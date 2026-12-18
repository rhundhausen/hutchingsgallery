"""Build the Scrapbook section from the scans and their transcripts.

For each clipping or magazine feature this writes a page bundle:

  content/scrapbook/<slug>/index.md     front matter + the transcription
  content/scrapbook/<slug>/scan-NN.jpg  the scans, turned upright

Transcripts come from research/transcripts/*.md (one per article). Scans come
from research/scans; rotations are listed here because many pages were laid
on the scanner sideways or upside down. Names starting "P1030" are the family's
May 2011 photographs in research/box2011: the paper is found against the dark
table and straightened before use. Names in CROPS_2014 are cut from the family's
January 2014 photographs in research/photos-2014.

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

import cv2
import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
TRANSCRIPTS = ROOT / "research" / "transcripts"
BOX = ROOT / "research" / "box2011"
PHOTOS_2014 = ROOT / "research" / "photos-2014"
# The family's January 2014 photos of the framed boards, straight on against a wall: a crop box is enough.
# name: (photo, (left, top, right, bottom)) in pixels of the 6000x4000 photo
CROPS_2014 = {
    "bee-1983-top": ("DSC_0116", (1040, 0, 5260, 2050)),
    "bee-1983-bottom": ("DSC_0116", (1040, 1950, 5260, 3880)),
    "ud-1995-looks-back": ("DSC_0157", (600, 40, 2960, 2780)),
    "ud-1995-weekend-cover": ("DSC_0157", (3180, 40, 5580, 2780)),
    "ud-1995-gadabout": ("DSC_0157", (1880, 2840, 4460, 4000)),
    "art-competition-handbook": ("DSC_0167", (180, 80, 5600, 3800)),
    "day-on-the-pier-labels": ("DSC_0155", (2600, 900, 3600, 3300)),
}
WHOLE_PHOTO = {"P1030214"}  # a large grey board that fills the frame: no table to find it against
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
         ("Watercolors Black Award.png", 90), ("Hutchings certificate left side.png", 180),
         ("Hutchings certificate right side.png", 0),
         ("Watercolors award #2.png", 90), ("Watercolors award.png", 90), ("Watercolors Blue Award.png", 90),
         ("Watercolors award sketch.png", 90), ("Hutchings Award.png", 0),
         ("Watercolors Black award #2.png", 90), ("Watercolor award.pdf", 270), ("Watercolors Award.pdf", 90),
         ("Gallery and Watercoloring school form.png", 180), ("Watercolor Workshop form.pdf", 270),
         ("Watercolors business card.png", 270)]),
}

# The family's May 2011 photographs (research/box2011). Letters whose letterheads carry
# private addresses are transcribed without their photograph; the BYU student's letter, the
# Foster contract, the hospital newsletter tribute and the blurred 1998 clipping are left out.
ITEMS.update({
    "1971-sun-telegram-the-searchers-purchase-award": (
        "1971-10-17-sun-telegram-the-searchers-wins-elliott-purchase-award.md", "Newspaper", "1971-10-17",
        [("P1030220", 0)]),
    "1974-all-california-art-exhibition-young-lovers": (
        "1974-03-14-national-orange-show-all-california-art-exhibition-young-lovers.md", "Exhibition", "1974-03-14",
        [("P1030214", 0)]),
    "1974-watercolor-west-invitation": (
        "1974-05-14-watercolor-west-letter-invitation-to-associate-membership.md", "Letter", "1974-05-14", []),
    "1977-national-watercolor-society-new-member": (
        "1977-10-04-national-watercolor-society-new-member-center-stage.md", "Letter", "1977-10-04", []),
    "1981-whos-who-in-american-art": (
        "1981-12-21-whos-who-in-american-art-invitation-letter.md", "Letter", "1981-12-21",
        [("P1030228", 0)]),
    "1984-watercolor-usa-springfield": (
        "1984-XX-springfield-art-museum-watercolor-usa-1984-jury-notification.md", "Exhibition", "1984-04-01",
        [("P1030222", 0)]),
    "1986-artists-magazine-six-ways-to-unify": (
        "1986-10-artists-magazine-six-ways-to-unify-your-paintings.md", "Magazine", "1986-10-01",
        [("P1030226", 0)]),
    "1989-aqueous-89-grumbacher-award": (
        "1989-10-16-kentucky-watercolor-society-aqueous-89-grumbacher-award.md", "Award", "1989-10-16",
        [("P1030216", 0)]),
    "1989-national-watercolor-society-santa-cruz": (
        "1989-10-23-national-watercolor-society-69th-annual-acceptance-santa-cruz.md", "Letter", "1989-10-23", []),
    "1993-union-democrat-25th-spring-show": (
        "1993-04-30-union-democrat-gallery-hosting-25th-spring-show.md", "Newspaper", "1993-04-30",
        [("P1030242", 0)]),
    "1994-union-democrat-spring-show": (
        "1994-04-29-union-democrat-spring-show-to-highlight-new-works.md", "Newspaper", "1994-04-29",
        [("P1030227", 0)]),
    "1994-book-club-autumn-shadows": (
        "1994-07-book-club-flyer-how-to-paint-trees-flowers-and-foliage-autumn-shadows.md", "Flyer", "1994-07-01",
        [("P1030231", 0)]),
    "1994-union-democrat-26th-fall-show": (
        "1994-11-11-union-democrat-jamestown-gallery-hosts-26th-fall-show.md", "Newspaper", "1994-11-11",
        [("P1030232", 0)]),
    "1996-union-democrat-28th-spring-show": (
        "1996-05-03-union-democrat-hutchings-unveils-new-art-at-28th-spring-show.md", "Newspaper", "1996-05-03",
        [("P1030236", 0)]),
    "1996-union-democrat-28th-autumn-show": (
        "1996-11-15-union-democrat-new-works-unveiled-in-28th-autumn-show.md", "Newspaper", "1996-11-15",
        [("P1030218", 0)]),
    "1997-union-democrat-spring-show": (
        "1997-05-02-union-democrat-spring-brings-new-hutchings-show.md", "Newspaper", "1997-05-02",
        [("P1030239", 0)]),
    "1983-modesto-bee-wins-as-author": (
        "1983-01-16-modesto-bee-lode-watercolorist-wins-as-author-too.md", "Newspaper", "1983-01-16",
        [("bee-1983-top", 0), ("bee-1983-bottom", 0)]),
    "1986-art-competition-handbook-cover": (
        "1986-north-light-art-competition-handbook-cover.md", "Book cover", "1986-01-02",
        [("art-competition-handbook", 0)]),
    "1987-studio-labels-day-on-the-pier": (
        "1987-studio-labels-day-on-the-pier.md", "Ephemera", "1987-01-01",
        [("day-on-the-pier-labels", 0)]),
    "1995-union-democrat-looks-back": (
        "1995-11-10-union-democrat-hutchings-looks-back-over-career.md", "Newspaper", "1995-11-10",
        [("ud-1995-looks-back", 0), ("ud-1995-weekend-cover", 0), ("ud-1995-gadabout", 0)]),
    "gallery-advertisement-artwork": (
        "undated-gallery-advertisement-artwork-add-a-hutchings-watercolor.md", "Ephemera", "1985-01-01",
        [("P1030229", 0)]),
})

# Letters and papers were never published; show who they came from instead of "none".
PUBLISHER = {
    "1974-watercolor-west-invitation": "Watercolor West",
    "1977-national-watercolor-society-new-member": "National Watercolor Society",
    "1981-whos-who-in-american-art": "Who's Who in American Art",
    "1984-watercolor-usa-springfield": "Springfield Art Museum",
    "1989-national-watercolor-society-santa-cruz": "National Watercolor Society",
    "awards-certificates-and-ephemera": "Family papers",
    "gallery-advertisement-artwork": "Family papers",
    "1987-studio-labels-day-on-the-pier": "Family papers",
}

DATE_LABEL = {
    "1981-06-01": "1981", "1986-06-01": "about 1986", "1968-01-01": "1968 to 1993",
    "1984-04-01": "1984", "1986-10-01": "October 1986", "1994-07-01": "July 1994", "1985-01-01": "1980s",
    "1986-01-02": "about 1986", "1987-01-01": "1987",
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


def box_photo(name: str) -> Image.Image:
    """A 2011 photo of a paper on the dark table: find the sheet and straighten it."""
    im = ImageOps.exif_transpose(Image.open(BOX / f"{name}.JPG")).convert("RGB")
    if name in WHOLE_PHOTO:
        return im
    a = np.asarray(im)
    h, w = a.shape[:2]
    s = 1000 / max(h, w)
    v = cv2.cvtColor(cv2.resize(a, (int(w * s), int(h * s))), cv2.COLOR_RGB2HSV)[..., 2]
    _, m = cv2.threshold(cv2.GaussianBlur(v, (5, 5), 0), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cs, key=cv2.contourArea)
    if cv2.contourArea(c) < 0.2 * m.size:
        return im
    hull = cv2.convexHull(c)
    ap = None
    for eps in np.linspace(0.01, 0.08, 15):
        ap = cv2.approxPolyDP(hull, eps * cv2.arcLength(hull, True), True)
        if len(ap) == 4:
            break
    if ap is None or len(ap) != 4:
        ap = cv2.boxPoints(cv2.minAreaRect(c))
    p = ap.reshape(4, 2).astype(np.float32) / s
    ssum, d = p.sum(1), np.diff(p, axis=1).ravel()
    P = np.array([p[ssum.argmin()], p[d.argmin()], p[ssum.argmax()], p[d.argmax()]], np.float32)
    wt = (np.linalg.norm(P[1] - P[0]) + np.linalg.norm(P[2] - P[3])) / 2
    ht = (np.linalg.norm(P[3] - P[0]) + np.linalg.norm(P[2] - P[1])) / 2
    D = np.array([[0, 0], [wt, 0], [wt, ht], [0, ht]], np.float32)
    out = cv2.warpPerspective(a, cv2.getPerspectiveTransform(P, D), (int(wt), int(ht)), flags=cv2.INTER_AREA)
    return Image.fromarray(out)


def source_exists(scan: str) -> bool:
    if scan in CROPS_2014:
        return (PHOTOS_2014 / f"{CROPS_2014[scan][0]}.JPG").exists()
    if scan.startswith("P1030"):
        return (BOX / f"{scan}.JPG").exists()
    scans = ROOT / "research" / "scans"
    return scans.exists() and any(p.name.replace(" ", "") == scan.replace(" ", "") for p in scans.iterdir())


def upright(scan: str, rot: int) -> Image.Image:
    if scan in CROPS_2014:
        name, box = CROPS_2014[scan]
        im = ImageOps.exif_transpose(Image.open(PHOTOS_2014 / f"{name}.JPG")).convert("RGB").crop(box)
    else:
        im = box_photo(scan) if scan.startswith("P1030") else load(scan)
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
        have_sources = all(source_exists(scan) for scan, _ in scans)
        if have_sources:
            if d.exists():
                shutil.rmtree(d)
            d.mkdir(parents=True)
            for n, (scan, rot) in enumerate(scans, 1):
                upright(scan, rot).save(d / f"scan-{n:02d}.jpg", quality=80, optimize=True, progressive=True)
        elif d.exists():  # scans archived elsewhere: keep the images already built, refresh the text
            print(f"{slug}: scan sources not found, keeping existing images")
        else:
            print(f"{slug}: scan sources not found, skipped")
            continue
        pub = PUBLISHER.get(slug) or meta.get("publication", "")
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
