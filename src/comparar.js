// Comparación de las estrategias A, B y C: la selección compartida, el selector, el acceso a los datos y los gráficos comparativos.
// Identidad visual: cada estrategia tiene su color en todas las tablas y gráficos (A cobalto, B cobre, C verde azulado).
import { h, s, fmt, usd, usdS, pct, pp, miles, state, CONFIGS, PROPS, COLP, NOMBRE_CORTO, nomCfg, nomLargo, ep, elegirCmp, alCambiarCmp,
  marginal, ANIOS, ruta, sum } from './util.js';
import { figura, scaleLinear, T, ancho, ejeY, ejeXAnios, bandaRegimen, marcaAnio, separar, line, curveLinear, curveStepAfter } from './graf.js';

// ---------------- datos de cada estrategia
export const cfgP = (D, k) => D.props[k];
export const cfgU = (D, k) => D.territorio.uso[k];
export const cfgR = (D, k) => D.escenarios.resumen[k];
export const cfgE = (D, k) => D.escenarios.resultados[k];
export const cfgClase = (D, k, c) => (D.territorio.clases[c].usada || {})[k] ?? 0;
export const cfgADEF = D => D.actividades_def;
export const famDe = sel => PROPS.filter(p => sel.includes(p));
export const selActual = () => state.cmp.slice();
export const FUENTE = 'Fuente: modelo del proyecto, caso central, dólares constantes. Mismo motor, mismo método de mano de obra y mismos escenarios para las tres estrategias.';

// ---------------- formato y materialidad
export const fmtInd = (x, t) => x === null || x === undefined ? 'sin dato' : t === 'usd' ? usd(x) : t === 'pct' ? pct(x) : t === 'anio' ? String(x) : t === 'emp' ? fmt(x, 1)
  : t === 'ha' ? `${fmt(x, 2)} ha` : t === 'esc' ? `${x} de 23` : fmt(x);
const TIPO_M = { usd: 'usd', pct: 'pct', emp: 'emp', ha: 'ha' };
export const esMarginal = (d, base, t) => TIPO_M[t] ? marginal(d, base, TIPO_M[t]) : d === 0;
const signo = (v, f) => (v > 0 ? '+' : v < 0 ? '−' : '') + f(Math.abs(v));
export function difTxt(d, t) {
  if (t === 'usd') return usdS(d);
  if (t === 'pct') return pp(d);
  if (t === 'anio') return d === 0 ? 'mismo año' : `${d > 0 ? '+' : '−'}${Math.abs(d)} ${Math.abs(d) === 1 ? 'año' : 'años'}`;
  if (t === 'ha') return signo(d, x => fmt(x, 2) + ' ha');
  if (t === 'emp') return signo(d, x => fmt(x, 1)) + ' puestos';
  if (t === 'esc') return d === 0 ? 'igual' : signo(d, x => String(x));
  return signo(d, x => fmt(x));
}
export const pctCambio = (d, base) => Math.abs(base) > 1e-9 ? signo(d / Math.abs(base) * 100, x => fmt(x, 1) + ' %') : '';
// dos valores empatan si su diferencia queda dentro del umbral de materialidad del indicador
export const empata = (a, b, t) => t === 'anio' || t === 'esc' ? a === b : esMarginal(a - b, b, t);

