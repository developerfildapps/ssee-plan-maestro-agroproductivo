// Motor de gráficos del plan: SVG propio con escalas de d3.
// Anatomía fija de cada figura: título que dice el hallazgo, bajada con qué se mide, en qué unidad y en qué período,
// marcas finas, etiquetas directas, anotaciones de hitos, fuente y la tabla de datos ("Ver los datos").
import { scaleLinear, scaleBand } from 'd3-scale';
import { line, area, curveLinear, curveStepAfter } from 'd3-shape';
import { h, s, fmt, usd, miles, ANIOS } from './util.js';

export { scaleLinear, scaleBand, line, area, curveLinear, curveStepAfter };
export const T = { tinta: '#1A1F24', tinta2: '#4A535B', tinta3: '#5E676F', linea: '#D5D9D3', piedra: '#EEF0EC', piedra2: '#E3E6E1', papel: '#FBFBF9', blanco: '#FFFFFF',
  A: '#2B5BB5', B: '#B85C1E', C: '#1F8A70', entra: '#0B8DA0', sale: '#C2872A', pos: '#0B8DA0', neg: '#A3324F', medio: '#ECEEEA', cond: '#7A5200', agua: '#2A86B8', vegetal: '#5E8A3C', animal: '#A0507E', petroleo: '#0B3440' };

const vivos = new Set();
export function liberar() { vivos.forEach(o => { try { o.disconnect(); } catch (e) { } }); vivos.clear(); }

// medición de texto con la letra real
let ctxMed = null;
export function ancho(texto, tam = 13, peso = 400) {
  if (!ctxMed) ctxMed = document.createElement('canvas').getContext('2d');
  ctxMed.font = `${peso} ${tam}px "IBM Plex Sans Variable", "IBM Plex Sans", sans-serif`;
  return ctxMed.measureText(String(texto)).width;
}
// separa etiquetas que se pisan en un eje vertical (y es el centro de cada etiqueta)
export function separar(items, alto = 16, min = -Infinity, max = Infinity) {
  const o = items.slice().sort((a, b) => a.y - b.y);
  for (let k = 1; k < o.length; k++) if (o[k].y - o[k - 1].y < alto) o[k].y = o[k - 1].y + alto;
  const exceso = o.length ? o[o.length - 1].y - max : 0;
  if (exceso > 0) { o[o.length - 1].y -= exceso; for (let k = o.length - 2; k >= 0; k--) if (o[k + 1].y - o[k].y < alto) o[k].y = o[k + 1].y - alto; }
  if (o.length && o[0].y < min) { const d = min - o[0].y; o.forEach(x => (x.y += d)); }
  return items;
}

