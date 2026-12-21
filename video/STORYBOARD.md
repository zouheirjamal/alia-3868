# Alïa 3868 · City to Home — reveal film

1920 × 1080, 60 fps, 66 s (3 960 frames). No voice-over, no music (none supplied).

## Brand lock (taken from the product, nothing redrawn)

| Item | Value | Source |
|---|---|---|
| Wine | `#6e2b3a` | `--wine` in `public/tour/city-to-home-v1/index.html` |
| Cream | `#f7f2ea` | `--cream` |
| Ink | `#231a1d` | `--ink` |
| Night | `#140e10` | the tour's dark glass `rgba(22,16,18,.78)` on black |
| Display type | Playfair Display | `font/playfair.woff2` in the tour |
| Text type | Manrope | `font/manrope.woff2` |
| Arabic type | Amiri, IBM Plex Arabic | `font/amiri.woff2`, `font/plex-ar-*.woff2` |
| Wordmark | "ALÏA 3868 / ADIBUILD · TRIPOLI" set in type, as the tour sets it | `#brand` |
| Product screens | real captures of the running app at 1920 × 1080 | `public/shots/` |
| Footage | the tour's own fly-in clip | `video/street-to-salon.mp4` |

There is no logo file for Alïa, ADIBUILD or Advantage Spaces in the repository, so none is drawn.

## Beats

| # | Beat | Frames | Time | On screen | Motion |
|---|---|---|---|---|---|
| 1 | Hook | 0–210 | 0:00–0:03.5 | Wordmark. "A home in Tripoli. A buyer in Sydney." | Streamlines switch on; wordmark and line arrive on arcs, heavy spring |
| 2 | Friction | 210–450 | 0:03.5–0:07.5 | Four pills: a PDF brochure, static renders, prices in the wrong currency, a nine-hour time difference | Pills drift in the airflow, then are blown off-frame; title "City to Home" lands |
| 3 | Product: the buyer | 450–750 | 0:07.5–0:12.5 | "Where do you live?" screen; six country pills | Hero card banks in; country pills draft behind it 4 frames apart |
| 4 | Product: the city | 750–1050 | 0:12.5–0:17.5 | The 3D city; view chips Building, Places, Street, City | Card slides on an arc; chips slipstream; slow push-in |
| 5 | Product: the building | 1050–1410 | 0:17.5–0:23.5 | Facade by day, then evening; unit pill "Block B, floor 3"; filter pill | Day to evening wipe inside the card; pills on the foreground plane |
| 6 | Product: step inside | 1410–1680 | 0:23.5–0:28 | The tour's fly-in clip, full frame; "Step inside." | Card expands to full bleed; clip plays once |
| 7 | Product: interiors | 1680–2100 | 0:28–0:35 | Salon in four designs; price chips; running total | Wipes left to right; total counts on a light spring |
| 8 | Product: rooms | 2100–2400 | 0:35–0:40 | Garden, kitchen, living room, salon | Four cards in a drafting line, each on its own arc |
| 9 | Product: the offer | 2400–2760 | 0:40–0:46 | Offer sheet; monthly figure, down payment, video call, WhatsApp | Sheet card banks in; figure pills follow |
| 10 | Product: sales team | 2760–3060 | 0:46–0:51 | Sales dashboard; three figures, marked as sample data | Card plus three metric pills on the foreground plane |
| 11 | Product: reach | 3060–3360 | 0:51–0:56 | Arabic screens; three phone screens | Desktop card and phones cross on opposite arcs |
| 12 | Product: 3D model | 3360–3660 | 0:56–1:01 | The walkable viewer: unit selector and furnished duplex | Two cards, one behind the other, parallax |
| 13 | Payoff | 3660–3960 | 1:01–1:06 | Evening facade, wordmark, "From the skyline to the sofa." | Slow push-in; wordmark settles; footnote |

## Truth in the film

Every price and every sales figure in the product is a sample (the code says so). The film shows them only inside
real screens or with a "Sample" tag, and the last frame carries "Artist's impressions. Sample prices and data."

## Physics

- Heavy elements (cards): `mass 1.2, damping 18, stiffness 140`. Light elements (pills): `mass 0.6, damping 14, stiffness 220`.
- Paths are arcs: x and y run on different springs; bank angle follows horizontal speed, within ±2°.
- Followers enter 4 frames after the leader.
- Blur and stretch follow speed and resolve to zero at rest.
- Nothing stops: resting elements hover on `sin(frame / 25) * 4 px`.
- Three planes: airflow 0.3×, product 1.0×, pills 1.35×.

## Version 2 (current cut)

72 s, 4 320 frames, with an original score (`score.py`, 100 BPM, one bar = 144 frames). The slide layout above was
replaced by full-frame shots, a moving camera, an on-screen cursor and single lines of type. Shot list and timing:
`CUTS` in `src/Reveal.tsx`; the score's cue list mirrors it. Version 1 is kept as `src/Reveal.v1.tsx.bak`.

| Shot | Frames | What happens |
|---|---|---|
| open | 0–432 | Three lines over the dark facade |
| title | 432–576 | "City to Home" on the first impact |
| buyer | 576–864 | Cursor picks Australia |
| city | 864–1152 | 3D city; cursor presses "Choose a home" |
| tower | 1152–1584 | Select Duplex A, switch to evening, press "Step inside" |
| inside | 1584–1872 | The tour's fly-in clip |
| looks | 1872–2448 | Four designs, one per bar |
| garden, kitchen, living | 2448–2736 | Room to room |
| offer | 2736–3024 | Payment plan, send on WhatsApp |
| sales | 3024–3312 | Sales dashboard (sample data) |
| reach | 3312–3600 | Arabic and phone |
| model | 3600–3888 | Unit selector and walk view |
| payoff | 3888–4320 | Evening facade, wordmark, tagline |

## Version 3 (current cut)

81.6 s, 4 896 frames. Product screens are shown whole (camera within about 2–3% of full frame), the room tour
leads, the 3D city sits near the end, and the outro is a trailer-style run of cards into the Spaces by Advantage
logo (`public/img/spaces-by-advantage.png`, as supplied). Version 2 is kept as `src/Reveal.v2.tsx.bak`.

| Shot | Frames | What happens |
|---|---|---|
| open | 0–432 | Three lines over the dimmed salon |
| title | 432–576 | "City to Home" on the first impact |
| inside | 576–864 | The tour's fly-in clip |
| looks | 864–1440 | Four designs, one per bar |
| walk1–3 | 1440–2088 | Salon to garden, salon to kitchen, kitchen to living room (tour clips) |
| tower | 2088–2448 | Select Duplex A, switch to evening |
| buyer | 2448–2736 | Cursor picks Australia |
| offer | 2736–3024 | Payment plan, send on WhatsApp |
| sales | 3024–3312 | Sales dashboard (sample data) |
| city | 3312–3600 | 3D city |
| model | 3600–3816 | Unit selector and walk view |
| reach | 3816–4032 | Arabic and phone |
| outro | 4032–4896 | EVERY HOME, EVERY ROOM, EVERY DESIGN, ONE LINK, wordmark, logo |
