# Duplex A salon: look-around, camera solve and the reference reel (15 Dec 2026)

## Rules (owner, 15 Dec)
- **Dimensions** come from the CAD plan and our 3D model (`pipeline/plan.json`, `build_duplex_a.py`). Never from AI.
- **Furniture** follows ADIBUILD's renders wherever a render shows the room. The plan drawing's furniture is only a fallback.
- **Furniture must be swappable.** The tour must later be able to change the whole style and furniture of a room, so furniture lives as its own layer (a "style set"), separate from the shell.
- **Higgsfield** is used only with the owner's explicit approval, per item, after showing the plan and the exact credit quote. Video model: MAGI-2 only.

## How the reference reel was made (measured on the file, `reel_shot_by_shot.jpg`)
The reel is a screen recording of a web player. It has a tower still with floor cards, 3 room panoramas, and 4 video clips only where the camera travels:
- fly-in, 1.0–2.9 s;
- lounge → kitchen, 7.0–9.5 s;
- kitchen → bedroom, 13.9–15.7 s;
- fly-out, 20.2–23.9 s.

How each part was identified:
- **Rooms are a camera that only turns and zooms**, dragged with inertia. Homography error 0.19–0.24 px.
- **Travel shots have parallax.**
- **Controls:** our turn-on-a-spot glide scores 0.07 px; our previs, moving through the model, scores 0.85 px.
- **Labels and buttons are fixed on screen.** They are web-page UI, not part of the image.

Each clip starts on the view the room was turned to and ends on the next room's view. Test: `tools/reel_analysis/parallax.py`.

## Render 03's camera, solved in plan coordinates
- **Position:** (−20.72, 0.43). **Eye height:** 1.20 m. **Heading:** −62.82° (0° = +x east). **Pitch:** 0 (two-point perspective, verticals parallel to 0.4°).
- **Lens:** horizontal FOV 53.42° on 2576 × 1829, f = 2558 px. Vanishing points at x = −3695 and x = 2602, horizon y = 914.5.
- **Inputs:**
  - the CAD bay: TV wall face x ≈ −13.38, return wall y = −2.53, inner glass y = −6.97;
  - render 01's proportions: bronze 1.76 m, TV 1.37 × 0.88 m, TV right edge y = −5.57;
  - render 03's TV size and position, and the garden-door floor line.
- **Consistency checks:**
  - garden door at x ≈ −16.6, 2.7–2.8 m high, about 1.1 m wide;
  - TV bottom 0.82 m above the floor;
  - floor and glazing line overlay at the door (`model_on_render03_camera.jpg`).
- **Finding:** the architecture lines up. The furniture does not. At this camera the model's plan-based dining table sits right in front of the lens, while ADIBUILD's render shows none there. Their sofas, rugs and dining position differ from the plan drawing.
- **Model gaps against ADIBUILD:**
  - no garden door in the front glazing (theirs is black-framed, ≈ 1.1 × 2.75 m, at x ≈ −16.6);
  - glazing transoms are assumed (2.40 m / 3.40 m) and don't match theirs;
  - full-height sheers are missing across the front glazing.

## Salon look-around (panorama method)
- `compose.py` and `build_v6.py` build a cylinder panorama at render 03's lens:
  - render 03 stays untouched;
  - render 01's TV wall is mapped in as a plane, fitted on real TV and bronze edges (the bronze edge lands within about 1 cm);
  - colour is matched per surface, and an offset is faded in at the join.
- **Result:** a 14° left glide with real walls only (`salon_glide_left_end_real_walls.jpg`).
- **Rejected AI fills (Nano Banana 3, 2.25 credits spent):**
  - L1 and L2 stretched the TV wall's left side about 2.9× (≈ 2.7 m), invented a wall where the entrance door is, and added a third sofa (`rejected_ai_tv_wall.jpg`);
  - R1 cut objects at the join and drew the art wall at the wrong angle (`rejected_ai_right_side.jpg`).
- **Lesson:** every AI output needs a dimension check (feature positions against renders and CAD) and an object count, not just pixel and perspective checks.

## Next
1. Furniture layer from ADIBUILD's renders (01, 03, 08, 09 for the salon) on the CAD shell, stored as a swappable style set.
2. Add the garden door and the full-height sheers to the shell.
3. Re-render the 360 from render 03's spot. It must reproduce render 03's composition.
4. Then a photoreal pass per view, checked automatically against the model's depth and edges.
5. Travel clips (MAGI-2, start and end frames) between standing points.
6. ADIBUILD has been asked for 360° panoramas from their 3ds Max scene. If they arrive, they replace the AI step.

Scripts in `pipeline/salon_pano/` are working scripts with absolute paths from the build machine (`/home/claude/...`).
