import meta from './model-meta.json';

export type UnitStatus = 'available' | 'reserved' | 'sold';
export type BlockId = 'A' | 'B' | 'C';

export interface Unit {
  id: string;            // e.g. "B-2" (block B, floor 2) or "B-D" (block B duplex)
  block: BlockId;
  type: 'simplex' | 'duplex';
  level: string;         // level code the unit sits on: G, L1..L4
  levels: string[];      // all level codes it occupies
  z: number;             // floor level in metres
  start: [number, number] | null; // walk-mode start point (plan x, y in metres)
  name: string;
  area: number;          // apartment area, m²
  storage?: number;      // storage room, m²
  garden?: number;
  backyard?: number;
  bedrooms?: string;
}

// Areas: ADIBUILD "Apartment areas" sheet (27/11/2026) and the unit sizes brief.
// Fields the sheet does not state (duplex A/C storage and bedrooms) are left empty on purpose.
const SPEC = {
  simplex: {
    A: { area: 260, storage: 20, bedrooms: '3 or 4' },
    B: { area: 208, storage: 15, bedrooms: '3' },
    C: { area: 208, storage: 15, bedrooms: '3' },
  },
  duplex: {
    A: { area: 255, garden: 65, backyard: 40 },
    B: { area: 231, storage: 15, garden: 60, backyard: 35, bedrooms: '3' },
    C: { area: 231, garden: 60, backyard: 35 },
  },
} as const;

export const LEVELS: { code: string; label: string; z: number }[] = [
  ...meta.levels.map(([code, kind, z]) => ({
    code: code as string,
    label: kind === 'ground' ? 'Ground' : kind === 'mezzanine' ? 'Mezz' : `Floor ${(code as string).slice(1)}`,
    z: z as number,
  })),
  { code: 'Roof', label: 'Roof', z: meta.roof },
];

export const UNITS: Unit[] = meta.units.map((u) => {
  const block = u.block as BlockId;
  const type = u.type as 'simplex' | 'duplex';
  return {
    ...(SPEC[type][block] as object),
    id: u.id,
    block,
    type,
    level: u.level,
    levels: u.levels,
    z: u.z,
    start: u.start as [number, number] | null,
    name: type === 'duplex' ? `Duplex ${block}` : `Simplex ${block} · Floor ${u.level.slice(1)}`,
  } as Unit;
});
