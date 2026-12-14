import { h, esc, fmt, usd, pct, state, mesTxt, cert, $ } from '../util.js';

export const IMPLS = ['A', 'B', 'C'];
export const tag = i => h('span', { class: 'impl-tag i' + i.toLowerCase(), 'aria-hidden': 'true' }, i);
export const nomImpl = (D, i) => h('span', {}, tag(i), D.impl[i].nombre);
export function info(D, clave) {
  const m = D.indicadores[clave]; if (!m) return null;
  const f = D.fuentes.find(x => x.id === m.src);
  const b = h('button', { class: 'info', 'aria-label': 'Procedencia del dato', title: 'Procedencia del dato' }, 'ⓘ');
  b.addEventListener('click', e => {
    e.stopPropagation(); document.querySelectorAll('.pop').forEach(p => p.remove());
    const r = b.getBoundingClientRect();
    const p = h('div', { class: 'pop', role: 'dialog' }, h('b', {}, 'Procedencia'), h('p', {}, m.det), h('p', {}, 'Fuente: ', f ? f.t : m.src), h('p', {}, 'Hoja del Excel: ', m.hoja || 'no figura en el Excel'), cert(m.cert));
    p.style.left = Math.min(window.scrollX + r.left, window.scrollX + window.innerWidth - 360) + 'px'; p.style.top = window.scrollY + r.bottom + 6 + 'px';
    document.body.append(p); setTimeout(() => document.addEventListener('click', () => p.remove(), { once: true }), 0);
  });
  return b;
}
export function resumenImpl(D, i) { return D.impl[i].resumen; }
export function estadoAnio(D, i, y) { return D.impl[i].fisico[y - 2027]; }
export function selectorComparacion(D, onCambio) {
  const w = h('div', { class: 'fila', role: 'group', 'aria-label': 'Propuestas a comparar' });
  w.append(h('span', { class: 'nota', style: 'margin:0' }, 'Comparar:'));
  IMPLS.forEach(i => {
    const cb = h('input', { type: 'checkbox', checked: state.comp.includes(i) ? true : null, 'aria-label': D.impl[i].nombre });
    const l = h('label', { class: 'chip' + (state.comp.includes(i) ? ' on' : '') }, cb, tag(i), D.impl[i].corto);
    cb.addEventListener('change', () => {
      let c = IMPLS.filter(x => x === i ? cb.checked : state.comp.includes(x)); if (c.length < 2) { cb.checked = true; return; }
      l.classList.toggle('on', cb.checked); onCambio({ comp: c, ref: c.includes(state.ref) ? state.ref : c[0] });
    });
    w.append(l);
  });
  const sel = h('select', { 'aria-label': 'Propuesta de referencia' }, ...IMPLS.map(i => h('option', { value: i, selected: i === state.ref ? true : null }, 'Referencia ' + i)));
  sel.addEventListener('change', () => onCambio({ ref: sel.value, comp: state.comp.includes(sel.value) ? state.comp : [...state.comp, sel.value].sort() }));
  w.append(sel);
  return w;
}
export const año = m => 2027 + Math.floor((m - 1) / 12);
export function implCard(D, i, onclick) {
  const r = D.impl[i].resumen, im = D.impl[i];
  return h('button', { class: 'ic-card' + (state.impl === i ? ' on' : ''), style: `border-top-color:${im.color}`, onclick },
    h('div', { class: 'eyebrow' }, 'Propuesta ', i), h('h3', {}, im.nombre),
    h('div', { class: 'big' }, usd(r.ext)), h('div', { class: 'nota', style: 'margin:0' }, `efectivo externo de un presupuesto de ${usd(im.tope)}`),
    h('dl', {}, h('dt', {}, 'VAN económico'), h('dd', {}, usd(r.e20)), h('dt', {}, 'Transferencia anual'), h('dd', {}, usd(r.treg)), h('dt', {}, 'Autoconsumo anual'), h('dd', {}, usd(r.evit)),
      h('dt', {}, 'Cobertura institucional'), h('dd', {}, pct(r.cobT)), h('dt', {}, 'Empleo remunerado'), h('dd', {}, fmt(r.emp, 1) + ' puestos'),
      h('dt', {}, 'Transferencias desde'), h('dd', {}, r.prims || 'no llega')));
}
