"""Titles, rooms and dates for the family's May 2011 photographs, used by import_box2011.py.

Each row: photo number, slug, title, room, year (or None), untitled flag, extra fields.
Titles in quotation marks on the sheet or mat are used as written; the others are
descriptive and marked untitled. Descriptions come from tools/box2011_corners.json
("subject"), and inscriptions read off the sheets are added to the page body.

Left out on purpose:
  P1030246-262, P1030267  nudes, held back until the family decides
  P1030269                the same painting as works/old-shanty (already on the site)
  P1030290                a second shot of the board in P1030291
  P1030241, 244, 265, 266 probably not his (a pastel, "Mollie H. Hutchings 1950", a swirl
                          painting in the same hand, a crayon drawing signed "M HUTCHINGS")
"""

TOR, OIL, LES = "Toronto, 1968", "The Oil Years", "The Lesson Boards"
ABS, FIG, RIV = "Abstracts & Experiments", "Figures & Flowers", "Rivers & Seasons"
COA, STU, BAR = "Coast & Harbor", "Studio & Sketchbook", "Barns & Back Roads"

T = True
ROWS = [
    # Toronto, July 1968
    (188, "oil-barges-at-toronto", "Oil Barges at Toronto", TOR, 1968, False, {}),
    (189, "soho-and-queen-toronto", "Soho & Queen, Toronto", TOR, 1968, False, {}),
    (190, "toronto-beach", "Toronto Beach", TOR, 1968, T, {}),
    (191, "toronto-center-island-ferry", "Toronto Center Island Ferry", TOR, 1968, False, {}),
    (192, "st-thomas-anglican-toronto", "St. Thomas Anglican", TOR, 1968, False, {}),
    (193, "hayden-street-toronto", "Hayden St., Toronto", TOR, 1968, False, {}),
    (194, "toronto-sky-line", "Toronto Sky Line", TOR, 1968, False, {}),
    (195, "toronto-streetcar", "Streetcar under the Bridge, Toronto", TOR, 1968, T, {}),
    (196, "toronto-harbour-storm", "Toronto Harbour, Stormy Sky", TOR, 1968, T, {}),
    (197, "dundas-and-pembroke-toronto", "Dundas & Pembroke, Toronto", TOR, 1968, False, {"weight": 10}),
    (198, "toronto-hotel-street", "Hotel Street, Toronto", TOR, 1968, T, {}),
    (199, "south-from-bloor-toronto", "South from Bloor", TOR, 1968, False, {}),
    # figures, crowds and abstracts
    (187, "abstract-band", "Abstract Band", ABS, None, T, {}),
    (201, "damnit-i-broke-my-heel", "Damnit, I Broke My Heel", FIG, None, False, {}),
    (202, "stacked-masks", "Stacked Masks", ABS, None, T, {}),
    (203, "drifting-washes", "Drifting Washes", ABS, None, T, {}),
    (204, "figures-in-blocks-of-colour", "Figures in Blocks of Colour", ABS, None, T, {}),
    (205, "crowd-in-red-and-rose", "Crowd in Red and Rose", FIG, None, T, {}),
    (206, "jose-gutierrez-workshop-1967", "Jose Gutierrez Workshop, 1967", STU, 1967, False,
     {"medium": "Palette knife painting, probably acrylic"}),
    (207, "the-party-crowd", "Party Crowd", FIG, None, T, {}),
    (208, "the-recital", "The Recital", FIG, None, False, {}),
    (209, "women-in-blue-and-pink", "Women in Blue and Pink", FIG, None, T, {}),
    (210, "woman-in-a-pale-blue-coat", "Woman in a Pale Blue Coat", FIG, None, T, {}),
    (211, "warm-crowd", "Women and Children in Red", FIG, None, T, {}),
    (212, "red-mask", "Red Mask", ABS, None, T, {}),
    (213, "two-women-and-a-girl", "Two Women and a Girl", FIG, None, T,
     {"image_note": "From an out-of-focus photograph; a sharper one is wanted"}),
    # framed and matted watercolors
    (263, "winter", "Winter", RIV, 1979, False, {}),
    (264, "broken-planes", "Broken Planes", ABS, None, T, {}),
    (271, "toaster-and-teapot-value-study", "Toaster and Teapot, Value Study", STU, None, T, {}),
    (272, "autumn-walk-demonstration", "Autumn Walk (demonstration)", FIG, None, T, {}),
    (273, "winter-stream-pink-mist", "Winter Stream in Pink Mist", RIV, None, T,
     {"image_note": "From an out-of-focus photograph; a sharper one is wanted"}),
    (274, "the-dock-restaurant", "The Dock Restaurant", COA, None, T,
     {"image_note": "From an out-of-focus photograph; a sharper one is wanted"}),
    (275, "whispering", "Whispering", RIV, 1987, False, {}),
    (276, "sundown-snowy-bank", "Sundown", RIV, None, False,
     {"body": "Lettered \"SUNDOWN\" in the snow with what may be the date ’80. Not the same painting as the [*Sundown*](/works/sundown/) from Palette Talk."}),
    (277, "the-island", "The Island", RIV, 1981, False, {}),
    (278, "pure-joy", "Pure Joy", BAR, None, False, {}),
    # early oils (media read from the 2011 photographs; no family record)
    (347, "woman-on-the-beach", "Woman on the Beach", OIL, 1962, T, {"medium": "Oil on canvas board"}),
    (349, "wooded-river", "Wooded River", OIL, None, T, {"medium": "Oil on canvas board"}),
    (351, "blonde-in-shadow", "Blonde in Shadow", OIL, None, T, {"medium": "Oil on canvas board"}),
    (353, "red-barns-in-a-dry-valley", "Red Barns in a Dry Valley", OIL, 1961, T, {"medium": "Oil on canvas board"}),
    (354, "girl-in-a-mauve-blouse", "Girl in a Mauve Blouse", OIL, None, T, {"medium": "Oil on canvas board"}),
    (355, "silver-woodland-stream", "Silver Woodland Stream", OIL, None, T, {"medium": "Oil on board, with white lines scratched into the paint"}),
    (356, "anemones-and-grapes", "Anemones and Grapes", OIL, 1971, T, {"medium": "Oil on canvas board"}),
    (357, "the-stagecoach", "The Stagecoach", OIL, 1958, T, {"medium": "Oil on canvas board, palette knife", "weight": 10}),
]

