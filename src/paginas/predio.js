import L from 'leaflet';
import { h, fmt, state, ruta, cabecera, bloque, tabla, aviso, mas, p as P, COLP } from '../util.js';
import { enVista, siguiente } from './comun.js';
export const ancha = true;

export const GRUPOS = {
  existente: ['Núcleo e instalaciones existentes', '#c2410c'], abierta: ['Tierra abierta: cultivos y frutales', '#d4b84a'],
  ladera: ['Laderas fuertes: guadua', '#9c7a3c'], secundaria: ['Vegetación secundaria: café, cacao y reserva', '#86a95f'],
  anegable: ['Bajo anegable: guadua y tilapia', '#4f8fbf'], ribera: ['Riberas y fondos de valle', '#2a8a8f'],
  bosque: ['Bosque del bloque sur: se conserva', '#2f5a33'], proteccion: ['Laderas muy fuertes: sin intervención', '#7a7a68'] };
const IMG = [['relieve.png', 'Relieve sombreado', 'B'], ['color_real_20261107.png', 'Color real, 7/11/2026', 'BG'], ['ndvi_seca_20241018.png', 'Vigor de la vegetación en seca (NDVI), 18/10/2024', 'BG'],
  ['ndwi_20260829_rel.png', 'Agua en superficie (NDWI), 29/08/2026', 'BG'], ['cobertura_202611.png', 'Cobertura, noviembre de 2026', 'BG'], ['escurrimiento.png', 'Escurrimiento', 'BS']];
