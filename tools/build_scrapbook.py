"""Build the Scrapbook section from the scans and their transcripts.

For each clipping or magazine feature this writes a page bundle:

  content/scrapbook/<slug>/index.md     front matter + the transcription
  content/scrapbook/<slug>/scan-NN.jpg  the scans, turned upright

Transcripts come from research/transcripts/*.md (one per article). Scans come
from research/scans; rotations are listed here because many pages were laid
on the scanner sideways or upside down.

Run from the repo root:  python tools/build_scrapbook.py
Re-running overwrites the generated bundles.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prepare_scans import load  # noqa: E402

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
TRANSCRIPTS = ROOT / "research" / "transcripts"
OUT = ROOT / "content" / "scrapbook"
MAX_SIDE = 1900

AW = "Art West Magazine {}.pdf"
T86 = "The Artist's Magazine #2 {}.pdf"
T91 = "The Artist's Magazine {}.pdf"
T94 = "The Artist's Magazine #3 {}.pdf"

# slug: (transcript, kind, sort date, [(scan, rotation)])
ITEMS = {
    "1974-evening-outlook-santa-monica": (
        "1974-12-02-evening-outlook-chamber-displays-art-by-hutchings.md", "Newspaper", "1974-12-02",
        [("Newspaper article 1st half.png", 0), ("Newspaper article 2nd half.png", 0)]),
    "1979-stockton-record-mother-lode-art": (
        "1979-08-31-stockton-record-gallery-features-mother-lode-art.md", "Newspaper", "1979-08-31",
        [("Gallery news article 1st half.png", 0), ("Gallery news article 2nd half.png", 0)]),
    "1979-union-democrat-gallery-opens": (
        "1979-09-07-union-democrat-lifelong-artist-opens-gallery.md", "Newspaper", "1979-09-07",
        [("Daily Union Newspaper article.png", 0)]),
    "1979-modesto-bee-artist-is-all-business": (
        "1979-12-16-modesto-bee-artist-is-all-business.md", "Newspaper", "1979-12-16",
        [("Modesto Bee News Article.png", 0)]),
    "1980-modesto-bee-painting-shacks": (
        "1980-10-19-modesto-bee-hes-made-an-art-of-painting-shacks.md", "Newspaper", "1980-10-19",
        [("Arts News Article left side.png", 0), ("Arts News Article right side.png", 0)]),
    "1981-palette-talk-wet-in-wet": (
        "1981-XX-palette-talk-watercolor-wet-in-wet.md", "Magazine", "1981-06-01",
        [("Palette Talk page 11.pdf", 0), ("Palette Talk page 10 .pdf", 180), ("Palette Talk Front Cover.pdf", 180)]),
    "1984-union-democrat-brush-to-paper": (
        "1984-04-27-union-democrat-brush-to-paper.md", "Newspaper", "1984-04-27",
        [("Article 1st half.png", 0), ("Article 2nd half.png", 0)]),
    "1985-art-west-a-love-affair": (
        "1985-03-art-west-lavere-hutchings-a-love-affair.md", "Magazine", "1985-03-01",
        [(AW.format("page 40"), 180), (AW.format("Cover"), 0), (AW.format("page 41"), 0),
         (AW.format("page 42"), 180), (AW.format("page 43"), 0), (AW.format("page 44"), 180)]),
    "1986-artists-magazine-making-your-colors-work": (
        "1986-05-artists-magazine-making-your-colors-work.md", "Magazine", "1986-05-01",
        [(T86.format("page 61"), 0), (T86.format("Front Cover"), 180), (T86.format("page 60"), 180),
         (T86.format("page 62"), 180), (T86.format("page 63"), 0), (T86.format("page 64"), 180),
         (T86.format("page 65"), 0)]),
    "1986-writing-on-watercolors": (
        "XXXX-XX-XX-union-democrat-writing-on-watercolors-a-blue-sky.md", "Newspaper", "1986-06-01",
        [("Writing on watercolors Quarter 1.png", 0)]),
    "1989-union-democrat-too-good-to-give-up": (
        "1989-04-28-union-democrat-too-good-to-give-up.md", "Newspaper", "1989-04-28",
        [("Too good to give up Left side.png", 0), ("Too good to give up Right side.png", 0)]),
    "1989-brochure-and-resume": (
        "1989-12-brochure-lavere-hutchings-watercolors.md", "Brochure", "1989-12-01",
        [("Watercolors Brochure.pdf", 90), ("Watercolors Brochure inside.pdf", 90)]),
    "1990-union-democrat-great-art-from-ordered-life": (
        "1990-04-27-union-democrat-great-art-from-ordered-life.md", "Newspaper", "1990-04-27",
        [("Weekend article 1st half.png", 0), ("Union Democrat 1st half.png", 0), ("Union Democrat 2nd half.png", 0),
         ("Small article #1.png", 0), ("Features and Regular Features.png", 0), ("Weekend article 2nd half.png", 0)]),
    "1991-artists-magazine-foreground-bugaboos": (
        "1991-02-artists-magazine-beating-foreground-bugaboos.md", "Magazine", "1991-02-01",
        [(T91.format("page 48"), 180), (T91.format("Front Cover"), 0), (T91.format("page 49"), 0),
         (T91.format("page 50"), 180), (T91.format("page 51"), 0), (T91.format("page 52"), 180),
         (T91.format("page 53"), 0)]),
    "1992-union-democrat-autumn-exhibit": (
        "1992-11-13-union-democrat-hutchings-to-unveil-new-works.md", "Newspaper", "1992-11-13",
        [("News Article 1st half.png", 0), ("News article 2nd half.png", 0)]),
    "1994-artists-magazine-get-ready-get-set-stop": (
        "1994-02-artists-magazine-get-ready-get-set-stop.md", "Magazine", "1994-02-01",
        [(T94.format("page 58 "), 180), (T94.format("Front Cover"), 0), (T94.format("page 59"), 0)]),
    "1995-union-democrat-spring-show": (
        "1995-04-28-union-democrat-new-work-unveiled.md", "Newspaper", "1995-04-28",
        [("Newspaper article Left.pdf", 90), ("Newspaper article Right.pdf", 90)]),
    "awards-certificates-and-ephemera": (
        "undated-ephemera-awards-forms-inscriptions.md", "Ephemera", "1968-01-01",
        [("Watercolors Black award #3.png", 270), ("Art Award Right Side.png", 0), ("Art Award Left Side.png", 180),
         ("Watercolors award #2.png", 90), ("Watercolors award.png", 90), ("Watercolors Blue Award.png", 90),
         ("Watercolors award sketch.png", 90), ("Hutchings Award.png", 0),
         ("Gallery and Watercoloring school form.png", 180), ("Watercolor Workshop form.pdf", 270),
         ("Watercolors business card.png", 270)]),
}

DATE_LABEL = {
    "1981-06-01": "1981", "1986-06-01": "about 1986", "1968-01-01": "1968 to 1993",
}


def header_and_body(text: str):
    lines = text.splitlines()
    title = lines[0].lstrip("# ").strip()
    meta, i = {}, 1
    while i < len(lines) and not lines[i].startswith("## "):
        m = re.match(r"^- \**([^:*]+):?\**:?\s*(.*)$", lines[i])
        if m:
            meta[m.group(1).strip().lower()] = m.group(2).strip()
        i += 1
    body = "\n".join(lines[i:]).strip()
    body = re.sub(r"^## Text\s*\n", "", body)
    body = re.sub(r"^## ", "### ", body, flags=re.M)
    return title, meta, body


def trim_paper(im: Image.Image, pad: int = 40) -> Image.Image:
    """Crop away empty scanner bed around a small item. Rows and columns
    count as content when more than 1.5% of their pixels are darker than the
    paper; a 2% margin at the scan edges is ignored (lid shadows)."""
    g = ImageOps.grayscale(im)
    w, h = g.size
    small = g.resize((w // 4, h // 4))
    sw, sh = small.size
    px = small.load()
    ex, ey = int(sw * 0.02), int(sh * 0.02)
    cols = [x for x in range(ex, sw - ex)
            if sum(px[x, y] < 205 for y in range(ey, sh - ey)) > 0.015 * sh]
    rows = [y for y in range(ey, sh - ey)
            if sum(px[x, y] < 205 for x in range(ex, sw - ex)) > 0.015 * sw]
    if not cols or not rows:
        return im
    l, r, t, b = cols[0] * 4, cols[-1] * 4 + 4, rows[0] * 4, rows[-1] * 4 + 4
    if (r - l) * (b - t) > 0.8 * w * h:
        return im
    return im.crop((max(0, l - pad), max(0, t - pad), min(w, r + pad), min(h, b + pad)))


def upright(scan: str, rot: int) -> Image.Image:
    im = load(scan)
    if rot:
        im = im.rotate(rot, expand=True)
    im = ImageOps.autocontrast(im, cutoff=0.2)
    im = trim_paper(im)
    im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    return im


def main() -> int:
    only = set(sys.argv[1:])
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, (tfile, kind, date, scans) in ITEMS.items():
        if only and slug not in only:
            continue
        title, meta, body = header_and_body((TRANSCRIPTS / tfile).read_text(encoding="utf-8"))
        title = title.replace("'A blue sk[cut off] in the pu[cut off]", "A blue sky in the puddle")
        d = OUT / slug
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        for n, (scan, rot) in enumerate(scans, 1):
            upright(scan, rot).save(d / f"scan-{n:02d}.jpg", quality=80, optimize=True, progressive=True)
        pub = meta.get("publication", "")
        fm = {
            "title": title,
            "date": date,
            "date_label": DATE_LABEL.get(date, ""),
            "clip_kind": kind,
            "publication": pub,
            "issue": meta.get("issue/date") or meta.get("issue date") or meta.get("date", ""),
            "byline": meta.get("byline", ""),
            "pages": meta.get("pages", ""),
            "scan_notes": meta.get("notes", ""),
        }
        lines = ["---"] + [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in fm.items() if v] + ["---", ""]
        (d / "index.md").write_text("\n".join(lines) + body + "\n", encoding="utf-8")
        print(f"{slug:48s} {len(scans)} scans")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