BOARDS = {
    279: ("main-street-with-flag", "Main Street with Flag"),
    280: ("river-at-sunset-with-geese", "River at Sunset with Geese"),
    281: ("park-pond", "Park Pond"),
    282: ("winter-river-with-rabbit", "Winter River with Rabbit"),
    283: ("skiers", "Skiers"),
    284: ("red-church-in-the-rain", "Red Church in the Rain"),
    285: ("winter-barn-by-the-creek", "Winter Barn by the Creek"),
    286: ("autumn-road-and-stone-wall", "Autumn Road and Stone Wall"),
    287: ("ranch-gate-and-bell", "Ranch Gate and Bell"),
    288: ("lone-tree-and-cattle", "Lone Tree and Cattle"),
    289: ("farmhouse-in-snow", "Farmhouse in Snow"),
    291: ("desert-and-clouds", "Desert and Clouds"),
    292: ("farm-buildings-afternoon", "Farm Buildings in Afternoon Light"),
    293: ("pond-at-dusk-with-duck", "Pond at Dusk"),
    294: ("doe-at-sunset", "Doe at Sunset"),
    295: ("winter-stream-with-duck", "Winter Stream with Duck"),
    296: ("waterfall", "Waterfall"),
    297: ("autumn-road-with-walkers", "Autumn Road with Walkers"),
    298: ("abandoned-house-by-the-pond", "Abandoned House by the Pond"),
    299: ("aspen-road", "Aspen Road"),
    300: ("red-farmhouse-and-bare-tree", "Red Farmhouse and Bare Tree"),
    301: ("valley-hamlet", "Valley Hamlet"),
    302: ("barn-with-cupola-by-the-stream", "Barn with Cupola by the Stream"),
    303: ("country-road-and-oak", "Country Road and Oak"),
    304: ("dilapidated-red-barn", "Dilapidated Red Barn"),
    305: ("autumn-pond", "Autumn Pond"),
    306: ("mountain-pond-with-deer", "Mountain Pond with Deer"),
    307: ("white-water", "White Water"),
    308: ("breaking-wave-and-gull", "Breaking Wave and Gull"),
    309: ("autumn-path", "Autumn Path"),
    310: ("winter-river-with-mallards", "Winter River with Mallards"),
    311: ("mining-town-cottage", "Mining Town Cottage"),
    312: ("white-country-church", "White Country Church"),
    313: ("barn-on-a-muddy-road", "Barn on a Muddy Road"),
    314: ("snowbound-stream", "Snowbound Stream"),
    315: ("snowy-crags", "Snowy Crags"),
    316: ("roofless-cottage-by-the-sea", "Roofless Cottage by the Sea"),
    317: ("red-schoolhouse-with-bell-tower", "Red Building with Bell Tower"),
    318: ("desert-shack", "Desert Shack"),
    319: ("red-barn-on-a-curving-road", "Red Barn on a Curving Road"),
    320: ("small-town-house-with-children", "Small-Town House with Children"),
    321: ("roadside-bar", "Roadside Bar"),
    322: ("river-at-sunset-with-cypress", "River at Sunset with Cypress"),
    325: ("farmhouse-in-snow-with-stovepipe", "Farmhouse with Stovepipe"),
    326: ("shack-and-telephone-poles", "Shack and Telephone Poles"),
    327: ("franklins-general-store", "Franklin's General Store"),
    328: ("sheepherders-wagon", "Sheepherder's Wagon"),
    329: ("surf-and-sea-stack", "Surf and Sea Stack"),
    330: ("white-house-with-cupola", "White House with Cupola"),
    331: ("derelict-brick-house", "Derelict Brick House"),
    332: ("windmill", "Windmill"),
    333: ("hillside-cabin", "Hillside Cabin"),
    334: ("acme-seed-store", "Acme Seed Store"),
    335: ("white-barn-and-walkers", "White Barn and Walkers"),
    336: ("wayside-garage", "Wayside Garage"),
    337: ("red-barn-and-lane", "Red Barn and Lane"),
    338: ("adobe-arcade", "Adobe Arcade"),
    339: ("royal-arms-hotel", "Royal Arms Hotel"),
    340: ("red-grist-mill", "Red Grist Mill"),
    341: ("yellow-cottage-by-the-pond", "Yellow Cottage by the Pond"),
    342: ("mercantile", "Mercantile"),
    343: ("caved-in-brick-house", "Caved-in Brick House"),
    344: ("barn-in-a-snowstorm", "Barn in a Snowstorm"),
    345: ("long-red-building", "Long Red Building"),
    346: ("winter-river-and-poplars", "Winter River and Poplars"),
}
POOR = {283, 284, 289, 301, 307, 313, 320, 342, 346}
GLARE = {342, 346}

