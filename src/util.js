// Utilidades comunes: formato rioplatense, DOM y estado global sincronizado con la URL.
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const fmt = (v, d = 0) => (v === null || v === undefined || Number.isNaN(+v)) ? '—' : (+v).toLocaleString('es-AR', { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/^-/, '−');
export const usd = (v, d = 0) => (v === null || v === undefined || Number.isNaN(+v)) ? 'no disponible' : (+v < 0 && Math.round(-v * 10 ** d) > 0 ? '−USD ' + fmt(-v, d) : 'USD ' + fmt(Math.abs(+v) < 0.5 / 10 ** d ? 0 : v, d));
export const usdS = v => (v === null || v === undefined) ? 'no disponible' : (v < 0 ? '−USD ' + fmt(-v) : '+USD ' + fmt(v));
export const pct = (v, d = 1) => (v === null || v === undefined) ? '—' : fmt(v * 100, d) + ' %';
export const ha = (v, d = 2) => fmt(v, d) + ' ha';
export const sinAcento = s => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
export const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
export const MES3 = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
export const mesTxt = m => `${MESES[(m - 1) % 12]} de ${2027 + Math.floor((m - 1) / 12)}`;
export const mesCorto = m => `${MES3[(m - 1) % 12]} ${String(2027 + Math.floor((m - 1) / 12)).slice(2)}`;
export const sum = a => a.reduce((s, x) => s + (+x || 0), 0);
export const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

export function h(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') e.className = v;
    else if (k === 'html') e.innerHTML = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k !== null && k !== undefined && k !== false) e.append(k instanceof Node ? k : document.createTextNode(k));
  return e;
}
export const div = (cls, html) => h('div', { class: cls, html });

