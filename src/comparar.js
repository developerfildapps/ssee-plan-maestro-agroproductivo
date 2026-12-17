// Comparación de configuraciones: la selección compartida, el selector, el acceso a los datos de las seis y los gráficos comparativos.
// Las originales se leen de D.base (proyecto.json) y las ampliadas de D.am (ampliadas.json), en cualquier vista.
// Identidad visual: cada familia tiene su color; la original va llena y con trazo continuo, la ampliada en el tono claro de la familia,
// con contorno y trazo punteado.
import { h, s, fmt, usd, usdS, pct, pp, miles, state, CONFIGS, PROPS, COLP, COLA, NOMBRE_CORTO, esAmp, nomCfg, colCfg, epc, elegirCmp, alCambiarCmp,
  marginal, umbral, ANIOS, ruta, sum } from './util.js';
import { figura, scaleLinear, T, ancho, ejeY, ejeXAnios, bandaRegimen, marcaAnio, separar, line, curveLinear, curveStepAfter } from './graf.js';

// ---------------- datos de cada configuración
export const cfgP = (D, k) => esAmp(k) ? D.am.props[k[0]] : D.base.props[k];
export const cfgU = (D, k) => D.am.territorio.uso[k];
export const cfgR = (D, k) => esAmp(k) ? D.am.escenarios.resumen[k[0]] : D.base.escenarios.resumen[k];
export const cfgE = (D, k) => esAmp(k) ? D.am.escenarios.resultados[k[0]] : D.base.escenarios.resultados[k];
export const cfgClase = (D, k, c) => esAmp(k) ? ((D.am.territorio.usada[c] || {})[k[0]] ?? 0) : (D.base.territorio.clases[c].usada[k] ?? 0);
export const cfgADEF = D => ({ ...D.base.actividades_def, ...D.am.actividades_def });
export const cortoCfg = k => `${k[0]} ${esAmp(k) ? 'ampl.' : 'orig.'}`;
export const varTxt = k => esAmp(k) ? 'ampliada' : 'original';
export const famDe = sel => PROPS.filter(p => sel.some(k => k[0] === p));
export const selActual = () => state.cmp.slice();
export const FUENTE6 = 'Fuente: modelo del proyecto, caso central, dólares constantes. Mismo motor, mismo método de mano de obra y mismos escenarios para las seis configuraciones.';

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

// ---------------- selección: atajos y selector compartido
export const PRESETS = [
  { k: 'seis', t: 'Las seis', l: 'Las seis configuraciones', sel: CONFIGS },
  { k: 'orig', t: 'Originales', l: 'Las tres originales', sel: ['A', 'B', 'C'] },
  { k: 'amp', t: 'Ampliadas', l: 'Las tres ampliadas', sel: ['Aa', 'Ba', 'Ca'] },
  { k: 'A', t: 'A', l: 'A original frente a A ampliada', sel: ['A', 'Aa'] },
  { k: 'B', t: 'B', l: 'B original frente a B ampliada', sel: ['B', 'Ba'] },
  { k: 'C', t: 'C', l: 'C original frente a C ampliada', sel: ['C', 'Ca'] }];
export const presetDe = sel => (PRESETS.find(p => p.sel.join() === sel.join()) || { k: 'pers' }).k;
export const nombreSel = sel => { const p = PRESETS.find(x => x.sel.join() === sel.join()); return p ? p.l : sel.map(nomCfg).join(', '); };