for n, (slug, title) in BOARDS.items():
    extra = {"medium": "Transparent watercolor on a lesson board", "inset": 3}
    if slug == "winter-barn-by-the-creek":
        extra["weight"] = 10
    if n in GLARE:
        extra["image_note"] = "From a photograph taken through a wrinkled plastic sleeve; a better one is wanted"
    elif n in POOR:
        extra["image_note"] = "From an out-of-focus photograph; a sharper one is wanted"
    if n == 310:
        extra["year"] = 1976
    ROWS.append((n, "lesson-" + slug, title, LES, extra.pop("year", None), True, extra))

# The family's photographs of April 23 and May 4, 2011 (P1030134 to P1030163), taken while
# going through the paintings. Family members appear in most of them; only the paintings are used.
WES = "Ranch & Range"
APR, MAY = "April 2011", "May 2011"
ROWS += [
    (134, "cowboy-and-sorrel-horse", "Cowboy and Sorrel Horse", WES, None, True, {"photo_date": APR}),
    (154, "carmel-beach", "Carmel", COA, None, False, {"photo_date": APR,
     "image_note": "Straightened from a photograph of the sheet held up by hand, so a little is cropped at the edges",
     "body": "Lettered \"CARMEL\" under the signature. Not the same painting as the [*Carmel*](/works/carmel/) of the mission."}),
    (157, "frame-house-with-hollyhocks", "Frame House with Hollyhocks", BAR, None, True, {"photo_date": APR}),
    (160, "anne", "Anne", FIG, None, False,
     {"photo_date": MAY, "medium": "Pastel", "image_note": "From a photograph through a plastic sleeve"}),
    (161, "man-with-a-cigar", "Man with a Cigar", FIG, None, True, {"photo_date": MAY}),
    # better images of works already on the site
    (136, "streetlights", "Streetlights", None, None, False, {"photo_date": APR, "image_only": True, "inset": 2}),
    (144, "saturday-night", "Saturday Night", None, None, False, {"photo_date": APR, "image_only": True, "inset": 2}),
    (146, "the-searchers", "The Searchers", None, None, False, {"photo_date": APR, "image_only": True, "inset": 2}),
    (151, "grandpa", "Grandpa", None, None, False, {"photo_date": APR, "image_only": True, "inset": 2}),
    (152, "morning-paper", "Morning Paper", None, None, False, {"photo_date": APR, "image_only": True, "inset": 2}),
    (162, "sunshine", "Sunshine", None, None, False, {"photo_date": MAY, "image_only": True, "inset": 2}),
]

LESSON_TEXT = ("One of the demonstration boards he painted for his Walter Foster lesson books in the "
               "later 1970s: the steps of the painting down one side and the finished watercolor beside "
               "them. The family photographed the boards in 2011. Which book this one was painted for is "
               "not yet known.")


def _works():
    import json
    from pathlib import Path
    corners = json.loads((Path(__file__).resolve().parent / "box2011_corners.json").read_text(encoding="utf-8"))
    out = []
    for n, slug, title, room, year, untitled, extra in ROWS:
        c = corners[str(n)]
        w = {"slug": slug, "photo": n, "title": title, "room": room}
        if year:
            w["year"] = year
        if untitled:
            w["untitled"] = True
        subj = (c.get("subject") or "").strip()
        if subj:
            w["description"] = subj
        body = []
        if room == LES:
            body.append(LESSON_TEXT)
        if extra.get("body"):
            body.append(extra.pop("body"))
        sig = (c.get("signature") or "").strip()
        if sig and "none" not in sig.lower()[:12] and "illegible" not in sig.lower():
            body.append(f"Signature, as read from the photograph: {sig}.".replace("..", "."))
        w["body"] = "\n\n".join(body)
        w.update(extra)
        out.append(w)
    return out


WORKS = _works()