// ---------------- selección: las tres por omisión, o una parte
export const nombreSel = sel => sel.length === CONFIGS.length ? 'las tres estrategias' : sel.length === 1 ? `la estrategia ${sel[0]}` : `${unir(sel)}`;
// barra para elegir qué estrategias se comparan; todas las barras de la página muestran la misma selección
export function selectorCmp({ pegado = false, id } = {}) {
  const todas = h('button', { type: 'button', class: 'cmp-todas', 'aria-pressed': 'false', onclick: () => elegirCmp(CONFIGS) }, 'Las tres');
  const chips = h('div', { class: 'cmp-chips', role: 'group', 'aria-label': 'Estrategias incluidas' },
    PROPS.map(p => h('button', { type: 'button', 'data-k': p, 'aria-pressed': 'false', title: `Incluir o quitar la estrategia ${p}`, style: `--fam:${COLP[p]}`,
      onclick: () => { const sel = state.cmp; elegirCmp(sel.includes(p) ? (sel.length > 1 ? sel.filter(x => x !== p) : sel) : [...sel, p]); } },
      ep(p), h('span', { class: 'cmp-chip-t' }, NOMBRE_CORTO[p]))));
  const cuenta = h('span', { class: 'cmp-n', 'aria-live': 'polite' });
  const el = h('div', { class: 'cmp-sel' + (pegado ? ' pegado' : ''), id: id || null, role: 'region', 'aria-label': 'Estrategias que se comparan' },
    h('div', { class: 'cmp-sel-in' }, h('span', { class: 'cmp-lbl' }, 'Comparar'), todas, chips, cuenta));
  const marcar = () => { const sel = state.cmp;
    todas.setAttribute('aria-pressed', String(sel.length === CONFIGS.length));
    chips.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(sel.includes(b.dataset.k))));
    cuenta.textContent = `${sel.length} de 3`; };
  marcar(); alCambiarCmp(marcar);
  return el;
}
// contenedor que se vuelve a dibujar cuando cambia la selección
export function siguiendo(pintar) {
  const el = h('div', { class: 'cmp-vivo' });
  const run = () => el.replaceChildren(...[].concat(pintar(selActual())).filter(Boolean));
  run(); alCambiarCmp(run);
  return el;
}

// ---------------- indicadores de la tabla ejecutiva
const I = (campo) => (D, k) => cfgP(D, k).ind[campo];
export const IND6 = [
  { g: 'Capital' },
  { k: 'tope', n: 'Presupuesto autorizado', t: 'usd', v: (D, k) => cfgP(D, k).tope },
  { k: 'ext', n: 'Efectivo externo necesario', t: 'usd', v: I('ext'), dir: 'min', gl: 'ext' },
  { k: 'sin', n: 'Capital sin comprometer', t: 'usd', v: I('sin_comprometer'), gl: 'sin_comprometer' },
  { k: 'inv', n: 'Inversión acumulada 2027-2051', t: 'usd', v: I('inversion_total') },
  { g: 'Operación, promedio anual 2042-2051' },
  { k: 'ventas', n: 'Facturación anual', t: 'usd', v: I('ventas_reg'), dir: 'max', gl: 'ventas' },
  { k: 'exc', n: 'Excedente operativo anual', t: 'usd', v: I('excedente_reg'), dir: 'max', gl: 'excedente' },
  { g: 'Lo que recibe el seminario' },
  { k: 'treg', n: 'Transferencia anual al seminario', t: 'usd', v: I('treg'), dir: 'max', gl: 'transferencia' },
  { k: 'evit', n: 'Valor anual del autoconsumo', t: 'usd', v: I('evit'), dir: 'max', gl: 'autoconsumo' },
  { k: 'cobT', n: 'Cobertura del gasto en régimen', t: 'pct', v: I('cobT'), dir: 'max', gl: 'cobT' },
  { k: 'cob41', n: 'Cobertura acumulada 2027-2041', t: 'pct', v: I('cob41'), dir: 'max', gl: 'cob41' },
  { k: 'prim', n: 'Primera transferencia', t: 'anio', v: I('prim'), dir: 'min', gl: 'prim' },
  { g: 'Valor y rentabilidad, 2027-2051, tasa de 10 %' },
  { k: 'vancj', n: 'VAN monetario', t: 'usd', v: I('vancj'), dir: 'max', gl: 'vancj' },
  { k: 'e20', n: 'VAN económico', t: 'usd', v: I('e20'), dir: 'max', gl: 'e20' },
  { k: 'bind', n: 'Beneficio institucional descontado', t: 'usd', v: I('bind'), dir: 'max', gl: 'bind' },
  { k: 'tir_mon', n: 'TIR institucional en dinero', t: 'pct', v: I('tir_mon'), dir: 'max', gl: 'tir_mon' },
  { k: 'tir_inst', n: 'TIR institucional con autoconsumo', t: 'pct', v: I('tir_inst'), dir: 'max', gl: 'tir_inst' },
  { g: 'Territorio y trabajo, régimen' },
  { k: 'emp', n: 'Empleo equivalente generado, puestos', t: 'emp', v: I('emp'), dir: 'max', gl: 'emp' },
  { k: 'ha', n: 'Hectáreas en uso dentro del lindero', t: 'ha', v: (D, k) => cfgU(D, k).usada },
  { k: 'pha', n: 'Parte del predio de 106,98 ha en uso', t: 'pct', v: (D, k) => cfgU(D, k).pct_predio },
  { k: 'pcl', n: 'Parte de las clases productivas en uso', t: 'pct', v: (D, k) => cfgU(D, k).pct_clases },
  { g: 'Robustez' },
  { k: 'rob', n: 'Escenarios adversos superados, de 23', t: 'esc', v: (D, k) => cfgR(D, k).cumplen_todos, dir: 'max' }];
