"""Import the internet artwork catalog into the Hugo site.

Reads research/internet/batch1/batch1.md (round 1 of the artwork search) and
the images beside it, and creates one page bundle per work:

  content/works/<slug>/index.md      front matter built from the catalog
  content/works/<slug>/painting.jpg  the cleanest available image

Safe to re-run whenever the catalog grows:
  * a bundle whose index.md already exists keeps its front matter (hand edits
    win), but a missing painting.jpg is filled in;
  * pass --refresh-images to replace painting.jpg in bundles that came from
    the catalog (source: internet) when a cleaner image has turned up.

Images are chosen by source: unwatermarked first (family blog, auction houses,
print sellers), then Bridgeman (faint mark), then Getty (boxed mark). Print
listings are trimmed of their white margins and caption lines.

Run from the repo root:  python tools/import_catalog.py [--refresh-images]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "research" / "internet" / "batch1" / "batch1.md"
IMAGES = CATALOG.parent
WORKS = ROOT / "content" / "works"
BOOKS = ROOT / "assets" / "images" / "books"

# Lower is better.
SOURCE_RANK = {
    "family-blog": 0,
    "invaluable": 1,
    "prints-com": 2,
    "bridgeman": 3,
    "getty": 4,
}

# Subject groupings used for the gallery filters (taxonomy "subjects").
SUBJECTS = {
    "barns": "Barns & Back Roads",
    "towns": "Gold Country Towns",
    "west": "Ranch & Range",
    "coast": "Coast & Harbor",
    "rivers": "Rivers & Seasons",
    "figures": "Figures & Flowers",
    "studio": "Studio & Sketchbook",
}

SUBJECT_OF = {
    "a-day-at-the-beach": "figures",
    "a-day-in-spring": "barns",
    "a-quiet-place": "rivers",
    "a-wet-day": "barns",
    "along-the-river": "rivers",
    "at-rest": "coast",
    "back-street": "towns",
    "banty-rooster": "figures",
    "boats-near-mendocino": "coast",
    "checking-the-calves": "west",
    "country-church": "barns",
    "digging-boys-at-work": "barns",
    "down-pour": "towns",
    "dusk": "rivers",
    "forgotten": "barns",
    "golden-autumn": "rivers",
    "jacksonville-road": "rivers",
    "late-march": "rivers",
    "main-street": "towns",
    "mark-twains-cabin": "towns",
    "old-hornitos": "towns",
    "on-the-pier": "coast",
    "posts-in-sunshine": "barns",
    "pursuit": "west",
    "quick-sketch-of-a-shack": "studio",
    "quiet-moments": "figures",
    "resting-for-a-while": "west",
    "splitting-the-herd": "west",
    "spring-at-dogtown": "towns",
    "spring-branding": "west",
    "streetlights": "towns",
    "the-old-farm": "barns",
    "the-searchers": "coast",
    "winter-decor": "towns",
    "autumn-in-jamestown": "towns",
}

# Slug overrides where the catalog title makes an awkward slug.
SLUG_OVERRIDE = {
    "Digging/Boys at Work": "digging-boys-at-work",
    "Quick Sketch of a Shack": "quick-sketch-of-a-shack",
}

FIELD = re.compile(r"^- ([^:]+):\s?(.*)$")


def slugify(title: str) -> str:
    if title in SLUG_OVERRIDE:
        return SLUG_OVERRIDE[title]
    s = title.lower().replace("'", "").replace("&", "and")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def parse(text: str):
    works = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        lines = block.splitlines()
        title = lines[0].strip()
        if title in ("Unconfirmed", "Could not download", "Search log"):
            continue
        fields, images = {}, []
        for line in lines[1:]:
            m = FIELD.match(line)
            if m and not images:
                fields[m.group(1).strip()] = m.group(2).strip()
            elif line.startswith("| images/"):
                cells = [c.strip() for c in line.strip("|").split("|")]
                images.append({
                    "file": cells[0].split("/", 1)[1],
                    "site": cells[1],
                    "page": cells[2],
                    "pixels": cells[4],
                    "watermark": cells[5].lower() == "yes",
                })
        works.append({"title": title, "fields": fields, "images": images})
    return works


def rank(img) -> tuple:
    m = re.search(r"--([a-z-]+)--\d+\.jpg$", img["file"])
    src = m.group(1) if m else "zzz"
    w, h = (int(v) for v in img["pixels"].split("x")) if "x" in img["pixels"] else (0, 0)
    return (img["watermark"], SOURCE_RANK.get(src, 9), -(w * h))


def trim_print(im: Image.Image) -> Image.Image:
    """Cut a print listing down to the painted image: drop white margins and
    the thin caption lines printed under it."""
    g = ImageOps.grayscale(im)
    w, h = g.size
    px = g.load()

    def ink(v):
        return v < 232

    rows = [sum(ink(px[x, y]) for x in range(0, w, 2)) / (w / 2) for y in range(h)]
    run, best, start = 0, (0, 0, h), 0
    for y, f in enumerate(rows + [0]):
        if f > 0.45:
            if run == 0:
                start = y
            run += 1
        else:
            if run > best[0]:
                best = (run, start, y)
            run = 0
    _, top, bottom = best
    cols = [sum(ink(px[x, y]) for y in range(top, bottom, 2)) / ((bottom - top) / 2) for x in range(w)]
    xs = [x for x, f in enumerate(cols) if f > 0.45]
    left, right = (xs[0], xs[-1] + 1) if xs else (0, w)
    pad = 3
    return im.crop((left + pad, top + pad, right - pad, bottom - pad))


def yaml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def front_matter(w, slug, chosen) -> str:
    f = w["fields"]
    subject = SUBJECT_OF.get(slug, "barns")
    kind = f.get("Type", "original")
    lines = ["---", f"title: {yaml_str(w['title'])}"]
    if f.get("Work ID"):
        lines.append(f"catalog_id: {f['Work ID']}")
    if f.get("Date"):
        lines.append(f"year: {yaml_str(f['Date'])}")
    medium = f.get("Medium") or "Transparent watercolor"
    if medium.lower().startswith("w/c"):
        medium = "Watercolor on paper"
    lines.append(f"medium: {yaml_str(medium)}")
    if f.get("Dimensions"):
        lines.append(f"size: {yaml_str(f['Dimensions'])}")
    if kind == "print":
        lines.append('edition: "Open-edition print (Haddad Fine Arts)"')
    if f.get("Description"):
        lines.append(f"description: {yaml_str(f['Description'])}")
    lines.append(f"subjects: [{yaml_str(SUBJECTS[subject])}]")
    lines.append("source: internet")
    lines.append(f"image_source: {yaml_str(chosen['site'])}")
    lines.append(f"image_page: {yaml_str(chosen['page'])}")
    lines.append(f"watermark: {'true' if chosen['watermark'] else 'false'}")
    others = [i for i in w["images"] if i is not chosen]
    if others:
        lines.append("also_seen:")
        for i in others:
            lines.append(f"  - {{site: {yaml_str(i['site'])}, page: {yaml_str(i['page'])}}}")
    # Clean images sort first in the gallery, then faint marks, then boxed marks.
    weight = 50 if not chosen["watermark"] else (60 if "Invaluable" in chosen["site"] else 70 if "Bridgeman" in chosen["site"] else 80)
    lines.append(f"weight: {weight}")
    lines.append("---")
    notes = f.get("Notes", "")
    body = ""
    if "Sold at" in notes:
        body = "\n" + notes.split(";")[0].strip().rstrip(".") + ".\n"
    return "\n".join(lines) + "\n" + body


def main() -> int:
    refresh = "--refresh-images" in sys.argv
    works = parse(CATALOG.read_text(encoding="utf-8"))
    BOOKS.mkdir(parents=True, exist_ok=True)
    made = kept = 0
    for w in works:
        if not w["images"]:
            continue
        slug = slugify(w["title"])
        chosen = sorted(w["images"], key=rank)[0]
        src = IMAGES / chosen["file"]
        if not src.exists():
            print(f"missing image {src.name}")
            continue

        if w["fields"].get("Type") == "book cover":
            im = Image.open(src).convert("RGB")
            im.thumbnail((1400, 1400), Image.LANCZOS)
            im.save(BOOKS / f"{slug}.jpg", quality=88, optimize=True, progressive=True)
            print(f"book  {slug}")
            continue

        d = WORKS / slug
        d.mkdir(parents=True, exist_ok=True)
        index, painting = d / "index.md", d / "painting.jpg"
        from_catalog = not index.exists() or "source: internet" in index.read_text(encoding="utf-8")

        if not painting.exists() or (refresh and from_catalog):
            im = Image.open(src).convert("RGB")
            if "prints-com" in chosen["file"] or "invaluable" in chosen["file"]:
                im = trim_print(im)
            im.thumbnail((2400, 2400), Image.LANCZOS)
            im.save(painting, quality=90, optimize=True, progressive=True)

        if not index.exists():
            index.write_text(front_matter(w, slug, chosen), encoding="utf-8")
            made += 1
            print(f"new   {slug:28s} <- {chosen['file']}")
        else:
            kept += 1
    print(f"{made} new works, {kept} existing kept")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