// barra para elegir qué configuraciones se comparan; todas las barras de la página muestran la misma selección
export function selectorCmp({ pegado = false, id } = {}) {
  const pres = h('div', { class: 'cmp-pres', role: 'group', 'aria-label': 'Comparaciones frecuentes' },
    PRESETS.map(p => h('button', { type: 'button', 'data-k': p.k, 'aria-pressed': 'false', title: p.l, 'aria-label': p.l, onclick: () => elegirCmp(p.sel) },
      p.k.length === 1 ? h('span', {}, p.t, h('span', { class: 'cmp-pres-x' }, ' original y ampliada')) : p.t)));
  const chips = h('div', { class: 'cmp-chips', role: 'group', 'aria-label': 'Configuraciones incluidas' },
    PROPS.map(p => h('div', { class: 'cmp-fam', style: `--fam:${COLP[p]}` },
      [p, p + 'a'].map(k => h('button', { type: 'button', 'data-k': k, 'aria-pressed': 'false', title: `Incluir o quitar ${nomCfg(k)}`,
        onclick: () => { const sel = state.cmp; elegirCmp(sel.includes(k) ? (sel.length > 1 ? sel.filter(x => x !== k) : sel) : [...sel, k]); } },
        epc(k), h('span', { class: 'cmp-chip-t' }, h('span', { class: 'cmp-chip-f' }, `${p} `), varTxt(k)))))));
  const abrir = h('button', { type: 'button', class: 'cmp-abrir', 'aria-expanded': 'false', onclick: () => { const ab = el.classList.toggle('abierto'); abrir.setAttribute('aria-expanded', String(ab)); } }, 'Elegir');
  const cuenta = h('span', { class: 'cmp-n', 'aria-live': 'polite' });
  const el = h('div', { class: 'cmp-sel' + (pegado ? ' pegado' : ''), id: id || null, role: 'region', 'aria-label': 'Configuraciones que se comparan' },
    h('div', { class: 'cmp-sel-in' }, h('span', { class: 'cmp-lbl' }, 'Comparar'), pres, abrir, chips, cuenta));
  const marcar = () => { const sel = state.cmp, pk = presetDe(sel);
    pres.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.k === pk)));
    chips.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(sel.includes(b.dataset.k))));
    cuenta.textContent = pk === 'pers' ? `Personalizada: ${sel.length} de 6` : `${sel.length} de 6`; };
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

// cabecera de dos filas: familia arriba, variante abajo
export function cabecera(sel, primera, extra = []) {
  const fams = famDe(sel);
  return h('thead', {},
    h('tr', { class: 'cmp-fh' }, h('th', { scope: 'col', rowspan: 2, class: 'cmp-ind' }, primera),
      fams.map(p => h('th', { scope: 'colgroup', colspan: sel.filter(k => k[0] === p).length * (extra.length || 1), style: `--fam:${COLP[p]}` }, `${p}, ${NOMBRE_CORTO[p].toLowerCase()}`))),
    h('tr', { class: 'cmp-vh' }, sel.flatMap(k => extra.length ? extra.map(e => h('th', { scope: 'col', class: 'n' }, e(k)))
      : [h('th', { scope: 'col', class: 'n' }, h('span', { class: 'cmp-cfg' }, epc(k), esAmp(k) ? 'Ampliada' : 'Original'))])));
}
// fila de grupo: el nombre del tema y, en pantallas angostas, los rótulos de las columnas repetidos para leer sin volver arriba
const filaGrupo = (g, rotulos) => h('tr', { class: 'grupo' }, h('td', {}, g), rotulos.map(r => h('td', { class: 'n cmp-gb', 'aria-hidden': 'true' }, r)));
const enlaceGlosa = (fila) => fila.gl ? h('a', { href: ruta('verificar', { v: 'g-' + fila.gl }) }, fila.n) : fila.n;

// tabla ejecutiva: indicadores en filas, configuraciones en columnas; en negrita el mejor valor de la fila y los que empatan con él
export function tablaCmp(D, sel, filas = IND6, { caption, primera = 'Indicador' } = {}) {
  const tb = h('tbody', {}, filas.map(f => {
    if (f.g) return filaGrupo(f.g, sel.map(k => h('span', { class: 'cmp-cfg' }, epc(k), esAmp(k) ? 'ampl.' : 'orig.')));
    const vals = sel.map(k => f.v(D, k));
    let mejor = vals.map(() => false);
    if (f.dir && sel.length > 1 && vals.every(v => v !== null && v !== undefined)) { const b = f.dir === 'min' ? Math.min(...vals) : Math.max(...vals); mejor = vals.map(v => empata(v, b, f.t)); if (mejor.every(Boolean)) mejor = mejor.map(() => false); }
    return h('tr', {}, h('th', { scope: 'row' }, enlaceGlosa(f), f.nota ? h('small', { class: 'chico', style: 'display:block' }, f.nota) : null),
      vals.map((v, j) => v === null || v === undefined ? h('td', { class: 'n nulo', title: 'No forma parte de esta configuración' }, '—')
        : h('td', { class: 'n' + (mejor[j] ? ' mejor' : '') + (esAmp(sel[j]) ? ' amp' : '') }, f.fmt ? f.fmt(v) : fmtInd(v, f.t))));
  }));
  return h('div', { class: 'tabla-env cmp-env', tabindex: 0, role: 'region', 'aria-label': caption || 'Comparación' },
    h('table', { class: 'tabla cmp-tabla' }, caption ? h('caption', {}, caption) : null, cabecera(sel, primera), tb));
}

