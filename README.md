# Alïa 3868 — interactive 3D sales viewer

Next.js app with the `AliaViewer` component: orbit, floor-by-floor cut, apartment selector with availability,
walk mode, and a furnished Block B simplex with baked lighting and three one-tap interior styles.

```bash
npm install
npm run dev
```

- `components/alia-viewer/` — the component (see its README for props and theming)
- `public/models/alia3868.glb` — building model
- `public/models/interior/` — furnished interior: model, lightmaps, textures
- `pipeline/` — Blender (bpy) scripts that generate the models from the CAD plan data

**Status: preliminary.** All heights, stairs, facade fins and the furniture layout are estimates pending the
architect's sections, elevations and schedules. Availability shown on the demo page is sample data.

## Block B floor 2 — 360° room tour (preview)

`public/tour/b2/` is a standalone page: drag-to-look 360° views of five rooms (living room, dining, kitchen,
master bedroom, bedroom 3), arrows in the real doorways, room buttons and a mini plan with "you are here".
It is the geometry-accurate guide for the later photoreal pass.

- Built by `pipeline/b2_build.py`. It reuses the interior shell from `build_interior.py`, moved to floor 2 (+9.80 m), and lays
  out the furniture and finishes from ADIBUILD's "ALIA — Apartment areas" sheet (27/11/2026). Finishes: travertine floors,
  walnut joinery and doors, a curved terracotta sofa, white marble.
- Rooms follow the architect's typical floor. The master bedroom is the back-right room with the en-suite. The glazed
  "Logia" next to the salon is shown as bedroom 3, as on ADIBUILD's sales sheet.
- The 10 doors come from the CAD door layer. Floor 2 of Blocks A and C stays in the model, so the window views are correct.
- The buildings outside are generic placeholders until the real OpenStreetMap context for the site is added.

```bash
python pipeline/make_b2_textures.py
python pipeline/b2_build.py plan                                # top view for the mini plan (run on its own)
python pipeline/b2_build.py pano:living:2560x1280:16 pano:kitchen:2560x1280:16 ...
```

Panorama convention: the image centre faces +x (plan east), and u grows clockwise (u = 0.5 − heading/360).

Guide views for the photoreal pass (level camera, plus depth and normal passes) and the geometry check:

```bash
python pipeline/b2_build.py persp:living_a:-3.2,-2.2:-7.0,-5.8:70:1536x1024:40   # name : eye x,y : target x,y : hfov : size : samples
python pipeline/verify_edges.py out/b2/guide_living_a path/to/ai_image.png      # did the AI keep walls, windows and doors?
```

The scripts find the project root from `ALIA_ROOT`, or use the folder above `pipeline/`. Review notes: `docs/tour-readiness-2026-12-12.md`.
