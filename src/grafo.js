// Grafo de una cadena productiva: capas de izquierda a derecha calculadas con ELK (algoritmo por capas, que reduce cruces),
// aristas ortogonales y un estilo por tipo de relación. Se carga solo cuando se abre el explorador.
import ELK from 'elkjs/lib/elk.bundled.js';
import { s, fmt } from './util.js';
import { ancho, T } from './graf.js';
import { DOM_COLOR, DESTINOS } from './cadenas.js';
const COLOR_DEST = Object.fromEntries(DESTINOS.map(d => ['D:' + d.k, d.c]));
export const PLANTA = '#5E676F';

const elk = new ELK();
export const ESTILO = {
  recurso: { t: 'Uso de tierra', stroke: '#5E676F', w: 1.25, dash: '5 4', marca: 'flecha' },
  agua: { t: 'Agua', stroke: '#2A86B8', w: 2, dash: '1 4', marca: 'flecha', cap: 'round' },
  insumo: { t: 'Insumo', stroke: '#5E676F', w: 1.25, dash: '5 4', marca: 'flecha' },
  fisico: { t: 'Producto o transformación', stroke: '#1A1F24', w: 1.75, marca: 'flecha' },
  destino: { t: 'Destino', stroke: '#1A1F24', w: 1.75, marca: 'flecha' },
  dependencia: { t: 'Depende de una obra', stroke: '#9AA19A', w: 1, marca: 'cuadro' } };

function medir(n) {
  const w1 = ancho(n.n, 13, 600), w2 = n.sub ? ancho(n.sub, 13, 400) : 0;
  const extra = n.cond ? ancho('condicionada', 13) + 10 : 0;
  return { w: Math.ceil(Math.max(w1, w2 + extra, 64) + (n.tipo === 'producto' ? 30 : 26)), h: n.tipo === 'producto' ? 46 : n.sub ? 42 : 30 };
}

