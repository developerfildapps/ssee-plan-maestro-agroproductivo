// Piezas compartidas entre páginas: textos de la estrategia elegida, figuras de series anuales y enlaces.
import { h, fmt, usd, pct, state, ruta, ANIOS, COLP, PROPS, regimen, sum } from '../util.js';
import { figura, ejeUSD, ejePct, ejeAnios, bandaRegimen } from '../charts.js';

export const FUENTE = 'Fuente: modelo del proyecto, caso central, USD constantes.';
export const nombreP = (D, p) => `${p} · ${D.props[p].nombre}`;
export const enlace = (texto, r, extra) => h('a', { href: ruta(r, extra) }, texto);
export const siguiente = (...items) => h('nav', { class: 'sub', 'aria-label': 'Para seguir' }, h('div', { class: 'eyebrow' }, 'Para seguir'),
  h('div', { class: 'rutas' }, items.map(([t, d, r]) => h('a', { class: 'ruta', href: ruta(r) }, h('b', {}, t), h('span', {}, d)))));

// Aviso fijo de qué estrategia se está viendo, con la aclaración de C cuando corresponde
export function enVista(D, extra) {
  const p = state.p, msg = [`Estás viendo la estrategia ${p}, ${D.props[p].nombre.toLowerCase()}.`];
  if (p === 'C') msg.push(' Su explotación es la misma que la de B: cambia solo el presupuesto autorizado.');
  if (extra) msg.push(' ' + extra);
  return h('div', { class: 'aviso dato' }, h('p', {}, ...msg, ' Cambiala arriba, en la barra de estrategia.'));
}

// Series anuales: una línea por estrategia. Como C replica a B, se dibuja A y B y se aclara en el subtítulo.
export function figSerie(D, { campo, titulo, unidad = 'USD por año', tipo = 'line', concl, props = ['A', 'B'], escala = 1, pctEje = false, sub, fuente, area = false }) {
  const series = props.map(p => ({ name: nombreP(D, p), type: tipo, data: D.props[p].anual[campo].map(v => v * escala), smooth: false, symbol: 'none', lineStyle: { width: p === state.p || (state.p === 'C' && p === 'B') ? 3 : 2 },
    itemStyle: { color: COLP[p] }, areaStyle: area ? { opacity: .08 } : undefined, markArea: props[0] === p ? bandaRegimen() : undefined }));
  const subt = sub || `2027-2051 · ${unidad} · ${props.length === 2 ? 'A y B (C coincide con B)' : 'A, B y C'}`;
  return figura({ titulo, sub: subt, concl, fuente: fuente || FUENTE,
    datos: { cols: ['Año', ...props.map(p => p)], filas: ANIOS.map((a, k) => [String(a), ...props.map(p => D.props[p].anual[campo][k] * escala)]) } },
  { xAxis: ejeAnios(ANIOS), yAxis: pctEje ? ejePct() : ejeUSD(), series, tooltip: { valueFormatter: v => pctEje ? fmt(v * 100, 1) + ' %' : fmt(v) } });
}

// Tabla de control de las tres estrategias, con todas las cifras del modelo
export const FILAS_CONTROL = [
  ['tope', 'Presupuesto autorizado', 'usd'], ['ext', 'Efectivo externo necesario', 'usd'], ['sin_comprometer', 'Capital sin comprometer', 'usd'],
  ['vancj', 'VAN monetario de la explotación', 'usd'], ['e20', 'VAN económico', 'usd'], ['bind', 'Beneficio institucional neto descontado', 'usd'],
  ['treg', 'Transferencia anual en régimen', 'usd'], ['evit', 'Autoconsumo anual en régimen', 'usd'], ['cobT', 'Cobertura del gasto en régimen', 'pct'],
  ['cob41', 'Cobertura acumulada 2027-2041', 'pct'], ['cob51', 'Cobertura acumulada 2027-2051', 'pct'], ['T41', 'Transferencias acumuladas 2027-2041', 'usd'],
  ['T51', 'Transferencias acumuladas 2027-2051', 'usd'], ['ev51', 'Autoconsumo acumulado 2027-2051', 'usd'], ['prim', 'Primera transferencia', 'anio'],
  ['prims', 'Transferencias sostenidas desde', 'anio'], ['madur', 'Maduración', 'anio'], ['tir_mon', 'TIR monetaria institucional', 'pct'],
  ['tir_inst', 'TIR institucional con autoconsumo', 'pct'], ['emp', 'Empleo contratado (puestos equivalentes)', 'emp']];
export const valor = (v, t) => t === 'usd' ? usd(v) : t === 'pct' ? pct(v) : t === 'anio' ? String(v) : t === 'emp' ? fmt(v, 1) : fmt(v);
export const glosK = { tope: null, ext: 'ext', sin_comprometer: 'sin_comprometer', vancj: 'vancj', e20: 'e20', bind: 'bind', treg: 'transferencia', evit: 'autoconsumo', cobT: 'cobT', cob41: 'cob41', cob51: 'cob51', T41: 'transferencia', T51: 'transferencia', ev51: 'autoconsumo', prim: 'prim', prims: 'prims', madur: 'madur', tir_mon: 'tir_mon', tir_inst: 'tir_inst', emp: 'emp' };

export const reg = (D, p, campo) => regimen(D.props[p].anual[campo]);
export const acum = (a, hasta = 2051) => sum(a.slice(0, hasta - 2026));
