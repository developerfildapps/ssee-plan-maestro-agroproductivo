// Originales y ampliadas: componentes que comparan las seis configuraciones con los mismos datos que usa el resto de la plataforma.
// Las originales se leen de D.base (proyecto.json sin cambios) y las ampliadas de D.am (ampliadas.json).
import { h, s, fmt, usd, usdS, pct, pp, state, ruta, ANIOS, PROPS, COLP, COLA, CONFIGS, nomCfg, colCfg, esAmp, epc, bloque, tabla, mas, prosa, lista, nota, seg, sum, acumular, estado, MES3, marginal, umbral, TXT_UMBRAL } from '../util.js';
import { figura, serieTiempo, scaleLinear, T, ancho } from '../graf.js';

export const FUENTE6 = 'Fuente: modelo del proyecto, caso central, dólares constantes. Mismo motor, mismo método de mano de obra y mismos escenarios para las seis configuraciones.';
export const cfgP = (D, k) => esAmp(k) ? D.am.props[k[0]] : D.base.props[k];
const resu = (D, k) => esAmp(k) ? D.am.escenarios.resumen[k[0]] : D.base.escenarios.resumen[k];
const usoT = (D, k) => D.am.territorio.uso[k];
const corto = k => `${k[0]} ${esAmp(k) ? 'ampl.' : 'orig.'}`;
const signo = (v, f) => (v > 0 ? '+' : v < 0 ? '−' : '') + f(Math.abs(v));
const DIAS_MES = 250 / 12;
const minus = t => t.charAt(0).toLowerCase() + t.slice(1);

// ---------------- indicadores de cada configuración, una sola definición para toda la página
export const IND = [
  { k: 'ext', n: 'Efectivo externo', t: 'usd', v: (D, k) => cfgP(D, k).ind.ext },
  { k: 'inv', n: 'Inversión acumulada 2027-2051', t: 'usd', v: (D, k) => cfgP(D, k).ind.inversion_total },
  { k: 'ct', n: 'Capital de trabajo acumulado', t: 'usd', v: (D, k) => sum(cfgP(D, k).anual.capital_trabajo) },
  { k: 'ventas', n: 'Facturación anual en régimen', t: 'usd', v: (D, k) => cfgP(D, k).ind.ventas_reg },
  { k: 'exc', n: 'Excedente operativo anual en régimen', t: 'usd', v: (D, k) => cfgP(D, k).ind.excedente_reg },
  { k: 'vancj', n: 'VAN monetario', t: 'usd', v: (D, k) => cfgP(D, k).ind.vancj },
  { k: 'e20', n: 'VAN económico', t: 'usd', v: (D, k) => cfgP(D, k).ind.e20 },
  { k: 'bind', n: 'Beneficio institucional descontado', t: 'usd', v: (D, k) => cfgP(D, k).ind.bind },
  { k: 'treg', n: 'Transferencia anual en régimen', t: 'usd', v: (D, k) => cfgP(D, k).ind.treg },
  { k: 'T51', n: 'Transferencias acumuladas 2027-2051', t: 'usd', v: (D, k) => cfgP(D, k).ind.T51 },
  { k: 'evit', n: 'Autoconsumo anual en régimen', t: 'usd', v: (D, k) => cfgP(D, k).ind.evit },
  { k: 'cobT', n: 'Cobertura del gasto en régimen', t: 'pct', v: (D, k) => cfgP(D, k).ind.cobT },
  { k: 'cob41', n: 'Cobertura acumulada 2027-2041', t: 'pct', v: (D, k) => cfgP(D, k).ind.cob41 },
  { k: 'prim', n: 'Primera transferencia', t: 'anio', v: (D, k) => cfgP(D, k).ind.prim },
  { k: 'emp', n: 'Empleo contratado, puestos equivalentes', t: 'emp', v: (D, k) => cfgP(D, k).ind.emp },
  { k: 'ha', n: 'Superficie en uso en régimen', t: 'ha', v: (D, k) => usoT(D, k).usada },
  { k: 'pha', n: 'Parte del predio en uso', t: 'pct', v: (D, k) => usoT(D, k).pct_predio },
  { k: 'rob', n: 'Escenarios adversos en que cumple todos los criterios', t: 'esc', v: (D, k) => resu(D, k).cumplen_todos },
];
export const valorI = (x, t) => t === 'usd' ? usd(x) : t === 'pct' ? pct(x) : t === 'anio' ? String(x) : t === 'emp' ? fmt(x, 1) : t === 'ha' ? `${fmt(x, 2)} ha` : t === 'esc' ? `${x} de 23` : fmt(x);
const difI = (d, t, base) => {
  if (t === 'usd') return usdS(d);
  if (t === 'pct') return pp(d);
  if (t === 'anio') return d === 0 ? 'igual' : `${d > 0 ? '+' : '−'}${Math.abs(d)} ${Math.abs(d) === 1 ? 'año' : 'años'}`;
  if (t === 'ha') return signo(d, x => fmt(x, 2) + ' ha');
  if (t === 'emp') return signo(d, x => fmt(x, 1));
  if (t === 'esc') return d === 0 ? 'igual' : signo(d, x => String(x));
  return signo(d, x => fmt(x));
};
// diferencia con criterio de materialidad: el valor exacto se conserva y se aclara cuando no cambia una elección
const TIPO_M = { usd: 'usd', pct: 'pct', emp: 'emp', ha: 'ha' };
const difM = (d, t, base) => TIPO_M[t] && marginal(d, base, TIPO_M[t]) && Math.abs(d) > 1e-9 ? `${difI(d, t, base)}, prácticamente igual` : Math.abs(d) <= 1e-9 && TIPO_M[t] ? 'igual' : difI(d, t, base);
const usdM = (d, base) => marginal(d, base) ? (Math.abs(d) < 0.5 ? 'igual' : `${usdS(d)}, prácticamente igual`) : usdS(d);
const difP = (d, base, t) => (t === 'usd' || t === 'ha' || t === 'emp') && Math.abs(base) > 1e-9 ? signo(d / Math.abs(base) * 100, x => fmt(x, 1) + ' %') : '';