let G = null;
export async function cargarGeo() {
  if (G) return G;
  const n = ['limite', 'unidades', 'curvas', 'galpones', 'sitio_sse', 'puntos', 'zonas', 'teca'];
  const r = await Promise.all(n.map(x => fetch(`./data/geo/${x}.geojson`).then(y => y.json())));
  G = { ...Object.fromEntries(n.map((x, k) => [x, r[k]])), fotos: await fetch('./data/fotos.json').then(x => x.json()), lim: await fetch('./data/img/limites.json').then(x => x.json()) };
  return G;
}
export function lightbox(f, lista) {
  let k = lista ? lista.indexOf(f) : -1;
  const img = h('img', { src: f.archivo, alt: f.titulo }), txt = h('p', {});
  const pinta = x => { img.src = x.archivo; img.alt = x.titulo; txt.textContent = `${x.titulo}. ${x.descripcion && x.descripcion !== x.titulo ? x.descripcion + '. ' : ''}${x.lote}. ${x.coord ? 'Ubicación por GPS del teléfono.' : 'Sin georreferenciar.'}`.replace(/\.\./g, '.'); };
  const cerrar = () => { lb.remove(); document.removeEventListener('keydown', tecla); };
  const mover = d => { if (k < 0) return; k = (k + d + lista.length) % lista.length; pinta(lista[k]); };
  const tecla = e => { if (e.key === 'Escape') cerrar(); if (e.key === 'ArrowRight') mover(1); if (e.key === 'ArrowLeft') mover(-1); };
  const lb = h('div', { class: 'lightbox', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Fotografía ampliada', onclick: e => { if (e.target === lb) cerrar(); } },
    h('button', { 'aria-label': 'Cerrar', onclick: cerrar }, '×'), img, txt,
    lista ? h('div', { style: 'display:flex;gap:10px;margin-top:8px' }, h('button', { class: 'btn sec', style: 'position:static;font-size:15px', onclick: () => mover(-1) }, 'Anterior'), h('button', { class: 'btn sec', style: 'position:static;font-size:15px', onclick: () => mover(1) }, 'Siguiente')) : null);
  pinta(f); document.body.append(lb); lb.querySelector('button').focus(); document.addEventListener('keydown', tecla);
}

function usoUnidad(D, f, pid) {
  const pr = f.properties, P0 = D.props[pid];
  const acts = Object.values(D.actividades_def).filter(a => pr.clases.includes(a.clase) && P0.actividades[a.a] && P0.actividades[a.a].superficie[24] > 0.005);
  return acts.map(a => `${a.n}: ${fmt(P0.actividades[a.a].superficie[24], 2)} ha`);
}
function seccionesUsadas(D, pid) {
  const a = D.props[pid].actividades.POC; if (!a) return { m2: 0, n: 0 };
  const m2 = a.nivel_reg * D.avicola.mod.m2_lote; return { m2, n: Math.ceil(m2 / 360 - 1e-6) };
}

export async function render(el, { D }) {
  const pid = state.p;
  el.append(cabecera('El predio', 'Qué existe en el predio y qué se proyecta',
    `${fmt(D.territorio.total_ha, 2)} ha en dos bloques. El norte tiene el seminario, el núcleo, la tierra abierta y el bajo. El sur es bosque. El mapa separa lo que existe de lo que se proyecta y marca lo que todavía no tiene ubicación o autorización.`));
  el.append(enVista(D, 'El mapa muestra el uso de la tierra y los galpones de la estrategia elegida.'));
  await cargarGeo();

  const mapaEl = h('div', { class: 'mapa', role: 'region', 'aria-label': 'Mapa del predio' }), ley = h('div', { class: 'leyenda', role: 'group', 'aria-label': 'Capas del mapa' });
  el.append(bloque('mapa', 'Mapa del predio', h('div', { class: 'mapa-lyt' }, mapaEl, ley),
    h('p', { class: 'peq mute' }, 'Imágenes de base: Esri y OpenStreetMap. Unidades de terreno, lindero y curvas: levantamiento topográfico de 2025 y lectura de imágenes Sentinel-2. El relieve del bloque sur es estimado.')));
  const map = L.map(mapaEl, { zoomSnap: .25, maxZoom: 20, minZoom: 12, scrollWheelZoom: false });
  const sat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', { attribution: 'Imágenes © Esri, Maxar, Earthstar Geographics', maxZoom: 20, maxNativeZoom: 18 }).addTo(map);
  const osm = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© colaboradores de OpenStreetMap', maxZoom: 19 });
  const lim = L.geoJSON(G.limite, { style: { color: '#ffe680', weight: 3 }, interactive: false }).addTo(map);
  map.fitBounds(lim.getBounds(), { padding: [10, 10] });
  const C = {};
  C.unidades = L.geoJSON(G.unidades, { style: f => ({ color: GRUPOS[f.properties.grupo][1], weight: 1, fillColor: GRUPOS[f.properties.grupo][1], fillOpacity: .42 }),
    onEachFeature: (f, l) => l.bindPopup(() => { const u = usoUnidad(D, f, state.p), pr = f.properties;
      const txt = pr.grupo === 'bosque' ? `Se conserva, con apiarios en el borde. El sitio de granjas propuesto está dentro del bosque y requiere decisión de la Orden.${u.length ? `<br><b>Granjas de la estrategia ${state.p}, si se autoriza el sitio:</b><br>${u.join('<br>')}` : ''}`
        : u.length ? `<b>Uso en la estrategia ${state.p}</b> (toda la clase de tierra del modelo):<br>${u.join('<br>')}` : 'Sin uso productivo en el plan.';
      return `<h4>${pr.nombre}</h4><b>${fmt(pr.ha, 2)} ha</b> · ${GRUPOS[pr.grupo][0]}<br>${txt}<br><span style="color:#5a574e">Confianza del relevamiento: ${pr.confianza}</span>`; }) }).addTo(map);
  C.sitio = L.geoJSON(G.sitio_sse, { style: f => ({ color: '#e0901f', weight: 2, dashArray: '6 5', fillOpacity: .08 }) })
    .bindPopup(l => `<h4>Sitio de granjas sur-sudeste</h4>${l.feature.properties.nombre}: ${fmt(+l.feature.properties.ha, 2)} ha, estimado.<br>Tiene bosque. Pendiente de decisión de la Orden y de permiso ambiental.`).addTo(map);
  const SU = seccionesUsadas(D, pid); C.galpones = L.layerGroup().addTo(map); let n = 0;
  const tercios = f => { const c = f.geometry.coordinates[0], l = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    return [0, 1, 2].map(k => [l(c[0], c[1], k / 3), l(c[0], c[1], (k + 1) / 3), l(c[3], c[2], (k + 1) / 3), l(c[3], c[2], k / 3)].map(q => [q[1], q[0]])); };
  G.galpones.features.filter(f => f.properties.tipo === 'galpon').flatMap(tercios).forEach(poly => {
    n++; const usa = n <= SU.n;
    L.polygon(poly, { color: '#7c2d12', weight: 1.4, fillColor: usa ? '#ea580c' : '#fde3c8', fillOpacity: usa ? .85 : .3, dashArray: usa ? null : '3 3' })
      .bindPopup(`<h4>Sección ${n} de 12 × 30 m</h4>Proyectada y condicionada. ${usa ? `La usa la estrategia ${pid}.` : `No la usa la estrategia ${pid}.`}<br>La estrategia ${pid} necesita unos ${fmt(SU.m2)} m² de galpón, ${SU.n} secciones de las 9 que admite el diseño del sitio.`).addTo(C.galpones);
  });
  C.zonas = L.geoJSON(G.zonas, { style: f => ({ color: f.properties.tipo === 'busqueda' ? '#e0901f' : '#b07ad8', weight: 1.5, dashArray: '8 6', fill: false }) }).bindTooltip(l => `${l.feature.properties.nombre}. ${l.feature.properties.nota}`, { sticky: true }).addTo(map);
  C.teca = L.geoJSON(G.teca, { style: { color: '#e9c46a', weight: 4, dashArray: '8 6' } }).bindTooltip('Teca en línea sobre el lindero (proyectada)');
  C.ref = L.geoJSON({ type: 'FeatureCollection', features: G.puntos.features.filter(f => f.properties.tipo === 'referencia') }, { pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 7, color: '#111', weight: 2, fillColor: '#fff', fillOpacity: 1 }) })
    .bindTooltip(l => `${l.feature.properties.nombre}${l.feature.properties.nota ? '. ' + l.feature.properties.nota : ''}`).addTo(map);
  C.obs = L.geoJSON({ type: 'FeatureCollection', features: G.puntos.features.filter(f => f.properties.tipo === 'observacion') }, { pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 5, color: '#0b6fa4', weight: 1, fillColor: '#7cc6ec', fillOpacity: .95 }) })
    .bindPopup(l => `<h4>${l.feature.properties.nombre}</h4>${l.feature.properties.subtipo}<br>${l.feature.properties.nota}`);
  C.fotos = L.layerGroup(G.fotos.filter(f => f.coord).map(f => L.circleMarker([f.coord[1], f.coord[0]], { radius: 7, color: '#fff', weight: 2, fillColor: '#a87f2a', fillOpacity: 1 })
    .bindPopup(`<h4>${f.titulo}</h4>${f.lote}<br><img src="${f.min}" alt="${f.titulo}" style="max-width:220px;margin:6px 0"><br><a href="#" data-foto="${f.id}">Ver grande</a>`)));
  C.curvas = L.geoJSON(G.curvas, { style: f => ({ color: '#fbf6e8', weight: f.properties.z % 10 === 0 ? 1.2 : .5, opacity: .85 }), interactive: false });
  const imgs = Object.fromEntries(IMG.map(([f, , b]) => [f, L.imageOverlay('data/img/' + f, G.lim[b], { opacity: .75 })]));
  map.on('popupopen', e => { const a = e.popup.getElement().querySelector('[data-foto]'); if (a) a.addEventListener('click', ev => { ev.preventDefault(); lightbox(G.fotos.find(f => f.id === a.dataset.foto)); }); });

  const chk = (txt, capa, on, sw, nota) => { const cb = h('input', { type: 'checkbox', checked: on || null }); cb.addEventListener('change', () => cb.checked ? capa.addTo(map) : map.removeLayer(capa));
    return h('label', {}, cb, sw ? h('span', { class: 'sw', style: sw }) : null, h('span', {}, txt, nota ? h('small', { class: 'mute', style: 'display:block' }, nota) : null)); };
  const base = h('select', { 'aria-label': 'Imagen de base' }, h('option', { value: 's' }, 'Imagen satelital'), h('option', { value: 'o' }, 'OpenStreetMap'), h('option', { value: 'n' }, 'Sin imagen de base'));
  base.addEventListener('change', () => { [sat, osm].forEach(l => map.removeLayer(l)); if (base.value === 's') sat.addTo(map); if (base.value === 'o') osm.addTo(map); });
  ley.append(h('h4', { style: 'margin-top:0' }, 'Uso de la tierra'), chk('Unidades de terreno', C.unidades, true),
    ...Object.entries(GRUPOS).map(([, [t, c]]) => h('div', { style: 'display:flex;gap:9px;margin:4px 0 4px 26px;font-size:13.5px' }, h('span', { class: 'sw', style: `background:${c}` }), t)),
    h('h4', {}, 'Existente'), chk('Seminario, obra de Lepanto, bomba y entrada', C.ref, true, 'background:#fff;border-radius:50%'),
    h('h4', {}, 'Proyectado'), chk(`Galpones: secciones que usa la estrategia ${pid}`, C.galpones, true, 'background:#ea580c', 'Las secciones claras completan el diseño del sitio y no se construyen en esta estrategia.'),
    chk('Teca en el lindero', C.teca, false, 'background:#e9c46a'),
    h('h4', {}, 'Pendiente de decisión'), chk('Sitio de granjas sur-sudeste, con bosque', C.sitio, true, 'background:transparent;border:2px dashed #e0901f'),
    chk('Distancias mínimas por olor y zona de búsqueda del segundo sitio', C.zonas, true, 'background:transparent;border:2px dashed #b07ad8'),
    h('p', { class: 'peq mute', style: 'margin:6px 0 0' }, 'Sin ubicación definida, no se dibujan: reservorios, albarrada, camino al sitio de granjas y segundo sitio de granjas.'),
    h('h4', {}, 'Relevamiento'), chk('Fotos de las recorridas', C.fotos, false, 'background:#a87f2a;border-radius:50%'), chk('Observaciones de campo', C.obs, false, 'background:#7cc6ec;border-radius:50%'), chk('Curvas de nivel cada 2 m', C.curvas, false),
    h('h4', {}, 'Imágenes satelitales'), ...IMG.map(([f, t]) => chk(t, imgs[f], false)), h('h4', {}, 'Imagen de base'), base);

  // superficies
  const cls = Object.entries(D.territorio.clases).filter(([, v]) => v.disponible > 0);
  el.append(bloque('superficies', 'Superficies',
    P('La tabla usa las clases de tierra del modelo. Cada clase suma partes de varias unidades del mapa. La superficie usada es la del régimen.'),
    tabla([{ t: 'Clase de tierra' }, { t: 'Disponible (ha)', n: 1 }, { t: 'Usada por A', n: 1 }, { t: 'Usada por B y C', n: 1 }],
      [...cls.map(([, v]) => [v.n, fmt(v.disponible, 2), fmt(v.usada.A, 2), fmt(v.usada.B, 2)]),
        ['Total de las clases productivas', fmt(cls.reduce((s, [, v]) => s + v.disponible, 0), 2), fmt(cls.reduce((s, [, v]) => s + v.usada.A, 0), 2), fmt(cls.reduce((s, [, v]) => s + v.usada.B, 0), 2)]], { total: true, caption: 'Tierra disponible y usada por clase, régimen' }),
    tabla([{ t: 'Unidad del mapa' }, { t: 'ha', n: 1 }, { t: 'Destino' }, { t: 'Confianza del relevamiento' }],
      G.unidades.features.map(f => f.properties).sort((a, b) => b.ha - a.ha).map(u => [u.nombre, fmt(u.ha, 2), GRUPOS[u.grupo][0], u.confianza]), { caption: 'Unidades de terreno del relevamiento' })));

  // incompatibilidades
  el.append(bloque('pendientes', 'Lo que todavía no tiene ubicación o autorización',
    P('El modelo cierra su balance de tierra. El terreno todavía no lo confirma en cuatro puntos. Ninguno se resuelve inventando una ubicación.'),
    h('div', { class: 'grid2' }, D.territorio.incompatibilidades.map(x => h('div', { class: 'tarjeta' }, h('h3', {}, x.n), P(x.detalle), h('span', { class: 'chip pend' }, x.estado)))),
    aviso('riesgo', h('b', {}, 'Bosque. '), D.territorio.autorizacion.institucional, ' ', D.territorio.autorizacion.ambiental)));

  // relieve 3D
  const v3 = h('div', { id: 'vista3d', style: 'display:grid;place-items:center;background:#ece6d8' }, h('button', { class: 'btn', onclick: async () => { v3.innerHTML = ''; v3.style.display = 'block'; const m = await import('./relieve3d.js'); limpiar3d = await m.montar(v3, D); } }, 'Cargar el relieve en 3D'));
  el.append(bloque('relieve', 'Relieve en tres dimensiones', P('El bloque norte usa el levantamiento topográfico de 2025. El relieve del bloque sur es estimado, con error de varios metros. Donde no hay dato el terreno no se dibuja.'), v3));

  // fotos
  const gal = h('div', { class: 'galeria' });
  G.fotos.forEach(f => gal.append(h('button', { type: 'button', onclick: () => lightbox(f, G.fotos), 'aria-label': 'Ampliar: ' + f.titulo }, h('img', { src: f.min, alt: '', loading: 'lazy' }), h('span', {}, f.titulo))));
  el.append(bloque('fotos', 'Fotografías de las recorridas', P('Recorridas de la Orden del 7 y del 9 de diciembre de 2026, en la estación de lluvias. Muestran el bajo anegado, el maíz sembrado, el gallinero existente y la obra de Lepanto.'), gal,
    siguiente(['Producción', 'Qué se produce en cada parte del predio', 'produccion'], ['Implementación', 'Validaciones territoriales y calendario', 'implementacion'])));
  let limpiar3d = null;
  return () => { map.remove(); if (limpiar3d) limpiar3d(); };
}
