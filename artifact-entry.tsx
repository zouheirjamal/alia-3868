import { createRoot } from 'react-dom/client';
import AliaViewer from './components/alia-viewer/AliaViewer';

// The artifact host does not serve .glb files, so the model ships as glTF JSON with its buffer
// embedded as base64; it is decoded here and assembled into an in-memory GLB.
async function loadGlb(url: string, onProgress: (f: number | null) => void): Promise<ArrayBuffer> {
  const res = await fetch(url.replace(/^\.?\//, '').replace(/\.glb$/, '.json'));   // keeps sub-folders such as duplex-a/
  if (!res.ok) throw new Error('HTTP ' + res.status);
  const total = +(res.headers.get('Content-Length') || 0);
  const reader = res.body!.getReader();
  const parts: Uint8Array[] = [];
  let got = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value);
    got += value.length;
    onProgress(total ? Math.min(1, got / total) : null);
  }
  const j = JSON.parse(new TextDecoder().decode(await new Blob(parts as BlobPart[]).arrayBuffer()));
  const uri: string = j.buffers[0].uri;
  const bin = Uint8Array.from(atob(uri.slice(uri.indexOf(',') + 1)), (c) => c.charCodeAt(0));
  delete j.buffers[0].uri;
  j.buffers[0].byteLength = bin.length;
  const enc = new TextEncoder().encode(JSON.stringify(j));
  const jl = (enc.length + 3) & ~3, bl = (bin.length + 3) & ~3;
  const glb = new ArrayBuffer(28 + jl + bl);
  const dv = new DataView(glb), u8 = new Uint8Array(glb);
  dv.setUint32(0, 0x46546c67, true); dv.setUint32(4, 2, true); dv.setUint32(8, glb.byteLength, true);
  dv.setUint32(12, jl, true); dv.setUint32(16, 0x4e4f534a, true); u8.fill(0x20, 20, 20 + jl); u8.set(enc, 20);
  dv.setUint32(20 + jl, bl, true); dv.setUint32(24 + jl, 0x004e4942, true); u8.set(bin, 28 + jl);
  return glb;
}

const NOTES = [
  'Preliminary grey model. All heights are estimates until the architect\'s sections arrive.',
  'Ground floor 3.40 m, mezzanine and typical floors 3.20 m floor to floor; slabs 0.30 m',
  'Windows: sill 0.90 m, head 2.40 m; doors 2.20 m; parapet and balcony glass 1.10 m',
  'Stairs, the fins between blocks B and C and the roof housings are placeholders',
  'Apartment highlights are approximate outlines; availability shown is sample data',
];
const dark = matchMedia('(prefers-color-scheme: dark)').matches;
createRoot(document.getElementById('app')!).render(
  <AliaViewer loadGlb={loadGlb} modelUrl="alia3868.glb" interiorBase="./" notes={NOTES} theme={dark ? 'dark' : 'light'} subtitle="Tripoli · Lebanon · preliminary model" statuses={{ 'B-2': 'reserved', 'C-4': 'sold' }} style={{ height: '100dvh' }} />,
);
