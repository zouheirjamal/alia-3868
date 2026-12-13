'use client';

import { useEffect, useMemo, useRef, useState, type CSSProperties } from 'react';
import type { Engine, InteriorOptions, InteriorState } from './engine';
import { STYLE_LABELS, type StyleId } from './styles';
import { LEVELS, UNITS, type Unit, type UnitStatus } from './units';
import s from './AliaViewer.module.css';

export interface AliaViewerProps {
  /** URL of the building model. Default: /models/alia3868.glb (served from /public). */
  modelUrl?: string;
  /** Advanced: return GLB bytes yourself for a given url (building and interior). Must be a stable function reference. */
  loadGlb?: (url: string, onProgress: (fraction: number | null) => void) => Promise<ArrayBuffer>;
  /** Folder with the furnished interior (interior.glb, lightmaps, tex/). Default: /models/interior/. Pass null to disable. */
  interiorBase?: string | null;
  /** Units that open the furnished interior in walk mode. Default: Block B simplexes. */
  interiorUnitIds?: string[];
  /** Folder with the furnished Block A duplex. Default: "duplex-a/" next to interiorBase. Pass null to disable. */
  duplexBase?: string | null;
  /** Advanced: the full list of furnished interiors; replaces interiorBase, interiorUnitIds and duplexBase. */
  interiors?: InteriorOptions[];
  /** Interior style shown first. */
  defaultStyle?: StyleId;
  /** Availability per unit id ("A-1" … "C-4", "A-D", "B-D", "C-D"). Units not listed are "available". */
  statuses?: Record<string, UnitStatus>;
  /** Controlled selection (optional). */
  selectedUnitId?: string | null;
  onUnitSelect?: (unit: Unit | null) => void;
  /** Called from the unit card's enquiry button. The button is hidden when this is not set. */
  onEnquire?: (unit: Unit) => void;
  title?: string;
  subtitle?: string;
  /** Short caveats shown in a collapsible "Model notes" box, e.g. assumed heights. */
  notes?: string[];
  theme?: 'light' | 'dark';
  className?: string;
  style?: CSSProperties;
}

const STATUS_LABEL: Record<UnitStatus, string> = { available: 'Available', reserved: 'Reserved', sold: 'Sold' };
const BLOCKS = ['A', 'B', 'C'] as const;
const DEFAULT_INTERIOR_UNITS = ['B-1', 'B-2', 'B-3', 'B-4'];
const ROWS = ['L4', 'L3', 'L2', 'L1', 'G'];

