// One-tap interior styles. Each style maps a material slot in interior.glb to PBR parameters.
// Lighting is baked once (lightmaps) and shared by all styles, so switching is instant.
export type StyleId = 'minimal' | 'modern' | 'luxury';
export const STYLE_LABELS: Record<StyleId, string> = { minimal: 'Minimal', modern: 'Modern', luxury: 'Luxury' };

export interface SlotStyle {
  color?: string;
  rough?: number;
  metal?: number;
  map?: string;      // file in <texBase>tex/, without extension
  normal?: string;
  size?: number;     // metres covered by one texture tile
}

const COMMON: Record<string, SlotStyle> = {
  Ceiling: { color: '#fbfaf8', rough: 0.9 },
  Plant_Leaf: { color: '#3f6b3a', rough: 0.7 },
  Screen: { color: '#050506', rough: 0.15 },
  Floor_Balcony: { map: 'porcelain', normal: 'tile_n', size: 1.2, rough: 0.6 },
  Grass: { color: '#5c7d3e', rough: 1 },
};

export const STYLES: Record<StyleId, Record<string, SlotStyle>> = {
  minimal: {
    ...COMMON,
    Wall: { color: '#f4f2ee', map: 'plaster', size: 2, rough: 0.9 },
    Floor: { map: 'wood_oak', normal: 'wood_oak_n', size: 2, rough: 0.5 },
    Fabric_Main: { color: '#d8d3c9', map: 'fabric', normal: 'fabric_n', size: 0.35, rough: 0.95 },
    Fabric_Accent: { color: '#a99d8d', map: 'fabric', normal: 'fabric_n', size: 0.35, rough: 0.95 },
    Wood: { map: 'wood_oak', size: 1.6, rough: 0.55 },
    Cabinet: { color: '#f1efea', rough: 0.35 },
    Metal: { color: '#1b1b1c', rough: 0.4, metal: 1 },
    Stone: { map: 'marble_slab', size: 1.4, rough: 0.25 },
    Rug: { color: '#e9e4da', map: 'rug', size: 2.5, rough: 1 },
    Bedding: { color: '#f6f4f0', map: 'fabric', size: 0.4, rough: 0.95 },
    Curtain: { color: '#f5f3ee', rough: 0.95 },
    Plant_Pot: { color: '#d9d4ca', rough: 0.8 },
    Art: { map: 'art', size: 1.8, rough: 0.8 },
    Frame: { color: '#232324', rough: 0.45, metal: 0.6 },
  },
  modern: {
    ...COMMON,
    Wall: { color: '#e4dfd7', map: 'plaster', size: 2, rough: 0.9 },
    Floor: { map: 'porcelain', normal: 'tile_n', size: 2.4, rough: 0.28 },
    Fabric_Main: { color: '#4b4e54', map: 'fabric', normal: 'fabric_n', size: 0.35, rough: 0.95 },
    Fabric_Accent: { color: '#a8693f', map: 'fabric', size: 0.35, rough: 0.7 },
    Wood: { map: 'wood_walnut', size: 1.6, rough: 0.45 },
    Cabinet: { color: '#34373b', rough: 0.4 },
    Metal: { color: '#262628', rough: 0.35, metal: 1 },
    Stone: { map: 'marble_dark', size: 1.4, rough: 0.2 },
    Rug: { color: '#9a958e', map: 'rug', size: 2.5, rough: 1 },
    Bedding: { color: '#ecebe8', map: 'fabric', size: 0.4, rough: 0.95 },
    Curtain: { color: '#d6d1c8', rough: 0.95 },
    Plant_Pot: { color: '#2e2f31', rough: 0.6 },
    Art: { map: 'art', size: 1.8, rough: 0.8 },
    Frame: { color: '#151516', rough: 0.4, metal: 0.7 },
  },
  luxury: {
    ...COMMON,
    Wall: { color: '#efe6d8', map: 'plaster', size: 2, rough: 0.85 },
    Floor: { map: 'marble_floor', normal: 'tile_n', size: 2.4, rough: 0.12 },
    Fabric_Main: { color: '#e9dfcf', map: 'fabric', normal: 'fabric_n', size: 0.3, rough: 1 },
    Fabric_Accent: { color: '#6e2b3a', map: 'fabric', size: 0.3, rough: 0.6 },
    Wood: { map: 'wood_veneer', size: 1.4, rough: 0.3 },
    Cabinet: { map: 'wood_veneer', size: 1.4, rough: 0.3 },
    Metal: { color: '#c9a35a', rough: 0.25, metal: 1 },
    Stone: { map: 'marble_dark', size: 1.4, rough: 0.12 },
    Rug: { color: '#d2c6b1', map: 'rug', size: 2.5, rough: 1 },
    Bedding: { color: '#f3ede2', map: 'fabric', size: 0.4, rough: 0.95 },
    Curtain: { color: '#eadfce', rough: 0.9 },
    Plant_Pot: { color: '#c9a35a', rough: 0.3, metal: 1 },
    Art: { map: 'art', size: 1.8, rough: 0.6 },
    Frame: { color: '#3b2f24', rough: 0.35, metal: 0.8 },
  },
};

