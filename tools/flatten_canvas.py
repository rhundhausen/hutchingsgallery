"""Unwarp a Great Big Canvas product render into a flat image of the painting.

Their renders show a gallery-wrapped canvas seen from the left: a gray wrapped
edge on the left, the front face running to the right border of the picture,
and top and bottom edges that converge symmetrically toward the right. We find
the four corners of the front face and map them back to a rectangle.
"""

from __future__ import annotations

import numpy as np
from PIL import Image


def corners(im: Image.Image):
    a = np.asarray(im.convert("L")).astype(float)
    h, w = a.shape
    ink = a < 243

    # Left edge of the front face: the strongest vertical edge just right of
    # the wrapped side strip, measured across the middle rows.
    mid = slice(h // 4, 3 * h // 4)
    prof = np.median(a[mid, 40:200], axis=0)
    jumps = np.abs(np.diff(prof))
    side_start = next(i for i, v in enumerate(prof) if v < 243)
    x0 = 40 + side_start + 4 + int(np.argmax(jumps[side_start + 4:side_start + 60])) + 1

    # Top edge: first ink row in each column, fitted with a line.
    xs = np.arange(x0 + 30, w - 4)
    tops = np.array([np.argmax(ink[:, x]) for x in xs])
    k, m = np.polyfit(xs, tops, 1)
    keep = np.abs(tops - (k * xs + m)) < 3
    k, m = np.polyfit(xs[keep], tops[keep], 1)
    top = lambda x: k * x + m

    # Bottom right: the last ink row at the right border (no shadow there).
    col = ink[:, w - 2]
    b1 = h - 1 - int(np.argmax(col[::-1]))
    centre = (top(w - 1) + b1) / 2
    t0 = top(x0)
    b0 = 2 * centre - t0
    return [(x0, t0), (w - 1, top(w - 1)), (w - 1, b1), (x0, b0)]


def flatten(im: Image.Image, aspect: float | None = None, inset: int = 2) -> Image.Image:
    (x0, t0), (x1, t1), (_, b1), (_, b0) = corners(im)
    height = b0 - t0
    if aspect is None:
        # Foreshortening factor measured on renders with a known flat copy.
        aspect = (x1 - x0) * 1.105 / height
    out_h = int(round(height))
    out_w = int(round(height * aspect))
    quad = (x0, t0, x0, b0, x1, b1, x1, t1)  # TL, BL, BR, TR
    flat = im.convert("RGB").transform((out_w, out_h), Image.QUAD, quad, Image.BICUBIC)
    return flat.crop((inset, inset, out_w - inset, out_h - inset))


def flatten_to_reference(render_path, reference_path, inset: int = 3) -> Image.Image:
    """Unwarp a render into the frame of a flat copy of the same painting.

    Matches SIFT features between the flat copy (any size, may carry a
    watermark) and the render, so the result has the painting's true
    proportions. Returns the part of the painting the canvas shows, at the
    render's own resolution.
    """
    import cv2

    ren = cv2.imread(str(render_path))
    ref = cv2.imread(str(reference_path), cv2.IMREAD_GRAYSCALE)
    sift = cv2.SIFT_create()
    k1, d1 = sift.detectAndCompute(ref, None)
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(ren, cv2.COLOR_BGR2GRAY), None)
    pairs = cv2.BFMatcher().knnMatch(d1, d2, k=2)
    good = [a for a, b in pairs if a.distance < 0.75 * b.distance]
    src = np.float32([k1[g.queryIdx].pt for g in good])
    dst = np.float32([k2[g.trainIdx].pt for g in good])
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 3.0)
    if H is None or mask.sum() < 40:
        raise ValueError(f"too few feature matches for {render_path}")

    quad = np.float32(corners(Image.open(render_path))).reshape(-1, 1, 2)
    face = cv2.perspectiveTransform(quad, np.linalg.inv(H)).reshape(-1, 2)  # TL, TR, BR, BL
    left, right = max(face[0][0], face[3][0]), min(face[1][0], face[2][0])
    top, bottom = max(face[0][1], face[1][1]), min(face[2][1], face[3][1])
    scale = (face[3][1] - face[0][1]) and (quad[3][0][1] - quad[0][0][1]) / (face[3][1] - face[0][1])
    S = np.array([[scale, 0, -left * scale], [0, scale, -top * scale], [0, 0, 1]])
    size = (int((right - left) * scale), int((bottom - top) * scale))
    flat = cv2.warpPerspective(ren, S @ np.linalg.inv(H), size, flags=cv2.INTER_CUBIC)
    flat = flat[inset:-inset, inset:-inset]
    return Image.fromarray(cv2.cvtColor(flat, cv2.COLOR_BGR2RGB)), int(mask.sum())


def unwarp_quad(im: Image.Image, quad, inset: int = 6) -> Image.Image:
    """Cut a painting out of a photo of it in its frame.

    quad is the painting's corners in the photo, TL, TR, BR, BL. The output
    keeps the average width and height of the quad, trimmed by inset pixels so
    no mat or liner shows at the edges.
    """
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = quad
    width = ((x1 - x0) + (x2 - x3)) / 2
    height = ((y3 - y0) + (y2 - y1)) / 2
    w, h = int(round(width)), int(round(height))
    flat = im.convert("RGB").transform((w, h), Image.QUAD, (x0, y0, x3, y3, x2, y2, x1, y1), Image.BICUBIC)
    return flat.crop((inset, inset, w - inset, h - inset))