export default function AliaViewer({
  modelUrl = '/models/alia3868.glb',
  loadGlb,
  interiorBase = '/models/interior/',
  interiorUnitIds = DEFAULT_INTERIOR_UNITS,
  duplexBase,
  interiors,
  defaultStyle = 'luxury',
  statuses,
  selectedUnitId,
  onUnitSelect,
  onEnquire,
  title = 'Alïa 3868',
  subtitle = 'Tripoli · Lebanon',
  notes,
  theme = 'light',
  className,
  style,
}: AliaViewerProps) {
  const root = useRef<HTMLDivElement>(null);
  const view = useRef<HTMLDivElement>(null);
  const engine = useRef<Engine | null>(null);
  const [state, setState] = useState<'loading' | 'ready' | 'error'>('loading');
  const [progress, setProgress] = useState<number | null>(null);
  const [error, setError] = useState('');
  const [walk, setWalk] = useState(false);
  const [level, setLevel] = useState('Roof');
  const [inner, setInner] = useState<string | null>(null);
  const [showAll, setShowAll] = useState(false);
  const [panelOpen, setPanelOpen] = useState(true);
  const [interior, setInterior] = useState<InteriorState>('off');
  const interiorList = useMemo<InteriorOptions[]>(() => {
    if (interiors) return interiors;
    if (!interiorBase) return [];
    const list: InteriorOptions[] = [{ url: interiorBase + 'interior.glb', propsUrl: interiorBase + 'props.glb', base: interiorBase, unitIds: interiorUnitIds }];
    const db = duplexBase === undefined ? interiorBase.replace(/[^/]+\/$/, '') + 'duplex-a/' : duplexBase;
    // Block A duplex: built at ground level; starts inside the entrance door, the level rail moves to the gallery upstairs
    if (db) list.push({ url: db + 'interior.glb', propsUrl: db + 'props.glb', base: db, texBase: interiorBase, unitIds: ['A-D'], baseZ: 0, fixedStyle: 'adibuild', start: [-17.2, -1.9, 2.3], levelStarts: { M: [-18.15, 2.6, 2.94] } });
    return list;
  }, [interiors, interiorBase, interiorUnitIds, duplexBase]);
  const [styleId, setStyleId] = useState<StyleId>(defaultStyle);
  const [walkUnit, setWalkUnit] = useState<string | null>(null);
  const sel = selectedUnitId !== undefined ? selectedUnitId : inner;
  const unit = useMemo(() => UNITS.find((u) => u.id === sel) ?? null, [sel]);
  const statusOf = (id: string): UnitStatus => statuses?.[id] ?? 'available';

  const select = (id: string | null) => {
    setInner(id);
    onUnitSelect?.(UNITS.find((u) => u.id === id) ?? null);
  };
  const selectRef = useRef(select);
  selectRef.current = select;

  useEffect(() => {
    let dead = false;
    let eng: Engine | null = null;
    const css = getComputedStyle(root.current!);
    const col = (n: string) => css.getPropertyValue(n).trim();
    import('./engine').then(({ createEngine }) => {
      if (dead || !view.current) return;
      eng = engine.current = createEngine(view.current, {
        modelUrl,
        loadGlb,
        interiors: interiorList,
        style: defaultStyle,
        onInterior: setInterior,
        dark: theme === 'dark',
        statusColors: { available: col('--alia-available'), reserved: col('--alia-reserved'), sold: col('--alia-sold') },
        onProgress: setProgress,
        onReady: () => setState('ready'),
        onError: (m) => { setError(m); setState('error'); },
        onPick: (id) => selectRef.current(id),
      });
      if (window.location.hash === '#alia-debug') (window as unknown as { __alia?: unknown }).__alia = eng; // test hook
    });
    return () => { dead = true; eng?.dispose(); engine.current = null; };
  }, [modelUrl, loadGlb, theme, interiorList, defaultStyle]);

  // on phones the apartment list starts collapsed so the model is visible first
  useEffect(() => { if (root.current && root.current.clientWidth < 700) setPanelOpen(false); }, []);
  useEffect(() => { if (state === 'ready') engine.current?.setStatuses(statuses ?? {}); }, [statuses, state]);
  useEffect(() => { if (state === 'ready') engine.current?.setSelected(sel ?? null); }, [sel, state]);
  useEffect(() => { if (state === 'ready') engine.current?.setShowAll(showAll); }, [showAll, state]);

  const pickLevel = (code: string) => {
    if (walk) {
      if (code === 'Roof') return;
      // stay in the same block when changing floor on foot
      const cur = UNITS.find((u) => u.id === walkUnit);
      const next = cur ? UNITS.find((u) => u.block === cur.block && u.levels.includes(code)) : undefined;
      engine.current?.setMode(true, { unitId: next?.id ?? null, level: code });
      setWalkUnit(next?.id ?? null);
      if (next) select(next.id);
      setLevel(code);
    } else {
      engine.current?.setLevel(code);
      setLevel(code);
    }
  };
  const toMode = (w: boolean, unitId?: string) => {
    const u = UNITS.find((x) => x.id === (unitId ?? sel));
    engine.current?.setMode(w, { unitId: u?.id ?? null, level });
    setWalk(w);
    setWalkUnit(w ? u?.id ?? null : null);
    setLevel(w ? (u ? u.level : level === 'Roof' || level === 'M' ? 'L1' : level) : 'Roof');
  };
  const pickStyle = (id: StyleId) => { setStyleId(id); engine.current?.setStyle(id); };
  const furnished = (id: string) => interiorList.some((i) => i.unitIds.includes(id));
  const fixedLook = !!interiorList.find((i) => walkUnit && i.unitIds.includes(walkUnit))?.fixedStyle;
  const pad = (k: string) => ({
    onPointerDown: () => engine.current?.key('pad' + k, true),
    onPointerUp: () => engine.current?.key('pad' + k, false),
    onPointerLeave: () => engine.current?.key('pad' + k, false),
  });

  return (
    <div ref={root} className={[s.root, className].filter(Boolean).join(' ')} data-theme={theme} style={style}>
      <div ref={view} className={s.view} />
      {state !== 'ready' && (
        <div className={s.load} role="status">
          {state === 'error' ? `The model could not load: ${error}` : `Loading model… ${progress != null ? Math.round(progress * 100) + '%' : ''}`}
        </div>
      )}

      <div className={s.top}>
        <div className={s.title}>
          <h2>{title}</h2>
          {subtitle && <p>{subtitle}</p>}
        </div>
        <div className={s.modes} role="group" aria-label="View mode">
          <button type="button" aria-pressed={!walk} onClick={() => toMode(false)}>Orbit</button>
          <button type="button" aria-pressed={walk} onClick={() => toMode(true)}>Walk</button>
        </div>
      </div>

      <nav className={s.rail} aria-label={walk ? 'Go to a floor' : 'Cut the building at a level'}>
        {LEVELS.filter((l) => !(walk && l.code === 'Roof')).map((l) => (
          <button type="button" key={l.code} aria-pressed={level === l.code} onClick={() => pickLevel(l.code)}>
            {l.label}
            <small>{l.z ? '+' + l.z.toFixed(1) : '±0'}</small>
          </button>
        ))}
      </nav>

      <aside className={s.panel} data-open={panelOpen}>
        <button type="button" className={s.panelHead} aria-expanded={panelOpen} onClick={() => setPanelOpen(!panelOpen)}>
          <span>Apartments</span>
          <span aria-hidden>{panelOpen ? '–' : '+'}</span>
        </button>
        {panelOpen && (
          <div className={s.panelBody}>
            <div className={s.grid} role="group" aria-label="Choose an apartment">
              <span />
              {BLOCKS.map((b) => <span key={b} className={s.colHead}>Block {b}</span>)}
              {ROWS.map((row) => (
                <div key={row} className={s.row}>
                  <span className={s.rowHead}>{row === 'G' ? 'Duplex' : `Floor ${row.slice(1)}`}</span>
                  {BLOCKS.map((b) => {
                    const u = UNITS.find((x) => x.block === b && x.level === row)!;
                    const st = statusOf(u.id);
                    return (
                      <button type="button" key={u.id} className={s.cell} data-status={st} aria-pressed={sel === u.id}
                        aria-label={`${u.name}, ${u.area} square metres, ${STATUS_LABEL[st]}`}
                        onClick={() => select(sel === u.id ? null : u.id)}>
                        {u.area}<small>m²</small>
                      </button>
                    );
                  })}
                </div>
              ))}
            </div>
            <div className={s.legend}>
              {(Object.keys(STATUS_LABEL) as UnitStatus[]).map((k) => (
                <span key={k}><i data-status={k} />{STATUS_LABEL[k]}</span>
              ))}
              <label><input type="checkbox" checked={showAll} onChange={(e) => setShowAll(e.target.checked)} /> Show on model</label>
            </div>

            {unit && (
              <div className={s.card}>
                <div className={s.cardHead}>
                  <h3>{unit.name}</h3>
                  <span className={s.badge} data-status={statusOf(unit.id)}>{STATUS_LABEL[statusOf(unit.id)]}</span>
                </div>
                <dl>
                  <div><dt>Apartment</dt><dd>{unit.area} m²</dd></div>
                  {unit.bedrooms && <div><dt>Bedrooms</dt><dd>{unit.bedrooms}</dd></div>}
                  {unit.garden && <div><dt>Front garden</dt><dd>{unit.garden} m²</dd></div>}
                  {unit.backyard && <div><dt>Backyard</dt><dd>{unit.backyard} m²</dd></div>}
                  {unit.storage && <div><dt>Storage room</dt><dd>{unit.storage} m²</dd></div>}
                  <div><dt>Parking</dt><dd>2 underground spaces</dd></div>
                </dl>
                <div className={s.actions}>
                  <button type="button" onClick={() => toMode(true, unit.id)}>{furnished(unit.id) ? 'Walk inside · furnished' : 'Walk inside'}</button>
                  {unit.id === 'B-2' && <a className={s.primary} href="/tour/b2/">360° room tour</a>}
                  {!walk && <button type="button" onClick={() => pickLevel(level === unit.level ? 'Roof' : unit.level)}>{level === unit.level ? 'Show whole building' : 'Open this floor'}</button>}
                  {onEnquire && statusOf(unit.id) !== 'sold' && <button type="button" className={s.primary} onClick={() => onEnquire(unit)}>Enquire</button>}
                </div>
              </div>
            )}
          </div>
        )}
      </aside>

      {notes && notes.length > 0 && (
        <details className={s.notes}>
          <summary>Model notes</summary>
          <ul>{notes.map((n) => <li key={n}>{n}</li>)}</ul>
        </details>
      )}

      {walk && interior !== 'off' && (
        <div className={s.styles} role="group" aria-label="Interior style">
          {interior === 'loading' ? <span>Loading the furnished interior…</span>
            : fixedLook ? <span>Developer&apos;s design</span>
            : (Object.keys(STYLE_LABELS) as StyleId[]).map((k) => (
              <button type="button" key={k} aria-pressed={styleId === k} onClick={() => pickStyle(k)}>{STYLE_LABELS[k]}</button>
            ))}
        </div>
      )}
      {walk && (
        <div className={s.pad} aria-label="Walk controls">
          <span /><button type="button" aria-label="Forward" {...pad('f')}>▲</button><span />
          <button type="button" aria-label="Turn left" {...pad('l')}>◀</button>
          <button type="button" aria-label="Back" {...pad('b')}>▼</button>
          <button type="button" aria-label="Turn right" {...pad('r')}>▶</button>
        </div>
      )}
      <div className={s.hint}>
        {walk ? 'Drag to look · W A S D or the arrows to move' : 'Drag to orbit · scroll or pinch to zoom · click an apartment'}
      </div>
    </div>
  );
}