// ---------------- banda que avisa la variante en vista, para las páginas de una sola configuración
export function bandaVariante(D) {
  if (D.variante !== 'a') return null;
  return h('div', { class: 'banda-var', role: 'note' }, epc(state.p + 'a'),
    h('p', { style: 'margin:0' }, `Variante ampliada de ${state.p}, con ${D.am.meta.familias[state.p].resumen} `, h('a', { href: ruta('estrategias', { v: 'originales-ampliadas' }) }, 'Qué cambia y con qué criterio se eligió'), '.'));
}

// aviso para las páginas que muestran las tres estrategias a la vez
export function avisoAmpliadas(D, pagina) {
  if (D.variante !== 'a') return null;
  return h('div', { class: 'banda-var', role: 'note' }, epc(state.p + 'a'),
    h('p', { style: 'margin:0' }, 'Esta página muestra las tres ampliadas. ', h('a', { href: `#/${pagina}?p=${state.p}&var=original` }, 'Ver las originales'), '.'));
}

// ---------------- comparador de las seis configuraciones
export function comparador(D) {
  const AM = D.am, M = AM.meta;
  let sel = [state.p, state.p + 'a'];
  const chips = h('div', { class: 'chips6', role: 'group', 'aria-label': 'Configuraciones que se comparan' });
  const marcar = () => chips.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(sel.includes(b.dataset.k))));
  const cambiar = nuevo => { sel = CONFIGS.filter(k => nuevo.includes(k)); marcar(); pintar(); };
  chips.append(h('span'), h('span', { class: 'fh' }, 'Original'), h('span', { class: 'fh' }, 'Ampliada'));
  PROPS.forEach(p => { chips.append(h('span', { class: 'fh' }, p));
    [p, p + 'a'].forEach(k => chips.append(h('button', { type: 'button', 'data-k': k, 'aria-pressed': 'false', 'aria-label': `Comparar ${nomCfg(k)}`,
      onclick: () => cambiar(sel.includes(k) ? (sel.length > 1 ? sel.filter(x => x !== k) : sel) : [...sel, k]) }, epc(k), nomCfg(k)))); });
  const presets = h('div', { class: 'presets', role: 'group', 'aria-label': 'Comparaciones frecuentes' },
    ...PROPS.map(p => h('button', { type: 'button', onclick: () => cambiar([p, p + 'a']) }, `${p}: original y ampliada`)),
    h('button', { type: 'button', onclick: () => cambiar(['A', 'B', 'C']) }, 'Las tres originales'),
    h('button', { type: 'button', onclick: () => cambiar(['Aa', 'Ba', 'Ca']) }, 'Las tres ampliadas'),
    h('button', { type: 'button', onclick: () => cambiar(CONFIGS) }, 'Las seis'));
  const tablaEl = h('div'), figEl = h('div');
  let serie = 'transferencia';
  const SERIES = [
    { k: 'transferencia', t: 'Transferencia', bajada: 'Transferencia anual al seminario, en dólares por año.', v: (D, k) => cfgP(D, k).anual.transferencia, f: usd },
    { k: 'aporte', t: 'Aporte acumulado', bajada: 'Aporte acumulado de la Orden, en dólares.', v: (D, k) => acumular(cfgP(D, k).anual.aporte_externo), f: usd, paso: true },
    { k: 'autoconsumo', t: 'Autoconsumo', bajada: 'Alimentos propios que consume el seminario, a precio de compra, en dólares por año.', v: (D, k) => cfgP(D, k).anual.autoconsumo, f: usd },
    { k: 'cobertura', t: 'Cobertura', bajada: 'Cobertura anual del gasto del seminario.', v: (D, k) => cfgP(D, k).anual.cobertura, f: x => pct(x), eje: x => fmt(x * 100, 0) + ' %' },
    { k: 'uso', t: 'Hectáreas en uso', bajada: 'Superficie en uso dentro del lindero medido, en hectáreas. No incluye el lote anexado de C.', v: (D, k) => usoT(D, k).total_anual, f: x => fmt(x, 1) + ' ha', eje: x => fmt(x, 0) },
    { k: 'empleo', t: 'Empleo', bajada: 'Puestos contratados equivalentes de 250 jornales por año.', v: (D, k) => cfgP(D, k).anual.empleo, f: x => fmt(x, 1), eje: x => fmt(x, 0) }];
  const segS = seg(SERIES.map(x => ({ k: x.k, t: x.t })), serie, k => { serie = k; pintarFig(); }, 'Serie del gráfico');
  function pintarFig() {
    const S = SERIES.find(x => x.k === serie);
    figEl.replaceChildren(serieTiempo({ titulo: tituloSerie(D, S, sel), bajada: S.bajada, fmtV: S.f, fmtEje: S.eje, decision: 'AB', fuente: FUENTE6,
      series: sel.map(k => ({ nombre: nomCfg(k), etiqueta: nomCfg(k), corto: corto(k), valores: S.v(D, k), color: colCfg(k), ancho: esAmp(k) ? 2.5 : 2.5, guion: esAmp(k), paso: S.paso })) }));
  }
  function pintar() {
    const dos = sel.length === 2;
    const cols = [{ t: 'Indicador' }, ...sel.map(k => ({ t: nomCfg(k), n: 1 })), ...(dos ? [{ t: `${corto(sel[1])} menos ${corto(sel[0])}`, n: 1 }, { t: '%', n: 1 }] : [])];
    const filas = IND.map(I => { const vals = sel.map(k => I.v(D, k)); const d = dos ? vals[1] - vals[0] : null;
      return [I.n, ...vals.map(x => valorI(x, I.t)), ...(dos ? [difM(d, I.t, vals[0]), TIPO_M[I.t] && marginal(d, vals[0], TIPO_M[I.t]) ? '' : difP(d, vals[0], I.t)] : [])]; });
    tablaEl.replaceChildren(tabla(cols, filas, { caption: `Indicadores de ${sel.map(nomCfg).join(', ')}, caso central` }),
      h('p', { class: 'chico' }, 'El modelo no lleva un balance patrimonial. La inversión acumulada y el capital de trabajo muestran cuánto capital queda invertido en la explotación. Robustez: política adaptativa, 23 escenarios adversos comunes. ' + TXT_UMBRAL));
    pintarFig();
  }
  marcar(); pintar();

  // respuestas por familia: qué se gana y qué se arriesga al pasar a la ampliada
  const OA = AM.orig_amp, SV = AM.sensibilidades;
  const peores = p => AM.sensibilidades.lista.filter(x => x.aplica.includes(p)).filter(x => {
    const o = SV.valores[p][x.k].bind, a = SV.valores[p + 'a'][x.k].bind; return a - o < -umbral(o); }).map(x => minus(x.n));
  const I0 = p => D.base.props[p].ind;
  const resp = [
    ['Efectivo externo adicional', p => usdM(OA[p].capital, I0(p).ext)],
    ['Hectáreas adicionales en uso', p => signo(OA[p].ha, x => fmt(x, 2) + ' ha')],
    ['Beneficio institucional adicional', p => usdM(OA[p].bind, I0(p).bind)],
    ['VAN monetario adicional', p => usdM(OA[p].vancj, I0(p).vancj)],
    ['VAN económico adicional', p => usdM(OA[p].e20, I0(p).e20)],
    ['Transferencia anual adicional en régimen', p => usdM(OA[p].transferencia, I0(p).treg)],
    ['Autoconsumo anual adicional en régimen', p => usdM(OA[p].evit, I0(p).evit)],
    ['Empleo adicional, puestos equivalentes', p => marginal(OA[p].empleo, 0, 'emp') ? `${signo(OA[p].empleo, x => fmt(x, 1))}, prácticamente igual` : signo(OA[p].empleo, x => fmt(x, 1))],
    ['Primer año con beneficio adicional', p => OA[p].beneficio_desde ? String(OA[p].beneficio_desde) : 'sin beneficio adicional'],
    ['Beneficio adicional por dólar de efectivo adicional', p => marginal(OA[p].capital, I0(p).ext) ? 'mismo efectivo que la original' : OA[p].por_dolar ? usd(OA[p].por_dolar, 2) : 'pide menos efectivo que la original'],
    ['Escenarios en que cumple todos los criterios', p => `${D.base.escenarios.resumen[p].cumplen_todos} → ${AM.escenarios.resumen[p].cumplen_todos} de 23`],
    ['Escenarios comunes en que supera a la original, plan fijo', p => { const g = AM.sensibilidades.gana[p]; return `${g.supera} de 23${g.igual ? `; prácticamente igual en ${g.igual}` : ''}${g.debajo ? `; por debajo en ${g.debajo}` : ''}`; }],
    ['Escenarios comunes en que pide más efectivo externo, plan fijo', p => { const F = AM.sensibilidades.fijo_comunes, d = Object.keys(F[p]).map(k => [F[p + 'a'][k].ext - F[p][k].ext, F[p][k].ext]).filter(([x, b]) => x > umbral(b)).map(([x]) => x);
      return d.length ? `${d.length} de 23, hasta ${usd(Math.max(...d))} más` : 'ninguno por encima del umbral'; }]];
  const tablaResp = tabla([{ t: 'De la original a la ampliada', w: '44%' }, ...PROPS.map(p => ({ t: p, n: 1 }))], resp.map(([n, fn]) => [n, ...PROPS.map(p => fn(p))]),
    { caption: 'Diferencias de cada ampliada respecto de su original, caso central' });
  const riesgos = h('dl', { class: 'dl-filas compacta' }, PROPS.flatMap(p => { const l = peores(p);
    return [h('dt', {}, `${p} ampliada queda por debajo de su original si`), h('dd', {}, l.length ? l.join('; ') + '.' : 'Ninguno de los casos propios la deja por debajo.')]; }));

  const supu = tabla([{ t: 'Supuesto' }, { t: 'Valor' }, { t: 'Estado' }, { t: 'Respaldo' }],
    M.supuestos.map(x => [x.n, x.v, x.estado === 'confirmado' ? estado('', 'Confirmado') : estado('pend', 'Pendiente de validación'), x.fuente]), { caption: 'Supuestos de las ampliadas' });

  return bloque('originales-ampliadas', 'Originales y ampliadas',
    prosa('Cada estrategia tiene dos configuraciones. La original es la aprobada, con la rotación del maní en A y C. La ampliada usa más tierra del predio con el mismo motor, el mismo método de mano de obra, la misma política de transferencias y los mismos 23 escenarios adversos.',
      M.criterio.regla, M.criterio.no_superior),
    h('dl', { class: 'dl-filas' }, PROPS.flatMap(p => [h('dt', {}, h('span', { style: 'display:flex;gap:10px;align-items:flex-start' }, epc(p + 'a'), `${p} ampliada`)),
      h('dd', {}, lista(M.familias[p].cambios), h('p', { class: 'chico' }, M.familias[p].porque))])),
    h('h3', { style: 'margin:var(--e6) 0 var(--e3)' }, 'Comparar configuraciones'),
    h('p', { class: 'chico', style: 'margin:0 0 var(--e3)' }, 'Elegí dos configuraciones para ver la diferencia, o más para verlas lado a lado.'),
    chips, presets, tablaEl, h('div', { style: 'margin:0 0 var(--e3)' }, segS), figEl,
    h('h3', { style: 'margin:var(--e6) 0 var(--e3)' }, 'Qué se gana y qué se arriesga con cada ampliada'),
    tablaResp,
    h('h4', { style: 'margin:var(--e5) 0 var(--e3)' }, 'Riesgos adicionales: casos propios en que la ampliada queda por debajo'),
    riesgos,
    h('p', { class: 'chico' }, 'Casos calculados con el plan fijo. Se listan solo las diferencias por encima del umbral de materialidad. El detalle está en Riesgos, en las sensibilidades propias de las ampliadas.'),
    nota('', h('b', {}, 'Otra ampliación evaluada. '), M.criterio.descartada),
    mas('Supuestos confirmados y pendientes de validación', supu,
      h('p', { class: 'chico' }, 'Las validaciones de las ampliadas están en Implementación, con la variante ampliada elegida.')));
}
function tituloSerie(D, S, sel) {
  if (sel.length !== 2 || sel[0][0] !== sel[1][0]) return `${S.t}: ${sel.map(nomCfg).join(', ')}`;
  const [o, a] = sel, vo = S.v(D, o), va = S.v(D, a), dr = sum(va.slice(15)) / 10 - sum(vo.slice(15)) / 10;
  if (S.k === 'uso') return `La ampliada de ${o[0]} usa ${fmt(va[24] - vo[24], 2)} ha más desde ${2027 + va.findIndex((x, i) => x - vo[i] > 0.5)}`;
  if (S.k === 'aporte') return marginal(va[24] - vo[24], vo[24]) ? `La ampliada de ${o[0]} pide prácticamente el mismo aporte de la Orden que la original` : `La ampliada de ${o[0]} pide ${usd(Math.abs(va[24] - vo[24]))} ${va[24] >= vo[24] ? 'más' : 'menos'} de aporte de la Orden`;
  const base = sum(vo.slice(15)) / 10;
  if (S.k === 'cobertura' ? marginal(dr, base, 'pct') : S.k === 'empleo' ? marginal(dr, base, 'emp') : marginal(dr, base)) return `${S.t}: en régimen la ampliada de ${o[0]} es prácticamente igual a la original`;
  return `${S.t} en régimen: la ampliada de ${o[0]} ${dr > 0 ? 'suma' : 'resta'} ${S.f(Math.abs(dr))} por año frente a la original`;
}

