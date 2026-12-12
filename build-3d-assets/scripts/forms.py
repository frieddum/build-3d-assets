"""Small modelling library: variable sections, twist-free sweeps and static PBR GLB.
Right handed metres, Y up. See references/tools.md for construction and limits.
"""
import json
import struct
from pathlib import Path
import numpy as np


def unit(x):
    x = np.asarray(x, dtype=float)
    length = np.linalg.norm(x, axis=-1, keepdims=True)
    if not np.isfinite(length).all() or (length < 1e-13).any():
        raise ValueError("Undefined direction, repeated section or degenerate face")
    return x / length


def _basis(curve, guide):
    # Transport the first radial axis by the smallest rotation between successive tangents.
    d = unit(np.diff(curve, axis=0))
    tangents = np.vstack((d[0], unit(d[:-1] + d[1:]), d[-1]))
    a = tangents[0]
    if guide is None:
        guide = np.eye(3)[np.argmin(np.abs(a))]
    x = unit(np.cross(np.cross(a, guide), a))
    frames = [x]
    for b in tangents[1:]:
        axis = np.cross(a, b)
        den = 1 + np.dot(a, b)
        if den < 1e-7:
            raise ValueError("Reverse tangent. Add sections around the bend.")
        x = x + np.cross(axis, x) + np.cross(axis, np.cross(axis, x)) / den
        x = unit(x - b * np.dot(x, b))
        frames.append(x)
        a = b
    return np.array(frames), np.cross(tangents, frames)


def sweep(path, r, depth=None, *, sides=48, power=2., twist=0., guide=None):
    """Return rings [station,angle,xyz]. Radii, exponent and twist (rad) may vary per station."""
    path = np.asarray(path, dtype=float)
    if path.ndim != 2 or path.shape[1] != 3 or len(path) < 2 or sides < 3:
        raise ValueError("At least two 3D points and three sides required")
    def field(q):
        return np.broadcast_to(np.asarray(q, float), (len(path),))[:, None]
    rx, ry = field(r), field(r if depth is None else depth)
    n, roll = field(power), field(twist)
    if min(rx.min(), ry.min(), n.min()) <= 0:
        raise ValueError("Use positive radii and exponents")
    u, v = _basis(path, guide)
    phi = (np.arange(sides) * (2*np.pi / sides))[None, :]
    def shape(w):
        return np.sign(w) * np.where(abs(w) < 1e-12, 0., abs(w)) ** (2/n)
    x, y = rx * shape(np.cos(phi)), ry * shape(np.sin(phi))
    a = x*np.cos(roll) - y*np.sin(roll)
    b = y*np.cos(roll) + x*np.sin(roll)
    return path[:, None] + u[:, None]*a[..., None] + v[:, None]*b[..., None]


def lathe(profile, sides=96, *, offset=(0, 0, 0)):
    """Ordered (radius, height) pairs. For a vessel go up outside and down inside."""
    r, y = np.asarray(profile, dtype=float).T
    if len(r) < 2 or sides < 3 or np.min(r) <= 0:
        raise ValueError("Need >= 2 rings. Close a pole with a cap, not zero radius.")
    t = np.arange(sides) * (2*np.pi / sides)
    return np.stack((np.outer(r, np.cos(t)), np.broadcast_to(y[:, None], (len(y), sides)),
                     -np.outer(r, np.sin(t))), axis=-1) + offset


def skin(rings, *, caps=True, loop=False):
    """Bridge ordered rings. Loop joins the final ring to the first, e.g. a tire."""
    rings = np.asarray(rings, dtype=float)
    n, m, c = rings.shape
    if c != 3 or n < (3 if loop else 2) or m < 3:
        raise ValueError("Insufficient section data")
    k = np.arange(n*m).reshape(n, m)
    a, b = k, np.roll(k, -1, axis=1)
    q, d = np.roll(a, -1, axis=0), np.roll(b, -1, axis=0)
    sel = slice(None) if loop else slice(None, -1)
    faces = np.stack((a, b, d, a, d, q), -1)[sel].reshape(-1, 3)
    p = rings.reshape(-1, 3)
    if caps and not loop:
        h = np.full(m, len(p))
        p = np.vstack((p, rings[0].mean(0), rings[-1].mean(0)))
        faces = np.vstack((faces, np.stack((h, b[0], a[0]), 1), np.stack((h+1, a[-1], b[-1]), 1)))
    return p, faces


def srgb(code):
    """Convert hex sRGB to a linear RGB triple."""
    code = code.lstrip("#")
    if len(code) != 6:
        raise ValueError("Expected #RRGGBB")
    v = np.array(list(bytes.fromhex(code)), float)/255
    return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)


