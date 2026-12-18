"""Cut paintings, portraits and ephemera out of the family scans.

Reads the 300 dpi scans in research/scans (PNG files, and the JPEG embedded in
each single-page PDF), rotates them upright, crops each item and writes
web-ready masters into the Hugo site:

  content/works/<slug>/painting.jpg   paintings (one page bundle per work)
  assets/images/<name>.jpg|png        portraits, signature, ephemera

Boxes are (left, top, right, bottom) in pixels of the page *after* rotation.
Rotation is in degrees counter-clockwise (Pillow convention).

Run from the repo root:  python tools/prepare_scans.py
Existing outputs are overwritten; front matter (index.md) is never touched.
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image, ImageOps, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SCANS = ROOT / "research" / "scans"
WORKS = ROOT / "content" / "works"
ASSETS = ROOT / "assets" / "images"

MAX_SIDE = 2400

AW = "Art West Magazine page {}.pdf"
TAM86 = "The Artist's Magazine #2 page {}.pdf"
TAM91 = "The Artist's Magazine page {}.pdf"
TAM94 = "The Artist's Magazine #3 page {}.pdf"

# slug, source file, rotation, box, colour-correct?
PAINTINGS = [
    ("carmel", AW.format(41), 0, (962, 458, 2290, 2480), True),
    ("last-cowboy-in", AW.format(42), 180, (232, 216, 2168, 1395), True),
    ("splitting-the-herd", AW.format(42), 180, (556, 1722, 2362, 2968), True),
    ("old-family-home", AW.format(43), 0, (272, 196, 2196, 1648), True),
    ("banty-rooster", AW.format(44), 180, (230, 290, 1606, 1296), True),
    ("winter-decor", TAM91.format(49), 0, (0, 110, 2282, 2552), True),
    ("mendocino", TAM91.format(51), 0, (125, 125, 2285, 2925), True),
    ("autumn-in-genoa", TAM91.format(52), 180, (390, 195, 2490, 1740), True),
    ("down-by-the-ocean", TAM91.format(53), 0, (45, 110, 2165, 1635), True),
    ("early-mendocino", TAM86.format(60), 180, (285, 775, 2515, 2795), True),
    ("old-school-at-milton", TAM86.format(63), 0, (120, 725, 2262, 2200), True),
    ("lower-falls", TAM86.format(64), 180, (245, 805, 1355, 1597), True),
    ("early-summer", TAM86.format(64), 180, (295, 1645, 1357, 2347), True),
    ("wet-street-in-jamestown", TAM86.format(65), 0, (18, 740, 1132, 2272), True),
    ("jamestown-1984", TAM94.format(59), 0, (62, 0, 2208, 1482), True),
    ("sundown", "Palette Talk page 10 .pdf", 180, (175, 1175, 2550, 3025), True),
    ("coulterville", "Watercolors Brochure.pdf", 90, (195, 165, 1405, 945), False),
    ("jenny-and-ethel", "Watercolors Brochure.pdf", 90, (185, 1235, 1415, 2105), False),
    ("california-poppies", "Watercolors Brochure.pdf", 90, (1655, 505, 3235, 2495), False),
    ("weathered-buildings", "Brown Building Art piece.png", 90, (75, 130, 3170, 2420), False),
    ("boats-at-kingston", "Sketching of boats.png", 90, (0, 0, 3300, 2550), False),
    ("color-wheel", "Color Art piece.png", 0, (115, 165, 2500, 3000), False),
    ("texture-studies", "Texture Art piece.png", 0, (45, 60, 2400, 3300), False),
]

# name, source, rotation, box, mode ("photo" | "ink")
EXTRAS = [
    ("portrait-straw-hat", AW.format(40), 180, (305, 1750, 1636, 3066), "photo"),
    ("portrait-hennings", "Palette Talk page 10 .pdf", 180, (372, 122, 1012, 1018), "photo"),
    ("dedication-1985", AW.format(40), 180, (1085, 1005, 1730, 1490), "ink"),
    ("note-to-dorothy", TAM86.format(65), 0, (1190, 2125, 2310, 2840), "ink"),
    ("signature-brochure", "Watercolors Brochure.pdf", 90, (1715, 190, 2370, 395), "ink"),
    ("signature-blue", TAM86.format(65), 0, (1265, 470, 2310, 735), "ink"),
    ("neon-inland-empire", "Inland Empire.png", 0, (490, 130, 3185, 2250), "photo"),
]


def load(name: str) -> Image.Image:
    path = SCANS / name
    if not path.exists():  # tolerate stray spaces in scan names
        alt = [p for p in SCANS.iterdir() if p.name.replace(" ", "") == name.replace(" ", "")]
        if not alt:
            raise FileNotFoundError(path)
        path = alt[0]
    if path.suffix.lower() == ".pdf":
        doc = fitz.open(path)
        xref = doc[0].get_images()[0][0]
        data = doc.extract_image(xref)["image"]
        return Image.open(io.BytesIO(data)).convert("RGB")
    return Image.open(path).convert("RGB")


# Plates the magazine printed back to front (the signature reads in mirror
# writing); the family's photographs of the originals show the true way round.
MIRRORED = {"banty-rooster"}


def cut(src: str, rot: int, box) -> Image.Image:
    im = load(src)
    if rot:
        im = im.rotate(rot, expand=True)
    w, h = im.size
    l, t, r, b = box
    return im.crop((max(0, l), max(0, t), min(w, r), min(h, b)))


def tidy(im: Image.Image, colour: bool) -> Image.Image:
    """Gentle cleanup of a magazine reproduction: neutralise the yellowed
    paper cast per channel and soften the halftone screen a little."""
    if colour:
        im = ImageOps.autocontrast(im, cutoff=(0.2, 0.4))
        im = im.filter(ImageFilter.GaussianBlur(0.6)).filter(
            ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))
    return im


def shrink(im: Image.Image, side: int = MAX_SIDE) -> Image.Image:
    im = im.copy()
    im.thumbnail((side, side), Image.LANCZOS)
    return im


def ink_png(im: Image.Image, colour=(63, 53, 52)) -> Image.Image:
    """Turn dark ink on paper into coloured ink on transparency."""
    g = ImageOps.autocontrast(im.convert("L"), cutoff=1)
    # darker = more opaque; drop the paper entirely
    alpha = g.point(lambda v: 0 if v > 200 else int(min(255, (200 - v) * 1.8)))
    out = Image.new("RGBA", im.size, colour + (0,))
    out.putalpha(alpha)
    return out


def main() -> int:
    only = set(sys.argv[1:])
    for slug, src, rot, box, colour in PAINTINGS:
        if only and slug not in only:
            continue
        im = shrink(tidy(cut(src, rot, box), colour))
        if slug in MIRRORED:
            im = ImageOps.mirror(im)
        d = WORKS / slug
        d.mkdir(parents=True, exist_ok=True)
        im.save(d / "painting.jpg", quality=90, optimize=True, progressive=True)
        print(f"work  {slug:28s} {im.size}")

    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, src, rot, box, mode in EXTRAS:
        if only and name not in only:
            continue
        im = cut(src, rot, box)
        if mode == "ink":
            colour = (36, 44, 161) if "blue" in name or "note" in name else (63, 53, 52)
            out = ink_png(shrink(im, 1400), colour)
            out.save(ASSETS / f"{name}.png", optimize=True)
        else:
            out = shrink(ImageOps.autocontrast(im, cutoff=0.3), 1600)
            out.save(ASSETS / f"{name}.jpg", quality=88, optimize=True, progressive=True)
        print(f"asset {name:28s} {out.size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
