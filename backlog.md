# Backlog

Work still to do on the site, and the questions still waiting for an answer from the family.
When a to-do is done, delete it. When a question is settled, move it to "Settled" with the answer,
or delete it. The research notes behind many of the questions are in `notes.md`; the family's
biography draft (section "Conflicts in the record and open questions") is kept outside the repo.

## To do

- [ ] **Contact form spam check.** Turnstile and the link rule went in in December 2026. Set the
  `TURNSTILE_SECRET_KEY` Worker secret before deploying (without it every message fails with a
  500), add the site's hostname to the Turnstile widget in the Cloudflare dashboard, then send a
  test message, one with a link (subject should carry `[Possible spam]`), and watch whether spam
  still gets through.
- [ ] **Content fixes still open.** From the December 2026 review: mark the misprints in the
  clippings "as printed" once checked against the scans (guarentee, inpeccable, boastul, wth,
  Phillipines, Pisarro, Heifitz, Montovani, "It think", Hardward, Haywood Veak); then settle the
  facts that disagree (sign business years, the clippings' date range, the *Art West* issue
  date, the Pike summers, the 1988 *American Artist* feature, book title forms), merge the
  duplicate descriptions on seven works, pick one size format, add per-page meta descriptions,
  make duplicate page titles unique, and add share images (og:image) and a favicon.
- [ ] **Tools and README after `research/`.** `research/` has been deleted, so the import scripts
  in `tools/` and `tools/build_scrapbook.py` no longer have their sources, and the README still
  describes them as runnable. Mark them as one-off history or remove them.
- [ ] **Scrapbook transcriptions.** Decide: fold them away behind a "Read the transcription" toggle
  (open by default on the three letters that have no images), or drop them and keep the zoomable
  scans only. The scrapbook pages in `content/scrapbook/` are now the only copy of the texts, so
  edit them there.
- [ ] **Awards entry text.** The "Awards, certificates and ephemera" transcription still describes
  14 items, including the "Est. 1968" paste-up and other partial scans that are no longer pictured.
  Trim `content/scrapbook/awards-certificates-and-ephemera/index.md` to match the 12 scans left.
- [ ] **Web address.** The site is live at https://hutchingsgallery.com/, but `baseURL` in
  `hugo.toml` is still `https://hutchingsgallery.example/`, so share-preview images and any
  absolute links point at the placeholder. Set it.
- [ ] **The books' pages.** No scans of the three books are on file. With photos or scans of the
  pages: match the lesson boards to the Foster book pages, and add contents and a few sample
  spreads and quotations to the Books page (short excerpts until the rights are clear, see
  "Book rights").
- [ ] **School certificate on the Studio page.** The cut-off certificate was removed. The complete
  Hutchings Watercolor School certificate is scan 3 of the awards entry; put it back on the Studio
  page if wanted.
- [ ] **Scrapbook cards on phones.** The tilted clipping cards come within a few pixels of the
  right edge at phone width. Pull them in if it looks cramped.
- [ ] **Letter images.** The 1974 Watercolor West letter, the 1977 NWS welcome letter and the 1989
  NWS *Santa Cruz* letter are transcription only, because their letterheads carry home addresses.
  With the family's photos P1030219, P1030221 and P1030223 (archived with the 2011 box), add
  copies with the addresses blacked out, as images in those scrapbook pages' folders.
- [ ] **Business card address.** The "Awards, certificates and ephemera" scrapbook entry quotes his
  1970s business card, with the Whittier home address and phone number. Remove it, to match the
  1974 letter?
- [ ] **Mobile check.** The home slideshow and the page margins were fixed for phones in December
  2026. The Toronto, Oil Years and Lesson Boards rooms and the lesson board pages still need a look
  on a phone.
- [ ] **Better photographs.** When retakes of the blurred or glare-hit 2011 photos arrive (see
  "Pictures wanted"), replace the images in those works' folders under `content/works/`.
- [ ] **Real titles.** When the family identifies a work with a descriptive title, change its
  title in `tools/box2011_catalog.py` (or the page) and drop `untitled`.
