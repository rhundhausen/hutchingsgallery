"""Import round 2 of the internet artwork search (research/internet/batch2).

Batch 2 brought three kinds of picture, each handled differently:

  * Great Big Canvas product renders: clean copies of paintings the site only
    had with Getty or Bridgeman watermarks. Each render is unwarped into the
    frame of the existing flat copy (tools/flatten_canvas.py) and replaces it.
  * eBay dealer photos of framed originals: new works. The painting is cut out
    of the photo from four hand-measured corners.
  * Small print-seller previews: used only where nothing better exists.

Listings that duplicate a better image already on the site are recorded under
also_seen. Pages that already exist keep their hand edits; only the image
fields named below are changed.

Run from the repo root:  python tools/import_batch2.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flatten_canvas import flatten, flatten_to_reference, unwarp_quad  # noqa: E402
from import_catalog import parse  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BATCH = ROOT / "research" / "internet" / "batch2"
WORKS = ROOT / "content" / "works"

GBC_NOTE = "Flattened from the print seller's picture of a stretched canvas, which trims a little from each edge"
PHOTO_NOTE = "Cut from the seller's photograph of the framed painting"
SMALL_NOTE = "A small preview from the print seller; a larger photograph is wanted"

# Catalog title -> existing slug, for works already on the site.
EXISTING = {
    "A Wet Day": "a-wet-day",
    "Down Pour": "down-pour",
    "Forgotten": "forgotten",
    "Golden Autumn": "golden-autumn",
    "Late March": "late-march",
    "Mark Twain's Cabin": "mark-twains-cabin",
    "Old Hornitos": "old-hornitos",
    "Spring at Dogtown": "spring-at-dogtown",
    "Street Lights": "streetlights",
    "The Old Farm": "the-old-farm",
    "Splitting the Herd": "splitting-the-herd",
    "Spring Branding": "spring-branding",
    "Checking the Calves": "checking-the-calves",
    "Resting for a While": "resting-for-a-while",
    "Quiet Moments": "quiet-moments",
    "The Banty Rooster": "banty-rooster",
}

# Existing works whose watermarked image the canvas render replaces.
REPLACE_WITH_CANVAS = {
    "a-wet-day", "down-pour", "forgotten", "golden-autumn", "late-march",
    "mark-twains-cabin", "old-hornitos", "spring-at-dogtown", "streetlights", "the-old-farm",
}

# New works: catalog title -> page settings. "quad" is TL, TR, BR, BL in the photo.
NEW = {
    "Dogtown Road Barn": dict(
        slug="dogtown-road-barn", subject="Barns & Back Roads", file="dogtown-road-barn--great-big-canvas--01.jpg",
        canvas_aspect=1.33, note=GBC_NOTE, weight=50,
        body="The inscription beside his signature reads \"Dogtown Rd. Barn\" and \"Demo\", which suggests he painted it as a class demonstration.\n"),
    "A Quiet Place (eBay original)": dict(
        slug="a-quiet-place-sunset", title="A Quiet Place", subject="Rivers & Seasons", file="a-quiet-place--ebay--01.jpg",
        quad=[(271, 237), (1316, 219), (1302, 979), (284, 1005)], inset=14, trim=(0, 6, 0, 0), note=PHOTO_NOTE, weight=55,
        body="Not the snowy river at dusk of the same name: this *A Quiet Place* is a still pond at sunset. An original, signed lower right, offered on eBay in a gold frame in 2026.\n"),
    "Evening Glow I": dict(
        slug="evening-glow-i", subject="Rivers & Seasons", file="evening-glow-i--ebay--01.jpg", size="10 x 16",
        quad=[(345, 239), (814, 239), (850, 1279), (311, 1279)], inset=8, note=PHOTO_NOTE, weight=55,
        body="One of a pair with [Evening Glow II](/works/evening-glow-ii/). Both originals were offered by the same eBay seller in 2026.\n"),
    "Evening Glow II": dict(
        slug="evening-glow-ii", subject="Rivers & Seasons", file="evening-glow-ii--ebay--01.jpg",
        quad=[(348, 236), (822, 236), (850, 1280), (314, 1281)], inset=8, note=PHOTO_NOTE, weight=55,
        body="Companion to [Evening Glow I](/works/evening-glow-i/). Laid down on mat board and signed on the bottom margin, with the artist's old label on the back.\n"),
    "Mid Century Beach Painting (untitled)": dict(
        slug="boat-rentals", title="Boat Rentals", untitled=True, subject="Coast & Harbor",
        file="mid-century-beach-painting--ebay--01.jpg", full=True, inset=6, note=PHOTO_NOTE, weight=55,
        body="A beach shack with a \"Boat Rentals\" sign and a bar next door, under tall palms. The painting has no title, so the site names it from the sign. The seller dates it to the 1960s, which would put it among his earliest known watercolors. Signed lower right and mounted to board by the artist.\n"),
    "Old House, Coulterville": dict(
        slug="old-house-coulterville", subject="Barns & Back Roads", file="old-house-coulterville--ebay--01.png",
        size="22 x 30", place="Coulterville, California",
        quad=[(287, 228), (1311, 238), (1311, 934), (267, 929)], inset=8, note=PHOTO_NOTE, weight=55,
        body="The same house as [Old Family Home](/works/old-family-home/), painted again from almost the same spot, under a darker, stormier sky. Both are full sheets, 22 x 30 inches. He often returned to a favourite subject to try it in a new light.\n"),
    "Old Tonopah Barn": dict(
        slug="old-tonopah-barn", subject="Barns & Back Roads", file="old-tonopah-barn--ebay--01.jpg", place="Tonopah, Nevada",
        quad=[(186, 200), (1408, 224), (1316, 1040), (232, 1036)], inset=14, trim=(0, 16, 0, 0), note=PHOTO_NOTE, weight=55,
        body="A long tin-roofed shed in the Nevada mining town of Tonopah. He wrote the title beside his signature.\n"),
    "Pastoral": dict(
        slug="pastoral", subject="Rivers & Seasons", file="pastoral--ebay--01.jpg",
        quad=[(273, 265), (1338, 266), (1308, 940), (300, 945)], inset=8, trim=(0, 12, 0, 0), note=PHOTO_NOTE, weight=55,
        body="Cattle at a fence line against a river at sunset. Signed in black ink.\n"),
    "R.R. Station at Currie, Nevada": dict(
        slug="rr-station-at-currie-nevada", subject="Barns & Back Roads", file="rr-station-at-currie-nevada--ebay--01.jpg",
        place="Currie, Nevada",
        quad=[(150, 178), (1400, 190), (1312, 1013), (210, 1018)], inset=14, trim=(0, 7, 0, 0), note=PHOTO_NOTE, weight=55,
        body="The railroad station and a red freight shed at Currie, a stop on the Nevada Northern Railway, under a heavy gray sky.\n"),
    "Untitled Landscape (Jon Berg Fine Art)": dict(
        slug="river-at-dusk", title="River at Dusk", untitled=True, subject="Rivers & Seasons",
        file="untitled-landscape-jon-berg--ebay--01.png",
        quad=[(64, 59), (1580, 60), (1516, 832), (70, 836)], inset=8, trim=(4, 0, 0, 0), note=PHOTO_NOTE, weight=55,
        body="A pale river running into a pink dusk between stands of bare trees. The painting has no title; the site names it for its subject. Offered by a Santa Monica dealer in 2026.\n"),
    "Woodland Scene": dict(
        slug="woodland-scene", subject="Rivers & Seasons", file="woodland-scene--ebay--01.jpg",
        quad=[(325, 250), (879, 248), (848, 1405), (346, 1403)], inset=14, trim=(0, 6, 0, 0), note=PHOTO_NOTE, weight=55,
        body="A tall tree over a quiet backwater, almost all in warm browns. He wrote the title on the backing.\n"),
    "A Stubborn Cuss": dict(
        slug="a-stubborn-cuss", subject="Ranch & Range", file="stubborn-cuss--elegant-horse--01.gif",
        crop=(20, 21, 476, 364), note=SMALL_NOTE, weight=65, edition="Open-edition print (Haddad Fine Arts)",
        body="Two riders rope a calf while a third watches from behind the rail fence. Known so far only from a print seller's small preview.\n"),
}


def decade(date: str) -> str:
    if len(date) == 9 and date[4] == "-" and date.endswith("9") and date[3] == "0":
        return date[:4] + "s"
    return date


def split(path: Path):
    text = path.read_text(encoding="utf-8")
    _, fm, body = text.split("---\n", 2)
    return yaml.safe_load(fm), body


def write(path: Path, fm: dict, body: str):
    dumped = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=1000)
    path.write_text(f"---\n{dumped}---\n{body}", encoding="utf-8")


def save(im: Image.Image, dest: Path):
    im = im.convert("RGB")
    im.thumbnail((2400, 2400), Image.LANCZOS)
    im.save(dest, quality=90, optimize=True, progressive=True)


def add_seen(fm: dict, images):
    seen = fm.setdefault("also_seen", [])
    known = {s["page"] for s in seen} | {fm.get("image_page")}
    for i in images:
        if i["page"] not in known:
            seen.append({"site": i["site"], "page": i["page"]})
            known.add(i["page"])


def main() -> int:
    catalog = parse((BATCH / "batch2.md").read_text(encoding="utf-8"))
    for w in catalog:
        title, f, images = w["title"], w["fields"], w["images"]
        if not images:
            continue
        for i in images:
            i["path"] = BATCH / i["file"]

        if title in EXISTING:
            slug = EXISTING[title]
            index = WORKS / slug / "index.md"
            fm, body = split(index)
            canvas = next((i for i in images if "great-big-canvas" in i["file"]), None)
            if slug in REPLACE_WITH_CANVAS and canvas and fm.get("watermark"):
                flat, matches = flatten_to_reference(canvas["path"], WORKS / slug / "painting.jpg")
                save(flat, WORKS / slug / "painting.jpg")
                add_seen(fm, [{"site": fm["image_source"], "page": fm["image_page"]}])
                fm.update(image_source="Great Big Canvas", image_page=canvas["page"], image_note=GBC_NOTE,
                          watermark=False, weight=50)
                print(f"clean {slug:28s} <- {canvas['file']} ({matches} matches)")
                images = [i for i in images if i is not canvas]
            add_seen(fm, images)
            fm["also_seen"] = [s for s in fm["also_seen"] if s["page"] != fm.get("image_page")]
            if not fm["also_seen"]:
                del fm["also_seen"]
            write(index, fm, body)
            continue

        spec = NEW.get(title)
        if spec is None:
            print(f"skip  {title} (no settings in NEW)")
            continue
        d = WORKS / spec["slug"]
        d.mkdir(parents=True, exist_ok=True)
        src = BATCH / spec["file"]
        im = Image.open(src)
        if "quad" in spec:
            im = unwarp_quad(im, spec["quad"], inset=spec["inset"])
        elif "canvas_aspect" in spec:
            im = flatten(im, aspect=spec["canvas_aspect"], inset=3)
        elif "crop" in spec:
            im = im.convert("RGB").crop(spec["crop"])
        elif spec.get("full"):
            n = spec["inset"]
            im = im.convert("RGB").crop((n, n, im.width - n, im.height - n))
        if "trim" in spec:  # extra trim (left, top, right, bottom) where a liner still shows
            l, t, r, b = spec["trim"]
            im = im.crop((l, t, im.width - r, im.height - b))
        save(im, d / "painting.jpg")

        index = d / "index.md"
        if index.exists():
            print(f"image {spec['slug']} (page kept)")
            continue
        chosen = next(i for i in images if i["file"] == spec["file"])
        fm = {"title": spec.get("title", title), "catalog_id": f["Work ID"]}
        if f.get("Date"):
            fm["year"] = decade(f["Date"])
        fm["medium"] = "Transparent watercolor"
        if spec.get("size") or f.get("Dimensions"):
            fm["size"] = spec.get("size") or f["Dimensions"]
        if spec.get("place"):
            fm["place"] = spec["place"]
        if spec.get("edition") or f.get("Type") == "print":
            fm["edition"] = spec.get("edition", "Open-edition print")
        if f.get("Description"):
            fm["description"] = f["Description"]
        if spec.get("untitled"):
            fm["untitled"] = True
        fm["subjects"] = [spec["subject"]]
        fm["source"] = "internet"
        fm["image_source"] = chosen["site"]
        fm["image_page"] = chosen["page"]
        fm["image_note"] = spec["note"]
        fm["watermark"] = False
        others = [i for i in images if i is not chosen]
        if others:
            add_seen(fm, others)
        fm["weight"] = spec["weight"]
        write(index, fm, "\n" + spec["body"])
        print(f"new   {spec['slug']:28s} <- {spec['file']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
