import { h, fmt, state, setState, seccion, nota, enlace, $, $$, sinAcento } from '../util.js';
import L from 'leaflet';
import { cargarGeo, lightbox, USO132 } from './territorio.js';
import { IMPLS } from './comun.js';

let G = null, mapas = [], D = null, capasDin = [], vista = '2d';
const IMG = [['relieve.png', 'Relieve sombreado', 'B'], ['color_real_20261107.png', 'Color real, 7/11/2026', 'BG'], ['ndvi_seca_20241018.png', 'NDVI de seca, 18/10/2024', 'BG'], ['ndvi_humeda_2025_2026.png', 'NDVI de lluvias 2025-2026', 'BG'],
  ['ndmi_seca_rel.png', 'NDMI de seca (humedad)', 'BG'], ['ndwi_20260829_rel.png', 'NDWI 29/08/2026 (agua)', 'BG'], ['cobertura_202611.png', 'Cobertura de noviembre de 2026', 'BG'], ['suelo_pardo_20260831.png', 'Suelo desnudo 31/08/2026', 'BG'], ['escurrimiento.png', 'Escurrimiento', 'BS']];

function secciones(f) {
  // divide un galpón de 12 × 90 m en tres secciones de 30 m
  const c = f.geometry.coordinates[0]; const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  return [0, 1, 2].map(k => [lerp(c[0], c[1], k / 3), lerp(c[0], c[1], (k + 1) / 3), lerp(c[3], c[2], (k + 1) / 3), lerp(c[3], c[2], k / 3)].map(p => [p[1], p[0]]));
}
function anioSeccion(i, n) { const k = D.impl[i].fisico.findIndex(f => f.secciones >= n); return k < 0 ? null : 2027 + k; }
function crearMapa(el, i, conControles) {
  const map = L.map(el, { zoomSnap: .25, maxZoom: 20, minZoom: 12 });
  const osm = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© <a href="https://www.openstreetmap.org/copyright">colaboradores de OpenStreetMap</a>', maxZoom: 19, maxNativeZoom: 19 });
  const sat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', { attribution: 'Imágenes © Esri, Maxar, Earthstar Geographics y la comunidad de usuarios de SIG', maxZoom: 20, maxNativeZoom: 18 });
  sat.addTo(map);
  const lim = L.geoJSON(G.limite, { style: { color: '#ffef9a', weight: 3, fill: false }, interactive: false }).addTo(map);
  map.fitBounds(lim.getBounds(), { padding: [10, 10] });
  const capas = {};
  capas.uso = L.geoJSON(G.uso_v5, { style: f => ({ color: f.properties.color, weight: 1, fillOpacity: .35 }), onEachFeature: (f, l) => l.on('click', e => {
    const p = f.properties, u = USO132(D, i, p.id);
    L.popup().setLatLng(e.latlng).setContent(`<h4>${p.nombre}</h4><b>${fmt(p.ha, 2)} ha</b> del relevamiento<br><b>Versión ${D.meta.version}, implementación ${i}:</b> ${u.length ? u.map(x => `${x.n} (${fmt(x.ha, 2)} ha)`).join('; ') : (['VAL', 'PRO', 'RIB'].includes(p.id) ? 'protección' : p.id === 'BOS' ? 'conservación, apiario y sitios de granjas' : 'sin actividad del modelo')}<br><span style="color:#5f5c54">Versión 5.1 (histórico): ${p.uso}</span>`).openOn(map);
  }) });
  capas.curvas = L.geoJSON(G.curvas, { style: f => ({ color: '#f6f1e7', weight: f.properties.z % 10 === 0 ? 1.2 : .5, opacity: .8 }), interactive: false });
  capas.sitio = L.geoJSON(G.sitio_sse, { style: f => ({ color: '#f59e0b', weight: 1.5, dashArray: f.properties.ha < 1 ? '4 4' : null, fillOpacity: .1 }) }).bindTooltip(l => `${l.feature.properties.nombre}: ${fmt(l.feature.properties.ha, 2)} ha (estimado)`);
  capas.galpones = L.layerGroup();
  capas.prolong = L.geoJSON({ type: 'FeatureCollection', features: G.galpones.features.filter(f => f.properties.tipo === 'prolongacion') }, { style: { color: '#ef4444', weight: 1.5, dashArray: '5 5', fill: false } })
    .bindTooltip(l => `${l.feature.properties.nombre}: ${l.feature.properties.motivo}`);
  capas.variante = L.geoJSON({ type: 'FeatureCollection', features: G.galpones.features.filter(f => f.properties.tipo === 'variante') }, { style: { color: '#14b8a6', weight: 1.5, dashArray: '2 6', fill: false } })
    .bindTooltip(l => `${l.feature.properties.nombre}. Variante con toda la plataforma en pendiente de hasta 25 %`);
  capas.zonas = L.geoJSON(G.zonas, { style: f => ({ color: f.properties.tipo === 'busqueda' ? '#f59e0b' : '#c084fc', weight: 1.5, dashArray: '8 6', fill: false }) }).bindTooltip(l => `${l.feature.properties.nombre}. ${l.feature.properties.nota}`, { sticky: true });
  capas.ref = L.geoJSON({ type: 'FeatureCollection', features: G.puntos.features.filter(f => f.properties.tipo === 'referencia') }, { pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 6, color: '#111', weight: 1.5, fillColor: '#fff', fillOpacity: 1 }) })
    .bindTooltip(l => `${l.feature.properties.nombre}${l.feature.properties.nota ? '. ' + l.feature.properties.nota : ''}`);
  capas.obs = L.geoJSON({ type: 'FeatureCollection', features: G.puntos.features.filter(f => f.properties.tipo === 'observacion') }, { pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 5, color: '#0ea5e9', weight: 1, fillColor: '#7dd3fc', fillOpacity: .9 }) })
    .bindPopup(l => `<h4>${l.feature.properties.nombre}</h4>${l.feature.properties.subtipo}<br>${l.feature.properties.nota}`);
  capas.fotos = L.layerGroup(G.fotos.filter(f => f.coord).map(f => L.circleMarker([f.coord[1], f.coord[0]], { radius: 7, color: '#fff', weight: 2, fillColor: '#b8913a', fillOpacity: 1 })
    .bindPopup(`<h4>${f.titulo}</h4>${f.fecha.split('-').reverse().join('/')} ${f.hora || ''}<img src="${f.min}" alt="${f.titulo}"><br><a href="#" data-foto="${f.id}">Ver grande</a>`)));
  capas.infra51 = L.geoJSON({ type: 'FeatureCollection', features: G.puntos.features.filter(f => f.properties.tipo === 'infra_v51') }, { pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 5, color: '#78716c', fillColor: '#d6d3d1', fillOpacity: 1, dashArray: '2 2' }) })
    .bindPopup(l => `<h4>${l.feature.properties.nombre}</h4><i>${l.feature.properties.estado}</i><br>${l.feature.properties.nota}`);
  capas.teca = L.geoJSON(G.teca, { style: { color: '#f59e0b', weight: 4, dashArray: '8 6' } }).bindTooltip('Teca en línea sobre el lindero (propuesta histórica v5.1)');
  capas.img = {};
  IMG.forEach(([f, n, b]) => { capas.img[f] = L.imageOverlay('data/img/' + f, G.lim[b], { opacity: .75 }); });
  ['uso', 'sitio', 'galpones', 'zonas', 'ref', 'fotos'].forEach(k => capas[k].addTo(map));
  map.on('popupopen', e => { const a = e.popup.getElement().querySelector('[data-foto]'); if (a) a.addEventListener('click', ev => { ev.preventDefault(); lightbox(G.fotos.find(f => f.id === a.dataset.foto)); }); });
  const m = { map, capas, base: { sat, osm }, i };
  pintarGalpones(m);
  return m;
}
function pintarGalpones(m) {
  m.capas.galpones.clearLayers(); const y = state.anio, i = m.i; let n = 0;
  G.galpones.features.filter(f => f.properties.tipo === 'galpon').forEach(f => {
    secciones(f).forEach((poly, k) => {
      n++; const a = anioSeccion(i, n), hecho = a && a <= y;
      L.polygon(poly, { color: '#7c2d12', weight: 1.5, fillColor: hecho ? '#ea580c' : '#fed7aa', fillOpacity: hecho ? .85 : .25, dashArray: hecho ? null : '3 3' })
        .bindPopup(`<h4>Sección ${n} de 12 × 30 m</h4>${f.properties.nombre}. Plataforma a cota ${f.properties.cota} m.<br>Implementación ${i}: ${a ? 'construida en ' + a : 'no se construye'}.<br>${hecho ? 'Existe en ' + y : 'Todavía no existe en ' + y}. Proyectado y condicionado a Agrocalidad.`).addTo(m.capas.galpones);
    });
  });
}
function controles(m, cont) {
  const c = m.capas; cont.innerHTML = '';
  const chk = (txt, layer, on) => { const cb = h('input', { type: 'checkbox', checked: on ? true : null }); cb.addEventListener('change', () => cb.checked ? layer.addTo(m.map) : m.map.removeLayer(layer)); return h('label', {}, cb, txt); };
  cont.append(h('h4', {}, 'Mapa base'));
  const bs = h('select', { 'aria-label': 'Mapa base' }, h('option', { value: 'sat' }, 'Imagen satelital'), h('option', { value: 'osm' }, 'OpenStreetMap'), h('option', { value: 'no' }, 'Sin mapa base'));
  bs.addEventListener('change', () => { Object.values(m.base).forEach(l => m.map.removeLayer(l)); if (m.base[bs.value]) m.base[bs.value].addTo(m.map); }); cont.append(bs);
  cont.append(h('h4', {}, 'Proyecto (versión ' + D.meta.version + ')'),
    chk('Galpones por año e implementación', c.galpones, true), chk('Sitio sur-sudeste (pendiente hasta 25 % y 20 %)', c.sitio, true), chk('Prolongaciones de 12 × 30 m evaluadas', c.prolong, false),
    chk('Variante de 72, 99 y 99 m', c.variante, false), chk('Zona de búsqueda del segundo sitio y distancias por olor', c.zonas, true), chk('Uso del suelo por unidad', c.uso, true));
  cont.append(h('h4', {}, 'Relevamiento'), chk('Puntos de referencia', c.ref, true), chk('Fotos georreferenciadas', c.fotos, true), chk('Observaciones de campo', c.obs, false), chk('Curvas de nivel cada 2 m', c.curvas, false),
    chk('Propuestas de la versión 5.1 (histórico)', c.infra51, false), chk('Teca en el lindero (histórico)', c.teca, false));
  cont.append(h('h4', {}, 'Imágenes satelitales e índices'));
  IMG.forEach(([f, n]) => {
    const cb = h('input', { type: 'checkbox' }), op = h('input', { type: 'range', min: 0, max: 1, step: .05, value: .75, 'aria-label': 'Opacidad ' + n });
    cb.addEventListener('change', () => cb.checked ? c.img[f].addTo(m.map) : m.map.removeLayer(c.img[f])); op.addEventListener('input', () => c.img[f].setOpacity(+op.value));
    cont.append(h('div', { class: 'op-row' }, h('label', { style: 'flex:1' }, cb, n), op));
  });
  cont.append(nota('Fuente de las imágenes: Sentinel-2 procesado en FinnApp Agro. El relieve del bloque sur es estimado.'));
}
function medicion(m, wrap) {
  let modo = null, pts = [], capa = L.layerGroup().addTo(m.map); const out = h('div', { class: 'medida', hidden: true });
  wrap.style.position = 'relative'; wrap.append(out);
  const dist = (a, b) => { const R = 6371000, r = Math.PI / 180, dl = (b.lat - a.lat) * r, dn = (b.lng - a.lng) * r; const x = Math.sin(dl / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dn / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(x)); };
  const area = ps => { const lat0 = ps[0].lat * Math.PI / 180; const xy = ps.map(p => [p.lng * 111320 * Math.cos(lat0), p.lat * 110574]); let s = 0; xy.forEach((p, k) => { const q = xy[(k + 1) % xy.length]; s += p[0] * q[1] - q[0] * p[1]; }); return Math.abs(s) / 2; };
  const pinta = () => {
    capa.clearLayers(); if (!pts.length) { out.hidden = true; return; } out.hidden = false;
    if (modo === 'd') { L.polyline(pts, { color: '#facc15', weight: 3 }).addTo(capa); let d = 0; for (let k = 1; k < pts.length; k++) d += dist(pts[k - 1], pts[k]); out.textContent = `Distancia: ${fmt(d)} m (clic para sumar puntos)`; }
    else { L.polygon(pts, { color: '#facc15', weight: 2, fillOpacity: .25 }).addTo(capa); const a = pts.length > 2 ? area(pts) : 0; out.textContent = `Superficie: ${fmt(a)} m² · ${fmt(a / 10000, 2)} ha`; }
  };
  m.map.on('click', e => { if (!modo) return; pts.push(e.latlng); pinta(); });
  const b = (t, md) => h('button', { class: 'btn sec', onclick: () => { modo = md; pts = []; pinta(); m.map.getContainer().style.cursor = md ? 'crosshair' : ''; } }, t);
  return h('div', { class: 'fila' }, b('Medir distancia', 'd'), b('Medir superficie', 'a'), b('Terminar', null));
}

