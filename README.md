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