// Fixed looks: an interior that reproduces a specific design (no style chips while it is on screen).
export const FIXED_STYLES: Record<string, Record<string, SlotStyle>> = {
  // ADIBUILD's Duplex A deck: silver striated marble, walnut and oak, bronze, burgundy accents, wood floors upstairs
  adibuild: {
    ...COMMON,
    Wall: { color: '#f3f0ea', map: 'plaster', size: 2, rough: 0.9 },
    Floor: { map: 'marble_grey', size: 2.4, rough: 0.28 },
    Floor_Wood: { map: 'wood_oak', normal: 'wood_oak_n', size: 2, rough: 0.5 },
    Stone: { map: 'marble_slab', size: 1.4, rough: 0.22 },
    Stone_Dark: { color: '#c9c9cc', map: 'marble_stair', size: 1.6, rough: 0.25 },
    Wood: { map: 'wood_walnut', size: 1.6, rough: 0.5 },
    Panel_Oak: { map: 'oak_panel', size: 2.4, rough: 0.55 },
    Bronze: { color: '#a78f73', rough: 0.45, metal: 0.35 },
    Relief: { color: '#f4f1eb', rough: 0.85 },
    Fabric_Main: { color: '#dedbd4', map: 'fabric', normal: 'fabric_n', size: 0.35, rough: 0.95 },
    Fabric_Accent: { color: '#b3a390', map: 'fabric', normal: 'fabric_n', size: 0.35, rough: 0.95 },
    Fabric_Burgundy: { color: '#8a5a5c', map: 'fabric', normal: 'fabric_n', size: 0.35, rough: 0.95 },
    Fabric_Blush: { color: '#ead9d0', map: 'fabric', normal: 'fabric_n', size: 0.35, rough: 0.95 },
    Fabric_Grey: { color: '#6e6f73', map: 'fabric', normal: 'fabric_n', size: 0.35, rough: 0.95 },
    Bedding: { color: '#f6f4f0', map: 'fabric', size: 0.4, rough: 0.95 },
    Rug: { color: '#e6ddcf', map: 'rug', size: 2.5, rough: 1 },
    Rug_Burgundy: { color: '#7c3336', map: 'rug', size: 2.5, rough: 1 },
    Rug_Pink: { color: '#dcb9ae', map: 'rug', size: 2.5, rough: 1 },
    Cabinet: { color: '#cdbfa9', rough: 0.4 },
    Cabinet_Dark: { color: '#2b2b2e', rough: 0.35 },
    Black: { color: '#121213', rough: 0.4 },
    Concrete: { color: '#a9a8a3', map: 'plaster', size: 1.5, rough: 0.9 },
    Ceramic: { color: '#f6f6f3', rough: 0.2 },
    Metal: { color: '#1b1b1c', rough: 0.4, metal: 1 },
    Curtain: { color: '#f5f2ea', rough: 0.95 },
    Plant_Pot: { color: '#d9d4ca', rough: 0.8 },
    Art: { map: 'art_red', size: 3.0, rough: 0.8 },
    Plant_Leaf: { color: '#3c5a33', rough: 0.9 },
    Grass: { color: '#567a3c', rough: 1 },
    Frame: { color: '#232324', rough: 0.45, metal: 0.6 },
  },
};