// ---------------- figura
// op: { titulo, bajada, leyenda: [{t, color, tipo}], fuente, nota, datos: {cols, filas}, alto (número o función del ancho), alt, id, clase }
export function figura(op, pintar) {
  const g = h('div', { class: 'fig-g' });
  const tipEl = h('div', { class: 'tip', 'aria-hidden': 'true' });
  g.append(tipEl);
  const tip = {
    mostrar(html, x, y) {
      tipEl.innerHTML = html; tipEl.classList.add('on');
      const w = tipEl.offsetWidth, hh = tipEl.offsetHeight, W = g.clientWidth;
      let left = x + 14; if (left + w > W) left = x - w - 14; if (left < 0) left = Math.max(0, Math.min(W - w, x - w / 2));
      let top = y - hh - 12; if (top < -40) top = y + 16;
      tipEl.style.left = left + 'px'; tipEl.style.top = top + 'px';
    },
    ocultar() { tipEl.classList.remove('on'); } };
  const tablaD = h('div', { class: 'fig-d', hidden: true });
  const btn = op.datos ? h('button', { type: 'button', 'aria-expanded': 'false', onclick: () => {
    const ab = tablaD.hidden; tablaD.hidden = !ab; btn.setAttribute('aria-expanded', String(ab)); btn.textContent = ab ? 'Ocultar los datos' : 'Ver los datos';
    if (ab && !tablaD.firstChild) tablaD.append(tablaDatos(op.datos));
  } }, 'Ver los datos') : null;
  const ley = op.leyenda && op.leyenda.length ? h('div', { class: 'fig-l' }, op.leyenda.map(l => h('span', {}, h('i', { class: l.tipo || '', style: `background:${l.color};color:${l.color}` }), l.t))) : null;
  const fig = h('figure', { class: 'fig ' + (op.clase || ''), id: op.id || null },
    h('figcaption', {}, h('p', { class: 'fig-t' }, op.titulo), op.bajada ? h('p', { class: 'fig-b' }, op.bajada) : null),
    ley, g, op.nota ? h('p', { class: 'chico', style: 'margin:8px 0 0;max-width:52em' }, op.nota) : null,
    h('div', { class: 'fig-p' }, h('span', {}, op.fuente || 'Fuente: modelo del proyecto, caso central, dólares constantes.'), btn), tablaD);
  let ultimo = 0;
  const run = () => {
    const w = Math.round(g.clientWidth); if (!w || Math.abs(w - ultimo) < 2) return; ultimo = w;
    g.querySelectorAll(':scope > svg').forEach(x => x.remove()); tip.ocultar();
    const H = typeof op.alto === 'function' ? op.alto(w) : (op.alto || 320);
    const svg = s('svg', { width: w, height: H, viewBox: `0 0 ${w} ${H}`, role: 'img', 'aria-label': `${op.titulo}. ${op.alt || op.bajada || ''}` });
    g.prepend(svg);
    pintar({ svg, w, h: H, tip, g });
  };
  const ro = new ResizeObserver(() => run()); ro.observe(g); vivos.add(ro);
  return fig;
}
export function tablaDatos({ cols, filas }) {
  return h('div', { class: 'tabla-env', tabindex: 0, role: 'region', 'aria-label': 'Datos del gráfico' }, h('table', { class: 'tabla' }, h('thead', {}, h('tr', {}, cols.map((c, k) => h('th', { class: k ? 'n' : null, scope: 'col' }, c)))),
    h('tbody', {}, filas.map(f => h('tr', {}, f.map((c, k) => h(k ? 'td' : 'th', { class: k ? 'n' : null, scope: k ? null : 'row' }, typeof c === 'number' ? fmt(c, Math.abs(c) < 1 && c !== 0 ? 3 : 0) : c)))))));
}

// ---------------- piezas
export const ticksAnios = (a0 = 2027, a1 = 2051, w = 800) => w < 520 ? [a0, 2036, 2042, a1] : [a0, 2032, 2036, 2042, 2047, a1];
export function ejeY(svg, y, x0, x1, { ticks = 5, fmtF = miles, valores = null, cero = true } = {}) {
  const g = s('g', { class: 'g-grid' }), et = s('g', { class: 'g-eje' });
  const vs = valores || y.ticks(ticks);
  vs.forEach(v => { const yy = Math.round(y(v)) + .5;
    if (!(cero && v === 0)) g.append(s('line', { x1: x0, x2: x1, y1: yy, y2: yy }));
    et.append(s('text', { x: x0, y: yy - 5 }, fmtF(v))); });
  svg.append(g, et);
  if (cero) { const [d0, d1] = y.domain(); if (d0 <= 0 && d1 >= 0) svg.append(s('line', { class: 'g-cero', x1: x0, x2: x1, y1: Math.round(y(0)) + .5, y2: Math.round(y(0)) + .5 })); }
}
export function ejeXAnios(svg, x, y0, anios, { band = false, w = 800 } = {}) {
  const et = s('g', { class: 'g-eje' });
  ticksAnios(anios[0], anios[anios.length - 1], w).forEach((a, i, arr) => { const xx = band ? x(a) + x.bandwidth() / 2 : x(a);
    et.append(s('line', { x1: xx, x2: xx, y1: y0, y2: y0 + 5, stroke: T.tinta, 'stroke-width': 1 }));
    et.append(s('text', { x: band && i === 0 ? x(a) : band && i === arr.length - 1 ? x(a) + x.bandwidth() : xx, y: y0 + 19, 'text-anchor': i === 0 ? 'start' : i === arr.length - 1 ? 'end' : 'middle' }, String(a))); });
  svg.append(et);
}
// banda de régimen y marca de la decisión de 2036
export function bandaRegimen(svg, x, y0, y1, { band = false, texto = 'Régimen, 2042 a 2051' } = {}) {
  const xa = band ? x(2042) : x(2042), xb = band ? x(2051) + x.bandwidth() : x(2051);
  svg.append(s('rect', { x: xa, y: y0, width: Math.max(0, xb - xa), height: y1 - y0, fill: T.piedra, opacity: .8 }));
  svg.append(s('text', { class: 'g-et', x: xa + 6, y: y0 + 14 }, texto));
}
export function marcaAnio(svg, xx, y0, y1, texto, { ancla = 'start', dy = 14 } = {}) {
  svg.append(s('line', { x1: xx, x2: xx, y1: y0, y2: y1, stroke: T.tinta, 'stroke-width': 1, 'stroke-dasharray': '2 3' }));
  if (texto) svg.append(s('text', { class: 'g-anot', x: ancla === 'end' ? xx - 6 : xx + 6, y: y0 + dy, 'text-anchor': ancla }, texto));
}
export function linRef(svg, x0, x1, yy, texto, { ancla = 'end' } = {}) {
  svg.append(s('line', { class: 'g-ref', x1: x0, x2: x1, y1: yy, y2: yy }));
  if (texto) svg.append(s('text', { class: 'g-et', x: ancla === 'end' ? x1 : x0, y: yy - 6, 'text-anchor': ancla }, texto));
}

