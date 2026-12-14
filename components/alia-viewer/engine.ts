import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { LEVELS, UNITS, type Unit, type UnitStatus } from './units';
import { STYLES, FIXED_STYLES, type StyleId, type SlotStyle } from './styles';

export interface InteriorOptions {
  /** interior.glb */
  url: string;
  /** props.glb: scanned furniture with per-vertex baked lighting (optional) */
  propsUrl?: string;
  /** folder holding lm_shell.jpg, lm_furn.jpg, lightmaps.json and tex/ (with trailing slash) */
  base: string;
  /** folder that holds tex/ (shared style textures). Default: base */
  texBase?: string;
  /** units that show the furnished interior in walk mode */
  unitIds: string[];
  /** height (m) the interior was built at. Default 6.6 (floor 1); the interior is moved to the unit's own level */
  baseZ?: number;
  /** where the visitor starts: plan x, y and heading (radians) */
  start?: [number, number, number];
  /** a fixed look from FIXED_STYLES (styles.ts) instead of the switchable styles */
  fixedStyle?: string;
  /** start points on the unit's other levels, by level code (a duplex mezzanine: { M: [x, y, heading] }) */
  levelStarts?: Record<string, [number, number, number]>;
}
export type InteriorState = 'off' | 'loading' | 'on';

export interface EngineOptions {
  modelUrl: string;
  /** Optional: supply GLB bytes yourself (used for both the building and the interior). */
  loadGlb?: (url: string, onProgress: (fraction: number | null) => void) => Promise<ArrayBuffer>;
  interior?: InteriorOptions;
  /** several furnished interiors (each for its own units) */
  interiors?: InteriorOptions[];
  style?: StyleId;
  onInterior?: (state: InteriorState) => void;
  dark?: boolean;
  statusColors: Record<UnitStatus, string>;
  onProgress?: (fraction: number | null) => void;
  onReady?: () => void;
  onError?: (message: string) => void;
  onPick?: (unitId: string | null) => void;
  onHover?: (unitId: string | null) => void;
}

export interface Engine {
  setLevel(code: string): void;
  setMode(walk: boolean, opts?: { unitId?: string | null; level?: string }): void;
  setSelected(unitId: string | null): void;
  setStatuses(s: Record<string, UnitStatus>): void;
  setShowAll(on: boolean): void;
  setStyle(id: StyleId): void;
  key(name: string, down: boolean): void;
  /** Walk mode: move the eye to plan (x, y) with the given heading (radians). */
  walkTo(x: number, y: number, yaw: number, pitch?: number): void;
  dispose(): void;
}

const HOME_POS = new THREE.Vector3(-48, 30, 58);
const HOME_TARGET = new THREE.Vector3(-5, 8, 0);

