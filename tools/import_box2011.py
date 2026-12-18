"""Import the family's May 2011 photographs of originals (research/box2011, P1030187 to P1030357).

The family laid each original on a dark table and photographed it with a 10-megapixel camera.
For every photo, tools/box2011_corners.json holds the four corners of the painting (measured by
hand at full resolution, TL TR BR BL, in pixels after EXIF orientation), an optional rotation,
and, for the Walter Foster lesson boards, the corners of the whole board.

This script straightens each painting, takes out the indoor colour cast using the white of the
paper, mat or board around it, and writes a page bundle per work: painting.jpg, plus board.jpg
for the lesson boards. Titles and text come from WORKS below. Pages that already exist are
rewritten only in the fields this script owns, so hand edits to the body are kept.

The nudes in the box (P1030246 to P1030262, P1030267) are left out on purpose, like the nudes
from the old websites, until the family decides. The papers (clippings, letters, certificates)
are transcribed separately in research/transcripts/ and go into the scrapbook.

Run from the repo root:  python tools/import_box2011.py [slug ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PHOTOS = ROOT / "research" / "box2011"
CORNERS = Path(__file__).resolve().parent / "box2011_corners.json"
WORKS = ROOT / "content" / "works"
MAX_SIDE = 2400
BOARD_SIDE = 2000

from box2011_catalog import WORKS as CATALOG  # noqa: E402  (titles, rooms and text; kept apart for length)


def load(n: int) -> np.ndarray:
    im = ImageOps.exif_transpose(Image.open(PHOTOS / f"P1030{n}.JPG")).convert("RGB")
    return np.asarray(im)


def warp(a: np.ndarray, quad, inset: float = 0.0) -> np.ndarray:
    P = np.array(quad, np.float32)
    if inset:
        c = P.mean(0)
        P = P + (c - P) / np.linalg.norm(c - P, axis=1, keepdims=True) * inset
    wt = (np.linalg.norm(P[1] - P[0]) + np.linalg.norm(P[2] - P[3])) / 2
    ht = (np.linalg.norm(P[3] - P[0]) + np.linalg.norm(P[2] - P[1])) / 2
    D = np.array([[0, 0], [wt, 0], [wt, ht], [0, ht]], np.float32)
    M = cv2.getPerspectiveTransform(P, D)
    return cv2.warpPerspective(a, M, (int(round(wt)), int(round(ht))), flags=cv2.INTER_LANCZOS4)


def white_reference(a: np.ndarray, quad, grow: float = 0.06):
    """Mean colour of the brightest neutral pixels in and around the quad (paper, mat or gutter)."""
    P = np.array(quad, np.float32)
    c = P.mean(0)
    big = c + (P - c) * (1 + grow)
    mask = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(mask, [big.astype(np.int32)], 1)
    px = a[mask.astype(bool)].reshape(-1, 3).astype(np.float32)
    hsv = cv2.cvtColor(px.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2HSV).reshape(-1, 3)
    v = hsv[:, 2].astype(np.float32)
    sel = (hsv[:, 1] < 60) & (v >= np.percentile(v, 88))
    if sel.sum() < 500:
        return None
    return px[sel].mean(0)


def correct(img: np.ndarray, ref) -> np.ndarray:
    f = img.astype(np.float32)
    if ref is not None:
        gain = ref.mean() / np.maximum(ref, 1)
        f = f * np.clip(gain, 0.8, 1.25)
    lum = f.mean(2)
    lo, hi = np.percentile(lum, 0.3), np.percentile(lum, 99.6)
    f = (f - lo) * (244.0 - 6.0) / max(hi - lo, 1) + 6.0
    return np.clip(f, 0, 255).astype(np.uint8)


def save(arr: np.ndarray, dest: Path, side: int, rot: int = 0):
    im = Image.fromarray(arr)
    if rot:
        im = im.rotate(rot, expand=True)
    im.thumbnail((side, side), Image.LANCZOS)
    im.save(dest, quality=90, optimize=True, progressive=True)


def split(path: Path):
    text = path.read_text(encoding="utf-8")
    _, fm, body = text.split("---\n", 2)
    return yaml.safe_load(fm), body


def write(path: Path, fm: dict, body: str):
    dumped = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=1000)
    path.write_text(f"---\n{dumped}---\n{body}", encoding="utf-8")


OWNED = ("title", "year", "medium", "size", "place", "subjects", "description", "untitled",
         "source", "image_note", "catalog_id", "photo", "photo_date", "weight", "alt_titles")


def main() -> int:
    corners = json.loads(CORNERS.read_text(encoding="utf-8"))
    only = set(sys.argv[1:])
    for i, w in enumerate(CATALOG, 1):
        slug = w["slug"]
        if only and slug not in only:
            continue
        n = w["photo"]
        c = corners[str(n)]
        if not (PHOTOS / f"P1030{n}.JPG").exists():
            print(f"{slug}: P1030{n}.JPG not in {PHOTOS}, skipped")
            continue
        a = load(n)
        ref = None if c.get("kind") == "oil" else white_reference(a, c.get("board_quad") or c["quad"])
        bundle = WORKS / slug
        bundle.mkdir(parents=True, exist_ok=True)
        save(correct(warp(a, c["quad"], inset=w.get("inset", 4)), ref), bundle / "painting.jpg", MAX_SIDE, c.get("rot", 0))
        if c.get("board_quad") and w.get("board", True):
            save(correct(warp(a, c["board_quad"]), ref), bundle / "board.jpg", BOARD_SIDE, c.get("rot", 0))
        elif (bundle / "board.jpg").exists():
            (bundle / "board.jpg").unlink()

        if w.get("image_only"):  # a better image of a work already on the site: keep its page, swap the picture
            index = bundle / "index.md"
            old, body = split(index)
            old.update({"source": "photo", "photo": f"P1030{n}", "photo_date": w.get("photo_date")})
            old.pop("image_note", None)
            old.pop("watermark", None)
            if w.get("image_note"):
                old["image_note"] = w["image_note"]
            write(index, {k: v for k, v in old.items() if v not in (None, "", [])}, body)
            print(f"{slug:48s} P1030{n} (image only)")
            continue

        fm = {
            "title": w["title"],
            "year": w.get("year"),
            "medium": w.get("medium", "Transparent watercolor"),
            "size": w.get("size"),
            "place": w.get("place"),
            "subjects": [w["room"]],
            "description": w.get("description"),
            "untitled": w.get("untitled"),
            "alt_titles": w.get("alt_titles"),
            "source": "photo",
            "image_note": w.get("image_note"),
            "photo": f"P1030{n}",
            "photo_date": w.get("photo_date"),
            "catalog_id": f"FB-{i:04d}",
            "weight": w.get("weight", 60),
        }
        fm = {k: v for k, v in fm.items() if v not in (None, "", [])}
        index = bundle / "index.md"
        if index.exists():
            old, body = split(index)
            for k in OWNED:
                old.pop(k, None)
            old.update(fm)
            fm = {k: old[k] for k in list(fm) + [k for k in old if k not in fm]}
        else:
            body = w.get("body", "")
            body = ("\n" + body.strip() + "\n") if body.strip() else ""
        write(index, fm, body)
        print(f"{slug:48s} P1030{n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
