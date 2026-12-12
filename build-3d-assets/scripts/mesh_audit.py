"""Read-only local mesh audit. Requires NumPy.

Supports uncompressed GLB 2.0 with indexed triangles and dense accessors.
Mesh coordinates only. No scene transforms, skinning, intermediate poses,
texture decoding, self-intersection tests or full glTF schema validation.
"""
import argparse
import json
from pathlib import Path
import struct
import sys

import numpy as np


def require(condition, message):
    if not condition:
        raise ValueError(message)


def uint(value):
    require(type(value) is int and value >= 0, f"Expected a nonnegative integer, got {value!r}")
    return value


def read_glb(path):
    data = memoryview(path.read_bytes())
    magic, version, size = struct.unpack_from("<4sII", data)
    require((magic, version, size) == (b"glTF", 2, len(data)), "Invalid GLB 2 header or length")
    offset = 12
    chunks = []
    for expected in (b"JSON", b"BIN\0"):
        length, kind = struct.unpack_from("<I4s", data, offset)
        offset += 8
        require(kind == expected and length % 4 == 0 and offset + length <= size,
                f"Expected a complete, aligned {expected!r} chunk")
        chunks.append(data[offset:offset+length])
        offset += length
    require(offset == size, "Extra chunks are unsupported")
    doc = json.loads(bytes(chunks[0]).decode("utf-8"))
    require(doc["asset"]["version"] == "2.0", "Only glTF 2.0 is supported")
    require(not doc.get("extensionsRequired"), "Required glTF extensions are unsupported")
    require(len(doc["buffers"]) == 1 and "uri" not in doc["buffers"][0],
            "Expected one embedded buffer")
    length = uint(doc["buffers"][0]["byteLength"])
    require(0 <= len(chunks[1]) - length <= 3, "Invalid binary buffer length")
    return doc, chunks[1][:length]


def view_bytes(doc, binary, index):
    view = doc["bufferViews"][uint(index)]
    require(uint(view["buffer"]) == 0 and "EXT_meshopt_compression" not in view.get("extensions", {}),
            "Expected an uncompressed bufferView in buffer 0")
    offset, length = uint(view.get("byteOffset", 0)), uint(view["byteLength"])
    require(length and offset + length <= len(binary), "bufferView out of range")
    return view, binary[offset:offset+length]


