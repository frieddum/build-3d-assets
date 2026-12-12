"""Read-only material diagnostics for forms.py GLBs. Requires NumPy and OpenCV."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct

import cv2
import numpy as np

from mesh_audit import accessor, read_glb, require, texture_slots, uint, view_bytes


def stats(label, values):
    q = np.percentile(values, [0, 5, 50, 95, 100])
    require(np.isfinite(q).all(), f"Invalid values in {label}")
    print(f"  {label}: " + "  ".join(f"{v:.4f}" for v in q))
    return q


def inspect(doc, binary, prim, dry):
    mat = doc["materials"][uint(prim["material"])] if "material" in prim else {}
    pbr = mat.get("pbrMetallicRoughness", {})
    slots = texture_slots(doc, binary, prim)  # Checks embedded PNG/JPEG signatures and UV bindings.
    images = set()

    def read(key):
        slot = slots[key]
        img = doc["images"][slot["image"]]
        _, data = view_bytes(doc, binary, img["bufferView"])
        flags = cv2.IMREAD_COLOR | cv2.IMREAD_ANYDEPTH | cv2.IMREAD_IGNORE_ORIENTATION
        bgr = cv2.imdecode(np.frombuffer(data, np.uint8), flags)
        require(bgr is not None, f"Could not decode {key}")
        images.add(sha256(bgr).digest())
        print(f"  {key} <- image {slot['image']}, {bgr.shape[1]}x{bgr.shape[0]}, {slot['uv']}")
        return bgr[..., ::-1].astype(np.float32) / float(np.iinfo(bgr.dtype).max)

    attrs = prim["attributes"]
    tint = accessor(doc, binary, attrs["COLOR_0"], "COLOR_0")[:, :3] if "COLOR_0" in attrs else 1.
    base = np.asarray(pbr.get("baseColorFactor", [1.] * 4)[:3], np.float32)
    weights = np.array([.2126, .7152, .0722], np.float32)
    if "baseColorTexture" in slots:
        rgb = read("baseColorTexture")
        rgb = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
        y = (rgb * base) @ weights
        stats("base linear Y (before vertex tint)", y)
        if min(y.shape) > 1:
            edge = np.maximum(abs(np.diff(y, axis=0)[:, :-1]), abs(np.diff(y, axis=1)[:-1]))
            stats("local |delta Y| (max of right/down)", edge)
        if "COLOR_0" in attrs:
            stats("vertex tint Y (separate)", tint @ weights)
        del rgb, y
    else:
        stats("base linear Y (factor x vertex tint)", (base * tint) @ weights)

    rf, mf = pbr.get("roughnessFactor", 1.), pbr.get("metallicFactor", 1.)
    require(0 <= rf <= 1 and 0 <= mf <= 1, "Invalid metallic or roughness factor")
    packed = read("metallicRoughnessTexture") if "metallicRoughnessTexture" in slots else np.ones(3)
    r = stats(f"roughness (linear G x {rf:g})", packed[..., 1] * rf)
    m = stats(f"metallic (linear B x {mf:g})", packed[..., 2] * mf)

    relief = False
    if "normalTexture" in slots:
        scale = mat["normalTexture"].get("scale", 1.)
        require(np.isfinite(scale), "Invalid normal scale")
        n = read("normalTexture") * 2 - 1  # Linear RGB, no sRGB transform.
        lengths = stats("tangent normal length (raw)", np.linalg.norm(n, axis=2))
        n[..., :2] *= scale
        norm = np.linalg.norm(n, axis=2)
        require(norm.min() > 0 and np.isfinite(norm).all(), "Invalid scaled normal")
        n /= norm[..., None]
        tilt = stats(f"tilt in degrees (XY scale {scale:g})", np.degrees(np.arccos(n[..., 2])))
        relief = (.85 <= lengths[1] and lengths[3] <= 1.15 and scale > 0
                  and 2 <= tilt[3] <= 35 and np.std(n[..., :2], axis=(0, 1)).max() > .01)
    else:
        print("  No normal map. Using mesh normals.")

    if dry:
        require(len(images) == 3, "Dry cone needs three distinct base, metallic-roughness and normal images")
        require(r[0] >= .65 and r[2] >= .75 and r[3] - r[1] >= .04,
                "Dry cone needs roughness min >= .65, median >= .75 and p95-p05 >= .04")
        require(m[4] == 0, "Dry cone requires zero effective metallic")
        require(relief, "Dry cone needs varied forward normals with moderate scaled tilt")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    parser.add_argument("--dry-cone", action="store_true", help="Enforce example-specific dry cone checks")
    args = parser.parse_args()
    try:
        doc, binary = read_glb(args.glb)
        print("Full texture and vertex statistics, not surface sampling or physical measurements.")
        print("Columns: min  p05  p50  p95  max. Untextured channels use 1 x factor.")
        count = 0
        for mesh in doc["meshes"]:
            for prim in mesh["primitives"]:
                print(f"{mesh.get('name', 'Mesh')} / material {prim.get('material', 'default')}")
                inspect(doc, binary, prim, args.dry_cone)
                count += 1
        require(count, "No primitives")
        if args.dry_cone:
            print("Dry cone regression passed.")
    except (ValueError, KeyError, TypeError, IndexError, OSError, struct.error, cv2.error) as exc:
        parser.exit(1, f"Material audit failed: {exc}\n")


if __name__ == "__main__":
    main()