// ---------------- serie de tiempo con etiquetas directas y cursor
// op: { series: [{nombre, valores, color, ancho, guion, area, paso, etiqueta}], anios, fmtV (tooltip), fmtEje, ymin, ymax, regimen, decision, marcas: [{anio, texto}], refs: [{valor, texto}], alto }
export function serieTiempo(op) {
  const anios = op.anios || ANIOS, fmtV = op.fmtV || usd, fmtEje = op.fmtEje || miles;
  const datos = op.datos || { cols: ['Año', ...op.series.map(x => x.nombre)], filas: anios.map((a, k) => [String(a), ...op.series.map(x => x.valores[k])]) };
  return figura({ ...op, datos, alto: op.alto || (w => w < 560 ? 300 : 360) }, ({ svg, w, h: H, tip }) => {
    const etW = Math.min(w < 560 ? 92 : 190, Math.max(...op.series.map(x => x.etiqueta === false ? 0 : ancho(x.etiqueta || x.nombre, 15, 500))) + 14);
    const m = { t: 24, r: op.sinEtiquetas ? 8 : etW, b: 30, l: 0 };
    const todos = op.series.flatMap(x => x.valores).concat((op.refs || []).map(r => r.valor));
    let lo = op.ymin !== undefined ? op.ymin : Math.min(0, ...todos), hi = op.ymax !== undefined ? op.ymax : Math.max(0, ...todos);
    if (hi === lo) hi = lo + 1;
    const x = scaleLinear().domain([anios[0], anios[anios.length - 1]]).range([m.l, w - m.r]);
    const y = scaleLinear().domain([lo, hi]).nice(5).range([H - m.b, m.t]);
    if (op.regimen !== false) bandaRegimen(svg, x, m.t - 8, H - m.b);
    ejeY(svg, y, m.l, w - m.r, { fmtF: fmtEje });
    ejeXAnios(svg, x, H - m.b, anios, { w });
    if (op.decision) marcaAnio(svg, x(2036), m.t - 8, H - m.b, w < 560 ? '' : op.decision === 'AB' ? 'Decisión de A y B, 2036' : 'Decisión de 2036', { ancla: 'end' });
    (op.marcas || []).forEach(mk => marcaAnio(svg, x(mk.anio), m.t - 8, H - m.b, mk.texto, { ancla: mk.ancla || 'start', dy: mk.dy || 28 }));
    (op.refs || []).forEach(r => linRef(svg, m.l, w - m.r, y(r.valor), r.texto));
    const gl = s('g', {});
    op.series.forEach(se => {
      const pts = se.valores.map((v, k) => [x(anios[k]), y(v)]);
      if (se.area) gl.append(s('path', { d: area().x(d => d[0]).y0(y(Math.max(lo, 0))).y1(d => d[1]).curve(se.paso ? curveStepAfter : curveLinear)(pts), fill: se.color, opacity: .12 }));
      gl.append(s('path', { d: line().curve(se.paso ? curveStepAfter : curveLinear)(pts), fill: 'none', stroke: se.color, 'stroke-width': se.ancho || 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', 'stroke-dasharray': se.guion ? '6 4' : null }));
    });
    svg.append(gl);
    // etiquetas al final de cada línea
    if (!op.sinEtiquetas) {
      const ets = op.series.filter(se => se.etiqueta !== false).map(se => ({ se, y: y(se.valores[se.valores.length - 1]) }));
      separar(ets, 18, m.t, H - m.b);
      ets.forEach(e => { const yv = y(e.se.valores[e.se.valores.length - 1]);
        svg.append(s('circle', { cx: w - m.r, cy: yv, r: 4, fill: e.se.color, stroke: T.papel, 'stroke-width': 2 }));
        const t = s('text', { class: 'g-dir', x: w - m.r + 10, y: e.y + 5, fill: T.tinta });
        if (w < 560) { t.append(s('tspan', {}, e.se.corto || e.se.etiqueta || e.se.nombre)); }
        else t.append(s('tspan', {}, e.se.etiqueta || e.se.nombre));
        svg.append(t); });
    }
    cursorAnios(svg, x, y, anios, op.series, fmtV, m, w, H, tip, op.extraTip);
  });
}
export function cursorAnios(svg, x, y, anios, series, fmtV, m, w, H, tip, extraTip) {
  const guia = s('line', { y1: m.t - 8, y2: H - m.b, stroke: T.tinta, 'stroke-width': 1, opacity: 0 });
  const puntos = series.map(se => s('circle', { r: 4, fill: se.color, stroke: T.papel, 'stroke-width': 2, opacity: 0 }));
  svg.append(guia, ...puntos);
  const hit = s('rect', { class: 'g-hit', x: m.l, y: m.t - 8, width: Math.max(0, w - m.r - m.l), height: H - m.b - m.t + 8 });
  const mover = ev => {
    const r = svg.getBoundingClientRect(), px = ev.clientX - r.left;
    const k = Math.max(0, Math.min(anios.length - 1, Math.round((x.invert(px) - anios[0]))));
    const xx = x(anios[k]); guia.setAttribute('x1', xx); guia.setAttribute('x2', xx); guia.setAttribute('opacity', .5);
    series.forEach((se, i) => { puntos[i].setAttribute('cx', xx); puntos[i].setAttribute('cy', y(se.valores[k])); puntos[i].setAttribute('opacity', 1); });
    tip.mostrar(`<b>${anios[k]}</b>` + series.map(se => `<div class="f"><span><i style="background:${se.color}"></i>${se.corto || se.nombre}</span><span>${fmtV(se.valores[k])}</span></div>`).join('') + (extraTip ? extraTip(k) : ''), xx, Math.min(...series.map(se => y(se.valores[k]))));
  };
  hit.addEventListener('mousemove', mover);
  hit.addEventListener('mouseleave', () => { guia.setAttribute('opacity', 0); puntos.forEach(p => p.setAttribute('opacity', 0)); tip.ocultar(); });
  svg.append(hit);
}

// ---------------- columnas por año, apiladas, con valores positivos y negativos
// op: { series: [{nombre, valores, color}], anios, fmtV, regimen, decision, alto, lineas: [{nombre, valores, color}] }
export function columnas(op) {
  const anios = op.anios || ANIOS, fmtV = op.fmtV || usd;
  const datos = op.datos || { cols: ['Año', ...op.series.map(x => x.nombre), ...(op.lineas || []).map(x => x.nombre)], filas: anios.map((a, k) => [String(a), ...op.series.map(x => x.valores[k]), ...(op.lineas || []).map(x => x.valores[k])]) };
  return figura({ ...op, datos, alto: op.alto || (w => w < 560 ? 280 : 340) }, ({ svg, w, h: H, tip }) => {
    const m = { t: 24, r: 8, b: 30, l: 0 };
    let lo = 0, hi = 0;
    anios.forEach((a, k) => { let p = 0, n = 0; op.series.forEach(se => { const v = se.valores[k]; if (v >= 0) p += v; else n += v; }); hi = Math.max(hi, p); lo = Math.min(lo, n); });
    (op.lineas || []).forEach(l => l.valores.forEach(v => { hi = Math.max(hi, v); lo = Math.min(lo, v); }));
    if (op.ymax !== undefined) hi = op.ymax; if (op.ymin !== undefined) lo = op.ymin;
    const x = scaleBand().domain(anios).range([m.l, w - m.r]).paddingInner(.28).paddingOuter(.1);
    const y = scaleLinear().domain([lo, hi || 1]).nice(5).range([H - m.b, m.t]);
    if (op.regimen) bandaRegimen(svg, x, m.t - 8, H - m.b, { band: true });
    ejeY(svg, y, m.l, w - m.r);
    ejeXAnios(svg, x, H - m.b, anios, { band: true, w });
    if (op.decision) marcaAnio(svg, x(2036) + x.bandwidth() / 2, m.t - 8, H - m.b, op.decision === 'AB' ? 'Decisión de A y B, 2036' : 'Decisión de 2036', { ancla: 'end' });
    const bw = Math.min(24, x.bandwidth());
    anios.forEach((a, k) => { let p = 0, n = 0; const x0 = x(a) + (x.bandwidth() - bw) / 2;
      op.series.forEach(se => { const v = se.valores[k]; if (!v) return;
        const ya = v >= 0 ? y(p + v) : y(n), yb = v >= 0 ? y(p) : y(n + v); if (v >= 0) p += v; else n += v;
        const hh = Math.max(0, yb - ya - (Math.abs(yb - ya) > 3 ? 1 : 0));
        svg.append(s('rect', { x: x0, y: v >= 0 ? ya : ya + (Math.abs(yb - ya) > 3 ? 1 : 0), width: bw, height: hh, fill: se.color })); }); });
    (op.lineas || []).forEach(l => { const pts = l.valores.map((v, k) => [x(anios[k]) + x.bandwidth() / 2, y(v)]);
      svg.append(s('path', { d: line()(pts), fill: 'none', stroke: l.color, 'stroke-width': 2, 'stroke-dasharray': l.guion ? '5 4' : null })); });
    (op.anotaciones || []).forEach(an => { const xx = x(an.anio) + x.bandwidth() / 2, yy = y(an.valor);
      svg.append(s('line', { x1: xx, x2: xx + (an.dx || 0), y1: yy - 4, y2: yy - (an.dy || 26), stroke: T.tinta, 'stroke-width': 1 }));
      svg.append(s('text', { class: 'g-anot', x: xx + (an.dx || 0) + (an.ancla === 'end' ? -4 : 4), y: yy - (an.dy || 26) - 4, 'text-anchor': an.ancla || 'start' }, an.texto)); });
    const hit = s('rect', { class: 'g-hit', x: m.l, y: m.t, width: w - m.l - m.r, height: H - m.t - m.b });
    hit.addEventListener('mousemove', ev => { const r = svg.getBoundingClientRect(), px = ev.clientX - r.left; const k = Math.max(0, Math.min(anios.length - 1, Math.floor((px - x(anios[0]) + x.step() * x.paddingInner() / 2) / x.step())));
      const all = [...op.series, ...(op.lineas || [])];
      tip.mostrar(`<b>${anios[k]}</b>` + all.map(se => `<div class="f"><span><i style="background:${se.color}"></i>${se.nombre}</span><span>${fmtV(se.valores[k])}</span></div>`).join(''), x(anios[k]) + x.bandwidth() / 2, m.t + 20); });
    hit.addEventListener('mouseleave', () => tip.ocultar());
    svg.append(hit);
  });
}

// ---------------- filas de puntos: compara estrategias en una escala propia por indicador
// op: { filas: [{nombre, unidad, valores: {A, B}, fmtV, dominio, nota, mejor}], ... }
export function filasPuntos(op) {
  return figura({ ...op, alto: w => op.filas.length * (w < 560 ? 74 : 58) + 12 }, ({ svg, w, tip }) => {
    const angosto = w < 560, lab = angosto ? 0 : Math.min(260, w * .32), x0 = lab + (angosto ? 0 : 24);
    const maxEt = Math.max(...op.filas.flatMap(f => Object.keys(f.valores).map(k => ancho(`${op.etiquetas[k]} ${(f.fmtV || usd)(f.valores[k])}`, 13, 500))));
    const x1 = angosto ? w - 8 : w - maxEt - 14;
    op.filas.forEach((f, i) => {
      const y0 = i * (angosto ? 74 : 58) + (angosto ? 18 : 8), yy = y0 + (angosto ? 34 : 22);
      svg.append(s('line', { x1: 0, x2: w, y1: y0 + (angosto ? 50 : 48), y2: y0 + (angosto ? 50 : 48), stroke: T.piedra2 }));
      svg.append(s('text', { x: 0, y: angosto ? y0 : yy + 5, 'font-size': 15, 'font-weight': 500, fill: T.tinta }, f.nombre));
      if (angosto) { const ks0 = Object.keys(f.valores); svg.append(s('text', { x: 0, y: y0 + 16, 'font-size': 13, fill: T.tinta2 }, ks0.map(k => `${op.etiquetas[k]} ${(f.fmtV || usd)(f.valores[k])}`).join('; '))); }
      const vals = Object.values(f.valores), dom = f.dominio || [Math.min(0, ...vals), Math.max(...vals) * 1.05];
      const x = scaleLinear().domain(dom).range([x0, x1]);
      svg.append(s('line', { x1: x0, x2: x1, y1: yy, y2: yy, stroke: T.linea, 'stroke-width': 1 }));
      if (dom[0] < 0 && dom[1] > 0) svg.append(s('line', { x1: x(0), x2: x(0), y1: yy - 8, y2: yy + 8, stroke: T.tinta, 'stroke-width': 1 }));
      const ks = Object.keys(f.valores), xs = ks.map(k => x(f.valores[k]));
      if (ks.length >= 2) svg.append(s('line', { x1: Math.min(...xs), x2: Math.max(...xs), y1: yy, y2: yy, stroke: T.tinta3, 'stroke-width': 2 }));
      const orden = ks.map((k, j) => ({ k, x: xs[j] })).sort((a, b) => a.x - b.x);
      // rótulos: el primero a la izquierda del punto, los demás a la derecha; si se pisan con otro de la misma fila, van debajo del punto
      const puestos = [];
      orden.forEach((o, j) => {
        const c = op.colores[o.k]; svg.append(s('circle', { cx: o.x, cy: yy, r: 6, fill: c, stroke: T.papel, 'stroke-width': 2 }));
        if (angosto) return;
        const t = `${op.etiquetas[o.k]} ${(f.fmtV || usd)(f.valores[o.k])}`, wt = ancho(t, 13, 500), izq = j === 0 && orden.length > 1;
        const a = izq ? o.x - 10 - wt : o.x + 10, b = a + wt;
        const pisa = fila => puestos.some(q => q.fila === fila && a < q.b + 6 && b > q.a - 6);
        const fila = !pisa('arriba') ? 'arriba' : !pisa('abajo') ? 'abajo' : 'arriba';
        puestos.push({ a, b, fila });
        svg.append(s('text', { x: izq ? o.x - 10 : o.x + 10, y: fila === 'arriba' ? yy - 9 : yy + 19, 'text-anchor': izq ? 'end' : 'start', 'font-size': 13, fill: T.tinta, 'font-weight': 500 }, t));
      });
      const hit = s('rect', { class: 'g-hit', x: 0, y: y0, width: w, height: angosto ? 50 : 48 });
      hit.addEventListener('mousemove', ev => tip.mostrar(`<b>${f.nombre}</b>${ks.map(k => `<div class="f"><span><i style="background:${op.colores[k]}"></i>${op.etiquetas[k]}</span><span>${(f.fmtV || usd)(f.valores[k])}</span></div>`).join('')}${f.nota ? `<div style="margin-top:6px;color:#4A535B">${f.nota}</div>` : ''}`, ev.clientX - svg.getBoundingClientRect().left, yy));
      hit.addEventListener('mouseleave', () => tip.ocultar());
      svg.append(hit);
    });
  });
}