export const indK = k => IND6.find(x => x.k === k);

// cabecera: una columna por estrategia, con su distintivo y su nombre corto
export function cabecera(sel, primera) {
  return h('thead', {}, h('tr', { class: 'cmp-vh' }, h('th', { scope: 'col', class: 'cmp-ind' }, primera),
    sel.map(k => h('th', { scope: 'col', class: 'n', style: `--fam:${COLP[k]}` }, h('span', { class: 'cmp-cfg' }, ep(k), h('span', { class: 'cmp-hn' }, NOMBRE_CORTO[k]))))));
}
// fila de grupo: el nombre del tema y, en pantallas angostas, los rótulos de las columnas repetidos para leer sin volver arriba
const filaGrupo = (g, sel) => h('tr', { class: 'grupo' }, h('td', {}, g), sel.map(k => h('td', { class: 'n cmp-gb', 'aria-hidden': 'true' }, h('span', { class: 'cmp-cfg' }, ep(k), k))));
const enlaceGlosa = (fila) => fila.gl ? h('a', { href: ruta('verificar', { v: 'g-' + fila.gl }) }, fila.n) : fila.n;

// tabla ejecutiva: indicadores en filas, estrategias en columnas; en negrita el mejor valor de la fila y los que empatan con él
export function tablaCmp(D, sel, filas = IND6, { caption, primera = 'Indicador' } = {}) {
  const tb = h('tbody', {}, filas.map(f => {
    if (f.g) return filaGrupo(f.g, sel);
    const vals = sel.map(k => f.v(D, k));
    let mejor = vals.map(() => false);
    if (f.dir && sel.length > 1 && vals.every(v => v !== null && v !== undefined)) { const b = f.dir === 'min' ? Math.min(...vals) : Math.max(...vals); mejor = vals.map(v => empata(v, b, f.t)); if (mejor.every(Boolean)) mejor = mejor.map(() => false); }
    return h('tr', {}, h('th', { scope: 'row' }, enlaceGlosa(f), f.nota ? h('small', { class: 'chico', style: 'display:block' }, f.nota) : null),
      vals.map((v, j) => v === null || v === undefined ? h('td', { class: 'n nulo', title: 'No forma parte de esta estrategia' }, '—')
        : h('td', { class: 'n' + (mejor[j] ? ' mejor' : '') }, f.fmt ? f.fmt(v) : fmtInd(v, f.t))));
  }));
  return h('div', { class: 'tabla-env cmp-env', tabindex: 0, role: 'region', 'aria-label': caption || 'Comparación' },
    h('table', { class: 'tabla cmp-tabla' }, caption ? h('caption', {}, caption) : null, cabecera(sel, primera), tb));
}

export const unir = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' y ' + a[a.length - 1];
// quién encabeza un indicador dentro de la selección, con los que empatan por materialidad
export function lider(D, sel, k) { const f = indK(k), vs = sel.map(x => f.v(D, x)), b = f.dir === 'min' ? Math.min(...vs) : Math.max(...vs);
  const ks = sel.filter(x => empata(f.v(D, x), b, f.t)); return { ks, todas: sel.length > 1 && ks.length === sel.length, nombres: unir(ks.map(nomCfg)) }; }
// frase para un título: «X pide menos efectivo», «X y Y piden…» o la frase de empate cuando todas quedan dentro del umbral
export const fraseLider = (D, sel, k, sing, plur, igual) => { const l = lider(D, sel, k); return l.todas ? igual : `${l.nombres} ${l.ks.length > 1 ? plur : sing}`; };
const mayus = t => t.charAt(0).toUpperCase() + t.slice(1);
export { mayus };

