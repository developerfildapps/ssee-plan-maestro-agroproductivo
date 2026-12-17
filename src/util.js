// Utilidades comunes: formato rioplatense, construcción del DOM, estado de la estrategia y componentes de lectura.
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const NB = ' ';
export const fmt = (v, d = 0) => (v === null || v === undefined || Number.isNaN(+v)) ? 'sin dato' : (+v).toLocaleString('es-AR', { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/^-/, '−');
export const usd = (v, d = 0) => (v === null || v === undefined || Number.isNaN(+v)) ? 'sin dato' : (Math.round(+v * 10 ** d) < 0 ? '−USD' + NB + fmt(-v, d) : 'USD' + NB + fmt(Math.abs(+v), d));
export const usdS = v => (Math.round(v) > 0 ? '+' : '') + usd(v);
export const pct = (v, d = 1) => (v === null || v === undefined) ? 'sin dato' : fmt(v * 100, d) + NB + '%';
export const pp = (v, d = 1) => (v > 0 ? '+' : '') + fmt(v * 100, d) + NB + 'puntos';
// cifras compactas para ejes: 0, 50 mil, 1,5 millones
export const miles = v => Math.abs(v) >= 1e6 ? fmt(v / 1e6, Math.abs(v) % 1e6 ? 1 : 0) + NB + 'M' : Math.abs(v) >= 1e3 ? fmt(v / 1e3, Math.abs(v) < 1e4 && Math.round(Math.abs(v)) % 1000 ? 1 : 0) + NB + 'mil' : fmt(v);
export const sinAcento = s => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
export const sum = a => a.reduce((s, x) => s + (+x || 0), 0);
export const media = a => sum(a) / a.length;
export const acumular = a => { let s = 0; return a.map(v => (s += +v || 0)); };
export const ANIOS = Array.from({ length: 25 }, (_, k) => 2027 + k);
export const MES3 = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
export const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
export const mesTxt = m => `${MESES[(m - 1) % 12]} de ${2027 + Math.floor((m - 1) / 12)}`;
export const PROPS = ['A', 'B', 'C'];
// dirección de un archivo de datos con la marca de la compilación
export const dato = ruta_ => `${ruta_}?v=${typeof __VERSION__ !== 'undefined' ? __VERSION__ : '0'}`;
// color de cada estrategia (paleta validada para visión de colores alterada: cobalto, cobre y verde azulado)
export const COLP = { A: '#2B5BB5', B: '#B85C1E', C: '#1F8A70' };
export const NOMBRE_CORTO = { A: 'Eficiencia', B: 'Cobertura', C: 'Autoabastecimiento' };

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
const SVGNS = 'http://www.w3.org/2000/svg';
export function s(tag, attrs = {}, ...kids) {
  const e = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith('on') && typeof v === 'function') e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat(Infinity)) if (k !== null && k !== undefined && k !== false) e.append(k instanceof Node ? k : document.createTextNode(String(k)));
  return e;
}