// diferencias de cada ampliada respecto de su original: valores, diferencia absoluta y porcentual con el criterio de materialidad
export function tablaDif(D, fams, filas = IND6, { caption } = {}) {
  const sel = fams.flatMap(p => [p, p + 'a']);
  const cab = h('thead', {},
    h('tr', { class: 'cmp-fh' }, h('th', { scope: 'col', rowspan: 2, class: 'cmp-ind' }, 'Indicador'),
      fams.map(p => h('th', { scope: 'colgroup', colspan: 3, style: `--fam:${COLP[p]}` }, `${p}, ${NOMBRE_CORTO[p].toLowerCase()}`))),
    h('tr', { class: 'cmp-vh' }, fams.flatMap(p => [h('th', { scope: 'col', class: 'n' }, h('span', { class: 'cmp-cfg' }, epc(p), 'Original')),
      h('th', { scope: 'col', class: 'n' }, h('span', { class: 'cmp-cfg' }, epc(p + 'a'), 'Ampliada')), h('th', { scope: 'col', class: 'n' }, 'Diferencia')])));
  const tb = h('tbody', {}, filas.map(f => {
    if (f.g) return filaGrupo(f.g, fams.flatMap(p => [h('span', { class: 'cmp-cfg' }, epc(p), 'orig.'), h('span', { class: 'cmp-cfg' }, epc(p + 'a'), 'ampl.'), h('span', {}, 'dif.')]));
    return h('tr', {}, h('th', { scope: 'row' }, enlaceGlosa(f)), fams.flatMap(p => { const o = f.v(D, p), a = f.v(D, p + 'a'), d = a - o, m = esMarginal(d, o, f.t);
      return [h('td', { class: 'n' }, fmtInd(o, f.t)), h('td', { class: 'n amp' }, fmtInd(a, f.t)),
        h('td', { class: 'n dif' + (m ? ' igual' : '') }, d === 0 ? (f.t === 'anio' ? 'mismo año' : 'igual') : difTxt(d, f.t),
          d !== 0 && (f.t === 'usd' || f.t === 'ha' || f.t === 'emp') ? h('small', {}, pctCambio(d, o)) : null,
          d !== 0 && m ? h('small', { class: 'marg' }, 'prácticamente igual') : null)]; }));
  }));
  return h('div', { class: 'tabla-env cmp-env', tabindex: 0, role: 'region', 'aria-label': caption || 'Original y ampliada' },
    h('table', { class: 'tabla cmp-tabla cmp-dif' }, caption ? h('caption', {}, caption) : null, cab, tb));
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
      h('dd', {}, todas ? h('span', { class: 'rr-igual' }, 'Todas prácticamente iguales') : gan.map((x, i) => h('span', { class: 'rr-g' }, epc(x.k), h('b', {}, nomCfg(x.k)), h('span', { class: 'rr-v' }, fmtInd(x.v, f.t)))),
        !todas && gan.length > 1 ? h('small', {}, gan.every(x => x.v === gan[0].v) ? 'Empatan.' : 'Prácticamente iguales: la diferencia queda dentro del umbral de materialidad.') : null)); });
  return h('dl', { class: 'rr-grid' }, items);
}

// ---------------- leyenda común de los gráficos
export const leyendaVar = sel => [...famDe(sel).map(p => ({ t: `${p}, ${NOMBRE_CORTO[p].toLowerCase()}`, color: COLP[p] })),
  ...(sel.some(k => !esAmp(k)) ? [{ t: 'Original: color pleno, trazo continuo', color: T.tinta, tipo: 'linea' }] : []),
  ...(sel.some(esAmp) ? [{ t: 'Ampliada: tono claro, trazo punteado', color: T.tinta, tipo: 'guion' }] : [])];