export async function render(main, ctx) {
  D = ctx.D; G = G || await cargarGeo(); mapas = [];
  vista = ctx.sub === '3d' ? '3d' : ctx.sub === 'comparar' ? 'comparar' : '2d';
  main.append(h('div', { class: 'eyebrow' }, 'Mapa interactivo'), h('h1', {}, 'La finca en el mapa'));
  main.append(h('p', { class: 'lede' }, 'Capas del relevamiento y del proyecto. Los galpones cambian con la implementación y el año elegidos arriba: las secciones llenas existen en ese año y las punteadas todavía no.'));
  main.append(h('div', { class: 'tabs no-print' }, ...[['2d', 'Mapa'], ['comparar', 'Comparar dos implementaciones'], ['3d', 'Vista 3D del relieve']].map(([id, t]) => h('a', { class: 'tab' + (vista === id ? ' on' : ''), href: enlace('mapa', id === '2d' ? '' : id) }, t))));
  if (vista === '3d') { const m3 = await import('./terreno3d.js'); return m3.render(main, ctx); }
  if (vista === 'comparar') {
    const sel = state.comp.length >= 2 ? [state.ref, state.comp.find(x => x !== state.ref)] : ['A', 'C'];
    main.append(nota(`Izquierda: implementación ${sel[0]} (referencia). Derecha: ${sel[1]}. Año ${state.anio}. Los dos mapas se mueven juntos. Elegí la comparación en el comparador o con los selectores de arriba.`));
    const w = h('div', { class: 'mapa2' }); main.append(w);
    sel.forEach(i => { const c = h('div'); const el = h('div', { class: 'mapa' }); c.append(h('h3', {}, `${i} · ${D.impl[i].nombre}`), el, h('p', { class: 'nota', id: 'res-' + i })); w.append(c); mapas.push(crearMapa(el, i)); });
    const [a, b] = mapas; let mov = false;
    a.map.on('move', () => { if (mov) return; mov = true; b.map.setView(a.map.getCenter(), a.map.getZoom(), { animate: false }); mov = false; });
    b.map.on('move', () => { if (mov) return; mov = true; a.map.setView(b.map.getCenter(), b.map.getZoom(), { animate: false }); mov = false; });
    resumen(); return () => mapas.forEach(m => m.map.remove());
  }
  const wrap = h('div', { class: 'mapa-wrap' }), ctl = h('div', { class: 'mapa-ctrl' }), el = h('div', { class: 'mapa' });
  const mw = h('div'); mw.append(el); wrap.append(ctl, mw); main.append(wrap);
  const m = crearMapa(el, state.impl); mapas.push(m); controles(m, ctl);
  // búsqueda de actividades
  const sa = h('select', { 'aria-label': 'Ubicar una actividad' }, h('option', { value: '' }, 'Ubicar una actividad…'), ...D.actividades.map(a => h('option', { value: a.a }, a.n)));
  sa.addEventListener('change', () => {
    const a = D.actividades.find(x => x.a === sa.value); if (!a) return; const ids = a.poligonos || [];
    const fs = G.uso_v5.features.filter(f => ids.includes(f.properties.id)); let target = fs.length ? L.geoJSON({ type: 'FeatureCollection', features: fs }) : null;
    if (a.clase === 'GRJ') target = L.geoJSON(G.sitio_sse); if (a.clase === 'GR2') target = L.geoJSON(G.zonas.features[0]);
    if (target) { m.map.fitBounds(target.getBounds(), { padding: [30, 30] }); const hl = target.setStyle({ color: '#facc15', weight: 4, fill: false }).addTo(m.map); setTimeout(() => m.map.removeLayer(hl), 4000); }
    const p = a.por_impl[state.impl]; L.popup().setLatLng(m.map.getCenter()).setContent(`<h4>${a.n}</h4>${a.clase_n}. ${p ? `Escala máxima ${fmt(p.escala)} ${p.unidad_fisica}; ${fmt(p.superficie, 2)} ha en régimen; inicio previsto en ${p.inicio}.` : `No integra la implementación ${state.impl}.`}<br><a href="${enlace('actividades', a.a)}">Abrir la ficha</a>`).openOn(m.map);
  });
  const share = h('button', { class: 'btn sec', onclick: async () => { const c = m.map.getCenter(); const url = location.href.split('#')[0] + enlace('mapa', '', { v: `${c.lat.toFixed(5)},${c.lng.toFixed(5)},${m.map.getZoom()}` }); try { await navigator.clipboard.writeText(url); share.textContent = 'Enlace copiado'; } catch (e) { prompt('Enlace a esta vista', url); } } }, 'Copiar enlace a esta vista');
  main.append(h('div', { class: 'fila', style: 'margin-top:10px' }, sa, medicion(m, mw), share));
  const v = ctx.q.get('v'); if (v) { const [la, lo, z] = v.split(',').map(Number); m.map.setView([la, lo], z); }
  main.append(h('p', { class: 'nota', id: 'res-' + state.impl }));
  resumen();
  main.append(nota('El segundo sitio porcino no tiene coordenadas: se muestra la zona de búsqueda. Las prolongaciones de 12 × 30 m se dibujan para mostrar por qué no entran. La variante de 72, 99 y 99 m queda dentro de la pendiente de hasta 25 % con menos corte.', 'cond'));
  return () => mapas.forEach(x => x.map.remove());
}
function resumen() {
  mapas.forEach(m => {
    const el = document.getElementById('res-' + m.i); if (!el) return; const f = D.impl[m.i].fisico[state.anio - 2027];
    const obras = [...Object.entries(D.impl[m.i].fix), ...Object.entries(D.impl[m.i].wat)].filter(([, y]) => y && y <= state.anio).map(([k]) => (D.instalaciones.find(x => x.k === k) || {}).n || k);
    el.innerHTML = `<b>${state.anio}, implementación ${m.i}:</b> ${fmt(f.galpon_m2)} m² de galpón en ${f.secciones} secciones, ${fmt(f.pollitos)} pollitos por año, ${fmt(f.cerdos)} cerdos, ${fmt(f.vacas)} vacas, ${fmt(f.tilapia_ha, 2)} ha de tilapia, ${fmt(f.guadua_ha, 1)} ha de guadua. Obras hechas: ${obras.join('; ') || 'ninguna'}.`;
  });
}
export function actualiza(st, p, ctx) {
  if (vista === '3d') return;
  if (p.impl && vista === '2d') { mapas.forEach(m => m.i = st.impl); const el = $('[id^=res-]'); if (el) el.id = 'res-' + st.impl; }
  if (vista === 'comparar' && (p.impl || p.comp || p.ref)) { ctx.ir('mapa', 'comparar'); return; }
  mapas.forEach(pintarGalpones); resumen();
}