// las seis configuraciones: familia más variante. Clave de datos: 'A' original, 'Aa' ampliada.
export const CONFIGS = ['A', 'Aa', 'B', 'Ba', 'C', 'Ca'];
// ---------------- estado: estrategia elegida y variante (original o ampliada) para explorar una configuración,
// y configuraciones elegidas para comparar. Las tres se sincronizan con la URL y con el navegador.
export const state = { p: 'A', v: 'o', cmp: CONFIGS.slice() };
const cmpTexto = sel => sel.join('-');
export const cmpPorDefecto = () => cmpTexto(state.cmp) === cmpTexto(CONFIGS);
const leerCmp = txt => { const v = String(txt || '').split('-'); const sel = CONFIGS.filter(k => v.includes(k)); return sel.length ? sel : null; };
export const VARIANTES = ['o', 'a'];
export const NOMBRE_VAR = { o: 'original', a: 'ampliada' };
const subs = new Set();
export const alCambiar = f => { subs.add(f); return () => subs.delete(f); };
export function escribirURL() {
  const [r, q] = location.hash.slice(1).split('?'); const qs = new URLSearchParams(q || ''); qs.set('p', state.p);
  if (state.v === 'a') qs.set('var', 'ampliada'); else qs.delete('var');
  if (!cmpPorDefecto()) qs.set('cmp', cmpTexto(state.cmp)); else qs.delete('cmp');
  history.replaceState(null, '', `#${r || '/'}?${qs}`);
}
// selección del comparador: los bloques que comparan se suscriben y se vuelven a dibujar sin recargar la página
const cmpSubs = new Set();
export const alCambiarCmp = f => { cmpSubs.add(f); return () => cmpSubs.delete(f); };
export const limpiarCmp = () => cmpSubs.clear();
export function elegirCmp(sel) {
  const nuevo = CONFIGS.filter(k => sel.includes(k));
  if (!nuevo.length || cmpTexto(nuevo) === cmpTexto(state.cmp)) return;
  state.cmp = nuevo; try { localStorage.setItem('ssee-cmp', cmpTexto(nuevo)); } catch (e) { }
  escribirURL(); cmpSubs.forEach(f => f(state.cmp));
}
export function elegir(p) {
  if (!PROPS.includes(p) || p === state.p) return;
  state.p = p; try { localStorage.setItem('ssee-prop', p); } catch (e) { }
  escribirURL(); subs.forEach(f => f(p));
}
export function elegirVariante(v) {
  if (!VARIANTES.includes(v) || v === state.v) return;
  state.v = v; try { localStorage.setItem('ssee-var', v); } catch (e) { }
  escribirURL(); subs.forEach(f => f(state.p));
}
export function leerEstado() {
  const q = new URLSearchParams(location.hash.split('?')[1] || '');
  let p = q.get('p'); if (!PROPS.includes(p)) { try { p = localStorage.getItem('ssee-prop'); } catch (e) { p = null; } }
  if (PROPS.includes(p)) state.p = p;
  // la variante de la dirección manda y queda guardada; sin ella se conserva la que está en vista
  // la selección del comparador: la de la dirección manda y queda guardada; sin ella se conserva la que está en uso
  const cq = leerCmp(q.get('cmp'));
  if (cq) { state.cmp = cq; try { localStorage.setItem('ssee-cmp', cmpTexto(cq)); } catch (e) { } }
  else if (!leerEstado.listo) { let c = null; try { c = leerCmp(localStorage.getItem('ssee-cmp')); } catch (e) { } if (c) state.cmp = c; }
  const vq = q.get('var'), vu = vq === 'ampliada' ? 'a' : vq === 'original' ? 'o' : null;
  if (vu) { state.v = vu; try { localStorage.setItem('ssee-var', vu); } catch (e) { } leerEstado.listo = true; return; }
  if (!leerEstado.listo) { let v = null; try { v = localStorage.getItem('ssee-var'); } catch (e) { } if (VARIANTES.includes(v)) state.v = v; }
  leerEstado.listo = true;
}
export const ruta = (r, extra = {}) => { const qs = new URLSearchParams({ p: state.p, ...(state.v === 'a' ? { var: 'ampliada' } : {}), ...(cmpPorDefecto() ? {} : { cmp: cmpTexto(state.cmp) }), ...extra }); return `#/${r}?${qs}`; };
// materialidad: una diferencia menor que el umbral queda dentro de la incertidumbre de los parámetros y se informa como prácticamente igual.
// En dólares, el mayor entre USD 1.000 y el 1 % del valor de referencia; en coberturas, medio punto; en empleo, medio puesto; en superficie, 0,1 ha.
export const UMBRAL = { usd: 1000, rel: 0.01, pct: 0.005, emp: 0.5, ha: 0.1 };
export const umbral = (base, t = 'usd') => t === 'pct' ? UMBRAL.pct : t === 'emp' ? UMBRAL.emp : t === 'ha' ? UMBRAL.ha : Math.max(UMBRAL.usd, UMBRAL.rel * Math.abs(base || 0));
export const marginal = (d, base, t = 'usd') => Math.abs(d) < umbral(base, t);
export const TXT_UMBRAL = 'Una diferencia menor que USD 1.000 o que el 1 % del valor de referencia, medio punto de cobertura o medio puesto queda dentro de la incertidumbre de los parámetros: se informa como prácticamente igual.';
export const fam = k => k[0];
export const esAmp = k => k.length > 1;
export const nomCfg = k => `${k[0]} ${esAmp(k) ? 'ampliada' : 'original'}`;
// la ampliada lleva el mismo tono de su familia, más claro y con trazo punteado; los seis tonos pasan el validador de paleta
// (la claridad pide rótulos directos y tabla de datos, que los gráficos tienen)
export const COLA = { A: '#7399E3', B: '#E89752', C: '#47C29F' };
export const colCfg = k => esAmp(k) ? COLA[k[0]] : COLP[k[0]];