class Model:
    """Static components with independent PBR factors, vertex tint and UV maps."""
    def __init__(self):
        self.binary = bytearray()
        self.doc = {"asset": {"version": "2.0", "generator": "build-3d-assets / forms"},
                    "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [],
                    "materials": [], "bufferViews": [], "accessors": []}

    def _view(self, data):
        while len(self.binary) % 4:
            self.binary.append(0)
        views = self.doc["bufferViews"]
        views.append({"buffer": 0, "byteOffset": len(self.binary), "byteLength": len(data)})
        self.binary.extend(data)
        return len(views)-1

    def _attr(self, data, kind, bounds=False):
        a = np.ascontiguousarray(data, dtype="<u4" if kind == "SCALAR" else "<f4")
        entry = {"bufferView": self._view(a.tobytes()), "type": kind, "count": len(a),
                 "componentType": 5125 if kind == "SCALAR" else 5126}
        if bounds:
            entry.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        self.doc["accessors"].append(entry)
        return len(self.doc["accessors"])-1

    def _texture(self, source):
        data = source if isinstance(source, bytes) else Path(source).read_bytes()
        mime = ("image/jpeg" if data.startswith(b"\xff\xd8\xff") else
                "image/png" if data.startswith(b"\x89PNG\r\n\x1a\n") else None)
        if not mime:
            raise ValueError("Textures must be JPEG or PNG")
        images = self.doc.setdefault("images", [])
        textures = self.doc.setdefault("textures", [])
        images.append({"bufferView": self._view(data), "mimeType": mime})
        textures.append({"source": len(images)-1})
        return {"index": len(textures)-1}

    def add(self, name, geometry, color="#ffffff", rough=.48, metal=0., *,
            tint=None, uv=None, albedo=None, metallic_roughness=None, normal=None,
            normal_scale=1., two_sided=False, split_folds=False):
        if uv is None and any(x is not None for x in (albedo, metallic_roughness, normal)):
            raise ValueError("Texture needs UVs")
        if not np.isfinite(normal_scale) or normal_scale < 0:
            raise ValueError("Use a nonnegative finite normal scale")
        p, f = map(np.asarray, geometry)
        if p.ndim != 2 or p.shape[1] != 3 or not np.isfinite(p).all():
            raise ValueError("Invalid positions")
        if (f.ndim != 2 or f.shape[1] != 3 or not f.size or f.dtype.kind not in "ui"
                or f.min() < 0 or f.max() >= len(p)):
            raise ValueError("Expected in-range integer triangle indices")
        if not (0 <= rough <= 1 and 0 <= metal <= 1):
            raise ValueError("Material factors out of range")
        p = p.astype("<f4").astype(float)
        e = p[f]
        face = unit(np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0]))
        normals = np.zeros_like(p)
        for i in range(3):
            a = unit(e[:, (i+1)%3] - e[:, i])
            b = unit(e[:, (i+2)%3] - e[:, i])
            angle = np.arccos(np.clip(np.einsum("ij,ij->i", a, b), -1, 1))
            np.add.at(normals, f[:, i], face * angle[:, None])
        normals = unit(normals)
        if split_folds:
            # At a tight return a vertex shared by two sides can cast a highlight
            # through the other side. Break smoothing at those corners only.
            alignment = np.einsum("ijk,ik->ij", normals[f], face)
            row, col = np.where(alignment < .035)
            if len(row):
                f = f.astype(np.int64, copy=True)
                ref = np.r_[np.arange(len(p)), f[row, col]]
                f[row, col] = np.arange(len(p), len(ref))
                keep, inverse = np.unique(f, return_inverse=True)
                f = inverse.reshape(f.shape)
                p = p[ref[keep]]
                normals = np.vstack((normals, face[row]))[keep]
                if tint is not None:
                    tint = np.asarray(tint)[ref[keep]]
                if uv is not None:
                    uv = np.asarray(uv)[ref[keep]]
        attrs = {"POSITION": self._attr(p, "VEC3", True), "NORMAL": self._attr(normals, "VEC3")}
        for key, values, n in [("COLOR_0", tint, 3), ("TEXCOORD_0", uv, 2)]:
            if values is not None:
                values = np.asarray(values)
                if values.shape != (len(p), n) or not np.isfinite(values).all():
                    raise ValueError(f"{key} must have {n} finite components per vertex")
                if key == "COLOR_0" and (values.min() < 0 or values.max() > 1):
                    raise ValueError("Linear COLOR_0 must be in [0,1]")
                attrs[key] = self._attr(values, "VEC"+str(n))
        doc = self.doc
        pbr = {"baseColorFactor": [*srgb(color).tolist(), 1.0], "metallicFactor": metal,
               "roughnessFactor": rough}
        material = {"name": name, "pbrMetallicRoughness": pbr, "doubleSided": two_sided}
        if albedo is not None:
            pbr["baseColorTexture"] = self._texture(albedo)
        if metallic_roughness is not None:
            pbr["metallicRoughnessTexture"] = self._texture(metallic_roughness)
        if normal is not None:
            material["normalTexture"] = dict(self._texture(normal), scale=float(normal_scale))
        index = len(doc["meshes"])
        doc["materials"].append(material)
        primitive = {"attributes": attrs, "indices": self._attr(f.ravel(), "SCALAR"), "material": index}
        doc["meshes"].append({"name": name, "primitives": [primitive]})
        doc["nodes"].append({"mesh": index, "name": name})
        doc["scenes"][0]["nodes"].append(index)

    def save(self, path):
        if not self.doc["meshes"]:
            raise ValueError("No geometry to export")
        self.doc["buffers"] = [{"byteLength": len(self.binary)}]
        payload = json.dumps(self.doc, allow_nan=False, separators=(",", ":")).encode()
        payload += b" " * (-len(payload) % 4)
        buf = self.binary + bytes(-len(self.binary) % 4)
        with Path(path).open("xb") as out:
            out.write(struct.pack("<4sII", b"glTF", 2, 28+len(payload)+len(buf)))
            for key, chunk in [(b"JSON", payload), (b"BIN\0", buf)]:
                out.write(struct.pack("<I4s", len(chunk), key))
                out.write(chunk)
