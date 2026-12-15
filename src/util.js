// Utilidades comunes: formato rioplatense, construcción del DOM, estado de la propuesta y componentes de lectura.
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const fmt = (v, d = 0) => (v === null || v === undefined || Number.isNaN(+v)) ? 'sin dato' : (+v).toLocaleString('es-AR', { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/^-/, '−');
export const usd = (v, d = 0) => (v === null || v === undefined || Number.isNaN(+v)) ? 'sin dato' : (Math.round(+v * 10 ** d) < 0 ? '−USD ' + fmt(-v, d) : 'USD ' + fmt(Math.abs(+v), d));
export const usdS = v => (Math.round(v) > 0 ? '+' : '') + usd(v);
export const pct = (v, d = 1) => (v === null || v === undefined) ? 'sin dato' : fmt(v * 100, d) + ' %';
export const pp = (v, d = 1) => (v > 0 ? '+' : '') + fmt(v * 100, d) + ' puntos';
export const miles = v => Math.abs(v) >= 1e6 ? fmt(v / 1e6, 2) + ' M' : Math.abs(v) >= 1e3 ? fmt(v / 1e3, 0) + ' mil' : fmt(v);
export const sinAcento = s => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
export const sum = a => a.reduce((s, x) => s + (+x || 0), 0);
export const media = a => sum(a) / a.length;
export const ANIOS = Array.from({ length: 25 }, (_, k) => 2027 + k);
export const MES3 = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
export const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
export const mesTxt = m => `${MESES[(m - 1) % 12]} de ${2027 + Math.floor((m - 1) / 12)}`;
export const PROPS = ['A', 'B', 'C'];
export const COLP = { A: '#5f6f2e', B: '#8b5e3c', C: '#1f3d2b' };

export function h(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') e.className = v;
    else if (k === 'html') e.innerHTML = v;
    else if (k.startsWith('on') && typeof v === 'function') e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat(Infinity)) if (k !== null && k !== undefined && k !== false) e.append(k instanceof Node ? k : document.createTextNode(String(k)));
  return e;
}
export const html = s => { const t = document.createElement('template'); t.innerHTML = s.trim(); return t.content; };

// ---------------- estado: propuesta seleccionada, sincronizada con la URL y con el navegador
export const state = { p: 'A' };
const subs = new Set();
export const alCambiar = f => { subs.add(f); return () => subs.delete(f); };
export function elegir(p) {
  if (!PROPS.includes(p) || p === state.p) return;
  state.p = p; try { localStorage.setItem('ssee-prop', p); } catch (e) { }
  const [r, q] = location.hash.slice(1).split('?'); const qs = new URLSearchParams(q || ''); qs.set('p', p);
  history.replaceState(null, '', `#${r || '/'}?${qs}`);
  subs.forEach(f => f(p));
}
export function leerEstado() {
  const q = new URLSearchParams(location.hash.split('?')[1] || '');
  let p = q.get('p'); if (!PROPS.includes(p)) { try { p = localStorage.getItem('ssee-prop'); } catch (e) { p = null; } }
  if (PROPS.includes(p)) state.p = p;
}
export const ruta = (r, extra = {}) => { const qs = new URLSearchParams({ p: state.p, ...extra }); return `#/${r}?${qs}`; };

// ---------------- componentes
export const lp = p => h('span', { class: 'lp', style: `background:${COLP[p]}`, 'aria-hidden': 'true' }, p);
export const chipP = (D, p) => h('span', { class: 'chip prop', style: `background:${COLP[p]}` }, `${p} · ${D.props[p].nombre}`);
export function cabecera(eyebrow, titulo, lede) {
  return h('header', { class: 'cab' }, h('div', { class: 'eyebrow' }, eyebrow), h('h1', {}, titulo), lede ? h('p', { class: 'lede' }, lede) : null);
}
export function bloque(id, titulo, ...kids) { return h('section', { class: 'bloque', id, 'aria-labelledby': id + '-t' }, h('h2', { id: id + '-t' }, titulo), ...kids); }
export const kpi = (valor, etiqueta, nota) => h('div', { class: 'kpi' }, h('b', {}, valor), h('span', {}, etiqueta), nota ? h('small', {}, nota) : null);
export const aviso = (tipo, ...kids) => h('div', { class: 'aviso ' + (tipo || ''), role: tipo === 'riesgo' ? 'note' : null }, h('p', {}, ...kids));
export function mas(resumen, ...kids) { return h('details', { class: 'mas' }, h('summary', {}, resumen), h('div', { class: 'cont' }, ...kids)); }
export function p(...kids) { return h('p', {}, ...kids); }
export function lista(items, ordenada) { return h(ordenada ? 'ol' : 'ul', {}, items.map(t => h('li', {}, t))); }

// tabla: cols = [{t, n (numérica), w}] ; filas = arrays de celdas (texto o nodo) ; opciones: caption, total (última fila), grupo (filas con un solo texto)
export function tabla(cols, filas, op = {}) {
  const thead = h('thead', {}, h('tr', {}, cols.map(c => h('th', { class: c.n ? 'n' : null, scope: 'col', style: c.w ? `width:${c.w}` : null }, c.t))));
  const tb = h('tbody', {}, filas.map((f, k) => {
    if (f && f.grupo) return h('tr', { class: 'grupo' }, h('td', { colspan: cols.length }, f.grupo));
    const cls = (op.total && k === filas.length - 1) ? 'total' : (f && f.cls) || null; const celdas = Array.isArray(f) ? f : f.c;
    return h('tr', { class: cls }, celdas.map((c, j) => h(j === 0 ? 'th' : 'td', { class: cols[j] && cols[j].n ? 'n' : null, scope: j === 0 ? 'row' : null, style: j === 0 ? 'font-weight:500' : null }, c)));
  }));
  return h('div', { class: 'tabla-env', tabindex: 0, role: 'region', 'aria-label': op.caption || 'Tabla' }, h('table', { class: 'tabla ' + (op.cls || '') }, op.caption ? h('caption', {}, op.caption) : null, thead, tb));
}
export function tabs(items, alCambiarTab) {
  const nav = h('div', { class: 'tabs', role: 'tablist' }); const panel = h('div', { role: 'tabpanel' }); let act = null;
  const ir = k => {
    act = k; nav.querySelectorAll('button').forEach(b => b.setAttribute('aria-selected', b.dataset.k === k ? 'true' : 'false'));
    panel.innerHTML = ''; const it = items.find(x => x.k === k); it.render(panel); if (alCambiarTab) alCambiarTab(k);
  };
  items.forEach(it => nav.append(h('button', { role: 'tab', 'data-k': it.k, 'aria-selected': 'false', onclick: () => ir(it.k) }, it.t)));
  return { el: h('div', {}, nav, panel), ir };
}
export function descargarCSV(nombre, cols, filas) {
  const s = [cols.join(';')].concat(filas.map(f => f.map(x => typeof x === 'number' ? String(x).replace('.', ',') : `"${String(x).replace(/"/g, '""')}"`).join(';'))).join('\n');
  const a = h('a', { href: URL.createObjectURL(new Blob(['﻿' + s], { type: 'text/csv;charset=utf-8' })), download: nombre }); document.body.append(a); a.click(); a.remove();
}
export const regimen = a => media(a.slice(15, 25));
