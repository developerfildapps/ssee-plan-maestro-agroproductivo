// Piezas compartidas entre páginas: estrategia en vista, regla del horizonte, enlaces para seguir y la tabla de control.
import { h, s, fmt, usd, pct, state, ruta, ANIOS, COLP, PROPS, regimen, sum, ep } from '../util.js';
import { serieTiempo, T } from '../graf.js';

export const FUENTE = 'Fuente: modelo del proyecto, caso central, dólares constantes.';
export const nombreP = (D, p) => `${p}, ${D.props[p].nombre.toLowerCase()}`;
export const enlace = (texto, r, extra) => h('a', { href: ruta(r, extra) }, texto);
export const siguiente = (...items) => h('nav', { class: 'seguir', 'aria-label': 'Para seguir' }, h('p', { class: 'rotulo' }, 'Para seguir'),
  h('div', { class: 'rutas' }, items.map(([t, d, r]) => h('a', { class: 'ruta', href: ruta(r) }, h('b', {}, t), h('span', {}, d)))));

// Línea de la estrategia en vista, con la aclaración de C cuando corresponde
export function enVista(D, extra) {
  const p = state.p, msg = [`Estrategia en vista: ${p}, ${D.props[p].nombre.toLowerCase()}.`];
  if (p === 'C') msg.push(' Su explotación es la misma que la de B; cambia solo el presupuesto autorizado.');
  if (extra) msg.push(' ' + extra);
  return h('p', { class: 'chico', style: 'display:flex;gap:10px;align-items:center;margin:0 0 var(--e5)' }, ep(p), h('span', {}, ...msg));
}

// Regla del horizonte: 2027 a 2051, decisión de 2036, régimen y los hitos de la estrategia elegida
export function horizonte(D, p, { ancho = 520, oscuro = false, alto = 46 } = {}) {
  const I = D.props[p].ind, x = a => 8 + (a - 2027) / 24 * (ancho - 16), tinta = oscuro ? '#DCE6E8' : T.tinta, c = COLP[p];
  const hitos = [[Math.floor((I.mes_ultimo_aporte - 1) / 12) + 2027, 'último aporte', 'arriba'], [I.prim, 'primera transferencia', 'abajo'], [I.madur, 'maduración', 'arriba']];
  const svg = s('svg', { class: 'horizonte', viewBox: `0 0 ${ancho} ${alto}`, width: ancho, height: alto, role: 'img',
    'aria-label': `Horizonte de 2027 a 2051 para la estrategia ${p}: último aporte en ${hitos[0][0]}, primera transferencia en ${I.prim}, decisión de crecimiento en 2036, maduración en ${I.madur}, régimen de 2042 a 2051.` });
  const y = alto / 2;
  svg.append(s('rect', { x: x(2042), y: y - 6, width: x(2051) - x(2042), height: 12, fill: tinta, opacity: oscuro ? .18 : .1 }));
  svg.append(s('line', { x1: x(2027), x2: x(2051), y1: y, y2: y, stroke: tinta, 'stroke-width': 1 }));
  svg.append(s('line', { x1: x(2036), x2: x(2036), y1: y - 9, y2: y + 9, stroke: tinta, 'stroke-width': 1.5 }));
  svg.append(s('text', { x: x(2036), y: alto - 2, 'text-anchor': 'middle', fill: tinta, 'font-size': 13 }, '2036'));
  svg.append(s('text', { x: x(2027), y: alto - 2, 'text-anchor': 'start', fill: tinta, 'font-size': 13 }, '2027'));
  svg.append(s('text', { x: x(2051), y: alto - 2, 'text-anchor': 'end', fill: tinta, 'font-size': 13 }, '2051'));
  svg.append(s('text', { x: (x(2042) + x(2051)) / 2, y: 12, 'text-anchor': 'middle', fill: tinta, 'font-size': 13 }, 'régimen'));
  hitos.forEach(([a, t]) => svg.append(s('circle', { cx: x(a), cy: y, r: 4.5, fill: c, stroke: oscuro ? '#0B3440' : T.papel, 'stroke-width': 2 }, s('title', {}, `${t}: ${a}`))));
  svg.append(s('text', { x: x(hitos[1][0]), y: 12, 'text-anchor': 'middle', fill: tinta, 'font-size': 13 }, `transfiere desde ${hitos[1][0]}`));
  return svg;
}

// Series anuales: una línea por estrategia. C replica a B: se dibuja A y la línea de B se rotula «B y C».
export function figSerie(D, { campo, titulo, bajada, fmtV = usd, fmtEje, escala = 1, regimen: reg = true, decision = true, marcas, area = false, ymin, fuente, datosExtra }) {
  const sel = state.p === 'C' ? 'B' : state.p;
  const series = ['A', 'B'].map(p => ({ nombre: p === 'A' ? 'A' : 'B y C', corto: p === 'A' ? 'A' : 'B y C', etiqueta: p === 'A' ? 'A' : 'B y C', valores: D.props[p].anual[campo].map(v => v * escala), color: COLP[p], ancho: p === sel ? 3 : 2, area }));
  return serieTiempo({ titulo, bajada, series, fmtV, fmtEje, regimen: reg, decision, marcas, ymin, fuente: fuente || FUENTE });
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