// ---------------- barras agrupadas por familia, un panel por indicador con su propia escala desde cero
export function barrasCfg(D, sel, inds, { titulo, bajada, fuente = FUENTE6, alto } = {}) {
  const datos = { cols: ['Indicador', ...sel.map(nomCfg)], filas: inds.map(f => [f.n, ...sel.map(k => f.t === 'pct' ? f.v(D, k) * 100 : f.v(D, k))]) };
  const nCols = w => w >= 980 ? 3 : w >= 600 ? 2 : 1, PH = 210;
  return figura({ titulo, bajada, fuente, datos, leyenda: leyendaVar(sel), alto: alto || (w => Math.ceil(inds.length / nCols(w)) * (PH + 18)) },
  ({ svg, w, tip }) => {
    const nc = nCols(w), gap = 32, pw = (w - gap * (nc - 1)) / nc, fams = famDe(sel);
    inds.forEach((f, i) => {
      const cx = (i % nc) * (pw + gap), cy = Math.floor(i / nc) * (PH + 18);
      const vals = sel.map(k => f.v(D, k)), lo = Math.min(0, ...vals), hi = Math.max(0, ...vals) || 1;
      const m = { t: 40, b: 30 };
      const y = scaleLinear().domain([lo, hi * 1.12]).range([cy + PH - m.b, cy + m.t]);
      svg.append(s('text', { x: cx, y: cy + 16, 'font-size': 15, 'font-weight': 600, fill: T.tinta }, f.n));
      svg.append(s('line', { x1: cx, x2: cx + pw, y1: y(0), y2: y(0), stroke: T.tinta }));
      // grupos por familia
      const gw = pw / fams.length;
      fams.forEach((p, j) => { const ks = sel.filter(k => k[0] === p), bw = Math.min(46, (gw - 18) / Math.max(2, ks.length)), x0 = cx + j * gw + (gw - bw * ks.length - 4 * (ks.length - 1)) / 2;
        svg.append(s('text', { class: 'g-et', x: cx + j * gw + gw / 2, y: cy + PH - 10, 'text-anchor': 'middle' }, p));
        ks.forEach((k, q) => { const v = f.v(D, k), xx = x0 + q * (bw + 4), ya = Math.min(y(v), y(0)), hh = Math.abs(y(v) - y(0));
          svg.append(s('rect', { x: xx, y: ya, width: bw, height: Math.max(1, hh), fill: colCfg(k), stroke: esAmp(k) ? COLP[p] : 'none', 'stroke-width': esAmp(k) ? 1.5 : 0, 'stroke-dasharray': esAmp(k) ? '4 2' : null }));
          const et = f.t === 'pct' ? fmt(v * 100, 1) : f.t === 'esc' ? String(v) : f.t === 'emp' ? fmt(v, 1) : f.t === 'ha' ? fmt(v, 1) : miles(v);
          svg.append(s('text', { x: xx + bw / 2, y: v >= 0 ? ya - 6 : ya + hh + 14, 'text-anchor': 'middle', 'font-size': bw < 30 ? 11 : 12, 'font-weight': 500, fill: T.tinta }, et));
          const hit = s('rect', { class: 'g-hit', x: xx - 2, y: cy + m.t - 10, width: bw + 4, height: PH - m.t - m.b + 10 });
          hit.addEventListener('mousemove', () => tip.mostrar(`<b>${nomCfg(k)}</b>${f.n}: ${fmtInd(v, f.t)}`, xx + bw / 2, ya)); hit.addEventListener('mouseleave', () => tip.ocultar());
          svg.append(hit); }); });
    });
  });
}

