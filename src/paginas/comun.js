// Piezas compartidas entre páginas: estrategia en vista, regla del horizonte, enlaces para seguir y la tabla de control.
import { h, s, fmt, usd, pct, state, ruta, ANIOS, COLP, COLA, PROPS, regimen, sum, ep, epc } from '../util.js';
import { serieTiempo, T } from '../graf.js';
import { bandaVariante } from './ampliadas.js';
import { siguiendo, panelesTiempo, cfgP, nombreSel } from '../comparar.js';

export const FUENTE = 'Fuente: modelo del proyecto, caso central, dólares constantes.';
export const nombreP = (D, p) => `${p}, ${D.props[p].nombre.toLowerCase()}`;
export const enlace = (texto, r, extra) => h('a', { href: ruta(r, extra) }, texto);
export const siguiente = (...items) => h('nav', { class: 'seguir', 'aria-label': 'Para seguir' }, h('p', { class: 'rotulo' }, 'Para seguir'),
  h('div', { class: 'rutas' }, items.map(([t, d, r]) => h('a', { class: 'ruta', href: ruta(r) }, h('b', {}, t), h('span', {}, d)))));

// Línea de la estrategia en vista
export function enVista(D, extra) {
  const p = state.p, msg = [`Estrategia en vista: ${p}, ${D.props[p].nombre.toLowerCase()}.`];
  if (extra) msg.push(' ' + extra);
  const linea = h('p', { class: 'chico', style: 'display:flex;gap:10px;align-items:center;margin:0 0 var(--e5)' }, D.variante === 'a' ? epc(p + 'a') : ep(p), h('span', {}, ...msg));
  const banda = bandaVariante(D);
  return banda ? h('div', {}, linea, banda) : linea;
}

// Regla del horizonte: 2027 a 2051, decisión de 2036, régimen y los hitos de la estrategia elegida
export function horizonte(D, p, { ancho = 520, oscuro = false, alto = 46 } = {}) {
  const I = D.props[p].ind, x = a => 8 + (a - 2027) / 24 * (ancho - 16), tinta = oscuro ? '#DCE6E8' : T.tinta, c = COLP[p];
  const hitos = [[Math.floor((I.mes_ultimo_aporte - 1) / 12) + 2027, 'último aporte', 'arriba'], [I.prim, 'primera transferencia', 'abajo'], [I.madur, 'maduración', 'arriba']];
  const svg = s('svg', { class: 'horizonte', viewBox: `0 0 ${ancho} ${alto}`, width: ancho, height: alto, role: 'img',
    'aria-label': `Horizonte de 2027 a 2051 para la estrategia ${p}: último aporte en ${hitos[0][0]}, primera transferencia en ${I.prim}, decisión de crecimiento en ${p === 'C' ? 'fines de 2027' : 2036}, maduración en ${I.madur}, régimen de 2042 a 2051.` });
  const y = alto / 2;
  svg.append(s('rect', { x: x(2042), y: y - 6, width: x(2051) - x(2042), height: 12, fill: tinta, opacity: oscuro ? .18 : .1 }));
  svg.append(s('line', { x1: x(2027), x2: x(2051), y1: y, y2: y, stroke: tinta, 'stroke-width': 1 }));
  const aDec = p === 'C' ? 2027.9 : 2036;
  svg.append(s('line', { x1: x(aDec), x2: x(aDec), y1: y - 9, y2: y + 9, stroke: tinta, 'stroke-width': 1.5 }));
  if (p !== 'C') svg.append(s('text', { x: x(2036), y: alto - 2, 'text-anchor': 'middle', fill: tinta, 'font-size': 13 }, '2036'));
  svg.append(s('text', { x: x(2027), y: alto - 2, 'text-anchor': 'start', fill: tinta, 'font-size': 13 }, '2027'));
  svg.append(s('text', { x: x(2051), y: alto - 2, 'text-anchor': 'end', fill: tinta, 'font-size': 13 }, '2051'));
  svg.append(s('text', { x: (x(2042) + x(2051)) / 2, y: 12, 'text-anchor': 'middle', fill: tinta, 'font-size': 13 }, 'régimen'));
  hitos.forEach(([a, t]) => svg.append(s('circle', { cx: x(a), cy: y, r: 4.5, fill: c, stroke: oscuro ? '#0B3440' : T.papel, 'stroke-width': 2 }, s('title', {}, `${t}: ${a}`))));
  svg.append(s('text', { x: x(hitos[1][0]), y: 12, 'text-anchor': 'middle', fill: tinta, 'font-size': 13 }, `transfiere desde ${hitos[1][0]}`));
  return svg;
}

// Series anuales comparativas: un panel por estrategia con la misma escala; en cada panel, la original continua y la ampliada punteada.
// Muestra las configuraciones elegidas en el comparador y se vuelve a dibujar si la selección cambia.
export function figSerie(D, { campo, titulo, bajada, fmtV = usd, fmtEje, escala = 1, decision = true, ymin }) {
  return siguiendo(sel => [panelesTiempo(D, sel, { titulo, bajada: `${bajada} Cada panel es una estrategia, con la misma escala.`, valores: k => cfgP(D, k).anual[campo].map(v => v * escala), fmtV, fmtEje, ymin, decision }),
    h('p', { class: 'chico', style: 'margin-top:calc(-1 * var(--e5))' }, `Configuraciones en el gráfico: ${nombreSel(sel).toLowerCase()}. `, h('a', { href: ruta('comparador') }, 'Cambiarlas en el comparador'), '.')]);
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