- [ ] **Copyright and placeholders.** Settle the scrapbook copyright question and replace the
  watermarked placeholders (see "Decisions for the family").

## Questions

### Decisions for the family

- [ ] **The nudes.** The old websites had six nudes: *Anne*, *Rivka*, *Rivka Posing*, *Maria*,
  *Jeannie* and one untitled. They are left off the site. One is titled after his wife, and
  *Jeannie* may share a family member's name. Show them, show some, or leave them out?
- [ ] **Self-portrait medium.** The 2004 inventory lists *LaVere Self Portrait*, 22½ x 16½. The
  strokes look like pastel over watercolor, so the site says "Mixed media". Does anyone know?
- [ ] **Descriptive titles.** These works have no known title and carry a descriptive one, marked
  as such on the page: Barn Study, Big Sky, Boat Rentals, The Color Wheel, For Sale, River at
  Dusk, Weathered Buildings, Winter River at Sundown, Woodland Light. Keep, or does anyone know
  the real titles?
- [ ] **Winter River at Sundown.** The first website filed this framed photograph as "Sundown",
  "private collection". It is a different painting from *Sundown* in *Palette Talk*. Who owns it,
  and what is it called?
- [ ] **Scrapbook copyright.** The scrapbook reproduces full newspaper and magazine articles.
  Ask the publishers, or trim to excerpts, before the site goes public?
- [ ] **Book rights.** Who holds the rights to the three books today: Walter Foster (now part of
  Quarto) for the two "It's Fun to Paint" books, and North Light or the estate for *Make Your
  Watercolors Sing*? That decides how much of them the site can show.
- [ ] **Old site private photos.** The old websites' `Hutchings Gallery 7/private/` folder (now
  archived outside the repo) holds
  photos from September 2005 of a Dan Muller painting and a locomotive painting. They are not
  used. Is the locomotive painting LaVere's?

### Pictures wanted

- [ ] **Watermarked placeholders** (only agency previews found): *A Day at the Beach*, *Along the
  River*, *Digging/Boys at Work*, *Pursuit*.
- [ ] **Small images** (about 400 to 500 px wide): *A Stubborn Cuss*, *Harrison's Antiques*,
  *Marina Reflections*, *Newport Marina*.
- [ ] **California Poppies** is known only from a black-and-white reproduction.
- [ ] **Signs.** Photographs of his Idaho Falls signs, beyond the Inland Empire Insurance sign.
  Are any of the neon signs on the 1950s "Howdy from Idaho Falls" postcard (Life page) his work?
- [ ] **The three books.** Photos or scans of the pages of *It's Fun to Paint Old Shacks & Barns*,
  *It's Fun to Paint Roads & Rivers in Watercolor* and *Make Your Watercolors Sing*.
- [ ] **The family's 2011 material.** The 2011 estate notes mention six boxes of his things, slides
  and transparencies, sketches, a stock of signed and unsigned posters, new (unseen) artwork, and a
  Flickr album of a "missing box". Where are they now? They are the likeliest source for the
  pictures above and for unpublished work.

### Conflicts in the record

