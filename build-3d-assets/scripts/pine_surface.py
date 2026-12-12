"""Dry scale material for the annotated Pine_cone2 specimen.

Single-view estimates. The reference remains intact. The GLB contains only
the UV region in use, with separate sRGB pigment and linear surface maps.
"""
import cv2
import numpy as np


def _encode(ext, bgr, options=()):
    pixels = np.rint(np.clip(bgr, 0, 255)).astype(np.uint8)
    ok, buf = cv2.imencode(ext, pixels, list(options))
    if not ok:
        raise ValueError(f"Unable to encode {ext} texture")
    return buf.tobytes()


def _blur(a, radius):
    return cv2.GaussianBlur(a, (0, 0), radius)


def _fibres(shape, rng):
    # Fine, interrupted fibres undulate across the woody surface. Bend their
    # grain on a larger scale to avoid a regular comb at close range.
    h, w = shape
    def field(rows, cols):
        return cv2.resize(rng.standard_normal((rows, cols), dtype=np.float32),
                          (w, h), interpolation=cv2.INTER_CUBIC)
    y, x = np.indices(shape, dtype=np.float32)
    strands = .68*field(h//8, w) + .47*field(h//4, w//2) + .25*field(h, w)
    return cv2.remap(strands, x + field(24, 16)*7 + field(100, 58)*.6,
                     y + field(12, 12)*9, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def shelter(points, faces, samples=48):
    """Approximate ambient exposure of each vertex under a uniform sky.

    Project the shell from evenly distributed directions. Depth splats with
    a small bias avoid ray-tracing dependencies. Use this only to strengthen
    contacts between scales, without painting any particular light into them.
    """
    p = (points - points.mean(0)).astype(np.float32)
    p *= 380 / np.ptp(p, axis=0).max()
    a, b, c = p[faces.T]
    n = np.zeros_like(p)
    face = np.cross(b-a, c-a)
    for i in faces.T:
        np.add.at(n, i, face)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
    cloud = np.vstack((p, (a+b+c)/3))
    exposed, weight = np.zeros((2, len(p)), np.float32)
    size = int(np.ceil(np.max(np.linalg.norm(p, axis=1))))*2 + 8
    depth = np.empty((size, size), np.float32)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    for i in range(samples):
        z, t = (2*i+1)/samples-1, i*2.39996323
        r = np.sqrt(1-z*z)
        look = np.array([r*np.cos(t), r*np.sin(t), z], np.float32)
        right = np.array([-np.sin(t), np.cos(t), 0], np.float32)
        basis = np.stack((right, np.cross(look, right), look))
        x, y, d = (cloud @ basis.T).T
        ix, iy = (x + size/2).astype(int), (y + size/2).astype(int)
        depth.fill(-size)
        np.maximum.at(depth, (iy, ix), d)
        nearest = cv2.dilate(depth, kernel)[iy[:len(p)], ix[:len(p)]]
        w = np.maximum(0, n @ look)
        weight += w
        exposed += w * np.clip((d[:len(p)] - nearest + 7)/4, 0, 1)
    vis = exposed / np.maximum(weight, 1.e-6)
    # Smooth the visibility on each plate without crossing contact gaps.
    i, j = faces.ravel(), np.roll(faces, -1, axis=1).ravel()
    neighbors = np.bincount(i, minlength=len(p)).clip(1)
    for _ in range(2):
        vis = .45*vis + .55*np.bincount(i, weights=vis[j], minlength=len(p))/neighbors
    return .09 + .91*np.clip(vis*1.12, 0, 1)**1.35


def dry_scales(photo, uv):
    src = cv2.imdecode(np.fromfile(photo, np.uint8), cv2.IMREAD_COLOR)
    if src is None or src.shape[:2] != (2513, 3457):
        raise ValueError("The material is registered to Pine_cone2.jpg")
    # Whole 32-pixel blocks with padding for filtering at donor boundaries.
    px = uv * src.shape[1::-1]
    lo = np.maximum(0, (px.min(0)//32 - 1).astype(int)*32)
    hi = np.minimum(src.shape[1::-1], (px.max(0)//32 + 2).astype(int)*32)
    wood = src[lo[1]:hi[1], lo[0]:hi[0]].astype(np.float32)
    gray = cv2.cvtColor(wood, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    rng = np.random.default_rng(6173)

    # Suppress the broad lighting field and the flash on pale tips. Retain
    # medium pigment patches, local chroma and fine marks, with soft limits
    # where the photo contains almost no usable colour information.
    small = _blur(gray, 1.65)
    mid = _blur(gray, 8.)
    broad = cv2.resize(_blur(cv2.resize(gray, (w//8, h//8),
                                        interpolation=cv2.INTER_AREA), 6.), (w, h))
    texture = .30*(broad - 96) + .48*(mid - broad) + .62*(small - mid) + .88*(gray - small)
    fibres = _fibres(gray.shape, rng)
    value = 113 + 70*np.tanh(texture/66) + 10*fibres
    chroma = np.clip(wood-gray[..., None], -30, 30)
    # The geometry already carries a warm vertex tint and darker scale roots.
    bgr = value[..., None]*np.array([.87, .96, 1.055], np.float32) + .51*chroma
    color = _encode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 89])

    # Broken, weathered patches scatter light more broadly. Estimate them by
    # local contrast, not by using the inverse of the photographic brightness.
    grit = _blur(abs(small-mid), 3.)
    rough = .78 + .153*np.tanh(grit/11) + .055*np.tanh((mid-small)/21)
    rough = cv2.resize(rough, (w//4, h//4), interpolation=cv2.INTER_AREA)
    packed = np.zeros((*rough.shape, 3), np.float32)
    packed[..., 1] = 255*np.clip(rough, .76, .97)  # glTF green. Blue stays zero.
    mr = _encode(".png", packed, [cv2.IMWRITE_PNG_COMPRESSION, 6])

    # Only the finest band enters the normal map. Larger ridges and return
    # edges are geometry. Derivatives follow increasing glTF UV coordinates.
    pores = rng.standard_normal(gray.shape, dtype=np.float32)
    height = .021*(gray - small) + .42*_fibres(gray.shape, rng) + .14*pores
    height = cv2.resize(height, (w//2, h//2), interpolation=cv2.INTER_AREA)
    dv, du = np.gradient(height)
    normal = np.stack((np.ones_like(du), -dv, -du), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    flags = [cv2.IMWRITE_JPEG_QUALITY, 87]
    if hasattr(cv2, "IMWRITE_JPEG_SAMPLING_FACTOR_444"):
        flags.extend([cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    relief = _encode(".jpg", 127.5*(normal+1), flags)
    return (px-lo)/(hi-lo), color, mr, relief