// ---------------- series de tiempo en paneles por familia, con la misma escala; original continua y ampliada punteada
export function panelesTiempo(D, sel, { titulo, bajada, valores, fmtV = usd, fmtEje = miles, paso = false, ymin, fuente = FUENTE6, refs, decision = true, nota, etiqueta = varTxt, leyenda } = {}) {
  const fams = famDe(sel), ser = sel.map(k => ({ k, v: valores(k) }));
  const datos = { cols: ['Año', ...sel.map(nomCfg)], filas: ANIOS.map((a, i) => [String(a), ...ser.map(x => x.v[i])]) };
  const nCols = w => w >= 900 ? Math.min(3, fams.length) : w >= 600 && fams.length > 1 ? 2 : 1, PH = w => w >= 900 ? 280 : 240;
  return figura({ titulo, bajada, fuente, datos, nota, leyenda: leyenda || leyendaVar(sel), alto: w => Math.ceil(fams.length / nCols(w)) * (PH(w) + 14) },
  ({ svg, w, tip }) => {
    const nc = nCols(w), gap = 30, pw = (w - gap * (nc - 1)) / nc, ph = PH(w);
    const todos = ser.flatMap(x => x.v).concat((refs ? fams.map(refs).filter(v => v !== null && v !== undefined) : []));
    const lo = ymin !== undefined ? ymin : Math.min(0, ...todos), hi = Math.max(0, ...todos) || 1;
    const y0 = scaleLinear().domain([lo, hi]).nice(4);
    fams.forEach((p, i) => {
      const cx = (i % nc) * (pw + gap), cy = Math.floor(i / nc) * (ph + 14), ks = ser.filter(x => x.k[0] === p);
      const etW = Math.max(...ks.map(x => ancho(etiqueta(x.k), 13, 500))) + 16;
      const m = { t: 40, b: 28, r: etW };
      const x = scaleLinear().domain([2027, 2051]).range([cx, cx + pw - m.r]), y = y0.copy().range([cy + ph - m.b, cy + m.t]);
      svg.append(s('text', { x: cx, y: cy + 16, 'font-size': 15, 'font-weight': 600, fill: T.tinta }, `${p}, ${NOMBRE_CORTO[p].toLowerCase()}`));
      bandaRegimen(svg, x, cy + m.t - 8, cy + ph - m.b, { texto: pw < 420 ? 'Régimen' : 'Régimen, 2042 a 2051' });
      ejeY(svg, y, cx, cx + pw - m.r, { fmtF: fmtEje, ticks: 4 });
      ejeXAnios(svg, x, cy + ph - m.b, ANIOS, { w: pw });
      if (decision && p !== 'C') marcaAnio(svg, x(2036), cy + m.t - 8, cy + ph - m.b, '', {});
      if (refs) { const rv = refs(p); if (rv !== null && rv !== undefined) { svg.append(s('line', { class: 'g-ref', x1: cx, x2: cx + pw - m.r, y1: y(rv), y2: y(rv) }));
        svg.append(s('text', { class: 'g-et', x: cx + pw - m.r, y: y(rv) - 5, 'text-anchor': 'end' }, `presupuesto ${miles(rv)}`)); } }
      ks.forEach(se => { const pts = se.v.map((v, j) => [x(ANIOS[j]), y(v)]);
        svg.append(s('path', { d: line().curve(paso ? curveStepAfter : curveLinear)(pts), fill: 'none', stroke: colCfg(se.k), 'stroke-width': 2.5, 'stroke-linejoin': 'round', 'stroke-dasharray': esAmp(se.k) ? '6 4' : null })); });
      const ets = ks.map(se => ({ se, y: y(se.v[24]) })); separar(ets, 17, cy + m.t, cy + ph - m.b);
      ets.forEach(e => { svg.append(s('circle', { cx: x(2051), cy: y(e.se.v[24]), r: 3.5, fill: colCfg(e.se.k), stroke: T.papel, 'stroke-width': 1.5 }));
        svg.append(s('text', { x: x(2051) + 8, y: e.y + 4, 'font-size': 13, 'font-weight': 500, fill: T.tinta }, etiqueta(e.se.k))); });
      // cursor del panel
      const guia = s('line', { y1: cy + m.t - 8, y2: cy + ph - m.b, stroke: T.tinta, 'stroke-width': 1, opacity: 0 }); svg.append(guia);
      const hit = s('rect', { class: 'g-hit', x: cx, y: cy + m.t - 8, width: pw - m.r, height: ph - m.b - m.t + 8 });
      hit.addEventListener('mousemove', ev => { const r = svg.getBoundingClientRect(), j = Math.max(0, Math.min(24, Math.round(x.invert(ev.clientX - r.left) - 2027))), xx = x(ANIOS[j]);
        guia.setAttribute('x1', xx); guia.setAttribute('x2', xx); guia.setAttribute('opacity', .5);
        tip.mostrar(`<b>${p}, ${ANIOS[j]}</b>` + ks.map(se => `<div class="f"><span><i style="background:${colCfg(se.k)}"></i>${etiqueta(se.k)}</span><span>${fmtV(se.v[j])}</span></div>`).join(''), xx, Math.min(...ks.map(se => y(se.v[j])))); });
      hit.addEventListener('mouseleave', () => { guia.setAttribute('opacity', 0); tip.ocultar(); });
      svg.append(hit);
    });
  });
}

