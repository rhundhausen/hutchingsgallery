# LaVere Hutchings, Watercolors

A Hugo site for the watercolorist, teacher and author LaVere Hutchings, N.W.S. (1918 to 1999):
the gallery of his paintings, his life story, his studio methods in his own words, his books,
and a scrapbook of forty years of clippings.

## Run it

Needs Hugo extended, v0.162 or later.

```
hugo server          # preview at http://localhost:1313/
hugo --gc --minify   # build into public/
```

Before going live, set `baseURL` in `hugo.toml`, and set `params.contactEmail` if you want the
"share a memory" button in the footer (it stays hidden while empty).

## Where things live

| Path | What it is |
| --- | --- |
| `content/works/<slug>/` | One painting per folder: `index.md` plus `painting.jpg` |
| `content/life/`, `studio/`, `books/` | The long-form pages |
| `content/scrapbook/<slug>/` | One clipping per folder: transcript plus `scan-NN.jpg` pages |
| `data/subjects.yaml` | The seven gallery "rooms", each keyed to a colour on his palette |
| `data/palette.yaml` | The fourteen pigments from his 1983 painted colour wheel |
| `data/timeline.yaml`, `data/glance.yaml` | The timeline and "at a glance" card on His Life |
| `assets/css/main.css`, `assets/js/main.js` | All styling, the lightbox, gallery filters, hero rotator |
| `research/` | Source material; ignored by Hugo and never published |

## Adding a painting

Make a folder `content/works/<slug>/` with a `painting.jpg` (about 2400px on the long side) and an
`index.md`:

```yaml
---
title: "Old Family Home"
year: 1985
medium: "Transparent watercolor"
size: "22 x 30"
subjects: ["Barns & Back Roads"]   # a name from data/subjects.yaml
source: family                     # family, scan or internet
featured: true                     # shows on the home page
weight: 1                          # lower sorts first
---
{{< in-his-words >}}Anything he said about the painting.{{< /in-his-words >}}
```

Works with `watermark: true` show a notice asking anyone with a clean photograph to send one.

## Tools

Python 3 with Pillow, PyMuPDF, PyYAML, NumPy and OpenCV
(`pip install pillow pymupdf pyyaml numpy opencv-python-headless`).

- `python tools/import_catalog.py` reads round 1 of the artwork search,
  `research/internet/batch1/batch1.md`, and creates any missing work pages, choosing the cleanest
  image for each (unwatermarked first). Existing pages are left alone.
- `python tools/import_batch2.py` imports round 2 (`research/internet/batch2/`). It replaces
  watermarked images with clean ones unwarped from Great Big Canvas product pictures, cuts new
  paintings out of dealers' photos of framed originals using hand-measured corners, and records
  duplicate listings under "Also listed at". `tools/flatten_canvas.py` holds the image geometry.
  For a later batch, copy this script and fill in its tables.
- `python tools/prepare_scans.py [names...]` crops paintings and portraits out of the scans in
  `research/scans/`.
- `python tools/build_scrapbook.py` rebuilds the scrapbook pages from `research/transcripts/` and
  the scans.

## Before publishing

- 15 of the 66 gallery images come from Getty Images, Bridgeman and similar sites and carry watermarks. They are
  placeholders until the family has clean photographs.
- The scrapbook reproduces full newspaper and magazine articles. The family owns the clippings,
  but the publishers may still hold copyright; consider asking them or trimming to excerpts before
  making the site public.