| Question | What the sources say | Current reading on the site |
| --- | --- | --- |
| His mother's first name | Obituary: Nellie. Find a Grave family link and the family's 2004 website: "Mellie" | Nellie, pending a family check |
| Year he went to Woodstock | Family website: 1970 ("the year he turned 52") and also "the summer of '68"; Pike sketch dated July 1970 | 1970 |
| When he gave up oils | AskART: 1965. Family website: oils until the late 1960s | Both mentioned; probably gradual |
| Return from the war | Family website: home when his third child was born in 1945. His own account: teaching in Manila in 1945 and 1946 | Not stated on the site |
| Arrival in California | Obituary implies about 1970; two Santa Monica Pier watercolors are dated 1969 | Painting there by 1969 |
| Sign business years | Obituary: 21 years. Family blog: about 25 years in sign design | "Two decades" |
| Sister Grace's married name | Obituary: Carstad. Her Find a Grave memorial: Karstad | Not stated on the site |
| *Prelude* or *Serenity* | Old website caption: *Prelude*. 2004 inventory: "Serenity, not called Prelude" | *Serenity*, also known as *Prelude* |
| *Near Steul* or *Near Stent* | CD-ROM file: "Near steul". 2003 website: "Near Stent" | *Near Steul*; neither place found |
| *Spring in Jamestown* | 2004 inventory: photo says "Winter in Jamestown"; same number 91-2688 as the CD-ROM's *Dogtown Road Barn* | *Spring in Jamestown*, 91-2688 |
| *Down Memory Lane* number | Inventory: 91-2743, "may be 91-2243" | 91-2743 |
| *The Searchers* number | Inventory: 82-1957, also s/n 9-1227, "many s/n's" | 82-1957 |
| *Country Church* date | Inventory: 84-2080 with a note "1979" | No date shown |
| *Melting Snow* | Website: opened an *American Artist* article (1988). CD-ROM: "feb 83 sw art" | Both mentioned |
| Sizes | Magazine sizes (image) often differ from the inventory (sheet or mat), e.g. *Splitting the Herd* 26 x 37 vs 33 x 43½, *Banty Rooster* 14½ x 22 vs 16 x 21½ | Magazine size kept where one exists |

### Research questions

- [ ] What do his inventory numbers mean? They look like year-number (81-1817), but *At Rest* is
  81-1817 and was a Hallmark card in 1981, while the family dates his Santa Monica work to the
  mid-1970s. Is the year when he painted it, or when he recorded or sold it? Older numbers
  (5-528, 7-941, 9-1302, 2-400) follow another scheme.
- [ ] Which Hallmark cards carried his paintings, after *At Rest*, the first?
- [ ] Which schools did he attend in Nevada (Ely?), and why did the family move there?
- [ ] What were his Army unit, rank and service dates? Ancestry has a record in *Utah, U.S.,
  Military Records, 1861-1970*.
- [ ] When exactly did Hutch Neon Sign Company operate?
- [ ] When was he in New York, and where did he study and show there?
- [ ] Where in Southern California did he live (Santa Monica, then Whittier), and did he teach?
- [ ] When were the two Walter Foster books first published?
- [ ] Which juried exhibitions accepted his work, and which prizes did he win before 1980?
- [ ] Which works do the Church History Museum and BYU hold?
- [ ] Who set up the BYU LaVere Hutchings Watercolor Award, and how long did it run?
- [ ] Where are *Weed Patterns*, *Parade*, *Shadows* and *Little Sweden* today?
- [ ] *North Light* magazine, August 1986: an eBay listing says the issue has an article by him on
  light and color. Find a copy; is the cover painting his?
- [ ] *Farewell to the Sierra* (about 1979, 11 x 14, the last run of the railway) was exhibited
  at the Riverside Museum, the Springville Museum of Art and CSU Northridge. Is there a picture?
- [ ] **The second North Light book.** The family recalled in 2011 that North Light planned a second
  book and dropped it when the editor changed ("Looking Back?", though *Looking Back* is also a
  1995 painting), and that "a couple of books" were never published. Does a manuscript or dummy
  survive? Was the editor Fritz Henning, who sent him a signed book and letter in 1986?
- [ ] ***Christ over Sonora.*** A painting named in the family's 2011 to-do list ("find the
  reproduction rights"). Not on the site and not in any clipping. Who has it, and was it reproduced?