// ---------------- respuestas rápidas sobre la selección
const PREGUNTAS = [
  { k: 'ext', q: 'Necesita menos efectivo externo' },
  { k: 'ha', q: 'Usa más hectáreas', dir: 'max' },
  { k: 'treg', q: 'Transfiere más al seminario por año' },
  { k: 'cobT', q: 'Cubre más gasto en régimen' },
  { k: 'cob41', q: 'Cubre más gasto hasta 2041' },
  { k: 'prim', q: 'Empieza a transferir antes' },
  { k: 'bind', q: 'Deja más beneficio institucional' },
  { k: 'e20', q: 'Tiene el mayor VAN económico' },
  { k: 'emp', q: 'Da más empleo' },
  { k: 'rob', q: 'Supera más escenarios adversos' }];
export function respuestas(D, sel) {
  const items = PREGUNTAS.map(P => { const f = indK(P.k), dir = P.dir || f.dir;
    const vals = sel.map(k => ({ k, v: f.v(D, k) })), b = dir === 'min' ? Math.min(...vals.map(x => x.v)) : Math.max(...vals.map(x => x.v));
    const gan = vals.filter(x => empata(x.v, b, f.t)).sort((x, y) => dir === 'min' ? x.v - y.v : y.v - x.v);
    const todas = gan.length === sel.length && sel.length > 1;
    return h('div', { class: 'rr' }, h('dt', {}, P.q),
      h('dd', {}, todas ? h('span', { class: 'rr-igual' }, 'Todas prácticamente iguales') : gan.map((x, i) => h('span', { class: 'rr-g' }, ep(x.k), h('b', {}, nomLargo(x.k)), h('span', { class: 'rr-v' }, fmtInd(x.v, f.t)))),
        !todas && gan.length > 1 ? h('small', {}, gan.every(x => x.v === gan[0].v) ? 'Empatan.' : 'Prácticamente iguales: la diferencia queda dentro del umbral de materialidad.') : null)); });
  return h('dl', { class: 'rr-grid' }, items);
}

// ---------------- leyenda común de los gráficos
export const leyendaCfg = sel => sel.map(p => ({ t: nomLargo(p), color: COLP[p] }));

// ---------------- barras: un panel por indicador con su propia escala desde cero, una barra por estrategia
export function barrasCfg(D, sel, inds, { titulo, bajada, fuente = FUENTE, alto } = {}) {
  const datos = { cols: ['Indicador', ...sel], filas: inds.map(f => [f.n, ...sel.map(k => f.t === 'pct' ? f.v(D, k) * 100 : f.v(D, k))]) };
  const nCols = w => w >= 980 ? 3 : w >= 600 ? 2 : 1, PH = 200;
  return figura({ titulo, bajada, fuente, datos, leyenda: leyendaCfg(sel), alto: alto || (w => Math.ceil(inds.length / nCols(w)) * (PH + 18)) },
  ({ svg, w, tip }) => {
    const nc = nCols(w), gap = 32, pw = (w - gap * (nc - 1)) / nc;
    inds.forEach((f, i) => {
      const cx = (i % nc) * (pw + gap), cy = Math.floor(i / nc) * (PH + 18);
      const vals = sel.map(k => f.v(D, k)), lo = Math.min(0, ...vals), hi = Math.max(0, ...vals) || 1;
      const m = { t: 40, b: 30 };
      const y = scaleLinear().domain([lo, hi * 1.12]).range([cy + PH - m.b, cy + m.t]);
      svg.append(s('text', { x: cx, y: cy + 16, 'font-size': 15, 'font-weight': 600, fill: T.tinta }, f.n));
      svg.append(s('line', { x1: cx, x2: cx + pw, y1: y(0), y2: y(0), stroke: T.tinta }));
      const gw = pw / sel.length, bw = Math.min(56, gw - 24);
      sel.forEach((k, j) => { const v = f.v(D, k), xx = cx + j * gw + (gw - bw) / 2, ya = Math.min(y(v), y(0)), hh = Math.abs(y(v) - y(0));
        svg.append(s('text', { class: 'g-et', x: xx + bw / 2, y: cy + PH - 10, 'text-anchor': 'middle' }, k));
        svg.append(s('rect', { x: xx, y: ya, width: bw, height: Math.max(1, hh), fill: COLP[k] }));
        const et = f.t === 'pct' ? fmt(v * 100, 1) : f.t === 'esc' ? String(v) : f.t === 'emp' ? fmt(v, 1) : f.t === 'ha' ? fmt(v, 1) : miles(v);
        svg.append(s('text', { x: xx + bw / 2, y: v >= 0 ? ya - 6 : ya + hh + 14, 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 500, fill: T.tinta }, et));
        const hit = s('rect', { class: 'g-hit', x: xx - 2, y: cy + m.t - 10, width: bw + 4, height: PH - m.t - m.b + 10 });
        hit.addEventListener('mousemove', () => tip.mostrar(`<b>${nomLargo(k)}</b>${f.n}: ${fmtInd(v, f.t)}`, xx + bw / 2, ya)); hit.addEventListener('mouseleave', () => tip.ocultar());
        svg.append(hit); });
    });
  });
}

