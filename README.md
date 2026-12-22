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
source: family                     # family, scan, internet, archive or photo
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
- `python tools/import_oldsites.py` imports from the family's old hutchingsgallery.com sites
  (`research/old websites/`): clean photographs of the originals (`source: archive`), sizes, his
  own inventory numbers (`ref`, shown as "His no.") and the family's notes. It leaves out the
  nudes and the photos in `Gallery 7/private` on purpose.
- `python tools/prepare_scans.py [names...]` crops paintings and portraits out of the scans in
  `research/scans/`.
- `python tools/import_box2011.py [slugs...]` imports the family's May 2011 photographs of the
  originals in `research/box2011/` (`source: photo`): the Toronto watercolors of 1968, the early
  oils, the crowd pieces and the Walter Foster lesson boards. It straightens each painting from the
  hand-measured corners in `tools/box2011_corners.json`, colour-corrects it from the white paper or
  board around it, and saves `board.jpg` beside `painting.jpg` when the whole lesson board is in
  frame. Titles, rooms and dates are in `tools/box2011_catalog.py`, which also lists what was left
  out and why (the nudes, a duplicate, pieces that are probably not his). Research notes on the
  family's papers and his art library are in `notes.md`.
- `python tools/build_scrapbook.py` rebuilds the scrapbook pages from `research/transcripts/`, the
  scans, the 2011 box photos and the family's January 2014 photos of the framed scrapbook boards
  (`research/photos-2014/`, cut out with the crop boxes in `CROPS_2014`). If a scan is no longer
  there, the entry keeps the images already built and only its text is refreshed.

## Contact form

The Contact page posts to `/api/contact`, handled by the Cloudflare Worker in `worker/index.js`
(every other request is served straight from `public/`). The Worker checks the form, drops
obvious bots (a hidden field, a too-fast submit and posts from other sites), verifies the
Cloudflare Turnstile token with Turnstile's siteverify endpoint, and sends the message through
Resend, with the visitor's address as Reply-To. A message whose subject or body contains a link
is still sent, with `[Possible spam]` after the `[Hutchings Gallery]` subject prefix.

The family's address is never in the repo or the page. Four secrets are required, set in the
Cloudflare dashboard (Worker > Settings > Variables and Secrets) or with
`npx wrangler secret put NAME`:

- `RESEND_API_KEY`: the Resend API key.
- `EMAIL_FROM`: the sender, in `Name <address>` form, on a domain verified in Resend.
- `EMAIL_TO`: where messages go: one address, or a comma-separated list for several recipients
  (spaces around the commas are fine). Every address must be valid, or nothing is sent.
- `TURNSTILE_SECRET_KEY`: the Cloudflare Turnstile secret key. The matching site key, which is
  public, is `turnstileSiteKey` in `hugo.toml`.

If a secret is missing or blank, the Worker logs which one and answers with a 500 without
calling Resend.

Turnstile needs JavaScript. With JavaScript off, the form says so instead of sending; if the
Turnstile script is blocked or fails to load, the form explains that too.

`contactFormLive` in `hugo.toml` switches the form on. Set to `false`, pressing Send shows a
"not working yet" notice and nothing is posted. Worker logs are in the Cloudflare dashboard
(observability is on in `wrangler.jsonc`).

To try it locally, put the four secrets in a `.dev.vars` file (gitignored), run `hugo`, then
`npx wrangler dev`. Turnstile's test keys (in its docs) always pass, for local use.

## Before publishing

- 4 of the 239 gallery images come from Getty Images, Bridgeman and similar sites and carry watermarks. They are
  placeholders until the family has clean photographs.
- The scrapbook reproduces full newspaper and magazine articles. The family owns the clippings,
  but the publishers may still hold copyright; consider asking them or trimming to excerpts before
  making the site public.
