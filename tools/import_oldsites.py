"""Import paintings from the family's old websites (research/old websites).

hutchingsgallery.com ran in several versions between 1999 and 2004. Its gallery
pictures were photographed from the originals, so they are clean (no agency
watermarks), and the 2004 CD-ROM copy names each file with the painting's size
and his own studio number ("ref 81-1817"). This script:

  * replaces the image of works that only had a watermarked preview,
  * adds size, studio number and the family's notes to works already here,
  * adds the paintings the site did not have yet.

The old site's nudes are left out on purpose (a family decision to make), as are
the photographs in "Gallery 7/private", which show another artist's painting.

Pages that already exist keep their hand edits: a field is only filled in when
it is missing, and a note is only appended when its first words are not
already on the page.

Run from the repo root:  python tools/import_oldsites.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flatten_canvas import unwarp_quad  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT / "research" / "old websites"
WORKS = ROOT / "content" / "works"

G1 = "Hutchings Gallery 1/"
G2 = "Hutchings Gallery 2/gallery/"
CD = "Hutchings Gallery 4/cdrom/images/"

WEIGHT = 40

# Existing works whose watermarked (or cropped) picture the old site's photograph replaces.
REPLACE = {
    "at-rest": G2 + "boatsandbeaches/AtRest.jpg",
    "on-the-pier": G2 + "boatsandbeaches/OnThePier.jpg",
    "the-searchers": G2 + "boatsandbeaches/TheSearchers.jpg",
    "posts-in-sunshine": G2 + "countryroads/PostsInSunshine.jpg",
    "country-church": G2 + "rusticstructures/CountryChurch.jpg",
    "a-day-in-spring": G2 + "smalltowns/ADayInSpring.jpg",
    "back-street": G2 + "smalltowns/Backstreet.jpg",
    "main-street": G2 + "smalltowns/MainStreet.jpg",
    "dusk": G2 + "winterscenes/Dusk.jpg",
    "a-quiet-place": CD + "A quiet place 14x10,25  ref 85-2144.jpg",
    "jacksonville-road": CD + "Jacksonville road  18x24  ref 91-2740.jpg",
    # The magazine plate crops the left third of the painting; the photograph shows all of it.
    "winter-decor": G2 + "winterscenes/WinterDecor.jpg",
}

# Facts for works already on the site: fields fill gaps only, "note" is appended once.
FACTS = {
    "at-rest": dict(size="21½ x 29½", ref="81-1817",
        note="He fell in love with reflections in his Santa Monica years and, the family wrote, spent hundreds of hours perfecting them. *At Rest* became a Hallmark card, the first of many."),
    "on-the-pier": dict(size="16½ x 22½",
        note="The Santa Monica Pier, one of his own favourites from the six years he spent on that waterfront after his summers with John Pike. It shows the original arcade and shooting gallery, with the merry-go-round house on the left and the date 1977 on the wall. He kept it to remind himself of what he called a golden period of his life."),
    "the-searchers": dict(size="10½ x 14½", ref="82-1957"),
    "posts-in-sunshine": dict(size="10½ x 14", ref="94-2905"),
    "country-church": dict(size="21½ x 14¼", ref="84-2080"),
    "a-day-in-spring": dict(size="6 x 8", ref="89-2335"),
    "back-street": dict(size="10½ x 14½", ref="83-2065"),
    "main-street": dict(size="10⅜ x 14⅜", ref="83-2063",
        note="The family's inventory notes that it was reproduced on the back cover of one of his watercolor books."),
    "a-quiet-place": dict(size="14 x 10¼", ref="85-2144"),
    "jacksonville-road": dict(size="18 x 24", ref="91-2740"),
    "winter-decor": dict(ref="88-2225",
        note="\"A brilliant execution of an impressionist style saturated with reality,\" the family's gallery called it: \"so typical of him that he would paint the simplicity of an alley, the road less traveled.\""),
    "splitting-the-herd": dict(ref="81-1830",
        note="One of his largest watercolors, and one he counted among his five most important. It was also issued as a signed print."),
    "banty-rooster": dict(
        note="When a well-known wine company asked to use the painting on a label, he marked it \"not for sale\": a devout Latter-day Saint, he did not want his rooster selling wine."),
    "golden-autumn": dict(size="10½ x 14½", ref="83-2062", alt_titles=["Autumn Song"],
        note="The family's gallery called it *Autumn Song* and showed it as the cover image of *Make Your Watercolors Sing* (North Light)."),
    "a-wet-day": dict(size="10⅜ x 14⅜", ref="81-1671"),
    "old-hornitos": dict(size="11 x 14", ref="94-2914"),
    "down-pour": dict(size="11 x 14", ref="92-2813", alt_titles=["Summer Downpour"]),
    "spring-at-dogtown": dict(size="15 x 22", ref="92-2791"),
    "streetlights": dict(size="21 x 29",
        note="A Christmas street scene in Jamestown, where he painted for the last twenty years of his life. It was made into a poster."),
    "late-march": dict(size="10¼ x 14¼", ref="80-1556"),
    "mark-twains-cabin": dict(size="5½ x 7½"),
}

ABS = "Abstracts & Experiments"
BARNS = "Barns & Back Roads"
TOWNS = "Gold Country Towns"
WEST = "Ranch & Range"
COAST = "Coast & Harbor"
RIVERS = "Rivers & Seasons"
FIG = "Figures & Flowers"
STUDIO = "Studio & Sketchbook"

CARD_ROOMS = "He painted abstracts as a break from the exacting detail of his Western work. *Forty Niners* and *Saturday Night* set out to catch the feeling, not the facts, of the Gold Rush days; the smoke-filled card rooms of Sonora inspired some of them."
SMALL_ABS = "His small abstracts were meant as entertainment, a splash of paint here and there. He had a dry sense of humor and found some of them extremely funny."
SHY = "He was shy with most people, the family wrote, and so he usually painted them from behind."
WOODLAND = "One of the small reflective pieces he called his \"woodland scenes\": meditative paintings, his commune with nature."

# New works. file is relative to research/old websites. quad (TL, TR, BR, BL) cuts a framed photo.
NEW = [
    # Abstracts
    dict(slug="goldies-place", title="Goldie's Place", subject=ABS, file=G2 + "abstracts/GoldiesPlace.jpg", size="21¼ x 29", ref="82-1902",
         description="A crowded saloon, with card players at a table and women in long gowns under hanging lamps.", body=CARD_ROOMS),
    dict(slug="saturday-night", title="Saturday Night", subject=ABS, file=G2 + "abstracts/SaturdayNight.jpg", size="14 x 21½",
         description="Cowboys and women in bright dresses crowd a gold-rush card room lit by hanging lamps.", body=CARD_ROOMS),
    dict(slug="forty-niners", title="Forty Niners", subject=ABS, file=G2 + "abstracts/FortyNiners.jpg",
         description="A loose crowd of miners in hats and coats, dissolving into washes of teal, red and brown.", body=CARD_ROOMS),
    dict(slug="the-master-speaks", title="The Master Speaks", subject=ABS, file=G2 + "abstracts/MasterSpeaks.jpg", size="4½ x 4",
         description="Two tall cloaked figures, one red and one blue, face each other in a spattered, playful sketch.",
         body=SMALL_ABS + " The family always thought this one had an uncanny resemblance to LaVere and Anne."),
    dict(slug="two-dogs", title="Two Dogs", subject=ABS, file=G2 + "abstracts/TwoDogs.jpg", size="6 x 9",
         description="A line of brightly coated figures walking away across the snow, with two small dogs at their heels.", body=SMALL_ABS),
    dict(slug="the-garden-wall", title="The Garden Wall", subject=ABS, file=G2 + "abstracts/GardenWall.jpg",
         description="Blocks of red, yellow and black built up like stones in a wall.", body=SMALL_ABS),
    dict(slug="the-garden", title="The Garden", subject=ABS, file=CD + "The garden 8x10 ref 2-400.jpg", size="8 x 10", ref="2-400",
         description="Bright red and orange shapes stacked against dark, spattered blocks.", body=SMALL_ABS),
    dict(slug="minnehaha", title="Minnehaha", subject=ABS, file=CD + "minnehaha 5x2,5 ref 92-2830.jpg", size="5 x 2½", ref="92-2830",
         description="A slim figure in a long red coat with a black braid, walking away.", body=SMALL_ABS),
    dict(slug="lynn", title="Lynn", subject=ABS, file=CD + "Untitled 2  size 3x6.jpg", size="3 x 6",
         description="A red-haired face half lost among loose purple and grey washes.", body=SMALL_ABS),
    # Animals and the West
    dict(slug="trail-herd", title="Trail Herd", subject=WEST, file=G2 + "animals/TrailHerd.jpg", size="12½ x 18¼",
         description="Two riders drive a herd of cattle through bright, dusty light.",
         body="Horses were, for him, the test of watercolor control: \"One mistake and the painting ends up in the trash.\""),
    dict(slug="birds-ahead", title="Birds Ahead", subject=WEST, file=G2 + "animals/BirdsAhead.jpg", size="7½ x 7¼", ref="82-1947",
         description="A white bird dog on point in tall brown grass.",
         body="The family's gallery hung it with his Westerns and *The Banty Rooster*."),
    dict(slug="the-drovers", title="The Drovers", subject=WEST, file=CD + "The Drovers 10,5x7 ref 932894.jpg", size="10½ x 7", ref="93-2894",
         description="Tall autumn trees over a winding stream, with small figures in the distance.", body=""),
    # Coast
    dict(slug="marina-reflections", title="Marina Reflections", subject=COAST, file=G1 + "Art/MarinaReflections.jpg", size="18 x 24",
         description="Fishing boats moored at a wharf, their hulls and masts mirrored in still water.",
         note="A small picture; a larger photograph is wanted",
         edition="Signed prints"),
    dict(slug="newport-marina", title="Newport Marina", subject=COAST, file=G1 + "Art/NewportMarina.jpg", size="18 x 25",
         description="Sport-fishing boats crowd a marina below a harbor office with a flag on its roof.",
         note="A small picture; a larger photograph is wanted",
         edition="Prints were offered"),
    dict(slug="holiday-in-carmel", title="Holiday in Carmel", subject=COAST, file=G2 + "boatsandbeaches/HolidayInCarmel.jpg",
         description="Walkers on a pale beach path at Carmel, under a cypress and a sky of soft clouds.", body=""),
    dict(slug="the-dotty-lee", title="The Dotty Lee", subject=COAST, file=G2 + "boatsandbeaches/TheDottyLee.jpg", size="14½ x 21", ref="88-2234",
         description="The fishing boat Dotty Lee hauled out on blocks in a boatyard, among grasses and other hulls.", body=""),
    dict(slug="sea-spray", title="Sea Spray", alt_titles=["Winter Storm"], subject=COAST, file=CD + "Winter storm.jpg", size="13½ x 10½", ref="81-1672",
         description="A big wave bursts against dark rocks, throwing white spray into a green sea.", body=""),
    dict(slug="boats-in-springtime", title="Boats in Springtime", subject=COAST, file=CD + "boats in springitme 11x15 ref 88-2236.jpg", size="11 x 15", ref="88-2236",
         description="White pleasure boats tied up in a marina, reflected in the water.", body=""),
    # Country roads, barns and shacks
    dict(slug="morning", title="Morning", subject=BARNS, file=G2 + "countryroads/Morning.jpg", size="6¼ x 8", ref="89-2336",
         description="A dirt road runs between dark oaks toward a bright morning sky.", body=""),
    dict(slug="near-steul", title="Near Steul", alt_titles=["Near Stent"], subject=BARNS, file=G2 + "countryroads/NearStent.jpg", size="14¼ x 10", ref="89-2305",
         description="A curving dirt road and a broken fence under a big summer cloud.",
         body="The CD-ROM copy reads \"Near Steul\", the earlier website \"Near Stent\"; we have not found either place."),
    dict(slug="shady-lane", title="Shady Lane", subject=BARNS, file=G2 + "countryroads/ShadyLane.jpg", size="10¼ x 14¼", ref="81-1615",
         description="A lane runs into the light between two dark masses of trees.", body=""),
    dict(slug="a-day-in-may", title="A Day in May", subject=BARNS, file=G2 + "rusticstructures/ADayInMay.jpg", size="10½ x 14½",
         description="A small white house under autumn-colored trees, with a path leading to the door.", body=""),
    dict(slug="jamestown-barn", title="Jamestown Barn", subject=BARNS, file=G2 + "rusticstructures/JamestownBarn.jpg", size="22½ x 15", ref="90-2367",
         description="A small red barn half hidden by trees beside a wooden fence and a sunny lane.", body=""),
    dict(slug="old-shanty", title="Old Shanty", alt_titles=["Jamestown Shanty"], subject=BARNS, file=G2 + "rusticstructures/JamestownShanty.jpg", size="14 x 10", ref="82-1925",
         description="A red shanty with a sagging roof and rusty barrels in front, under dark trees.", body=""),
    dict(slug="spring-in-jamestown", title="Spring in Jamestown", subject=BARNS, file=G2 + "rusticstructures/SpringInJamestown.jpg", size="11 x 15", ref="91-2688",
         description="A tin-roofed shack among green trees, with puddles in the yard.",
         body="The family's photograph of it was labeled *Winter in Jamestown*."),
    dict(slug="summer-morn", title="Summer Morn", subject=BARNS, file=G2 + "rusticstructures/SummerMorn.jpg", ref="89-2333",
         description="A big red barn in morning light, with a field of yellow grass in front.", body=""),
    dict(slug="oaks-and-wild-oats", title="Oaks and Wild Oats", subject=BARNS, file=CD + "Oaks of wild oats 15x22 ref 91-2736.jpg", size="15 x 22", ref="91-2736",
         description="Gnarled oaks and a fence post standing in tall golden grass.", body=""),
    dict(slug="a-country-stroll", title="A Country Stroll", subject=BARNS, file=CD + "a country stroll  21x14.jpg", size="21 x 14",
         description="Two small figures walk a sunlit road under bright autumn trees.", body=""),
    dict(slug="september-song", title="September Song", subject=BARNS, file=CD + "September song.jpg",
         description="A dirt road past white houses and a water tower, with a pink car parked by the trees.", body=""),
    dict(slug="south-of-jamestown", title="South of Jamestown", subject=BARNS, file=CD + "South of jamestown 7,25x10,25  ref 82-1913.jpg", size="7¼ x 10¼", ref="82-1913",
         description="A weathered barn with a blue doorway behind a field of purple and yellow weeds.", body=""),
    dict(slug="harrisons-antiques", title="Harrison's Antiques", subject=BARNS, file=G1 + "images/Harrison.jpg", size="20 x 25",
         description="An old wooden shop with a Pepsi sign, wagon wheels stacked against the wall and harness hung by the door.",
         note="A small picture; a larger photograph is wanted", body=""),
    # Towns
    dict(slug="spring-lace", title="Spring Lace", subject=TOWNS, file=CD + "Sping lace.jpg", size="14½ x 22",
         description="A red clapboard church with a tall steeple, framed by budding spring trees.", body=""),
    dict(slug="the-village", title="The Village", subject=TOWNS, file=CD + "the village 3x5 ref 83-2057.jpg", size="3 x 5", ref="83-2057",
         description="A village of steeples and rooftops in silhouette beneath a big sky of white clouds.", body=""),
    dict(slug="for-sale", title="For Sale", untitled=True, subject=TOWNS, file=CD + "Untitled 6  14,5x10,5  1987.jpg", size="14½ x 10½", year="1987",
         description="A street corner with a hand-lettered For Sale sign, a red-roofed shed, a water tower and a parked yellow car.",
         body="Untitled; the family's photograph is dated 1987."),
    # Rivers and seasons
    dict(slug="melting-snow", title="Melting Snow", subject=RIVERS, file=G2 + "winterscenes/MeltingSnow.jpg", size="14½ x 21½",
         description="A snowy riverside cabin, with laundry on the line and the thaw spreading across the yard.",
         body="It opened a feature article in *American Artist* (1988). The CD-ROM copy is also labeled \"Feb 83 SW Art\", perhaps an earlier showing in *Southwest Art*."),
    dict(slug="tranquility", title="Tranquility", subject=RIVERS, file=G2 + "winterscenes/Tranquility.jpg", size="11 x 14", ref="94-2909",
         description="Dark trees and snowbanks along still water that holds a pink evening light.", body=WOODLAND),
    dict(slug="winter-rhapsody", title="Winter Rhapsody", subject=RIVERS, file=G2 + "winterscenes/WinterRhapsody.jpg",
         description="Snowy firs and a frozen stream beneath a craggy peak.",
         body="One of several paintings of the wild solitude of southeastern Idaho. In his Idaho years he travelled between Idaho Falls and Jackson Hole, painting the rivers, streams and mountains he loved."),
    dict(slug="elegance", title="Elegance", subject=RIVERS, file=CD + "Elegance  10x14  ref 95-2995.jpg", size="10 x 14", ref="95-2995",
         description="Soft violet and rose trees mirrored in a winter pond edged with snow.", body=WOODLAND),
    dict(slug="high-meadow", title="High Meadow", subject=RIVERS, file=CD + "High meadow.jpg", size="10½ x 14½", ref="82-1871",
         description="A row of dark firs above a snowy meadow stream under a blue sky.", body=""),
    dict(slug="lavender-splendor", title="Lavender Splendor", subject=RIVERS, file=CD + "Lavender splendor  14,5x10,5  ref81-1679.jpg", size="14½ x 10½", ref="81-1679",
         description="A wooded island glows gold above lavender water and patches of snow.", body=WOODLAND),
    dict(slug="motherlode-scene", title="Motherlode Scene", subject=RIVERS, file=CD + "Motherlode scene  10,5x14,5  ref 80-1542.jpg", size="10½ x 14½", ref="80-1542",
         description="Dark trees and a road through golden winter grass under a stormy blue sky.", body=""),
    dict(slug="winter-sky", title="Winter Sky", subject=RIVERS, file=CD + "Winter sky  9,5x14.jpg", size="9½ x 14",
         description="A snow-roofed cabin among firs under a pink and violet sky.", body=""),
    dict(slug="winters-eve", title="Winter's Eve", subject=RIVERS, file=CD + "Winters eve  10,5x14,5  ref 9-1302.jpg", trim=(2, 0, 2, 2), size="10½ x 14½", ref="9-1302",
         description="A winter pond at dusk, the trees glowing orange against a green sky.", body=WOODLAND),
    dict(slug="the-joy-of-early-spring", title="The Joy of Early Spring", subject=RIVERS, file=CD + "The joy of early spring 10x14 ref 96-3022.jpg", size="10 x 14", ref="96-3022",
         description="A fisherman wades a pink-lit river between the last banks of snow.",
         body="The trout streams he fished with his father as a boy stayed with him all his life."),
    dict(slug="consumnes-river-bridge", title="Consumnes River Bridge", subject=RIVERS, file=CD + "Consomnes river bridge.jpg", size="10 x 14", ref="91-2104",
         description="An old stone arch bridge seen from below, under blazing autumn trees.", body="The river is the Cosumnes; the title is spelled as in the family's records."),
    dict(slug="jesus-maria", title="Jesus Maria", subject=RIVERS, file=CD + "Jesus maria  5,5x7,5.jpg", size="5½ x 7½",
         description="A creek tumbling white over rocks beneath autumn trees.", body=""),
    dict(slug="pheasants", title="Pheasants", subject=RIVERS, file=CD + "Pheasants  9x13  ref 5-528.jpg", size="9 x 13", ref="5-528",
         description="Pheasants in a snowy field with a red barn and a broken fence behind.", body=""),
    dict(slug="woodland-light", title="Woodland Light", untitled=True, subject=RIVERS, file=CD + "Unnamed.jpg",
         description="Sunlight through a grove of slender trees, with a small figure walking among them.",
         body="The family's archive lists this one as \"Unnamed\". " + WOODLAND),
    dict(slug="winter-sundown", title="Winter River at Sundown", untitled=True, subject=RIVERS, file=G1 + "Art/Private_Sundown.jpg",
         quad=[(99, 151), (1084, 133), (1088, 782), (116, 791)], inset=6, trim=(0, 0, 4, 0),
         description="A snowy river at sundown, with frosted trees, cattails and geese flying low over the water.",
         note="Cut from the family's photograph of the framed painting",
         body="The family's first website filed this photograph as *Sundown*, a painting in a private collection. It is a different picture from the [Sundown](/works/sundown/) printed in *Palette Talk*."),
    dict(slug="big-sky", title="Big Sky", untitled=True, subject=RIVERS, file=CD + "untitled 4.jpg",
         description="Towering white clouds over a blue range of hills and a bare tree.", body="Untitled in the family's archive."),
    # People and flowers
    dict(slug="self-portrait", title="Self-Portrait", subject=FIG, file=CD + "Lavere Hutchings.jpg", size="22½ x 16½", medium="Mixed media",
         description="The painter in his later years: grey beard, glasses and a dark open-necked shirt.",
         body="Listed in the family's 2004 inventory as *LaVere Self Portrait*. The broken, chalky strokes in the shirt look like pastel worked over watercolor."),
    dict(slug="serenity", title="Serenity", alt_titles=["Prelude"], subject=FIG, file=G2 + "people/Prelude.jpg", size="14 x 20", ref="83-1999",
         description="A woman with a ponytail sits on the sand, her back to us, looking out over dark water.",
         body=SHY + " The old website called this painting *Prelude*; the family's 2004 inventory corrects it to *Serenity*."),
    dict(slug="orange-butterfly", title="Orange Butterfly", subject=FIG, file=CD + "Orange butterfly.jpg", size="21¾ x 14½", ref="83-2041",
         description="A small boy kneels on a sunny path, reaching toward an orange butterfly.", body=""),
    dict(slug="down-memory-lane", title="Down Memory Lane", subject=FIG, file=CD + "Down memory lane.jpg", size="23 x 14", ref="91-2743",
         description="An elderly couple in pale coats walk arm in arm down a snowy lane.", body=SHY),
    dict(slug="grandpa", title="Grandpa", subject=FIG, file=CD + "Grandpa.jpg", size="9½ x 9", ref="83-2020",
         description="An old man in a broad-brimmed hat, his face lit against a dark background.", body=""),
    dict(slug="sunshine", title="Sunshine", subject=FIG, file=CD + "Sunshine.jpg",
         description="A barefoot woman in a long white coat walks away into the light.", body=SHY),
    dict(slug="blondie", title="Blondie", subject=FIG, file=G2 + "people/Blondie.jpg",
         description="A blonde woman in a pink jacket sits in a field, sketching.", body=SHY),
    dict(slug="morning-paper", title="Morning Paper", subject=FIG, file=CD + "Morning paper.jpg", size="10¾ x 14½",
         description="An old man in a cap, pipe in his mouth, reading a folded newspaper.", body=""),
    dict(slug="ramona", title="Ramona", subject=FIG, file=CD + "Ramona.jpg",
         description="A young woman in a blue skirt stands with her back to us in a misty wood.", body=SHY),
    dict(slug="california-color", title="California Color", alt_titles=["California Poppies"], subject=FIG, file=G2 + "flowers/CaliforniaPoppies.jpg", size="21¾ x 14½",
         description="Orange California poppies blazing against a deep blue and violet background.",
         body="Flowers were not often his subject, the family wrote, \"yet whenever he painted them something wonderful happened.\" Most of his flower paintings sold. Not the same picture as the [California Poppies](/works/california-poppies/) known from a black-and-white reproduction."),
    dict(slug="dogwood-in-may", title="Dogwood in May", subject=FIG, file=G2 + "flowers/DogwoodInMay.jpg",
         description="White dogwood blossoms against dark green leaves.", body="The family's gallery also listed it as \"Untitled\"."),
    dict(slug="spring-color", title="Spring Color", subject=FIG, file=G2 + "flowers/SpringColor.jpg", size="7½ x 4½", ref="93-2883",
         description="A bright tangle of orange and yellow poppies on a dark ground.", body=""),
    # Sketchbook
    dict(slug="barn-study", title="Barn Study", untitled=True, subject=STUDIO, file=G1 + "images/Barn 01.jpg", medium="Pencil",
         description="A pencil sketch of a big barn with a cupola, bare trees and a snowy field.", body=""),
]

def split(path: Path):
    text = path.read_text(encoding="utf-8")
    _, fm, body = text.split("---\n", 2)
    return yaml.safe_load(fm), body


def write(path: Path, fm: dict, body: str):
    dumped = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=1000)
    path.write_text(f"---\n{dumped}---\n{body}", encoding="utf-8")


def trim_border(im: Image.Image, limit: int = 24) -> Image.Image:
    """Remove flat white or black strips the web export left around a picture."""
    a = np.asarray(im.convert("L"), dtype=np.float32)

    def flat(line):
        return line.std() < 6 and (line.mean() > 240 or line.mean() < 18)

    t = 0
    while t < limit and flat(a[t]):
        t += 1
    b = 0
    while b < limit and flat(a[-1 - b]):
        b += 1
    l = 0
    while l < limit and flat(a[:, l]):
        l += 1
    r = 0
    while r < limit and flat(a[:, -1 - r]):
        r += 1
    return im.crop((l, t, im.width - r, im.height - b))


def picture(spec_file: str, quad=None, inset=0, trim=None) -> Image.Image:
    im = Image.open(OLD / spec_file).convert("RGB")
    if quad:
        im = unwarp_quad(im, quad, inset=inset)
    else:  # trim flat strips, then two more pixels for the scanner's edge shading
        im = trim_border(im)
        im = im.crop((2, 2, im.width - 2, im.height - 2))
    if trim:
        l, t, r, b = trim
        im = im.crop((l, t, im.width - r, im.height - b))
    return im


def save(im: Image.Image, dest: Path):
    im.save(dest, quality=92, optimize=True, progressive=True)


def add_note(body: str, note: str) -> str:
    if not note or note[:40] in body:
        return body
    return body.rstrip("\n") + ("\n\n" if body.strip() else "\n") + note + "\n"


def main() -> int:
    for slug, f in REPLACE.items():
        index = WORKS / slug / "index.md"
        fm, body = split(index)
        save(picture(f), WORKS / slug / "painting.jpg")
        if fm.get("source") == "archive":
            continue
        if fm.get("source") == "internet":
            seen = fm.get("also_seen", [])
            if fm.get("image_page"):
                seen.insert(0, {"site": fm["image_source"], "page": fm["image_page"]})
            for k in ("image_source", "image_page", "image_note", "watermark", "also_seen"):
                fm.pop(k, None)
            if seen:
                fm["also_seen"] = seen
            fm["weight"] = WEIGHT
        fm["source"] = "archive"
        write(index, fm, body)
        print(f"clean {slug}")

    for slug, facts in FACTS.items():
        index = WORKS / slug / "index.md"
        fm, body = split(index)
        for k in ("size", "ref", "alt_titles"):
            if k in facts and k not in fm:
                fm[k] = facts[k]
            elif k in facts and fm[k] != facts[k]:
                print(f"keep  {slug}: {k} {fm[k]!r} (old site says {facts[k]!r})")
        if "ref" in fm:  # keep the field next to size for readability
            fm = {k: v for k, v in fm.items() if k != "ref"} | {"ref": fm["ref"]}
        write(index, fm, add_note(body, facts.get("note", "")))

    n = 0
    for i, spec in enumerate(NEW, start=1):
        d = WORKS / spec["slug"]
        d.mkdir(parents=True, exist_ok=True)
        save(picture(spec["file"], spec.get("quad"), spec.get("inset", 0), spec.get("trim")), d / "painting.jpg")
        index = d / "index.md"
        if index.exists():
            continue
        fm = {"title": spec["title"], "catalog_id": f"OW-{i:04d}"}
        if spec.get("alt_titles"):
            fm["alt_titles"] = spec["alt_titles"]
        if spec.get("year"):
            fm["year"] = spec["year"]
        fm["medium"] = spec.get("medium", "Transparent watercolor")
        if spec.get("size"):
            fm["size"] = spec["size"]
        if spec.get("ref"):
            fm["ref"] = spec["ref"]
        if spec.get("edition"):
            fm["edition"] = spec["edition"]
        fm["description"] = spec["description"]
        if spec.get("untitled"):
            fm["untitled"] = True
        fm["subjects"] = [spec["subject"]]
        fm["source"] = "archive"
        if spec.get("note"):
            fm["image_note"] = spec["note"]
        fm["weight"] = WEIGHT
        write(index, fm, "\n" + (spec.get("body") or "") + ("\n" if spec.get("body") else ""))
        n += 1
        print(f"new   {spec['slug']}")
    print(f"{n} new works")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