- [ ] The 1955 pastel of two kittens (Dorothy's): can it be photographed?
- [ ] Works in the 2004 inventory with no picture yet: *Brown Cabin with Woman*, *Caramel*,
  *Gordon's Market*, *Morning Sunshine "Price"* (a fisherman, made into a print), *Mt Marion
  cabin* (1970), *One Last Look*, *Shadows*, *Winter Along the Tuolumne River*, *Yosemite
  Spring*.
- [ ] **Walter Foster lesson boards: page numbers.** The 2011 photos of the original lesson boards
  (P1030279 to P1030301) carry pencil numbers in the bottom margin: 6, 8, 9, 10 and 11 in a corner
  (plate numbers?), and pairs such as 12/13, 24/25 and 26/27 under the step panels and the finished
  panel (page numbers of a two-page spread?), plus single 14, 16 and 17. Two different boards
  (P1030293, a misty pond, and P1030297, an autumn road) are both marked 24/25, so they probably come
  from different books. Which board is on which page of which Walter Foster book?
- [ ] **"27 FC".** The waterfall board (P1030296) has "FC" in pencil next to page number 27. Does it
  mean front cover, and was this painting the cover of one of the Walter Foster books?
- [ ] Four lesson-board photos (P1030283 skiers, P1030284 red church, P1030289 snowy farmhouse,
  P1030301 valley hamlet) are out of focus. Do the family still have these boards, so they can be
  photographed again?
- [ ] Two lesson-board photos (P1030342 mercantile store, P1030346 winter river at sunset) were taken
  through a wrinkled plastic sleeve, and the glare hides much of the finished painting. Can these
  boards be photographed again out of their sleeves?
- [ ] **Toronto, July 1968.** Twelve 2011 photos (P1030188 to P1030199) show Toronto street and
  harbour watercolors dated July 1968, several "July 4 '68", with pencil titles such as *Oil Barges
  at Toronto*, *Soho & Queen*, *Toronto Center Island Ferry*, *Hayden St.*, *St. Thomas Anglican*,
  *Dundas & Pembroke* and *South from Bloor*. Why was he in Toronto that summer? Was it the same
  trip as the "summer of '68" the family website mentions for Woodstock?
- [ ] **"Jose Gutierrez Workshop 1967".** A palette-knife portrait of a seated man in a white cap
  (P1030206, signed "Hutchings '67") carries this inscription. Where and when did he study with
  José Gutiérrez, the acrylic and polymer painter? Is the picture acrylic or oil, and who is the
  sitter?
- [ ] **Unsigned figure and abstract pieces.** Several 2011 photos show unsigned work in his late
  loose style: crowds of women (P1030205, P1030209, P1030210, P1030211) and abstracts (P1030187,
  P1030202, P1030203, P1030204, P1030212). Are they all his, and are any titled or dated?
- [ ] ***"Damnit, I Broke My Heel"*** (P1030201, signed LaVere Hutchings, matted under plastic):
  when was it painted, and does the family still have it? P1030213 (a tall strip of women in long
  gowns) is out of focus and should be photographed again.
- [ ] **"BC 25".** The autumn-trees lesson board (P1030309) has "# 24" under the step panels and
  "BC 25" under the finished panel, after a scribbled-out mark. Does "BC" mean back cover (as "FC"
  on P1030296 may mean front cover)? Other boards in P1030302 to P1030322 show only "2" (P1030310,
  winter river with ducks), a faint "23"? (P1030315, snowy peaks) and a number cut off by the frame
  (P1030312, white church).
- [ ] **Lesson board dated 1976.** The winter-river-with-ducks board (P1030310) is signed
  "LaVere Hutchings ©1976 N.W.S.", the only dated board in P1030302 to P1030322. Does that date
  the Walter Foster book it was painted for?
- [ ] Three more lesson-board photos are out of focus (P1030307 white-water rapids, P1030313 red
  barn on a muddy road, P1030320 house with a woman and dog). Can these boards be photographed
  again?
- [ ] **Mollie H. Hutchings.** A swirled finger-paint style sheet (P1030244) is signed in ink
  "Mollie H. Hutchings 1950"; a framed grey-green piece in the same technique (P1030265) is unsigned,
  and a framed crayon picture of a man fishing (P1030266) is signed "M HUTCHINGS". Who was Mollie?
  Could she be his mother (the record has Nellie and "Mellie"), his wife or a child? Should these,
  and the unsigned pastel still life of a jug, pitcher and apples (P1030241), be kept off the site
  as not his work?
- [ ] **"SUNDOWN".** A matted watercolor of a sunset river with snowy banks (P1030276) is titled
  "SUNDOWN" in ink beside the signature. Is this the *Sundown* in *Palette Talk*, or the painting
  the first website filed as "Sundown" (now *Winter River at Sundown*)?
- [ ] **Titles inscribed on 2011 matted pieces.** "WINTER" (©'79, P1030263), "WHISPERING" (©87,
  P1030275), "THE ISLAND" (©81, P1030277), "PURE JOY" (P1030278), "OLD ...ANTY", probably *Old
  Shanty* (P1030269, partly hidden by glare), and a workshop piece marked "DEMO" (P1030272). Are
  these in the 2004 inventory, and does the family still have them? The year on *Whispering*
  could also be read 57.
- [ ] **Oils after 1965.** The 2011 oils include dated pieces: "Hutchings '62" (P1030347, woman on
  a beach), "L. Hutchings '61" (P1030353, barns), "L. Hutchings '58"? (P1030357, stagecoach) and a
  flower still life signed "LaVere Hutchings '71" (P1030356). If the '71 is right, he was still
  painting in oil later than AskART's 1965 says. Can the family confirm the date?
- [ ] Three 2011 photos of matted watercolors are out of focus (P1030265 grey-green swirls,
  P1030273 winter stream, P1030274 *The Dock Restaurant* wharf), so the signatures cannot be read.
  Can these be photographed again?
- [ ] **"OLD ...ANTY" is *Old Shanty*.** P1030269 matches the *Old Shanty* already on the site
  stroke for stroke, so it was not imported twice. (The rest of the item above stays open.)
- [ ] **The 2011 box: titles given on the site.** About 90 of the 109 pieces imported from the box
  photos carry no title on the sheet, so the site gives them descriptive titles marked "descriptive
  title" (for example *Windmill*, *Toronto Beach*, *Stacked Masks*). Does the family know their real
  titles?
- [ ] **A third Foster book?** Many lesson boards (seascapes, snowy mountains, the windmill, the
  sheepherder's wagon, the waterfall marked "FC") fit neither *Old Shacks & Barns* nor *Roads &
  Rivers*. Was there a third Walter Foster book, or an unpublished one? Which board belongs to
  which book? (The pencil numbers look like page numbers.)
- [ ] **Toronto, July 1968.** Twelve dated watercolors show he spent July 1968 in Toronto, before
  he left the sign business. Why was he there: a workshop, a convention, family?
- [ ] **The "M. Hutchings" scratchboard.** See the Mollie item above; P1030266 is signed
  "M HUTCHINGS", which could also be Marion, his own first name, as a boy.
- [ ] **The 1998 Union Democrat article** (P1030224) is too blurred to transcribe with confidence.
  Can it be scanned again?
- [ ] **The Fort Bragg workshop sketch** (P1030237), with six students drawn and named by first
  name, is left off the site. Show it with the names cropped, or leave it out?
- [ ] **Nudes in the box.** P1030246 to P1030262 and P1030267 are nudes; they join the existing
  decision about the nudes from the old websites and are not on the site.
- [ ] **The watercolor school.** The 1993 *Union Democrat* says the school "was a short-lived
  dream, closing after six months", but it was billed in 1979 as a year-round school and the
  workshops went on (a February 1980 certificate, Fort Bragg in October 1990). When did the
  school itself close?
- [ ] **Show numbering.** The 1984 article's "17th annual spring show" implies the 26th in 1993,
  but 1993 is printed as the 25th and the later shows count on from that. Misprint, or a change
  in the count?

#### From the 2011 papers

- [ ] Where is *Young Lovers* now? It was bought by Santa Fe Federal Savings and Loan, San
  Bernardino, in 1974; the bank was later absorbed.
- [ ] Where is *Christ, Light of the Foothills*, the commission for Sonora Community Hospital
  (now Sonora Regional Medical Center), and when was it painted?
- [ ] Is *Autumn Shadows* still in the foyer of the Sonora LDS chapel?
- [ ] What was his BYU student award: its name, the years it ran and the amount?
- [ ] Anne's exact date of death (June 1997) and burial place. Is there a *Union Democrat* obituary?
- [ ] Which of the 1993 and 1994 Quarto titles are the same book ("Trees, Foliage and Flowers",
  *How to Paint Trees, Flowers and Foliage*; *One Thousand Watercolor Tips*, "100 Great
  Watercolor Tips")?
- [ ] Did the 1974 Watercolor West associate membership lead to full membership, and when? Who
  was Don Jolley?
- [ ] What did his *Who's Who in American Art* entry (15th edition, 1982) say, and who recommended him?
- [ ] Born in Idaho and educated in Utah (1998 article, tentative), or educated in Idaho and
  Nevada as earlier sources say?
- [ ] Where are *The Searchers* (1971) and *Center Stage* (1977) now?
- [ ] Did *Boats Near Mendocino* win anything at Watercolor U.S.A. 1984? Was *Santa Cruz* sold?
- [ ] Is the "Add a LaVere Hutchings watercolor" advertisement artwork (P1030229) from the
  Jamestown gallery, and was it printed?
- [ ] Was the first Foster book published under the contract title "It's Fun to Paint Old Shacks
  and Barns", and in what year did it actually appear?

#### From the family's photos of April and May 2011

- [ ] **Anniversary party photos.** Two scans from the August 1990 fiftieth anniversary
  ("...Aug 1990 5" and "6") show Anne with a man in a plaid shirt, without glasses. Is that
  LaVere? They are not on the site until someone confirms.
- [ ] **Man with a Cigar** (P1030161) and **Cowboy and Sorrel Horse** (P1030134), **Frame House
  with Hollyhocks** (P1030157): real titles?
- [ ] **Carmel.** A beach scene lettered "CARMEL" (P1030154) is a different painting from the
  mission *Carmel*. Which one was in the 1994 spring and fall shows?

#### From the family's photos of January 2014

- [ ] **The Art Competition Handbook cover.** What is the painting on the jacket of John M.
  Angelini's *The North Light Art Competition Handbook* called, where is the original, and what
  year did the book come out (about 1986)?
- [ ] **Day on the Pier** (serial 87-2185, 14 x 21, 1987). Only its labels were photographed. Is
  there a photograph of the painting? Do other paintings' backs carry serial numbers, and could
  they date the works?
- [ ] **Paintings named in the 1983 and 1995 articles, with no picture on the site:** *Willie
  Nobles* (pastel portrait, 1967), *A Happy Man* (his father fishing), *Western Rainbow*, *Evening
  Pink*, *The Gourmets*, *Ballet*, and the water-glass study for a workshop. Is *Pastorale* the
  *Pastoral* on the site?
- [ ] **The Southwest Art feature,** "LaVere Hutchings Paints the Mother Lode," January 1983: does
  the family have a copy?

## Settled

- Death year is 1999 (June 17), not 1998 as AskART, Invaluable and 1stDibs say; age 80, not 81.
- The third book is *Make Your Watercolors Sing*, not *Let Your Watercolors Sing*.
- The Walter Foster titles are the "It's Fun to Paint" ones printed on the covers.
- The surname is Hutchings, not Hutchins.
- The pastel portrait in pearls (P1030160) is Anne, his wife: now the work *Anne*.
- They married in August 1940: the family's photos of the fiftieth anniversary are dated August 1990.
- *It's Fun to Paint Roads & Rivers* is Walter Foster no. 185 (printed on the cover).
- *Banty Rooster*: the magazine printed it mirrored; the site shows it the right way round, as in
  the family's photographs of the original.
- *Winter Decor*: the site uses the full photograph instead of the magazine's cropped plate.
- *Golden Autumn* is the painting the family called *Autumn Song*, the cover image of *Make Your
  Watercolors Sing* (confirmed by matching the images).
- He was a member of the National Watercolor Society: the 1992 and 1993 NWS annual exhibition
  catalogues in his library list him (page 32). Whether he was a *signature* member is still open.
- The short blog bio from 2011 gives 1918 to 1998; that is the same wrong death year.
- The six award certificate scans that were left over (the hand-drawn Hutchings Art Award, the
  "Est. 1968" paste-up in two halves, the seal proof and the blue-ribbon and gold-seal blanks) are
  now in the scrapbook's "Awards, certificates and ephemera" entry.
- The site's address is https://hutchingsgallery.com/ (Cloudflare Workers).
- Visitors reach the family through the Contact page form, not a published email address.
- Personal details from the old websites (visitor log, domain registration, crate locations in
  the inventory) are not published.