// ---------------- series de tiempo: un solo panel con una línea por estrategia y rótulos al final de cada línea
export function panelesTiempo(D, sel, { titulo, bajada, valores, fmtV = usd, fmtEje = miles, paso = false, ymin, fuente = FUENTE, refs, decision = true, nota, etiqueta = nomLargo, leyenda } = {}) {
  const ser = sel.map(k => ({ k, v: valores(k) }));
  const datos = { cols: ['Año', ...sel], filas: ANIOS.map((a, i) => [String(a), ...ser.map(x => x.v[i])]) };
  const PH = w => w >= 900 ? 340 : 280;
  return figura({ titulo, bajada, fuente, datos, nota, leyenda: leyenda || leyendaCfg(sel), alto: PH },
  ({ svg, w, tip }) => {
    const ph = PH(w), refMap = {};
    if (refs) sel.forEach(p => { const v = refs(p); if (v !== null && v !== undefined) (refMap[v] = refMap[v] || []).push(p); });
    const todos = ser.flatMap(x => x.v).concat(Object.keys(refMap).map(Number));
    const lo = ymin !== undefined ? ymin : Math.min(0, ...todos), hi = Math.max(0, ...todos) || 1;
    const etW = Math.max(...ser.map(x => ancho(etiqueta(x.k), 13, 500))) + 16;
    const m = { t: 24, b: 28, r: etW };
    const x = scaleLinear().domain([2027, 2051]).range([0, w - m.r]), y = scaleLinear().domain([lo, hi]).nice(5).range([ph - m.b, m.t]);
    bandaRegimen(svg, x, m.t - 8, ph - m.b, { texto: w < 420 ? 'Régimen' : 'Régimen, 2042 a 2051' });
    ejeY(svg, y, 0, w - m.r, { fmtF: fmtEje, ticks: 5 });
    ejeXAnios(svg, x, ph - m.b, ANIOS, { w });
    if (decision && sel.some(p => p !== 'C')) marcaAnio(svg, x(2036), m.t - 8, ph - m.b, '', {});
    Object.entries(refMap).forEach(([v, ps]) => { const yv = y(+v);
      svg.append(s('line', { class: 'g-ref', x1: 0, x2: w - m.r, y1: yv, y2: yv }));
      svg.append(s('text', { class: 'g-et', x: w - m.r, y: yv - 5, 'text-anchor': 'end' }, `presupuesto de ${unir(ps)}: ${miles(+v)}`)); });
    ser.forEach(se => { const pts = se.v.map((v, j) => [x(ANIOS[j]), y(v)]);
      svg.append(s('path', { d: line().curve(paso ? curveStepAfter : curveLinear)(pts), fill: 'none', stroke: COLP[se.k], 'stroke-width': 2.5, 'stroke-linejoin': 'round' })); });
    const ets = ser.map(se => ({ se, y: y(se.v[24]) })); separar(ets, 17, m.t, ph - m.b);
    ets.forEach(e => { svg.append(s('circle', { cx: x(2051), cy: y(e.se.v[24]), r: 3.5, fill: COLP[e.se.k], stroke: T.papel, 'stroke-width': 1.5 }));
      svg.append(s('text', { x: x(2051) + 8, y: e.y + 4, 'font-size': 13, 'font-weight': 500, fill: T.tinta }, etiqueta(e.se.k))); });
    const guia = s('line', { y1: m.t - 8, y2: ph - m.b, stroke: T.tinta, 'stroke-width': 1, opacity: 0 }); svg.append(guia);
    const hit = s('rect', { class: 'g-hit', x: 0, y: m.t - 8, width: w - m.r, height: ph - m.b - m.t + 8 });
    hit.addEventListener('mousemove', ev => { const r = svg.getBoundingClientRect(), j = Math.max(0, Math.min(24, Math.round(x.invert(ev.clientX - r.left) - 2027))), xx = x(ANIOS[j]);
      guia.setAttribute('x1', xx); guia.setAttribute('x2', xx); guia.setAttribute('opacity', .5);
      tip.mostrar(`<b>${ANIOS[j]}</b>` + ser.map(se => `<div class="f"><span><i style="background:${COLP[se.k]}"></i>${etiqueta(se.k)}</span><span>${fmtV(se.v[j])}</span></div>`).join(''), xx, Math.min(...ser.map(se => y(se.v[j])))); });
    hit.addEventListener('mouseleave', () => { guia.setAttribute('opacity', 0); tip.ocultar(); });
    svg.append(hit);
  });
}