// ---------------------------------------------------------------- estado global
export const state = { impl: 'A', anio: 2037, comp: ['A', 'B', 'C'], ref: 'A' };
// implementaciones publicadas: la opción sin límite de efectivo externo quedó retirada el 11/12/2026
export const PUBLICADAS = 'ABC';
const subs = new Set();
export const onState = f => (subs.add(f), () => subs.delete(f));
export function setState(p, silencioso = false) {
  Object.assign(state, p);
  escribirURL();                     // la URL se actualiza antes de avisar: render() vuelve a leer la selección desde la URL
  if (!silencioso) subs.forEach(f => f(state, p));
}
export function leerURL() {
  const [ruta, qs] = (location.hash.replace(/^#\/?/, '') || 'inicio').split('?');
  const q = new URLSearchParams(qs || '');
  if (q.get('i') && PUBLICADAS.includes(q.get('i'))) state.impl = q.get('i');
  if (q.get('y') && +q.get('y') >= 2027 && +q.get('y') <= 2046) state.anio = +q.get('y');
  if (q.get('c')) state.comp = q.get('c').split('').filter(c => PUBLICADAS.includes(c)); if (state.comp.length < 2) state.comp = PUBLICADAS.split('');
  if (q.get('r') && PUBLICADAS.includes(q.get('r'))) state.ref = q.get('r');
  const partes = ruta.split('/');
  return { seccion: partes[0] || 'inicio', sub: partes.slice(1).join('/'), q };
}
let rutaActual = 'inicio', subActual = '', extra = {};
export function escribirURL() {
  const q = new URLSearchParams({ i: state.impl, y: state.anio, c: state.comp.join(''), r: state.ref, ...extra });
  const nueva = `#/${rutaActual}${subActual ? '/' + subActual : ''}?${q.toString()}`;
  if (location.hash !== nueva) history.replaceState(null, '', nueva);
}
export function fijarRuta(r, s, x = {}) { rutaActual = r; subActual = s || ''; extra = x; }
export const enlace = (seccion, sub = '', x = {}) => {
  const q = new URLSearchParams({ i: state.impl, y: state.anio, c: state.comp.join(''), r: state.ref, ...x });
  return `#/${seccion}${sub ? '/' + sub : ''}?${q.toString()}`;
};

// ---------------------------------------------------------------- piezas de interfaz
export function kpi(valor, etiqueta, info) {
  return h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, valor), h('div', { class: 'kpi-l' }, etiqueta, info ? info : null));
}
export function nota(txt, cls = '') { return h('p', { class: 'nota ' + cls, html: txt }); }
export function tabla(cols, filas, opt = {}) {
  const t = h('table', { class: 'tabla ' + (opt.cls || '') });
  if (opt.caption) t.append(h('caption', {}, opt.caption));
  t.append(h('thead', {}, h('tr', {}, ...cols.map((c, i) => h('th', { scope: 'col', class: opt.num && opt.num.includes(i) ? 'n' : '' }, c)))));
  const tb = h('tbody');
  filas.forEach(f => tb.append(h('tr', { class: f._cls || '' }, ...f.map((c, i) => h('td', { class: opt.num && opt.num.includes(i) ? 'n' : '', html: c === null || c === undefined ? '—' : String(c) })))));
  t.append(tb);
  if (opt.ordenable) hacerOrdenable(t);
  return h('div', { class: 'tabla-wrap', tabindex: '0', role: 'region', 'aria-label': opt.caption || 'Tabla' }, t);
}
export function hacerOrdenable(t) {
  $$('th', t).forEach((th, i) => {
    th.tabIndex = 0; th.classList.add('ord'); th.title = 'Ordenar';
    const fn = () => {
      const tb = $('tbody', t); const filas = [...tb.rows]; const asc = th.dataset.o !== 'asc';
      $$('th', t).forEach(x => delete x.dataset.o); th.dataset.o = asc ? 'asc' : 'desc';
      const val = r => { const s = r.cells[i].textContent.replace(/USD|ha|%|−/g, m => m === '−' ? '-' : '').replace(/\./g, '').replace(',', '.').trim(); const n = parseFloat(s); return Number.isNaN(n) ? sinAcento(r.cells[i].textContent) : n; };
      filas.sort((a, b) => { const x = val(a), y = val(b); return (x > y ? 1 : x < y ? -1 : 0) * (asc ? 1 : -1); });
      filas.forEach(r => tb.append(r));
    };
    th.addEventListener('click', fn); th.addEventListener('keydown', e => { if (e.key === 'Enter') fn(); });
  });
}
export function pestañas(defs, onSel, activa) {
  const w = h('div', { class: 'tabs', role: 'tablist' });
  defs.forEach(([id, txt]) => w.append(h('button', { role: 'tab', class: 'tab' + (id === activa ? ' on' : ''), 'aria-selected': id === activa ? 'true' : 'false', 'data-id': id, onclick: e => {
    $$('.tab', w).forEach(b => { b.classList.toggle('on', b.dataset.id === id); b.setAttribute('aria-selected', b.dataset.id === id ? 'true' : 'false'); }); onSel(id);
  } }, txt)));
  return w;
}
export function seccion(titulo, intro, ...kids) {
  return h('section', { class: 'bloque' }, h('h2', {}, titulo), intro ? h('p', { class: 'lede', html: intro }) : null, ...kids);
}
export function cert(c) {
  const n = { medido: 'Medido', relevado: 'Relevado', cotizado: 'Cotizado', oficial: 'Fuente oficial', referencia: 'Referencia técnica', proyectado: 'Proyectado', hipotesis: 'Hipótesis', condicionado: 'Condicionado', pendiente: 'Pendiente', estimado: 'Estimado' }[c] || c;
  return h('span', { class: 'cert cert-' + c, title: 'Certidumbre: ' + n }, n);
}
export function descargarCSV(nombre, filas) {
  const s = filas.map(f => f.map(x => `"${String(x ?? '').replace(/"/g, '""')}"`).join(';')).join('\n');
  const a = h('a', { href: URL.createObjectURL(new Blob(['﻿' + s], { type: 'text/csv;charset=utf-8' })), download: nombre });
  document.body.append(a); a.click(); a.remove();
}
