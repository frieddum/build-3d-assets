"""Compare two registered silhouettes. Dependencies: NumPy and OpenCV."""

import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np


def read_mask(path, threshold):
    # imdecode also handles paths containing non-ASCII characters on Windows.
    pixels = cv.imdecode(np.fromfile(path, dtype=np.uint8), cv.IMREAD_UNCHANGED)
    if pixels is None or pixels.dtype not in (np.uint8, np.uint16):
        raise ValueError(f"{path} requires a supported 8-bit or 16-bit image")
    white = np.iinfo(pixels.dtype).max
    alpha = pixels[:, :, 3] if pixels.ndim == 3 and pixels.shape[2] == 4 else None
    if alpha is not None and alpha.min() < white:
        mask = alpha >= threshold * (white // 255)
        source = "alpha"
    else:
        mono = pixels if pixels.ndim == 2 else pixels[:, :, 0]
        if pixels.ndim == 3 and not np.all(pixels[:, :, :3] == mono[:, :, None]):
            raise ValueError(f"{path} requires a transparent background with alpha or a binary mask")
        if not np.all((mono == 0) | (mono == white)):
            raise ValueError(f"{path} must contain only black and white pixels")
        mask = mono == white
        source = "binary"
    area = int(mask.sum())
    if area == 0 or area == mask.size:
        raise ValueError(f"{path} has no separable foreground and background. Check the mask and threshold.")
    x, y, w, h = cv.boundingRect(mask.astype(np.uint8))
    return mask, {
        "source": source, "area_px": area, "bbox_xyxy": [x, y, x + w, y + h],
        "touches_frame": x == 0 or y == 0 or x + w == mask.shape[1] or y + h == mask.shape[0],
    }


def span(mask):
    """Vertical distance including both extremes and any enclosed holes."""
    h = mask.shape[0]
    return np.where(mask.any(axis=0), h - mask.argmax(axis=0) - mask[::-1].argmax(axis=0), 0)


def profile(reference, render):
    a, b = span(reference), span(render)
    delta = b - a
    error = np.abs(delta)
    worst = int(error.argmax())
    return {
        "mae_px": float(error[(a > 0) | (b > 0)].mean()),
        "max_abs_px": int(error[worst]),
        "worst_at": worst if error[worst] else None,
        "signed_difference_px": int(delta[worst]),
    }


def border(mask):
    eroded = cv.erode(mask.astype(np.uint8), np.ones((3, 3), np.uint8),
                      borderType=cv.BORDER_CONSTANT, borderValue=0)
    return mask & (eroded == 0)


def directed(source, target):
    distances = cv.distanceTransform((~target).astype(np.uint8), cv.DIST_L2, cv.DIST_MASK_PRECISE)
    return distances[source]


def contour(reference, render):
    a, b = border(reference), border(render)
    both = np.concatenate((directed(a, b), directed(b, a)))
    median, p95 = np.percentile(both, (50, 95))
    worst = int(both.argmax())
    count_a = int(a.sum())
    on_ref = worst < count_a
    point = None
    if both[worst] > 0:
        y, x = np.argwhere(a if on_ref else b)[worst if on_ref else worst - count_a]
        point = {"xy": [int(x), int(y)], "on": "reference" if on_ref else "render"}
    return {"median_px": float(median), "p95_px": float(p95), "max_px": float(both[worst]),
            "worst_point": point}


def regions(mask, kind, top):
    stats = cv.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)[2][1:]
    for i in np.argsort(-stats[:, cv.CC_STAT_AREA], kind="stable")[:top]:
        x, y, w, h, area = map(int, stats[i])
        yield {"kind": kind, "area_px": area, "bbox_xyxy": [x, y, x + w, y + h]}


def compare(reference, render, threshold=128, top=5):
    a, ref = read_mask(reference, threshold)
    b, result = read_mask(render, threshold)
    if a.shape != b.shape:
        raise ValueError(f"Canvas sizes differ, {a.shape[::-1]} and {b.shape[::-1]}")
    overlap = int((a & b).sum())
    missed = ref["area_px"] - overlap
    excess = result["area_px"] - overlap
    errors = [*regions(a & ~b, "missing", top), *regions(b & ~a, "extra", top)]
    return {
        "canvas_wh": list(a.shape[::-1]), "alpha_threshold": threshold,
        "reference": ref, "render": result,
        "iou": overlap / (overlap + missed + excess),
        "missing_fraction_of_reference": missed / ref["area_px"],
        "extra_fraction_of_reference": excess / ref["area_px"],
        "height_by_x": profile(a, b), "width_by_y": profile(a.T, b.T),
        "contour": contour(a, b),
        "largest_regions": sorted(errors, key=lambda group: -group["area_px"])[:top],
    }


def main():
    parser = argparse.ArgumentParser(
        description="Compare equal-size silhouettes without translating, cropping, or fitting them.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Use either a white subject on a pure black background with no gray pixels
or a subject on a transparent background. If transparency is present, alpha takes precedence.
The report is JSON on stdout. Coordinates start at zero in the upper left.
The right and bottom bounds of bbox_xyxy are exclusive. IoU is the area of
intersection divided by the area of union. Missing and excess areas are normalized
by the reference area. Profiles measure the span between outermost subject pixels
in rows or columns occupied by either silhouette. Signed error is render minus
reference. Contours use inner boundary pixels, including those around holes.
The median and p95 pool Euclidean distances to the nearest pixel on the other
contour in both directions. Error regions use eight-connected neighborhoods.
A matching silhouette only establishes agreement in this view.

Example  python -X utf8 compare.py mask.png render.png --top 3""")
    parser.add_argument("reference", type=Path, help="reference mask")
    parser.add_argument("render", type=Path, help="rendered mask in the same coordinates")
    parser.add_argument("--threshold", type=int, default=128, help="inclusive alpha threshold from 1 to 255 (default 128)")
    parser.add_argument("--top", type=int, default=5, help="number of largest mismatch regions to show (default 5)")
    args = parser.parse_args()
    if not 1 <= args.threshold <= 255 or args.top < 1:
        parser.error("--threshold must be between 1 and 255 and --top must be at least 1")
    try:
        print(json.dumps(compare(**vars(args)), indent=2, allow_nan=False))
    except (OSError, ValueError, cv.error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