// ---------------- componentes de lectura
export const ep = p => h('span', { class: 'ep ' + p, style: `background:${COLP[p]}`, 'aria-hidden': 'true' }, p);
// distintivo de una configuración: relleno para la original, contorno para la ampliada
export const epc = k => esAmp(k) ? h('span', { class: 'ep amp', style: `border-color:${COLP[k[0]]}`, 'aria-hidden': 'true' }, k[0]) : ep(k[0]);
export function apertura(rotulo, titulo, lede, lado) {
  return h('header', { class: 'apertura' }, rotulo ? h('p', { class: 'rotulo' }, rotulo) : null, h('h1', {}, titulo), lede ? h('p', { class: 'lede' }, lede) : null, lado ? h('div', { class: 'ap-lado' }, lado) : null);
}
export const cabecera = apertura;
export function bloque(id, titulo, ...kids) { return h('section', { class: 'sec', id, 'aria-labelledby': id + '-t' }, h('h2', { id: id + '-t' }, titulo), ...kids); }
export const prosa = (...kids) => h('div', { class: 'prosa' }, kids.map(k => typeof k === 'string' ? h('p', {}, k) : k));
export const margen = (...kids) => h('aside', { class: 'margen' }, kids.map(k => typeof k === 'string' ? h('p', {}, k) : k));
export const cifra = (valor, etiqueta, nota) => h('div', { class: 'cifra' }, h('b', {}, valor), h('span', {}, etiqueta), nota ? h('small', {}, nota) : null);
export const kpi = cifra;
export const cifras = (...items) => h('div', { class: 'cifras' }, ...items);
export const aviso = (tipo, ...kids) => h('div', { class: 'nota ' + (tipo || ''), role: tipo === 'riesgo' ? 'note' : null }, h('p', {}, ...kids));
export const nota = aviso;
export const estado = (k, t) => h('span', { class: 'estado ' + (k || '') }, t);
export function mas(resumen, ...kids) { return h('details', { class: 'mas' }, h('summary', {}, resumen), h('div', { class: 'cont' }, ...kids)); }
export function p(...kids) { return h('p', {}, ...kids); }
export function lista(items, ordenada) { return h(ordenada ? 'ol' : 'ul', {}, items.map(t => h('li', {}, t))); }
export const listaReglada = items => h('ul', { class: 'lista-reglada' }, items.map(t => h('li', {}, t)));

// tabla: cols = [{t, n (numérica), w}] ; filas = arrays de celdas (texto o nodo) ; opciones: caption, total (última fila), grupo (filas con un solo texto), cls
export function tabla(cols, filas, op = {}) {
  const thead = h('thead', {}, h('tr', {}, cols.map(c => h('th', { class: c.n ? 'n' : null, scope: 'col', style: c.w ? `width:${c.w}` : null }, c.t))));
  const tb = h('tbody', {}, filas.map((f, k) => {
    if (f && f.grupo) return h('tr', { class: 'grupo' }, h('td', { colspan: cols.length }, f.grupo));
    const cls = (op.total && k === filas.length - 1) ? 'total' : (f && f.cls) || null; const celdas = Array.isArray(f) ? f : f.c;
    return h('tr', { class: cls, id: f && f.id ? f.id : null }, celdas.map((c, j) => h(j === 0 ? 'th' : 'td', { class: cols[j] && cols[j].n ? 'n' : null, scope: j === 0 ? 'row' : null }, c)));
  }));
  return h('div', { class: 'tabla-env', tabindex: 0, role: 'region', 'aria-label': op.caption || 'Tabla' }, h('table', { class: 'tabla ' + (op.cls || '') }, op.caption ? h('caption', {}, op.caption) : null, thead, tb));
}
// pestañas subrayadas
export function tabs(items, alCambiarTab) {
  const nav = h('div', { class: 'tabs', role: 'tablist' }); const panel = h('div', { role: 'tabpanel' });
  const ir = k => {
    nav.querySelectorAll('button').forEach(b => { b.setAttribute('aria-selected', b.dataset.k === k ? 'true' : 'false'); b.tabIndex = b.dataset.k === k ? 0 : -1; });
    panel.innerHTML = ''; const it = items.find(x => x.k === k); it.render(panel); if (alCambiarTab) alCambiarTab(k);
  };
  items.forEach((it, i) => nav.append(h('button', { role: 'tab', 'data-k': it.k, 'aria-selected': 'false', onclick: () => ir(it.k),
    onkeydown: e => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); const q = items[(i + (e.key === 'ArrowRight' ? 1 : items.length - 1)) % items.length]; ir(q.k); nav.querySelector(`[data-k="${q.k}"]`).focus(); } } }, it.t)));
  return { el: h('div', {}, nav, panel), ir };
}
// control segmentado: opciones [{k, t}], valor inicial y función al cambiar
export function seg(opciones, valor, alCambiarSeg, etiqueta) {
  const el = h('div', { class: 'seg', role: 'group', 'aria-label': etiqueta || null });
  const marcar = k => el.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k ? 'true' : 'false'));
  opciones.forEach(o => el.append(h('button', { type: 'button', 'data-k': o.k, 'aria-pressed': o.k === valor ? 'true' : 'false', onclick: () => { marcar(o.k); alCambiarSeg(o.k); } }, o.t)));
  return el;
}
export function descargarCSV(nombre, cols, filas) {
  const s = [cols.join(';')].concat(filas.map(f => f.map(x => typeof x === 'number' ? String(x).replace('.', ',') : `"${String(x).replace(/"/g, '""')}"`).join(';'))).join('\n');
  const a = h('a', { href: URL.createObjectURL(new Blob(['﻿' + s], { type: 'text/csv;charset=utf-8' })), download: nombre }); document.body.append(a); a.click(); a.remove();
}
export const regimen = a => media(a.slice(15, 25));