// ---------------- dispersión: efectivo externo y hectáreas en uso frente al beneficio institucional
export function dispersionCfg(D, sel, { titulo, bajada } = {}) {
  const X = [{ n: 'Efectivo externo necesario', v: k => cfgP(D, k).ind.ext, f: usd, eje: miles }, { n: 'Hectáreas en uso', v: k => cfgU(D, k).usada, f: v => fmt(v, 2) + ' ha', eje: v => fmt(v, 0) + ' ha' }];
  const Y = k => cfgP(D, k).ind.bind;
  const datos = { cols: ['Configuración', 'Efectivo externo', 'Hectáreas en uso', 'Beneficio institucional descontado'], filas: sel.map(k => [nomCfg(k), X[0].v(k), X[1].v(k), Y(k)]) };
  return figura({ titulo, bajada, fuente: FUENTE6, datos, leyenda: leyendaVar(sel), alto: w => w >= 760 ? 340 : 2 * 320 },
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
      // flecha de la original a la ampliada de cada familia
      famDe(sel).forEach(p => { if (!sel.includes(p) || !sel.includes(p + 'a')) return;
        svg.append(s('line', { x1: x(ax.v(p)), y1: y(Y(p)), x2: x(ax.v(p + 'a')), y2: y(Y(p + 'a')), stroke: COLP[p], 'stroke-width': 1.25, opacity: .7 })); });
      const ets = [];
      sel.forEach(k => { const xx = x(ax.v(k)), yy = y(Y(k));
        svg.append(s('circle', { cx: xx, cy: yy, r: 8, fill: colCfg(k), stroke: esAmp(k) ? COLP[k[0]] : T.papel, 'stroke-width': 2, 'stroke-dasharray': esAmp(k) ? '3 2' : null }));
        ets.push({ k, x: xx, y: yy });
        const hit = s('circle', { class: 'g-hit', cx: xx, cy: yy, r: 14 });
        hit.addEventListener('mousemove', () => tip.mostrar(`<b>${nomCfg(k)}</b><div class="f"><span>${ax.n}</span><span>${ax.f(ax.v(k))}</span></div><div class="f"><span>Beneficio institucional</span><span>${usd(Y(k))}</span></div>`, xx, yy));
        hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
      // rótulos: a la derecha del punto; si se pisan, debajo
      const puestos = [];
      ets.sort((a, b) => a.y - b.y).forEach(e => { const t = cortoCfg(e.k), wt = ancho(t, 13, 500);
        const opciones = [[e.x + 12, e.y + 4, 'start'], [e.x - 12, e.y + 4, 'end'], [e.x, e.y + 22, 'middle'], [e.x, e.y - 14, 'middle']];
        const caja = ([tx, ty, an]) => { const a = an === 'start' ? tx : an === 'end' ? tx - wt : tx - wt / 2; return { a, b: a + wt, y0: ty - 12, y1: ty + 3 }; };
        const libre = o => { const c = caja(o); return c.a >= cx + 46 && c.b <= cx + pw && !puestos.some(q => c.a < q.b + 4 && c.b > q.a - 4 && c.y0 < q.y1 + 2 && c.y1 > q.y0 - 2); };
        const o = opciones.find(libre) || opciones[0]; puestos.push(caja(o));
        svg.append(s('text', { x: o[0], y: o[1], 'text-anchor': o[2], 'font-size': 13, 'font-weight': 500, fill: T.tinta }, t)); });
    });
  });
}

