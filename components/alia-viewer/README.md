# AliaViewer — React / Next.js component

Interactive 3D model of Alïa 3868: orbit, floor-by-floor cut, walk mode, and an apartment selector with availability.

## Install into an existing Next.js site

1. Copy this folder to `components/alia-viewer/`.
2. Copy `public/models/` (the building `alia3868.glb` and the `interior/` folder) into your site's `public/models/`.
3. `npm install three` (and `npm install -D @types/three` for TypeScript).

## Use

```tsx
import AliaViewer from '@/components/alia-viewer';

<AliaViewer
  style={{ height: '80vh' }}
  statuses={{ 'B-2': 'reserved', 'C-4': 'sold' }}   // from your CMS / CRM
  onEnquire={(unit) => router.push(`/contact?unit=${unit.id}`)}
/>
```

It is a client component (`'use client'`); it can be imported from a server page directly.
Three.js is loaded lazily, so it adds nothing to the page's first-load JavaScript.
The component fills its parent: give it a height.

| Prop | Purpose |
|---|---|
| `statuses` | `{ [unitId]: 'available' \| 'reserved' \| 'sold' }`; missing ids are available |
| `selectedUnitId`, `onUnitSelect` | optional controlled selection |
| `onEnquire` | shows an "Enquire" button on the unit card |
| `modelUrl` | default `/models/alia3868.glb` |
| `interiorBase` | folder of the furnished interior, default `/models/interior/`; `null` disables it |
| `interiorUnitIds` | units that open the furnished interior in walk mode, default Block B floors 1–4 |
| `defaultStyle` | `minimal`, `modern` or `luxury` (default) |
| `title`, `subtitle`, `notes`, `theme` | chrome text, caveat list, `light` / `dark` |

Unit ids: `A-1` … `A-4`, `B-1` … `B-4`, `C-1` … `C-4` (block-floor) and `A-D`, `B-D`, `C-D` (duplexes).

## Theming

Fonts are inherited from the host page. Colours are CSS custom properties on the root, e.g.

```css
.myViewer { --alia-accent: #6e2b3a; --alia-bg: #f8f1e7; --alia-available: #2f8f5b; }
```

## Updating the model

`alia3868.glb` and `model-meta.json` are both written by the Blender pipeline (`build_blender.py`).
Replace the two files together after a rebuild; no component code changes are needed.
Object names drive behaviour: `G_*`, `M_*`, `L1_*`… are cut by the level rail, `Unit_<block>_<level>` are the selector highlight volumes.

## Furnished interior

Walking into a Block B simplex loads `interior.glb` (about 3 MB: shell, sofas, beds, kitchen) plus two baked lightmaps and a small texture set, on demand.
Scanned furniture and plants (`props.glb`, about 7 MB, Poly Haven CC0 models: lounge chair, armchair, coffee tables, dining chairs, TV cabinet, plants, vases, ottoman, bar stools) load right after; they keep their own textures, carry baked lighting per vertex, do not change with the style and are not collidable. The interior works without that file.
Styles live in `styles.ts`: each style maps a material slot (Floor, Wall, Fabric_Main, Wood, Metal, Stone…) to colour, roughness and textures.
Lighting is baked once in Blender Cycles (`pipeline/build_interior.py`, `pack_lightmaps.py`) and shared by all styles, so switching is instant.

### Block A duplex

Walking into unit `A-D` loads `public/models/duplex-a/`: the ground floor (double-height salon and dining, living room, kitchen,
maid's room, guest WC, garden, backyard) and the first floor (two master bedrooms, two bedrooms). The level rail ("Ground" / "Mezz")
moves the visitor between the floors; the stair itself is not walkable.

It follows ADIBUILD's "Duplex A" deck: room uses and sizes, the U-shaped marble stair beside the dining area, the curved sofa and the
two facing sofas, the TV feature wall, the U-shaped walnut kitchen, the panelled living room, bed positions, garden 9.50 x 6.90 m and
backyard 7.50 x 5.00 m, and the material palette. It uses one fixed look (`fixedStyle: 'adibuild'` in `styles.ts`), so the style chips
are replaced by "Developer's design". The furniture is built from simple shapes: it stands in for the designer pieces in the renders.
**Still estimated:** all heights, and which lane of the stair is the lower flight.
Built by `pipeline/build_duplex_a.py` (textures: `make_duplex_textures.py`). Disable with `duplexBase={null}`; add other interiors
with the `interiors` prop (see `InteriorOptions` in `engine.ts`).