export function createEngine(container: HTMLElement, o: EngineOptions): Engine {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  const canvas = renderer.domElement;
  canvas.style.cssText = 'display:block;width:100%;height:100%;touch-action:none';
  container.appendChild(canvas);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(o.dark ? 0x1b1c20 : 0xdfe5ea);
  scene.fog = new THREE.Fog(scene.background as THREE.Color, 140, 320);
  const pm = new THREE.PMREMGenerator(renderer);
  const envRT = pm.fromScene(new RoomEnvironment(), 0.04);
  scene.environment = envRT.texture;
  scene.environmentIntensity = 0.55;
  const hemi = new THREE.HemisphereLight(0xffffff, 0x8a8578, 0.8);
  scene.add(hemi);
  const outdoor = { bg: scene.background, fog: scene.fog, env: 0.55, sun: 2.4, hemi: 0.8, exposure: 1.0 };
  const sun = new THREE.DirectionalLight(0xfff3e0, 2.4);
  sun.position.set(-30, 45, 40);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 150 });
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.03;
  scene.add(sun);

  const cam = new THREE.PerspectiveCamera(40, 1, 0.05, 800);
  cam.position.copy(HOME_POS);
  const controls = new OrbitControls(cam, canvas);
  controls.enableDamping = true;
  controls.target.copy(HOME_TARGET);
  controls.maxPolarAngle = Math.PI * 0.49;
  controls.minDistance = 4;
  controls.maxDistance = 180;
  let atHome = true;
  controls.addEventListener('start', () => { atHome = false; });

  const groups: Record<string, THREE.Mesh[]> = {};
  const solid: THREE.Mesh[] = [];
  const unitMesh = new Map<string, THREE.Mesh>();
  const unitById = new Map<string, Unit>(UNITS.map((u) => [u.id, u]));
  let statuses: Record<string, UnitStatus> = {};
  let selected: string | null = null;
  let hovered: string | null = null;
  let showAll = false;
  let cut = 'Roof';
  let walking = false;
  let disposed = false;
  const levelIdx = (code: string) => LEVELS.findIndex((l) => l.code === code);

  function refreshUnits() {
    const ci = levelIdx(cut);
    for (const [id, m] of unitMesh) {
      const u = unitById.get(id)!;
      const mat = m.material as THREE.MeshBasicMaterial;
      mat.color.set(o.statusColors[statuses[id] ?? 'available']);
      const inCut = levelIdx(u.level) <= ci;
      const on = !walking && inCut && (id === selected || id === hovered || showAll);
      m.visible = on;
      mat.opacity = id === selected ? 0.5 : id === hovered ? 0.32 : 0.22;
    }
  }

  const onModel = (g: { scene: THREE.Group }) => {
      if (disposed) return;
      g.scene.traverse((obj) => {
        const m = obj as THREE.Mesh;
        if (!m.isMesh) return;
        const n = m.name || m.parent?.name || '';
        const um = n.match(/^Unit_([ABC])_(G|L\d)/);
        if (um) {
          const id = um[2] === 'G' ? `${um[1]}-D` : `${um[1]}-${um[2].slice(1)}`;
          m.material = new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.3, depthTest: false, depthWrite: false, fog: false });
          m.renderOrder = 10;
          m.visible = false;
          m.userData.unitId = id;
          unitMesh.set(id, m);
          return;
        }
        m.castShadow = true;
        m.receiveShadow = true;
        const key = n.startsWith('Roof') || n.startsWith('Core') ? 'Roof' : (n.match(/^(G|M|L\d)_/) || [])[1] || 'Site';
        (groups[key] ??= []).push(m);
        solid.push(m);
        const mat = m.material as THREE.MeshStandardMaterial;
        if (/glass/i.test(mat.name)) {
          mat.transparent = true;
          mat.opacity = /rail/i.test(mat.name) ? 0.22 : 0.32;
          mat.depthWrite = false;
          mat.roughness = 0.05;
          mat.metalness = 0.1;
          m.castShadow = false;
        }
        if (/Site_Paving/i.test(mat.name)) m.castShadow = false;
      });
      scene.add(g.scene);
      setLevel('Roof');
      o.onReady?.();
  };
  const fail = (e: unknown) => o.onError?.(e instanceof Error ? e.message : 'The model could not be loaded');
  if (o.loadGlb) {
    o.loadGlb(o.modelUrl, (f) => o.onProgress?.(f)).then((buf) => new GLTFLoader().parse(buf, '', onModel, fail)).catch(fail);
  } else {
    new GLTFLoader().load(o.modelUrl, onModel, (e) => o.onProgress?.(e.lengthComputable ? e.loaded / e.total : null), fail);
  }

  function setLevel(code: string) {
    cut = code;
    const idx = levelIdx(code);
    for (const [k, arr] of Object.entries(groups)) {
      const i = levelIdx(k);
      for (const m of arr) m.visible = !m.userData.hiddenByInterior && (k === 'Site' || i <= idx);
    }
    refreshUnits();
  }

  // ---- camera moves (orbit) ----
  let fly: { p0: THREE.Vector3; t0: THREE.Vector3; p1: THREE.Vector3; t1: THREE.Vector3; t: number } | null = null;
  function flyTo(pos: THREE.Vector3, target: THREE.Vector3) {
    atHome = false;
    fly = { p0: cam.position.clone(), t0: controls.target.clone(), p1: pos, t1: target, t: 0 };
  }
  function focusUnit(id: string) {
    const m = unitMesh.get(id);
    if (!m) return;
    const c = new THREE.Box3().setFromObject(m).getCenter(new THREE.Vector3());
    const dir = cam.position.clone().sub(controls.target).normalize();
    const dist = 52 * Math.max(1, 1.1 / cam.aspect);
    // portrait layouts have the apartment sheet over the lower half: frame the unit in the upper half
    if (cam.aspect < 1) c.y -= dist * 0.16;
    flyTo(c.clone().addScaledVector(dir, dist), c);
  }

  // ---- furnished interiors (baked lighting, switchable styles) ----
  type Loaded = { opt: InteriorOptions; idx: number; root: THREE.Group; meshes: THREE.Mesh[]; solid: THREE.Mesh[]; lm: Record<string, { tex: THREE.Texture; intensity: number }> };
  const intOpts: InteriorOptions[] = [...(o.interiors ?? []), ...(o.interior ? [o.interior] : [])];
  const DEFAULT_START: [number, number, number] = [-4.2, -2.4, 2.41]; // plan x, y and heading: entry side, looking at the salon
  const loadedInt = new Map<InteriorOptions, Loaded>();
  const loadingInt = new Map<InteriorOptions, Promise<Loaded>>();
  let interior: Loaded | null = null;     // the interior on screen
  let interiorOn = false;
  let style: StyleId = o.style ?? 'luxury';
  const texCache = new Map<string, THREE.Texture>();
  const matCache = new Map<string, THREE.Material>();
  const texLoader = new THREE.TextureLoader();
  function tex(base: string, file: string, size: number, srgb: boolean) {
    const key = `${base}|${file}|${size}`;
    let t = texCache.get(key);
    if (!t) {
      t = texLoader.load(base + 'tex/' + file + '.jpg');
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.repeat.set(1 / size, 1 / size);
      t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      texCache.set(key, t);
    }
    return t;
  }
  function interiorMaterial(slot: string, group: string, L: Loaded): THREE.Material {
    const fixed = L.opt.fixedStyle ? FIXED_STYLES[L.opt.fixedStyle] : undefined;
    const key = `${fixed ? L.opt.fixedStyle : style}|${slot}|${group}|${L.idx}`;
    let m = matCache.get(key);
    if (m) return m;
    if (slot === 'Light_Emit') m = new THREE.MeshBasicMaterial({ color: 0xfff1dc, toneMapped: false });
    else if (slot === 'Glass' || slot === 'Glass_Rail') m = new THREE.MeshStandardMaterial({ color: 0xdfeef2, roughness: 0.05, metalness: 0.1, transparent: true, opacity: slot === 'Glass' ? 0.14 : 0.22, depthWrite: false, side: THREE.DoubleSide });
    else {
      const d: SlotStyle = (fixed ?? STYLES[style])[slot] ?? { color: '#cccccc', rough: 0.7 };
      const sm = new THREE.MeshStandardMaterial({ color: d.color ?? '#ffffff', roughness: d.rough ?? 0.7, metalness: d.metal ?? 0 });
      const tb = L.opt.texBase ?? L.opt.base;
      if (d.map) sm.map = tex(tb, d.map, d.size ?? 1, true);
      if (d.normal) { sm.normalMap = tex(tb, d.normal, d.size ?? 1, false); sm.normalScale.set(0.6, 0.6); }
      const lmG = L.lm[group];
      if (lmG) { sm.lightMap = lmG.tex; sm.lightMapIntensity = lmG.intensity; }
      m = sm;
    }
    m.name = slot;
    matCache.set(key, m);
    return m;
  }
  function applyStyle() {
    for (const L of loadedInt.values()) for (const m of L.meshes) m.material = interiorMaterial(m.userData.slot, m.userData.group, L);
  }
  /** Scanned furniture/plants: own textures, lighting baked per vertex (COLOR_0 = irradiance / scale). Not style-switched, not collidable. */
  function loadProps(url: string, scale: number, root: THREE.Group) {
    const p: Promise<{ scene: THREE.Group }> = o.loadGlb
      ? o.loadGlb(url, () => {}).then((buf) => new Promise((res, rej) => new GLTFLoader().parse(buf, '', res, rej)))
      : new GLTFLoader().loadAsync(url);
    p.then((g) => {
      if (disposed) return;
      const white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1);
      white.needsUpdate = true;
      const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
      g.scene.traverse((obj) => {
        const m = obj as THREE.Mesh;
        if (!m.isMesh) return;
        const sm = m.material as THREE.MeshStandardMaterial;
        sm.vertexColors = !!m.geometry.getAttribute('color');
        sm.lightMap = white; sm.lightMapIntensity = scale * Math.PI;
        if (sm.map) sm.map.anisotropy = aniso;
        if (sm.transparent) { sm.transparent = false; sm.alphaTest = 0.5; sm.depthWrite = true; sm.side = THREE.DoubleSide; }
        sm.needsUpdate = true;
      });
      root.add(g.scene);
    }).catch(() => { /* the interior still works without the props */ });
  }
  function loadInterior(I: InteriorOptions): Promise<Loaded> {
    const had = loadingInt.get(I);
    if (had) return had;
    const glb: Promise<{ scene: THREE.Group }> = o.loadGlb
      ? o.loadGlb(I.url, () => {}).then((buf) => new Promise((res, rej) => new GLTFLoader().parse(buf, '', res, rej)))
      : new GLTFLoader().loadAsync(I.url);
    const meta = fetch(I.base + 'lightmaps.json').then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
    const pr = Promise.all([glb, meta]).then(async ([g, info]: [{ scene: THREE.Group }, Record<string, { file?: string; scale: number }>]) => {
      const lm: Loaded['lm'] = {};
      for (const [group, v] of Object.entries(info)) {
        if (!v.file) continue;
        const t = await texLoader.loadAsync(I.base + v.file);
        t.flipY = false; t.channel = 1; t.colorSpace = THREE.SRGBColorSpace;
        lm[group] = { tex: t, intensity: v.scale * Math.PI };
      }
      const meshes: THREE.Mesh[] = [];
      g.scene.traverse((obj) => {
        const m = obj as THREE.Mesh;
        if (!m.isMesh) return;
        const owner = (m.parent && m.parent !== g.scene ? m.parent.name : m.name) || m.name;
        m.userData.slot = (m.material as THREE.Material).name.replace(/\.\d+$/, '');
        m.userData.group = owner.startsWith('IntShell') ? 'shell' : owner.startsWith('IntFurn') ? 'furn' : 'none';
        meshes.push(m);
      });
      g.scene.visible = false;
      scene.add(g.scene);
      const L: Loaded = { opt: I, idx: intOpts.indexOf(I), root: g.scene, meshes, lm, solid: meshes.filter((m) => m.userData.slot !== 'Glass' && m.userData.slot !== 'Light_Emit') };
      loadedInt.set(I, L);
      for (const m of meshes) m.material = interiorMaterial(m.userData.slot, m.userData.group, L);
      if (I.propsUrl && info.props) loadProps(I.propsUrl, info.props.scale, g.scene);
      return L;
    });
    loadingInt.set(I, pr);
    pr.catch(() => loadingInt.delete(I));
    return pr;
  }
  const sky = (() => {
    const c = document.createElement('canvas'); c.width = 4; c.height = 256;
    const x = c.getContext('2d')!; const g = x.createLinearGradient(0, 0, 0, 256);
    g.addColorStop(0, '#6fa3d8'); g.addColorStop(0.48, '#cfe0ee'); g.addColorStop(0.52, '#e9e6de'); g.addColorStop(1, '#b9b4a8');
    x.fillStyle = g; x.fillRect(0, 0, 4, 256);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.mapping = THREE.EquirectangularReflectionMapping; return t;
  })();
  function showInterior(on: boolean, unit?: Unit, L?: Loaded) {
    interior = on && L ? L : null;
    interiorOn = !!interior;
    for (const x of loadedInt.values()) x.root.visible = x === interior;
    if (interior && unit) interior.root.position.y = unit.z - (interior.opt.baseZ ?? 6.6);
    for (const m of solid) m.userData.hiddenByInterior = interiorOn;
    scene.background = interiorOn ? sky : outdoor.bg;
    scene.fog = interiorOn ? null : outdoor.fog;
    scene.environmentIntensity = interiorOn ? 0.22 : outdoor.env;
    sun.intensity = interiorOn ? 0 : outdoor.sun;
    hemi.intensity = interiorOn ? 0 : outdoor.hemi;
    renderer.toneMappingExposure = interiorOn ? 0.92 : outdoor.exposure;
    setLevel(cut);
    o.onInterior?.(interiorOn ? 'on' : 'off');
  }

  // ---- walk mode ----
  let yaw = 0, pitch = 0, walkToken = 0;
  const keys: Record<string, boolean> = {};
  const eye = new THREE.Vector3();
  function enterWalk(unitId?: string | null, level?: string) {
    const u = (unitId && unitById.get(unitId)) || null;
    let x = -5, y = -3.5, z = LEVELS[2].z;
    if (u) {
      z = u.z;
      if (u.start) [x, y] = u.start;
    } else if (level && level !== 'Roof') {
      const L = LEVELS[levelIdx(level)];
      // the mezzanine is entered from the duplex salon below it
      z = L.code === 'M' ? LEVELS[0].z : L.z;
      if (L.code === 'G' || L.code === 'M') { x = -4.9; y = -3.65; }
    }
    eye.set(x, z + 1.6, -y); // plan (x, y) -> scene (x, height, -y)
    yaw = 0;
    pitch = -0.02;
  }
  function setMode(walk: boolean, opts: { unitId?: string | null; level?: string } = {}) {
    walking = walk;
    controls.enabled = !walk;
    fly = null;
    if (walk) {
      const keep = cut;
      setLevel('Roof');
      const uid = opts.unitId === undefined ? selected : opts.unitId;
      enterWalk(uid, opts.level ?? keep);
      cam.fov = 62;
      const u = uid ? unitById.get(uid) : undefined;
      const io = u ? intOpts.find((i) => i.unitIds.includes(u.id)) : undefined;
      if (u && io) {
        // a duplex has a start point per level; the level rail moves the visitor between them
        const other = opts.level ? io.levelStarts?.[opts.level] : undefined;
        const st = other ?? io.start ?? DEFAULT_START;
        const lz = other && opts.level ? LEVELS[levelIdx(opts.level)].z : u.z;
        const place = () => { eye.set(st[0], lz + 1.6, -st[1]); yaw = st[2]; pitch = -0.05; };
        const token = ++walkToken;
        const have = loadedInt.get(io);
        if (have) { place(); showInterior(true, u, have); }
        else {
          showInterior(false);
          o.onInterior?.('loading');
          loadInterior(io).then((L) => { if (!disposed && walking && token === walkToken) { place(); showInterior(true, u, L); } })
            .catch(() => { o.onInterior?.('off'); });
        }
      } else { walkToken++; showInterior(false); }
    } else {
      walkToken++;
      showInterior(false);
      cam.fov = 40;
      atHome = true;
      cam.position.copy(HOME_POS);
      fitHome();
      controls.target.copy(HOME_TARGET);
      setLevel('Roof');
    }
    cam.updateProjectionMatrix();
    refreshUnits();
  }

  // ---- pointer: look (walk) / pick + hover (orbit) ----
  const ray = new THREE.Raycaster();
  const ndc = new THREE.Vector2();
  let drag: { x: number; y: number } | null = null;
  let down: { x: number; y: number } | null = null;
  function unitAt(e: PointerEvent): string | null {
    const r = canvas.getBoundingClientRect();
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, cam);
    ray.far = Infinity;
    const ci = levelIdx(cut);
    const cands = [...unitMesh.values()].filter((m) => levelIdx(unitById.get(m.userData.unitId)!.level) <= ci);
    const hit = ray.intersectObjects(cands, false)[0];
    return hit ? (hit.object.userData.unitId as string) : null;
  }
  const onDown = (e: PointerEvent) => {
    down = { x: e.clientX, y: e.clientY };
    if (walking) { drag = { x: e.clientX, y: e.clientY }; canvas.setPointerCapture(e.pointerId); }
  };
  const onMove = (e: PointerEvent) => {
    if (walking) {
      if (!drag) return;
      yaw -= (e.clientX - drag.x) * 0.004;
      pitch = Math.max(-1.2, Math.min(1.2, pitch - (e.clientY - drag.y) * 0.004));
      drag = { x: e.clientX, y: e.clientY };
    } else if (e.pointerType === 'mouse' && !e.buttons) {
      const id = unitAt(e);
      if (id !== hovered) { hovered = id; canvas.style.cursor = id ? 'pointer' : ''; refreshUnits(); o.onHover?.(id); }
    }
  };
  const onUp = (e: PointerEvent) => {
    drag = null;
    if (!walking && down && e.target === canvas && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 5) o.onPick?.(unitAt(e));
    down = null;
  };
  const onLeave = () => { if (hovered) { hovered = null; refreshUnits(); o.onHover?.(null); } };
  const typing = (e: KeyboardEvent) => /^(INPUT|TEXTAREA|SELECT)$/.test((e.target as HTMLElement)?.tagName ?? '');
  const onKeyDown = (e: KeyboardEvent) => {
    if (!walking || typing(e)) return;
    const k = e.key.toLowerCase();
    if (k.startsWith('arrow')) e.preventDefault(); // keep the host page from scrolling while walking
    keys[k] = true;
  };
  const onKeyUp = (e: KeyboardEvent) => { keys[e.key.toLowerCase()] = false; };
  canvas.addEventListener('pointerdown', onDown);
  canvas.addEventListener('pointermove', onMove);
  canvas.addEventListener('pointerleave', onLeave);
  window.addEventListener('pointerup', onUp);
  window.addEventListener('keydown', onKeyDown);
  window.addEventListener('keyup', onKeyUp);

  function blocked(dir: THREE.Vector3) {
    ray.set(eye, dir);
    ray.far = 0.45;
    const set = interiorOn && interior ? interior.solid : solid.filter((m) => m.visible && !/glass/i.test((m.material as THREE.Material).name));
    return ray.intersectObjects(set, false).length > 0;
  }

  const size = () => {
    const w = container.clientWidth, h = container.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    cam.aspect = w / h;
    cam.updateProjectionMatrix();
    if (!walking && atHome) fitHome();
  };
  // pull the home view back on narrow (portrait) containers so the whole building stays in frame
  function fitHome() {
    const k = Math.min(2.1, Math.max(1, 1.25 / cam.aspect));
    cam.position.copy(HOME_TARGET).addScaledVector(HOME_POS.clone().sub(HOME_TARGET), k);
  }
  const ro = new ResizeObserver(size);
  ro.observe(container);
  size();

  const clock = new THREE.Clock();
  renderer.setAnimationLoop(() => {
    const dt = Math.min(clock.getDelta(), 0.05);
    if (walking) {
      if (keys['arrowleft'] || keys['padl']) yaw += dt * 1.6;
      if (keys['arrowright'] || keys['padr']) yaw -= dt * 1.6;
      const f = (keys['w'] || keys['arrowup'] || keys['padf'] ? 1 : 0) - (keys['s'] || keys['arrowdown'] || keys['padb'] ? 1 : 0);
      const s = (keys['d'] ? 1 : 0) - (keys['a'] ? 1 : 0);
      const fw = new THREE.Vector3(-Math.sin(yaw), 0, -Math.cos(yaw));
      const rt = new THREE.Vector3(Math.cos(yaw), 0, -Math.sin(yaw));
      const mv = fw.multiplyScalar(f).add(rt.multiplyScalar(s));
      if (mv.lengthSq() > 0) { mv.normalize(); if (!blocked(mv)) eye.addScaledVector(mv, dt * 1.8); }
      cam.position.copy(eye);
      cam.rotation.set(pitch, yaw, 0, 'YXZ');
    } else {
      if (fly) {
        fly.t = Math.min(1, fly.t + dt / 0.7);
        const k = fly.t * fly.t * (3 - 2 * fly.t);
        cam.position.lerpVectors(fly.p0, fly.p1, k);
        controls.target.lerpVectors(fly.t0, fly.t1, k);
        if (fly.t >= 1) fly = null;
      }
      controls.update();
    }
    renderer.render(scene, cam);
  });

  return {
    setLevel,
    setMode,
    setSelected(id) { selected = id; refreshUnits(); if (id && !walking) focusUnit(id); },
    setStatuses(s) { statuses = s; refreshUnits(); },
    setShowAll(on) { showAll = on; refreshUnits(); },
    setStyle(id) { style = id; applyStyle(); },
    key(name, isDown) { keys[name] = isDown; },
    walkTo(x, y, a, p = -0.05) { eye.x = x; eye.z = -y; yaw = a; pitch = p; },
    dispose() {
      disposed = true;
      renderer.setAnimationLoop(null);
      ro.disconnect();
      window.removeEventListener('pointerup', onUp);
      window.removeEventListener('keydown', onKeyDown);
      window.removeEventListener('keyup', onKeyUp);
      controls.dispose();
      scene.traverse((obj) => {
        const m = obj as THREE.Mesh;
        if (m.isMesh) { m.geometry.dispose(); (Array.isArray(m.material) ? m.material : [m.material]).forEach((x) => x.dispose()); }
      });
      texCache.forEach((t) => t.dispose()); loadedInt.forEach((L) => Object.values(L.lm).forEach((l) => l.tex.dispose())); sky.dispose();
      envRT.dispose();
      pm.dispose();
      renderer.dispose();
      canvas.remove();
    },
  };
}
