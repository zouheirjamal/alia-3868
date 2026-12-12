# Alïa 3868 — 360 tour: readiness review before Higgsfield (12 Dec 2026)

Status: **not ready for a full Higgsfield pass; ready for a small living-room test** once the quote is approved.
Nothing has been generated with Higgsfield and no credits have been spent.

## What was checked
- The five panoramas and the mini plan in `public/tour/b2/`, opened and looked at.
- `pipeline/b2_build.py` and `b2_head.py`, read and re-run.
- The model plan (walls, windows, door openings from `pipeline/plan.json`) against ADIBUILD's Simplex B/C sheet.
- NOT checked: the architect's vector PDF. It is not in this workspace, so "matches the architect" is unverified here.
  `plan.json` was extracted from that PDF earlier; the door coordinates in `b2_build.py` are hard-coded and cannot be traced.

## Findings that change decisions
1. **The en-suite bathroom belongs to the "Logia" room, not to the back-right room.** In the wall geometry the 4.6 m² bathroom
   has one opening, 0.78 m wide, in its south wall into the Logia room (x -5.86..-5.08, y 6.33). The bathroom next to the
   back-right room opens to the corridor (x -2.12, y 8.89..9.59); the wall between it and that bedroom is solid.
   ADIBUILD's sheet says "1 master bedroom, 2 bedrooms sharing a bathroom". So the tour's "Master Bedroom" (back right) is
   most likely a shared-bathroom bedroom and "Bedroom 3" is the master. Needs a decision before any photoreal image is labelled.
2. **The Logia room's outer wall is fully glazed in the model; ADIBUILD's sheet puts a bed headboard on that wall.**
   One of the two is wrong. A photoreal image would lock in whichever we render.
3. **"Golden-hour light" was never applied.** The sun-direction line sat inside a comment, so the sun pointed straight down.
   All five published panoramas were lit by sky and downlights only. Fixed on the branch; the panoramas are not re-rendered yet.
4. **The kitchen does not follow ADIBUILD's sheet.** Model: counter on the north wall plus an island with two stools.
   Sheet: counter with hob on the south wall, appliances on the east wall, walnut tall unit on the west wall, no island.
5. **The front door was missing**, so the unlit lift lobby showed as a black hole from the living room and dining views. Fixed.
6. **Higgsfield account: 10 credits, free plan.** A 5 s 1080p clip quotes at 80 credits (Seedance 2.5) or 12.5 (MAGI-2), so no
   video is possible on the current balance. Stills quote at 0.75-2 credits each at 2K.

## Other mismatches against ADIBUILD's sheet
- Bedroom 3 / Logia: bed head on the south wall and wardrobe on the east wall; sheet has head on the west wall, wardrobe on the south wall.
- Dining: no sideboard on the north wall (bare wall in the panorama).
- Entrance: no console; guest WC, maid's room and the shared bathroom are empty shells.
- Surroundings: generic white blocks at the same height, very prominent through the front glazing.

## Fixed on `b2-360-tour` in this pass
- Sun direction applied (golden hour; orientation is still an assumption: front taken as south-west).
- Closed entrance door added.
- Paths: project root from `ALIA_ROOT` or the folder above `pipeline/` (no `/home/user/alia` in the b2 scripts).
- `plan` always runs last, so it can share a run with other renders.
- New `persp:` mode: level perspective guide view plus depth and normal passes.
- New `pipeline/verify_edges.py`: scores how much of the guide's structure survives in an AI image and writes an overlay.
  Measured: the guide against itself 0.96; an unrelated room 0.33.

## Must happen before a full Higgsfield pass (ranked)
1. Re-upload the architect's PDF and confirm items 1 and 2 above (which room is the master; Logia wall glazed or solid).
2. Real surroundings and orientation, or frame the view out (sheer curtains drawn, sky only) and label the view "indicative".
3. Kitchen rebuilt to ADIBUILD's sheet; sideboard and entrance console added.
4. Perspective guide views per room (not panoramas), cameras at least 1.2 m from walls.
5. Heights, sills and balcony edge confirmed from a section, or shown to ADIBUILD as assumptions before they see photoreal images.

## Living-room test (awaiting approval)
See the session message of 12 Dec for the exact quote. Guide inputs: `out/b2/guide_living_a|b|c` (+ depth, normal).

## Living-room test, step 1 (12 Dec, 3.5 credits spent, 6.5 left)
Guide `guide_living_a`, one 2K image per model, same prompt, files in `docs/guides/test1/`.

| Model | Credits | Geometry check (recall) | Notes |
|---|---|---|---|
| Seedream 5.5 | 1.5 | 0.890 pass | Most photographic; kept the pink rug; hazy invented town outside |
| Nano Banana (requested as Pro; the job reports `nano_banana_2`) | 2 | 0.891 pass | Cleaner, more "render-like"; rug turned cream; invented white hill-town with tiled roofs outside |

Both lose the ceiling-recess edge at the top right (low contrast, not a moved wall). The view through the glazing is invented in both.
Step 2 (two more views in the approved hero's style) waits for the hero choice.