export async function dibujarGrafo(cont, { nodos, rels }, { alElegir, compacto = false } = {}) {
  const tam = new Map(nodos.map(n => [n.id, medir(n)]));
  const primero = n => ['recurso', 'insumo'].includes(n.tipo);
  const etq = e => e.pct === undefined || e.tipo === 'dependencia' ? null : e.pct >= .995 ? '100 %' : e.pct < .01 ? 'menos de 1 %' : fmt(e.pct * 100, 0) + ' %';
  const g = { id: 'raiz', layoutOptions: {
    'elk.algorithm': 'layered', 'elk.direction': 'RIGHT', 'elk.edgeRouting': 'ORTHOGONAL',
    'elk.layered.spacing.nodeNodeBetweenLayers': compacto ? '36' : '48', 'elk.spacing.nodeNode': '12', 'elk.spacing.edgeEdge': '7', 'elk.layered.spacing.edgeNodeBetweenLayers': '18',
    'elk.layered.crossingMinimization.strategy': 'LAYER_SWEEP', 'elk.layered.nodePlacement.strategy': 'NETWORK_SIMPLEX', 'elk.layered.considerModelOrder.strategy': 'NODES_AND_EDGES',
    'elk.layered.thoroughness': '40', 'elk.spacing.edgeLabel': '3', 'elk.spacing.labelLabel': '4', 'elk.spacing.portPort': '16', 'elk.padding': '[top=8,left=2,bottom=8,right=2]' },
    children: nodos.map(n => ({ id: n.id, width: tam.get(n.id).w, height: tam.get(n.id).h,
      layoutOptions: primero(n) ? { 'elk.layered.layering.layerConstraint': 'FIRST' } : n.tipo === 'destino' ? { 'elk.layered.layering.layerConstraint': 'LAST' } : {} })),
    edges: rels.map(e => { const t = etq(e); return { id: e.id, sources: [e.de], targets: [e.a], labels: [] }; }) };
  const r = await elk.layout(g);
  const W = Math.ceil(r.width), H = Math.ceil(r.height);
  const svg = s('svg', { class: 'grafo', width: W, height: H + 4, viewBox: `0 0 ${W} ${H + 4}`, role: 'group', 'aria-label': 'Relaciones de la cadena' });
  const defs = s('defs', {});
  Object.entries(ESTILO).forEach(([k, e]) => defs.append(e.marca === 'cuadro'
    ? s('marker', { id: 'm-' + k, viewBox: '0 0 6 6', refX: 5, refY: 3, markerWidth: 6, markerHeight: 6, orient: 'auto' }, s('rect', { x: 0, y: 0, width: 6, height: 6, fill: e.stroke }))
    : s('marker', { id: 'm-' + k, viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' }, s('path', { d: 'M0,1 L9,5 L0,9 z', fill: e.stroke }))));
  DESTINOS.forEach(d => defs.append(s('marker', { id: 'm-D' + d.k, viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' }, s('path', { d: 'M0,1 L9,5 L0,9 z', fill: d.c }))));
  svg.append(defs);
  const pos = new Map(r.children.map(c => [c.id, c]));
  const gA = s('g', {}), gN = s('g', {}), gL = s('g', {});
  const aristas = new Map();
  r.edges.forEach(re => { const e = rels.find(x => x.id === re.id), st = ESTILO[e.tipo], sec = re.sections && re.sections[0]; if (!sec) return;
    const pts = [sec.startPoint, ...(sec.bendPoints || []), sec.endPoint];
    const col = e.tipo === 'destino' ? (COLOR_DEST[e.a] || st.stroke) : st.stroke;
    const p = s('path', { class: 'arista', d: redondear(pts, 6), fill: 'none', stroke: col, 'stroke-width': st.w, 'stroke-dasharray': st.dash || null, 'stroke-linecap': st.cap || 'butt', 'marker-end': `url(#m-${e.tipo === 'destino' ? e.a.replace(':', '') : e.tipo})` });
    p.dataset.id = e.id; gA.append(p); aristas.set(e.id, p);
    const lb = re.labels && re.labels[0];
    if (lb) { const t = s('text', { class: 'arista', x: lb.x + 2, y: lb.y + 12, 'font-size': 13, fill: T.tinta2 }, lb.text);
      t.dataset.id = e.id; gL.append(t); } });
  nodos.forEach(n => { const c = pos.get(n.id); if (!c) return; const { w, h } = tam.get(n.id);
    const gn = s('g', { class: 'nodo ' + n.tipo, transform: `translate(${c.x},${c.y})`, tabindex: 0, role: 'button', 'aria-label': n.det || n.n });
    gn.dataset.id = n.id;
    const rx = n.tipo === 'producto' ? h / 2 : 2;
    let fill = T.blanco, stroke = T.linea, sw = 1, dash = null, txt = T.tinta;
    if (n.tipo === 'recurso') { fill = T.piedra; stroke = 'none'; }
    if (n.tipo === 'insumo') { fill = 'none'; stroke = T.tinta3; dash = '4 3'; }
    if (n.tipo === 'infra') { fill = 'none'; stroke = '#9AA19A'; txt = T.tinta2; }
    if (n.tipo === 'transf') { stroke = T.tinta; sw = 1.5; }
    if (n.tipo === 'producto') { fill = T.piedra; stroke = 'none'; }
    if (n.tipo === 'destino') { stroke = T.tinta; sw = 2; }
    if (n.cond) { stroke = T.cond; dash = '5 3'; sw = 1.5; }
    gn.append(s('rect', { x: .5, y: .5, width: w - 1, height: h - 1, rx, fill, stroke, 'stroke-width': sw, 'stroke-dasharray': dash }));
    const barra = n.tipo === 'actividad' ? DOM_COLOR[n.dom] : n.tipo === 'recurso' ? n.color : n.tipo === 'destino' ? n.color : null;
    if (barra) gn.append(s('rect', { x: 0, y: 0, width: 4, height: h, fill: barra }));
    const x0 = n.tipo === 'producto' ? 15 : 13;
    gn.append(s('text', { x: x0, y: n.sub ? 18 : 19, 'font-size': 13, 'font-weight': 600, fill: txt }, n.n));
    if (n.sub) { const t = s('text', { x: x0, y: 34, 'font-size': 13, fill: T.tinta2 }, n.sub); gn.append(t);
      if (n.cond) gn.append(s('text', { x: x0 + ancho(n.sub, 13) + 10, y: 34, 'font-size': 13, fill: T.cond }, 'condicionada')); }
    if (n.tipo === 'producto') { const sal = rels.filter(e => e.de === n.id && e.pct !== undefined), x1 = 14, x2 = w - 14; let xx = x1;
      sal.forEach(e => { const ww = (x2 - x1) * e.pct; if (ww < .6) return; gn.append(s('rect', { x: xx, y: h - 7, width: Math.max(1, ww - (ww > 3 ? 1 : 0)), height: 3, fill: e.tipo === 'destino' ? (COLOR_DEST[e.a] || T.tinta) : PLANTA })); xx += ww; }); }
    gn.append(s('title', {}, n.det || n.n));
    gN.append(gn); });
  svg.append(gA, gL, gN);
  // foco: lo que entra y lo que sale del nodo, hasta el final de la cadena
  const vecinos = id => { const vivos = new Set([id]), vivas = new Set();
    const ir = (x, dir) => rels.forEach(e => { const [d, a] = dir ? [e.de, e.a] : [e.a, e.de]; if (d === x && !vivas.has(e.id)) { vivas.add(e.id); vivos.add(a); if (e.tipo !== 'dependencia') ir(a, dir); } });
    ir(id, true); ir(id, false); return { vivos, vivas }; };
  const marcar = id => { svg.classList.add('foco'); const { vivos, vivas } = vecinos(id);
    svg.querySelectorAll('.nodo').forEach(x => x.classList.toggle('vivo', vivos.has(x.dataset.id)));
    svg.querySelectorAll('.arista').forEach(x => x.classList.toggle('viva', vivas.has(x.dataset.id))); };
  let fijo = null;
  const soltar = () => { if (fijo) { marcar(fijo); return; } svg.classList.remove('foco'); svg.querySelectorAll('.vivo,.viva').forEach(x => x.classList.remove('vivo', 'viva')); };
  svg.querySelectorAll('.nodo').forEach(gn => { const id = gn.dataset.id;
    gn.addEventListener('mouseenter', () => marcar(id)); gn.addEventListener('mouseleave', soltar);
    gn.addEventListener('focus', () => marcar(id)); gn.addEventListener('blur', soltar);
    const elegir = () => { fijo = fijo === id ? null : id; svg.querySelectorAll('.nodo').forEach(x => x.classList.toggle('fijo', x.dataset.id === fijo)); if (fijo) marcar(fijo); else soltar(); if (alElegir) alElegir(fijo ? nodos.find(n => n.id === fijo) : null); };
    gn.addEventListener('click', elegir); gn.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); elegir(); } }); });
  cont.replaceChildren(svg);
  const disp = cont.clientWidth;
  if (disp && W > disp) { const k = disp / W; if (k >= .86) { svg.setAttribute('width', disp); svg.setAttribute('height', Math.round((H + 4) * k)); } }
  return { svg, ancho: W, alto: H };
}

function redondear(pts, r) {
  if (pts.length < 3) return 'M' + pts.map(p => `${p.x},${p.y}`).join('L');
  let d = `M${pts[0].x},${pts[0].y}`;
  for (let i = 1; i < pts.length - 1; i++) { const a = pts[i - 1], b = pts[i], c = pts[i + 1];
    const l1 = Math.hypot(b.x - a.x, b.y - a.y), l2 = Math.hypot(c.x - b.x, c.y - b.y), rr = Math.min(r, l1 / 2, l2 / 2);
    const p1 = { x: b.x - (b.x - a.x) / l1 * rr, y: b.y - (b.y - a.y) / l1 * rr }, p2 = { x: b.x + (c.x - b.x) / l2 * rr, y: b.y + (c.y - b.y) / l2 * rr };
    d += `L${p1.x},${p1.y}Q${b.x},${b.y} ${p2.x},${p2.y}`; }
  const z = pts[pts.length - 1]; return d + `L${z.x},${z.y}`;
}

// muestra de cada tipo de relación, para la clave del grafo
export function claveRelacion(tipo) {
  const e = ESTILO[tipo];
  if (tipo === 'destino') return s('svg', { width: 34, height: 10, 'aria-hidden': 'true' }, ...['#0B8DA0', '#1A1F24', '#C2872A', '#B8BEB6'].map((c, i) => s('line', { x1: 1 + i * 7, x2: 8 + i * 7, y1: 5, y2: 5, stroke: c, 'stroke-width': 2 })), s('path', { d: 'M27,1 L34,5 L27,9 z', fill: '#1A1F24' }));
  return s('svg', { width: 34, height: 10, 'aria-hidden': 'true' }, s('line', { x1: 1, x2: 28, y1: 5, y2: 5, stroke: e.stroke, 'stroke-width': e.w, 'stroke-dasharray': e.dash || null, 'stroke-linecap': e.cap || 'butt' }),
    e.marca === 'cuadro' ? s('rect', { x: 28, y: 2, width: 6, height: 6, fill: e.stroke }) : s('path', { d: 'M27,1 L34,5 L27,9 z', fill: e.stroke }));
}