def accessor(doc, binary, index, semantic, expected_count=None):
    item = doc["accessors"][uint(index)]
    require("sparse" not in item and "bufferView" in item, "Only dense accessors are supported")
    view, data = view_bytes(doc, binary, item["bufferView"])
    count, kind, component = uint(item["count"]), item["type"], uint(item["componentType"])
    require(count and expected_count in (None, count), f"{semantic} has incorrect count")
    normalized = item.get("normalized", False)
    if semantic == "indices":
        require(kind == "SCALAR" and component in (5121, 5123, 5125) and not normalized
                and "byteStride" not in view, "Expected contiguous unsigned indices")
    elif semantic.startswith(("COLOR_", "TEXCOORD_")):
        kinds = ("VEC3", "VEC4") if semantic.startswith("COLOR_") else ("VEC2",)
        require(kind in kinds and ((component == 5126 and not normalized)
                                   or (component in (5121, 5123) and normalized is True)),
                f"Invalid {semantic} type or normalization")
    else:
        require(kind == "VEC3" and component == 5126 and not normalized, f"Expected float3 {semantic}")
    dtype = np.dtype({5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[component])
    width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[kind]
    packed = width * dtype.itemsize
    stride = uint(view.get("byteStride", packed))
    start = uint(item.get("byteOffset", 0))
    require(start % dtype.itemsize == 0 and (view.get("byteOffset", 0) + start) % dtype.itemsize == 0
            and stride >= packed and ("byteStride" not in view or (stride <= 252 and stride % 4 == 0))
            and start + (count - 1) * stride + packed <= len(data),
            f"Invalid {semantic} offset, stride or byte range")
    values = np.ndarray((count, width), dtype=dtype, buffer=data, offset=start,
                        strides=(stride, dtype.itemsize))
    if semantic == "indices":
        require(count % 3 == 0 and values.max() != np.iinfo(dtype).max, "Invalid triangle indices")
        return values.reshape(-1, 3).astype(np.int64)
    return values.astype(np.float64) / np.iinfo(dtype).max if normalized else values.astype(np.float64)


def texture_slots(doc, binary, primitive):
    """Report core material bindings only. Check image headers, never follow URIs."""
    if "material" not in primitive:
        return {}
    material = doc["materials"][uint(primitive["material"])]
    slots = {}
    for group in (material, material.get("pbrMetallicRoughness", {})):
        for key, info in group.items():
            if not key.endswith("Texture"):
                continue
            uv = "TEXCOORD_" + str(uint(info.get("texCoord", 0)))
            require(uv in primitive["attributes"], f"{key} references missing {uv}")
            tex = doc["textures"][uint(info["index"])]
            src = uint(tex["source"])
            image = doc["images"][src]
            require("bufferView" in image and "uri" not in image, "Only embedded images are supported")
            _, data = view_bytes(doc, binary, image["bufferView"])
            signature = {"image/png": b"\x89PNG\r\n\x1a\n", "image/jpeg": b"\xff\xd8\xff"}.get(image["mimeType"])
            require(signature and data[:len(signature)] == signature, f"Invalid or unsupported image {src}")
            slots[key] = {"image": src, "uv": uv}
    return slots


def edges(faces):
    # Packing the two vertex IDs into one key avoids high-overhead tuples for large meshes.
    a = faces.ravel().astype(np.uint64)
    b = faces[:, [1, 2, 0]].ravel().astype(np.uint64)
    keep = a != b
    a, b = a[keep], b[keep]
    keys = (np.minimum(a, b) << 32) | np.maximum(a, b)
    _, groups, counts = np.unique(keys, return_inverse=True, return_counts=True)
    direction = np.bincount(groups, weights=np.where(a < b, 1, -1))
    return {"open_edges": int((counts == 1).sum()), "nonmanifold_edges": int((counts > 2).sum()),
            "winding_conflicts": int(((counts == 2) & (direction != 0)).sum())}


def geometry(points, faces, normals=None):
    bad = int((~np.isfinite(points)).sum())
    if bad:
        return {"nonfinite_coordinates": bad, "degenerate_triangles": None,
                "orientation": "unknown", "passed": False}
    lo, hi = points.min(axis=0), points.max(axis=0)
    a, b, c = (points[faces[:, k]] for k in range(3))
    cross = np.cross(b - a, c - a)
    # Relative to each triangle, so tiny well-shaped details are preserved.
    scale = np.maximum.reduce([np.sum(e * e, axis=1) for e in (b - a, c - a, c - b)])
    flat = np.linalg.norm(cross, axis=1) <= 1e-12 * scale
    _, welded = np.unique(points, axis=0, return_inverse=True)
    topology = edges(welded.reshape(-1)[faces])
    closed = not any(topology.values()) and not flat.any()
    volume = float(np.einsum("ij,ij->", a - lo, cross) / 6) if closed else None
    orientation = "unknown" if not volume else ("outward" if volume > 0 else "inward")
    stats = {"min": lo.tolist(), "max": hi.tolist(), "dimensions": (hi - lo).tolist(),
             "nonfinite_coordinates": 0, "degenerate_triangles": int(flat.sum()),
             **topology, "signed_volume": volume, "orientation": orientation,
             "passed": not bool(flat.any())}
    if normals is not None and np.isfinite(normals).all():
        dot = np.einsum("ij,ij->i", cross, normals[faces].sum(axis=1))
        stats["faces_opposing_mean_normal"] = int(((dot < 0) & ~flat).sum())
        stats["zero_normals"] = int((np.linalg.norm(normals, axis=1) == 0).sum())
    return stats


def audit_mesh(doc, binary, mesh, closed):
    primitives = mesh["primitives"]
    require(primitives, "Mesh without primitives")
    n_targets = len(primitives[0].get("targets", []))
    parts, faces, positions, normals = [], [], [], []
    targets = [[] for _ in range(n_targets)]
    offset = 0
    for p in primitives:
        require(p.get("mode", 4) == 4 and "indices" in p, "Only indexed TRIANGLES are supported")
        require("KHR_draco_mesh_compression" not in p.get("extensions", {}), "Draco is unsupported")
        attrs = p["attributes"]
        xyz = accessor(doc, binary, attrs["POSITION"], "POSITION")
        idx = accessor(doc, binary, p["indices"], "indices")
        require(idx.max() < len(xyz), "Triangle references a missing vertex")
        require(offset + len(xyz) <= 2**32, "Too many vertices in one mesh")
        positions.append(xyz)
        faces.append(idx + offset)
        offset += len(xyz)
        bad_attrs = {}
        for name, acc in attrs.items():
            if name == "NORMAL" or name.startswith(("TEXCOORD_", "COLOR_")):
                values = accessor(doc, binary, acc, name, len(xyz))
                bad_attrs[name] = int((~np.isfinite(values)).sum())
                if name == "NORMAL":
                    normals.append(values)
        require(len(p.get("targets", [])) == n_targets, "Mismatched morph target count")
        for i, t in enumerate(p.get("targets", [])):
            require("POSITION" in t, "Each morph target must have POSITION deltas")
            targets[i].append(accessor(doc, binary, t["POSITION"], "POSITION", len(xyz)))
        parts.append({"vertices": len(xyz), "triangles": len(idx), "attributes": sorted(attrs),
                      "nonfinite_attributes": bad_attrs, "textures": texture_slots(doc, binary, p)})
    xyz, idx = np.concatenate(positions), np.concatenate(faces)
    normal = np.concatenate(normals) if len(normals) == len(parts) else None
    base = geometry(xyz, idx, normal)
    poses = [{"target_index": i, **geometry(xyz + np.concatenate(t), idx)} for i, t in enumerate(targets)]
    passed = all(s["passed"] and (not closed or s["orientation"] == "outward") for s in [base, *poses])
    return {"name": mesh.get("name"), "vertices": len(xyz), "triangles": len(idx),
            "primitives": parts, "indexed_edges": edges(idx), "base": base, "targets": poses,
            "passed": passed and not any(sum(p["nonfinite_attributes"].values()) for p in parts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    parser.add_argument("--closed", action="store_true",
                        help="Also require closed, consistently wound meshes with positive net volume")
    args = parser.parse_args()
    try:
        doc, binary = read_glb(args.glb)
        require(doc["meshes"], "No meshes found")
        meshes = [audit_mesh(doc, binary, mesh, args.closed) for mesh in doc["meshes"]]
        result = {"file": str(args.glb), "passed": all(m["passed"] for m in meshes),
                  "triangles": sum(m["triangles"] for m in meshes),
                  "has_textures": any(p["textures"] for m in meshes for p in m["primitives"]),
                  "require_closed": args.closed, "meshes": meshes,
                  "scope": "Mesh-local, per mesh, all stored vertices. Each POSITION target alone at weight 1. "
                           "Base and target edges join exact XYZ matches across primitives, including UV seams "
                           "and possibly distinct touching surfaces. Indexed edges keep primitives separate. "
                           "Orientation is net signed volume only. Core texture headers only. "
                           "No scene transforms, skinning, animation, self-intersection or full glTF checks."}
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))
        return 0 if result["passed"] else 1
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, OverflowError,
            struct.error, RecursionError) as exc:
        print(json.dumps({"passed": False, "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