// ---------------- cambio de la original a la ampliada, en porcentaje, con la misma escala para las tres familias
export const IND_DIF = ['ext', 'inv', 'ventas', 'exc', 'treg', 'evit', 'vancj', 'e20', 'bind', 'emp', 'ha'];
export function difFamilias(D, fams, { titulo, bajada } = {}) {
  const inds = IND_DIF.map(indK);
  const filas = fams.flatMap(p => inds.map(f => { const o = f.v(D, p), a = f.v(D, p + 'a'), d = a - o; return { p, f, o, a, d, r: o ? d / Math.abs(o) : 0, m: esMarginal(d, o, f.t) }; }));
  const max = Math.max(.05, ...filas.map(x => Math.abs(x.r))) * 1.05;
  const datos = { cols: ['Indicador', ...fams.flatMap(p => [`${p} original`, `${p} ampliada`, `${p}: cambio %`])], filas: inds.map(f => [f.n, ...fams.flatMap(p => { const x = filas.find(z => z.p === p && z.f === f); return [x.o, x.a, x.r * 100]; })]) };
  const FH = 26;
  return figura({ titulo, bajada, fuente: FUENTE6, datos,
    leyenda: [...fams.map(p => ({ t: `${p}: cambio de la original a la ampliada`, color: COLP[p] })), { t: 'Dentro del umbral de materialidad: prácticamente igual', color: T.tinta3, tipo: 'hueco' }],
    alto: w => w >= 900 ? inds.length * FH + 56 : fams.length * (inds.length * FH + 56) },
  ({ svg, w, tip }) => {
    const nc = w >= 900 ? fams.length : 1, gap = 28, lab = w >= 900 ? 0 : Math.min(190, w * .44), pw0 = nc > 1 ? (w - 210 - gap * (nc - 1)) / nc : w - lab;
    if (nc > 1) inds.forEach((f, j) => svg.append(s('text', { x: 0, y: 46 + j * FH + 13, 'font-size': 13, fill: T.tinta }, f.n.replace(' necesario', '').replace(', puestos', ''))));
    fams.forEach((p, i) => {
      const cx = nc > 1 ? 210 + i * (pw0 + gap) : lab, cy = nc > 1 ? 0 : i * (inds.length * FH + 56), pw = pw0;
      const x = scaleLinear().domain([-max, max]).range([cx + 4, cx + pw - 4]);
      svg.append(s('text', { x: nc > 1 ? cx : 0, y: cy + 18, 'font-size': 15, 'font-weight': 600, fill: T.tinta }, `${p}, ${NOMBRE_CORTO[p].toLowerCase()}`));
      svg.append(s('line', { x1: x(0), x2: x(0), y1: cy + 30, y2: cy + 40 + inds.length * FH, stroke: T.tinta }));
      inds.forEach((f, j) => { const z = filas.find(q => q.p === p && q.f === f), yy = cy + 46 + j * FH;
        if (nc === 1) svg.append(s('text', { x: 0, y: yy + 13, 'font-size': 13, fill: T.tinta }, f.n.replace(' necesario', '').replace(', puestos', '')));
        const x0 = x(Math.min(0, z.r)), x1 = x(Math.max(0, z.r));
        svg.append(s('rect', { x: x0, y: yy + 2, width: Math.max(1.5, x1 - x0), height: 14, fill: z.m ? T.papel : COLP[p], stroke: z.m ? T.tinta3 : 'none', 'stroke-width': z.m ? 1.25 : 0 }));
        const t = z.m ? 'prácticamente igual' : pctCambio(z.d, z.o), der = z.r >= 0;
        svg.append(s('text', { x: der ? x1 + 6 : x0 - 6, y: yy + 14, 'text-anchor': der ? 'start' : 'end', 'font-size': 12, fill: z.m ? T.tinta2 : T.tinta, 'font-weight': z.m ? 400 : 500 }, t));
        const hit = s('rect', { class: 'g-hit', x: cx, y: yy, width: pw, height: FH - 2 });
        hit.addEventListener('mousemove', () => tip.mostrar(`<b>${p}: ${f.n}</b><div class="f"><span>Original</span><span>${fmtInd(z.o, f.t)}</span></div><div class="f"><span>Ampliada</span><span>${fmtInd(z.a, f.t)}</span></div><div class="f"><span>Diferencia</span><span>${difTxt(z.d, f.t)}</span></div>${z.m ? '<div>Prácticamente igual: dentro del umbral de materialidad.</div>' : ''}`, x1, yy));
        hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
    });
  });
}

// ---------------- filas por configuración: una fila por configuración elegida, agrupadas por familia
export const filasSel = sel => sel.map(k => ({ k, n: nomCfg(k), c: colCfg(k), amp: esAmp(k) }));
export const sumaReg = a => sum(a.slice(15)) / 10;