// ---------------- dispersión: efectivo externo y hectáreas en uso frente al beneficio institucional
export function dispersionCfg(D, sel, { titulo, bajada } = {}) {
  const X = [{ n: 'Efectivo externo necesario', v: k => cfgP(D, k).ind.ext, f: usd, eje: miles }, { n: 'Hectáreas en uso', v: k => cfgU(D, k).usada, f: v => fmt(v, 2) + ' ha', eje: v => fmt(v, 0) + ' ha' }];
  const Y = k => cfgP(D, k).ind.bind;
  const datos = { cols: ['Estrategia', 'Efectivo externo', 'Hectáreas en uso', 'Beneficio institucional descontado'], filas: sel.map(k => [k, X[0].v(k), X[1].v(k), Y(k)]) };
  return figura({ titulo, bajada, fuente: FUENTE, datos, leyenda: leyendaCfg(sel), alto: w => w >= 760 ? 340 : 2 * 320 },
  ({ svg, w, tip }) => {
    const nc = w >= 760 ? 2 : 1, gap = 40, pw = (w - gap * (nc - 1)) / nc, ph = 320;
    const ys = sel.map(Y), yl = Math.min(...ys), yh = Math.max(...ys), pad = (yh - yl) * .18 || 10000;
    X.forEach((ax, i) => {
      const cx = (i % nc) * (pw + gap), cy = Math.floor(i / nc) * ph, xs = sel.map(ax.v), xl = Math.min(...xs), xh = Math.max(...xs), px = (xh - xl) * .14 || 1;
      const m = { t: 40, b: 36, l: 0, r: 16 };
      const x = scaleLinear().domain([xl - px, xh + px]).nice(4).range([cx + 46, cx + pw - m.r]), y = scaleLinear().domain([yl - pad, yh + pad]).nice(4).range([cy + ph - m.b, cy + m.t]);
      svg.append(s('text', { x: cx, y: cy + 16, 'font-size': 15, 'font-weight': 600, fill: T.tinta }, `${ax.n} y beneficio institucional`));
      y.ticks(4).forEach(v => { svg.append(s('line', { x1: cx + 46, x2: cx + pw - m.r, y1: y(v), y2: y(v), stroke: T.piedra2 })); svg.append(s('text', { class: 'g-et', x: cx + 40, y: y(v) + 4, 'text-anchor': 'end' }, miles(v))); });
      x.ticks(4).forEach(v => svg.append(s('text', { class: 'g-et', x: x(v), y: cy + ph - m.b + 18, 'text-anchor': 'middle' }, ax.eje(v))));
      svg.append(s('line', { x1: cx + 46, x2: cx + pw - m.r, y1: cy + ph - m.b, y2: cy + ph - m.b, stroke: T.tinta }));
      const ets = [];
      sel.forEach(k => { const xx = x(ax.v(k)), yy = y(Y(k));
        svg.append(s('circle', { cx: xx, cy: yy, r: 8, fill: COLP[k], stroke: T.papel, 'stroke-width': 2 }));
        ets.push({ k, x: xx, y: yy });
        const hit = s('circle', { class: 'g-hit', cx: xx, cy: yy, r: 14 });
        hit.addEventListener('mousemove', () => tip.mostrar(`<b>${nomLargo(k)}</b><div class="f"><span>${ax.n}</span><span>${ax.f(ax.v(k))}</span></div><div class="f"><span>Beneficio institucional</span><span>${usd(Y(k))}</span></div>`, xx, yy));
        hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
      // rótulos: a la derecha del punto; si se pisan, debajo
      const puestos = [];
      ets.sort((a, b) => a.y - b.y).forEach(e => { const t = e.k, wt = ancho(t, 13, 500);
        const opciones = [[e.x + 12, e.y + 4, 'start'], [e.x - 12, e.y + 4, 'end'], [e.x, e.y + 22, 'middle'], [e.x, e.y - 14, 'middle']];
        const caja = ([tx, ty, an]) => { const a = an === 'start' ? tx : an === 'end' ? tx - wt : tx - wt / 2; return { a, b: a + wt, y0: ty - 12, y1: ty + 3 }; };
        const libre = o => { const c = caja(o); return c.a >= cx + 46 && c.b <= cx + pw && !puestos.some(q => c.a < q.b + 4 && c.b > q.a - 4 && c.y0 < q.y1 + 2 && c.y1 > q.y0 - 2); };
        const o = opciones.find(libre) || opciones[0]; puestos.push(caja(o));
        svg.append(s('text', { x: o[0], y: o[1], 'text-anchor': o[2], 'font-size': 13, 'font-weight': 500, fill: T.tinta }, t)); });
    });
  });
}

// ---------------- perfil de cada estrategia: qué la distingue y cuándo conviene
export function perfil(D, p) {
  const I = D.props, dA = I.B.ind.ext - I.A.ind.ext;
  return {
    A: { que: `Pide el menor aporte y es la más eficiente: tiene el mayor VAN económico y el mayor beneficio institucional descontado, y transfiere desde ${I.A.ind.prim}.`, si: 'la Orden quiere arriesgar poco capital y recibir dinero pronto.' },
    B: { que: 'Granjas de pollos y cerdos más grandes y un segundo local de venta. Cubre más gasto en régimen y da más empleo contratado.', si: `la Orden prioriza la cobertura del gasto en régimen y el empleo, y puede aportar ${usd(dA)} más que con A.` },
    C: { que: `Granja porcina con reproducción propia desde 2028 y cría bovina en el lote anexado de 11 ha. Transfiere desde ${I.C.ind.prim} y desde 2038 produce la mitad de la carne vacuna de la casa. Tiene el menor VAN económico de las tres.`, si: 'la Orden prioriza criar sus propios animales y abastecer de carne a la casa, y acepta resignar valor económico frente a A.' } }[p];
}
// dónde encabeza y dónde queda última cada estrategia entre las tres, con el criterio de materialidad
export const IND_PERFIL = ['ext', 'bind', 'e20', 'vancj', 'treg', 'cobT', 'cob41', 'prim', 'emp', 'rob'];
export function extremos(D, p) {
  const a = [], c = [];
  IND_PERFIL.forEach(k => { const f = indK(k), dir = f.dir || 'max', vals = CONFIGS.map(q => f.v(D, q));
    const mejor = dir === 'min' ? Math.min(...vals) : Math.max(...vals), peor = dir === 'min' ? Math.max(...vals) : Math.min(...vals);
    const gan = CONFIGS.filter(q => empata(f.v(D, q), mejor, f.t)), per = CONFIGS.filter(q => empata(f.v(D, q), peor, f.t));
    if (gan.length === 1 && gan[0] === p) a.push({ f, v: f.v(D, p) });
    else if (per.length === 1 && per[0] === p) c.push({ f, v: f.v(D, p) }); });
  return { a, c };
}

// ---------------- filas por estrategia
export const filasSel = sel => sel.map(k => ({ k, n: nomLargo(k), c: COLP[k] }));
export const sumaReg = a => sum(a.slice(15)) / 10;