// ---------------- uso del territorio de las seis configuraciones
const CATC = { agricola: '#E2CC85', agroforestal: '#86A36F', forestal: '#B59A52', pecuaria: '#86B6D1', infraestructura: '#7A7F78' };
export function usoTerritorio(D) {
  const U = D.am.territorio.uso, R = D.am.territorio.resto, CN = D.am.territorio.categorias, cats = Object.keys(CN);
  const filas = [
    ...cats.map(c => [CN[c], ...CONFIGS.map(k => fmt(U[k].categorias[c], 2))]),
    { cls: 'total', c: ['En uso dentro del lindero medido', ...CONFIGS.map(k => fmt(U[k].usada, 2))] },
    ['Parte del predio de 106,98 ha', ...CONFIGS.map(k => pct(U[k].pct_predio))],
    ['Parte de las clases productivas del modelo', ...CONFIGS.map(k => pct(U[k].pct_clases))],
    ['Libre en las clases productivas, reserva para expansión', ...CONFIGS.map(k => fmt(U[k].libre_total, 2))],
    ['En descanso de la rotación, incluido arriba', ...CONFIGS.map(k => fmt(U[k].descanso_anual[24], 2))],
    ['Lote anexado, fuera del lindero', ...CONFIGS.map(k => U[k].anexo ? fmt(U[k].anexo, 0) : '0')]];
  const fig = figura({ titulo: `Las ampliadas usan entre ${fmt(Math.min(...PROPS.map(p => U[p + 'a'].usada - U[p].usada)), 0)} y ${fmt(Math.max(...PROPS.map(p => U[p + 'a'].usada - U[p].usada)), 0)} ha más que sus originales, todas en tierra agrícola y agroforestal`,
    bajada: 'Hectáreas en uso en régimen por categoría, dentro del lindero medido de 106,98 ha.', fuente: FUENTE6, alto: w => CONFIGS.length * (w < 560 ? 46 : 38) + 36,
    leyenda: cats.map(c => ({ t: CN[c], color: CATC[c] })),
    datos: { cols: ['Configuración', ...cats.map(c => CN[c]), 'Total'], filas: CONFIGS.map(k => [nomCfg(k), ...cats.map(c => U[k].categorias[c]), U[k].usada]) } },
  ({ svg, w, tip }) => {
    const angosto = w < 560, lab = angosto ? 0 : 120, fh = angosto ? 46 : 38, max = Math.ceil(Math.max(...CONFIGS.map(k => U[k].usada)) / 5) * 5;
    const x = scaleLinear().domain([0, max]).range([lab, w - 70]);
    [0, 10, 20, 30, 40].filter(v => v <= max).forEach(v => { svg.append(s('line', { x1: x(v), x2: x(v), y1: 4, y2: CONFIGS.length * fh + 4, stroke: v ? T.piedra2 : T.tinta }));
      svg.append(s('text', { class: 'g-et', x: x(v), y: CONFIGS.length * fh + 22, 'text-anchor': 'middle' }, `${v} ha`)); });
    CONFIGS.forEach((k, i) => { const y = i * fh + (angosto ? 20 : 8); let acc = 0;
      svg.append(s('text', { x: 0, y: angosto ? y - 5 : y + 14, 'font-size': 13, 'font-weight': esAmp(k) ? 600 : 400, fill: T.tinta }, nomCfg(k)));
      cats.forEach(c => { const v = U[k].categorias[c]; if (v <= 0) return;
        svg.append(s('rect', { x: x(acc), y, width: Math.max(0, x(acc + v) - x(acc) - 1), height: 20, fill: CATC[c] })); acc += v; });
      svg.append(s('rect', { x: x(0), y, width: x(acc) - x(0), height: 20, fill: 'none', stroke: colCfg(k), 'stroke-width': 2, 'stroke-dasharray': esAmp(k) ? '4 3' : null }));
      svg.append(s('text', { x: x(acc) + 8, y: y + 15, 'font-size': 13, fill: T.tinta, 'font-weight': 500 }, `${fmt(U[k].usada, 1)} ha`));
      const hit = s('rect', { class: 'g-hit', x: 0, y: y - 4, width: w, height: fh - 6 });
      hit.addEventListener('mousemove', () => tip.mostrar(`<b>${nomCfg(k)}</b>${cats.map(c => `<div class="f"><span>${CN[c]}</span><span>${fmt(U[k].categorias[c], 2)} ha</span></div>`).join('')}<div class="f"><span>Total</span><span>${fmt(U[k].usada, 2)} ha</span></div>`, x(acc), y));
      hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
  });
  let p = state.p;
  const evo = h('div');
  const pintarEvo = () => { const o = U[p], a = U[p + 'a'];
    evo.replaceChildren(serieTiempo({ titulo: `${p}: la ampliada llega a ${fmt(a.total_anual[24], 1)} ha en uso; ${fmt(a.plena_anual[24], 1)} ha en plena producción y ${fmt(a.descanso_anual[24], 1)} ha en descanso`,
      bajada: 'Hectáreas en uso cada año: implantadas en total y en plena producción. Las plantaciones jóvenes de guadua, café y cacao están implantadas antes de producir a pleno. El descanso de la rotación está implantado y no produce.',
      fmtV: x => fmt(x, 1) + ' ha', fmtEje: x => fmt(x, 0), decision: false, fuente: FUENTE6, ymin: 0,
      series: [{ nombre: `${p} original, implantada`, etiqueta: 'original, implantada', corto: 'orig. impl.', valores: o.total_anual, color: COLP[p], ancho: 2.5 },
        { nombre: `${p} original, plena producción`, etiqueta: 'original, plena', corto: 'orig. plena', valores: o.plena_anual, color: COLP[p], ancho: 1.5 },
        { nombre: `${p} ampliada, implantada`, etiqueta: 'ampliada, implantada', corto: 'ampl. impl.', valores: a.total_anual, color: COLA[p], ancho: 2.5, guion: true },
        { nombre: `${p} ampliada, plena producción`, etiqueta: 'ampliada, plena', corto: 'ampl. plena', valores: a.plena_anual, color: COLA[p], ancho: 1.5, guion: true }] })); };
  pintarEvo();
  return bloque('uso-territorio', 'Uso del territorio en las seis configuraciones',
    prosa(`El lindero medido tiene ${fmt(D.territorio.total_ha, 2)} ha. Las clases productivas del modelo suman ${fmt(U.A.clases_productivas, 2)} ha. El resto es bosque del bloque sur que se conserva (${fmt(R.bosque, 2)} ha), laderas muy fuertes sin intervención (${fmt(R.proteccion, 2)} ha), el núcleo con sus servicios (${fmt(R.existente, 2)} ha) y franjas de riberas y de vegetación secundaria que el modelo no asigna (${fmt(R.fuera_clases, 2)} ha).`,
      'Cada hectárea se cuenta una vez. El descanso de la rotación del norte está dentro de la superficie agrícola. El fréjol intercalado en el maíz no suma superficie. El café y el cacao bajo sombra cuentan la superficie de la plantación.'),
    fig,
    tabla([{ t: 'Hectáreas en régimen' }, ...CONFIGS.map(k => ({ t: nomCfg(k), n: 1 }))], filas, { caption: 'Uso del territorio por categoría y configuración, régimen' }),
    h('div', { style: 'margin:var(--e5) 0 var(--e3)' }, seg(PROPS.map(q => ({ k: q, t: `Estrategia ${q}` })), p, q => { p = q; pintarEvo(); }, 'Estrategia del gráfico')),
    evo);
}

// ---------------- cambios por actividad entre la original y la ampliada de una familia
const TIPO = { nueva: 'Nueva', ampliada: 'Ampliada', reducida: 'Reducida', eliminada: 'Sale del plan', 'sin cambio de escala': 'Misma escala' };
export function cambios(D) {
  let p = state.p; const cont = h('div');
  const PDEF = D.productos_def, ADEF = { ...D.base.actividades_def, ...D.am.actividades_def };
  const pintar = () => {
    const C = D.am.cambios[p], o = D.base.props[p], a = D.am.props[p];
    const n2 = x => fmt(x, 2), sa = (x, f = n2) => `${f(x.o)} → ${f(x.a)}`;
    const acts = tabla([{ t: 'Actividad y motivo', w: '30%' }, { t: 'Cambio' }, { t: 'Superficie en régimen (ha)', n: 1 }, { t: 'Jornales por año', n: 1 }, { t: 'Costo por año', n: 1 }, { t: 'Ingreso por año', n: 1 }, { t: 'Inversión 2027-2051', n: 1 }, { t: 'Desde', n: 1 }],
      C.actividades.map(x => [h('span', {}, h('a', { href: ruta('actividad/' + x.a) }, x.n), h('small', { class: 'chico', style: 'display:block;margin-top:2px' }, x.motivo)), TIPO[x.tipo], sa(x.superficie), sa(x.jornales, v => fmt(v)), sa(x.costo, v => usd(v)), sa(x.ingreso, v => usd(v)), sa(x.inversion, v => usd(v)),
        x.inicio.a ? (x.estabiliza ? `${x.inicio.a}; plena en ${x.estabiliza}` : x.a === 'DES' ? `${x.inicio.a}; no produce` : String(x.inicio.a)) : 'sale del plan']), { caption: `Actividades que cambian entre ${p} original y ${p} ampliada, promedio de 2042 a 2051` });
    const prods = tabla([{ t: 'Producto' }, { t: 'Producción', n: 1 }, { t: 'Autoconsumo', n: 1 }, { t: 'Uso interno', n: 1 }, { t: 'Venta', n: 1 }, { t: 'Ingreso por año', n: 1 }],
      C.productos.map(x => { const d = PDEF[x.q] || { n: x.q, u_txt: '' }, u = d.u_txt || d.u || '';
        return [`${d.n}${u ? ` (${u})` : ''}`, sa(x.produccion, v => fmt(v)), sa(x.autoconsumo, v => fmt(v)), sa(x.uso_interno, v => fmt(v)), sa(x.venta, v => fmt(v)), sa(x.ingreso, v => usd(v))]; }),
      { caption: `Productos que cambian entre ${p} original y ${p} ampliada, promedio anual de 2042 a 2051` });
    const sinCambio = Object.keys(o.actividades).filter(k => !C.actividades.some(x => x.a === k) && o.actividades[k].nivel_reg > 0).map(k => ADEF[k] ? ADEF[k].n : k);
    cont.replaceChildren(acts, prods,
      h('p', { class: 'chico' }, `Sin cambio entre las dos: ${sinCambio.map(minus).join(', ')}.`),
      nota('', h('b', {}, 'Agua. '), 'Los cultivos que agregan las ampliadas son de secano. La demanda de riego y el balance mensual de agua son los mismos de la original.'));
  };
  pintar();
  return bloque('cambios-ampliada', 'Qué cambia en la ampliada',
    prosa('Las tablas comparan la original y la ampliada de la estrategia elegida. Las granjas, la guadua, la agroindustria y el rodeo no cambian. Cambian la rotación del bloque norte, el café con manejo técnico de A y B y el arroz del borde del bajo, y lo que esas actividades mueven en el resto del sistema.'),
    h('div', { style: 'margin:0 0 var(--e4)' }, seg(PROPS.map(q => ({ k: q, t: `Estrategia ${q}` })), p, q => { p = q; pintar(); }, 'Estrategia de las tablas')), cont);
}

// ---------------- trabajo con definiciones homogéneas
export function trabajo(D) {
  const TR = D.am.trabajo.series, MET = D.am.trabajo.metodos, MR = D.am.trabajo.metodos_res, Y = 20, REGI = a => sum(a.slice(15)) / 10;
  const filas = [
    ['Jornales requeridos por año, campo, granjas y venta', k => fmt(REGI(TR[k].requeridos))],
    ['Jornales de las siete personas de la Orden', k => fmt(REGI(TR[k].orden))],
    ['Jornales contratados por día de trabajo', k => fmt(REGI(TR[k].contratados))],
    ['Jornales del personal comercial', k => fmt(REGI(TR[k].comercial))],
    ['Puestos contratados equivalentes, de 250 jornales', k => fmt(REGI(TR[k].puestos), 1)],
    ['Mes de mayor demanda, jornales de campo y granjas', k => `${fmt(Math.max(...TR[k].pico_total.slice(15)))} en ${MES3[TR[k].mes_pico[Y] - 1]}`],
    ['Mes de mayor contratación, jornales contratados', k => fmt(Math.max(...TR[k].pico_contratado.slice(15)))],
    ['Puestos equivalentes en el mes de mayor contratación', k => fmt(Math.max(...TR[k].pico_contratado.slice(15)) / DIAS_MES, 1)],
    ['Costo monetario de la mano de obra por año', k => usd(REGI(TR[k].costo_monetario))],
    ['Costo económico, con el trabajo de la Orden a USD 20', k => usd(REGI(TR[k].costo_economico))]];
  const t1 = tabla([{ t: 'Promedio de 2042 a 2051' }, ...CONFIGS.map(k => ({ t: nomCfg(k), n: 1 }))], filas.map(([n, fn]) => [n, ...CONFIGS.map(fn)]), { caption: 'Mano de obra de las seis configuraciones, definiciones homogéneas' });
  let ind = 'bind';
  const IND_M = [{ k: 'bind', t: 'Beneficio institucional' }, { k: 'ext', t: 'Efectivo externo' }, { k: 'vancj', t: 'VAN monetario' }, { k: 'e20', t: 'VAN económico' }];
  const t2 = h('div');
  const pintarT2 = () => t2.replaceChildren(tabla([{ t: 'Forma de contratar' }, ...CONFIGS.map(k => ({ t: nomCfg(k), n: 1 }))],
    MET.map(m => [h('span', {}, m.n, h('small', { class: 'chico', style: 'display:block' }, m.que)), ...CONFIGS.map(k => usd(MR[k][m.k][ind]))]),
    { caption: `${IND_M.find(x => x.k === ind).t} según la forma de contratar` }));
  pintarT2();
  let p = state.p; const mes = h('div');
  const pintarMes = () => { const o = TR[p].mensual_reg, a = TR[p + 'a'].mensual_reg, cap = TR[p].capacidad_orden_mes[Y];
    mes.replaceChildren(figura({ titulo: `${p} en 2047: la ampliada pide hasta ${fmt(Math.max(...a.contratado.map((v, i) => v - o.contratado[i])))} jornales contratados más en un mes`,
      bajada: `Jornales de campo y granjas por mes en 2047. Barras: original y ampliada. Línea: los ${fmt(cap)} jornales por mes que cubren las siete personas de la Orden; el resto se contrata.`, fuente: FUENTE6, alto: 300,
      leyenda: [{ t: `${p} original`, color: COLP[p] }, { t: `${p} ampliada`, color: COLA[p] }, { t: 'Capacidad de la Orden', color: T.tinta, tipo: 'linea' }],
      datos: { cols: ['Mes', 'Original', 'Ampliada', 'Contratados original', 'Contratados ampliada'], filas: MES3.map((m, i) => [m, o.total[i], a.total[i], o.contratado[i], a.contratado[i]]) } },
    ({ svg, w, tip }) => {
      const H = 300, mb = 28, mt = 14, x0 = 44, bw = (w - x0 - 8) / 12, max = Math.max(...a.total, ...o.total, cap) * 1.08;
      const y = scaleLinear().domain([0, max]).range([H - mb, mt]).nice();
      y.ticks(4).forEach(v => { svg.append(s('line', { x1: x0, x2: w - 8, y1: y(v), y2: y(v), stroke: v ? T.piedra2 : T.tinta })); svg.append(s('text', { class: 'g-et', x: x0 - 6, y: y(v) + 4, 'text-anchor': 'end' }, fmt(v))); });
      MES3.forEach((m, i) => { const xx = x0 + i * bw;
        [[o.total[i], COLP[p], 0], [a.total[i], COLA[p], 1]].forEach(([v, c, j]) => svg.append(s('rect', { x: xx + bw * .14 + j * bw * .37, y: y(v), width: bw * .34, height: y(0) - y(v), fill: c })));
        svg.append(s('text', { class: 'g-et', x: xx + bw / 2, y: H - 8, 'text-anchor': 'middle' }, w < 560 ? m[0] : m));
        const hit = s('rect', { class: 'g-hit', x: xx, y: mt, width: bw, height: H - mb - mt });
        hit.addEventListener('mousemove', () => tip.mostrar(`<b>${m} de 2047</b><div class="f"><span>Original</span><span>${fmt(o.total[i])} jornales</span></div><div class="f"><span>Ampliada</span><span>${fmt(a.total[i])} jornales</span></div><div class="f"><span>Contratados, original</span><span>${fmt(o.contratado[i])}</span></div><div class="f"><span>Contratados, ampliada</span><span>${fmt(a.contratado[i])}</span></div>`, xx + bw / 2, y(a.total[i])));
        hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
      svg.append(s('line', { x1: x0, x2: w - 8, y1: y(cap), y2: y(cap), stroke: T.tinta, 'stroke-width': 2 }));
    })); };
  pintarMes();
  const leg = MR.A.compartido_legal, legA = MR.Aa.compartido_legal;
  return bloque('trabajo', 'Trabajo con definiciones homogéneas',
    prosa('Las seis configuraciones usan el mismo método: las siete personas de la Orden cubren hasta 1.650 jornales de campo y granjas por año, el resto se paga por día trabajado a USD 20 y el personal comercial tiene sueldo anual. Un puesto equivalente son 250 jornales por año. No es una cantidad de personas: el mismo trabajo puede repartirse entre más personas con menos días cada una.',
      'El mes de mayor contratación es el que más pesa en la caja y en la búsqueda de personal. Se informa en jornales y en puestos equivalentes de un mes, con 20,8 días por puesto.'),
    t1,
    h('div', { style: 'margin:var(--e5) 0 var(--e3)' }, seg(PROPS.map(q => ({ k: q, t: `Estrategia ${q}` })), p, q => { p = q; pintarMes(); }, 'Estrategia del gráfico mensual')),
    mes,
    h('h3', { style: 'margin:var(--e6) 0 var(--e3)' }, 'Sensibilidad a la forma de contratar'),
    prosa(`Con contratos permanentes con las cargas de ley el beneficio institucional baja con fuerza en las seis configuraciones. En A pasa de ${usd(MR.A.anterior.bind)} a ${usd(leg.bind)} en la original y de ${usd(MR.Aa.anterior.bind)} a ${usd(legA.bind)} en la ampliada. Es un riesgo que comparten todas: no es una ventaja ni una desventaja de la ampliada.`),
    h('div', { style: 'margin:0 0 var(--e3)' }, seg(IND_M, ind, k => { ind = k; pintarT2(); }, 'Indicador de la tabla')),
    t2,
    h('p', { class: 'chico' }, 'Los resultados de esta tabla usan el plan del caso central sin la regla de crecimiento. El método del plan reproduce las cifras publicadas.'));
}

// ---------------- caja anual y mensual de la original y de la ampliada
export function caja(D) {
  let p = state.p; const cont = h('div');
  const pintar = () => {
    const o = D.base.props[p], a = D.am.props[p], dif = (k) => a.anual[k].map((v, i) => v - o.anual[k][i]);
    const filas = ANIOS.map((y, i) => [String(y), usd(o.anual.flujo[i]), usd(a.anual.flujo[i]), usdS(a.anual.flujo[i] - o.anual.flujo[i]), usd(o.anual.aporte_externo[i]), usd(a.anual.aporte_externo[i]), usd(o.anual.transferencia[i]), usd(a.anual.transferencia[i])]);
    const mo = o.mensual.saldo, ma = a.mensual.saldo, n = Math.min(mo.length, ma.length, 156);
    const mes = figura({ titulo: `${p}: caja mensual de 2027 a 2039, original y ampliada`, bajada: 'Saldo de caja al cierre de cada mes, en dólares. La línea punteada es la ampliada.', fuente: FUENTE6, alto: 280,
      leyenda: [{ t: `${p} original`, color: COLP[p] }, { t: `${p} ampliada`, color: COLA[p], tipo: 'linea' }],
      datos: { cols: ['Mes', 'Original', 'Ampliada'], filas: Array.from({ length: n }, (_, i) => [`${MES3[i % 12]} ${2027 + Math.floor(i / 12)}`, mo[i], ma[i]]) } },
    ({ svg, w, tip }) => {
      const H = 280, mb = 26, mt = 12, x0 = 56, vals = [...mo.slice(0, n), ...ma.slice(0, n)];
      const x = scaleLinear().domain([0, n - 1]).range([x0, w - 10]), y = scaleLinear().domain([Math.min(0, ...vals), Math.max(...vals)]).nice().range([H - mb, mt]);
      y.ticks(4).forEach(v => { svg.append(s('line', { x1: x0, x2: w - 10, y1: y(v), y2: y(v), stroke: v ? T.piedra2 : T.tinta })); svg.append(s('text', { class: 'g-et', x: x0 - 6, y: y(v) + 4, 'text-anchor': 'end' }, fmt(v / 1000) + ' mil')); });
      for (let a0 = 2027; a0 <= 2039; a0 += 3) svg.append(s('text', { class: 'g-et', x: x((a0 - 2027) * 12), y: H - 6, 'text-anchor': 'middle' }, String(a0)));
      const path = (arr, c, g) => svg.append(s('path', { d: arr.slice(0, n).map((v, i) => `${i ? 'L' : 'M'}${x(i)},${y(v)}`).join(''), fill: 'none', stroke: c, 'stroke-width': 2, 'stroke-dasharray': g ? '6 4' : null }));
      path(mo, COLP[p], false); path(ma, COLA[p], true);
      const hit = s('rect', { class: 'g-hit', x: x0, y: mt, width: w - x0 - 10, height: H - mb - mt });
      hit.addEventListener('mousemove', ev => { const r = svg.getBoundingClientRect(), i = Math.max(0, Math.min(n - 1, Math.round(x.invert(ev.clientX - r.left))));
        tip.mostrar(`<b>${MES3[i % 12]} de ${2027 + Math.floor(i / 12)}</b><div class="f"><span>Original</span><span>${usd(mo[i])}</span></div><div class="f"><span>Ampliada</span><span>${usd(ma[i])}</span></div>`, x(i), y(Math.max(mo[i], ma[i]))); });
      hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit);
    });
    const dFl = dif('flujo'), primero = dFl.findIndex(v => Math.abs(v) > 1);
    cont.replaceChildren(
      prosa(`Con ${p}, la caja de la ampliada se separa de la original en ${2027 + primero}. ` + (marginal(sum(dFl.slice(15)) / 10, sum(o.anual.flujo.slice(15)) / 10) ? `En régimen su flujo monetario es prácticamente igual al de la original: ${usdS(sum(dFl.slice(15)) / 10)} por año.` : `En régimen su flujo monetario es ${usdS(sum(dFl.slice(15)) / 10)} por año frente a la original.`)),
      mes,
      mas('Caja anual de la original y de la ampliada', tabla([{ t: 'Año' }, { t: 'Flujo, original', n: 1 }, { t: 'Flujo, ampliada', n: 1 }, { t: 'Diferencia', n: 1 }, { t: 'Aporte, original', n: 1 }, { t: 'Aporte, ampliada', n: 1 }, { t: 'Transferencia, original', n: 1 }, { t: 'Transferencia, ampliada', n: 1 }],
        filas, { caption: `Caja anual de ${p}, original y ampliada` })));
  };
  pintar();
  return bloque('caja-ampliada', 'Caja de la original y de la ampliada',
    h('div', { style: 'margin:0 0 var(--e4)' }, seg(PROPS.map(q => ({ k: q, t: `Estrategia ${q}` })), p, q => { p = q; pintar(); }, 'Estrategia de la caja')), cont);
}

// ---------------- sensibilidades propias y comparación en igualdad de condiciones
export function sensibilidades(D) {
  const SL = D.am.sensibilidades.lista, SV = D.am.sensibilidades.valores, G = D.am.sensibilidades.gana, F = D.am.sensibilidades.fijo_comunes, L = D.escenarios.lista;
  let ind = 'bind';
  const IND_S = [{ k: 'bind', t: 'Beneficio institucional' }, { k: 'ext', t: 'Efectivo externo' }, { k: 'vancj', t: 'VAN monetario' }, { k: 'e20', t: 'VAN económico' }];
  let fa = state.p; const cont = h('div');
  const pintar = () => { const o = SV[fa], a = SV[fa + 'a'], f = ind === 'ext' ? usd : usd;
    cont.replaceChildren(tabla([{ t: 'Caso', w: '46%' }, { t: `${fa} original`, n: 1 }, { t: `${fa} ampliada`, n: 1 }, { t: 'Ampliada menos original', n: 1 }],
      [['Caso central', f(o.central[ind]), f(a.central[ind]), usdM(a.central[ind] - o.central[ind], o.central[ind])],
        ...SL.filter(x => x.aplica.includes(fa)).map(x => [h('span', {}, x.n, h('small', { class: 'chico', style: 'display:block' }, x.que)), f(o[x.k][ind]), f(a[x.k][ind]), usdM(a[x.k][ind] - o[x.k][ind], o[x.k][ind])])],
      { caption: `${IND_S.find(x => x.k === ind).t} de ${fa} en los casos propios de las ampliadas, plan fijo` })); };
  pintar();
  const debajo = p => SL.filter(x => x.aplica.includes(p) && SV[p + 'a'][x.k].bind - SV[p][x.k].bind < -umbral(SV[p][x.k].bind));
  const filasG = L.map(e => [e.nombre, ...PROPS.map(p => usdM(F[p + 'a'][e.k].bind - F[p][e.k].bind, F[p][e.k].bind))]);
  const gtxt = p => `${G[p].supera} en ${p}${G[p].igual ? ` (prácticamente igual en ${G[p].igual})` : ''}`;
  return bloque('sensibilidades', 'Sensibilidades propias de las ampliadas',
    prosa('Estos casos no forman parte de los 23 escenarios comunes. Miden los supuestos que solo usan las ampliadas: el precio y el rendimiento del maní, el maíz del norte, el café con manejo técnico, el cacao y el jornal. Se calculan con el plan fijo, sin la regla de crecimiento, para la original y para la ampliada.',
      `En los 23 escenarios comunes, con el plan fijo, la ampliada supera a su original en beneficio institucional en ${gtxt('A')}, ${gtxt('B')} y ${gtxt('C')}. La diversificación agrega cultivos de secano con precios que no dependen del mercado de carnes ni de la guadua.`, TXT_UMBRAL),
    h('div', { style: 'display:flex;gap:var(--e3);flex-wrap:wrap;margin:0 0 var(--e3)' }, seg(PROPS.map(q => ({ k: q, t: `Estrategia ${q}` })), fa, q => { fa = q; pintar(); }, 'Estrategia de la tabla'), seg(IND_S, ind, k => { ind = k; pintar(); }, 'Indicador de la tabla')),
    cont,
    h('h3', { style: 'margin:var(--e5) 0 var(--e3)' }, 'Cuándo conviene mantener la original'),
    lista([
      'Si el recorrido de 2027 muestra que el bloque norte no admite las 6,0 ha de la ampliada.',
      ...PROPS.map(p => { const d = debajo(p); return d.length ? `En ${p}, si se confirma alguno de estos casos: ${d.map(x => minus(x.n)).join('; ')}.` : `En ${p}, ninguno de los casos propios deja a la ampliada por debajo de la original.`; }),
      'Si la Orden prefiere no sumar jornales contratados en los meses de siembra del norte.']),
    mas('Ampliada menos original en los 23 escenarios comunes, plan fijo', tabla([{ t: 'Escenario' }, ...PROPS.map(p => ({ t: `${p}: beneficio institucional`, n: 1 }))], filasG,
      { caption: 'Diferencia de beneficio institucional descontado entre la ampliada y la original, plan fijo' })));
}
