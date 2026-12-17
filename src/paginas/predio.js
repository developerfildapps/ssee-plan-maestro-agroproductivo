import L from 'leaflet';
import { dato, h, s, fmt, pct, state, ruta, PROPS, COLP, COLA, apertura, bloque, tabla, mas, prosa, margen, nota, estado, seg } from '../util.js';
import { figura, scaleLinear, T } from '../graf.js';
import { enVista, siguiente } from './comun.js';
import { usoTerritorio } from './ampliadas.js';
export const ancha = true;

// paleta cartográfica: la misma del sistema productivo y del relieve en 3D
export const GRUPOS = {
  existente: ['Núcleo e instalaciones existentes', '#D9D4CA'], abierta: ['Tierra abierta: cultivos y frutales', '#E2CC85'],
  ladera: ['Laderas fuertes: guadua', '#B59A52'], secundaria: ['Vegetación secundaria: café, cacao, rotación del maní y reserva', '#86A36F'],
  anegable: ['Bajo anegable: guadua y tilapia', '#86B6D1'], ribera: ['Riberas y fondos de valle', '#5E9C96'],
  bosque: ['Bosque del bloque sur: se conserva', '#3C5A44'], proteccion: ['Laderas muy fuertes: sin intervención', '#A7A99E'] };
const PROY = '#FFFFFF', PEND = '#F0B429', AGUA = '#2F7FB5';
// uso actual marcado por la Orden y clases de pendiente del relieve
const USO_HOY = { maiz: ['Maíz sembrado hoy', '#D9952B'], platano: ['Plátano sembrado hoy', '#5E8F2F'], desmonte: ['Maíz anterior, hoy desmontado', '#9B5B34'] };
const PENDIENTE = [['Menos de 5 %', '#FDEFD6'], ['5 a 12 %', '#F8CD8C'], ['12 a 25 %', '#E89448'], ['25 a 50 %', '#BE5224'], ['Más de 50 %', '#702616']];
const DIR = { 'Bomba existente': 'left', 'Entrada del predio': 'right', 'Obra de Lepanto': 'right' };
const IMG = [['relieve.png', 'Relieve sombreado', 'B'], ['color_real_20261107.png', 'Color real, 7 de noviembre de 2026', 'BG'], ['ndvi_seca_20241018.png', 'Vigor de la vegetación en seca (NDVI), 18 de octubre de 2024', 'BG'],
  ['ndwi_20260829_rel.png', 'Agua en superficie (NDWI), 29 de agosto de 2026', 'BG'], ['cobertura_202611.png', 'Cobertura, noviembre de 2026', 'BG'], ['escurrimiento.png', 'Escurrimiento', 'BS']];
let G = null;
export async function cargarGeo() {
  if (G) return G;
  const n = ['limite', 'unidades', 'curvas', 'galpones', 'sitio_sse', 'puntos', 'zonas', 'teca', 'uso_hoy', 'caminos', 'santuario', 'sitio_cerdos', 'cauces', 'ampliadas'];
  const r = await Promise.all(n.map(x => fetch(dato(`./data/geo/${x}.geojson`)).then(y => y.json())));
  G = { ...Object.fromEntries(n.map((x, k) => [x, r[k]])), fotos: await fetch(dato('./data/fotos.json')).then(x => x.json()), lim: await fetch('./data/img/limites.json').then(x => x.json()) };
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
    h('button', { class: 'cerrar', 'aria-label': 'Cerrar', onclick: cerrar }, 'Cerrar'), img, txt,
    lista ? h('div', { class: 'nav-lb' }, h('button', { onclick: () => mover(-1) }, 'Anterior'), h('button', { onclick: () => mover(1) }, 'Siguiente')) : null);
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
  el.append(apertura('El predio', 'Qué existe en el predio y qué se proyecta',
    `${fmt(D.territorio.total_ha, 2)} ha en dos bloques. El norte tiene el seminario, el núcleo, la tierra abierta y el bajo. El sur es bosque. El mapa separa lo que existe de lo que se proyecta y marca lo que todavía no tiene ubicación o autorización.`));
  el.append(enVista(D, 'El mapa muestra el uso de la tierra y los galpones de la estrategia elegida.'));
  await cargarGeo();

  // ---------------- atlas
  const mapaEl = h('div', { class: 'mapa', role: 'region', 'aria-label': 'Mapa del predio' }), lado = h('div', { class: 'atlas-lado' });
  el.append(bloque('mapa', 'Mapa del predio', h('div', { class: 'atlas' }, lado, mapaEl),
    h('p', { class: 'chico' }, 'Imágenes de base: Esri y OpenStreetMap. Unidades de terreno, lindero y curvas: levantamiento topográfico de 2025 y lectura de imágenes Sentinel-2. El relieve del bloque sur es estimado.')));
  const map = L.map(mapaEl, { zoomSnap: .25, maxZoom: 20, minZoom: 12, scrollWheelZoom: false });
  const sat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', { attribution: 'Imágenes © Esri, Maxar, Earthstar Geographics', maxZoom: 20, maxNativeZoom: 18, className: 'base-apagada' }).addTo(map);
  const osm = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© colaboradores de OpenStreetMap', maxZoom: 19, className: 'base-apagada' });
  const lim = L.geoJSON(G.limite, { style: { color: '#FFFFFF', weight: 2.5, opacity: 1 }, interactive: false }).addTo(map);
  const limSombra = L.geoJSON(G.limite, { style: { color: '#0B3440', weight: 5, opacity: .55 }, interactive: false }).addTo(map); limSombra.bringToBack();
  map.fitBounds(lim.getBounds(), { padding: [16, 16] });
  const C = {};
  C.unidades = L.geoJSON(G.unidades, { style: f => ({ color: '#FFFFFF', weight: .8, opacity: .7, fillColor: GRUPOS[f.properties.grupo][1], fillOpacity: .62 }),
    onEachFeature: (f, l) => l.bindPopup(() => { const u = usoUnidad(D, f, state.p), pr = f.properties;
      const txt = pr.grupo === 'bosque' ? `Se conserva, con apiarios en el borde. El sitio de granjas propuesto y el segundo sitio de cerdos están dentro del bosque y requieren decisión de la Orden.${u.length ? `<br><b>Granjas de la estrategia ${state.p}, si se autoriza el sitio:</b><br>${u.join('<br>')}` : ''}`
        : u.length ? `<b>Uso en la estrategia ${state.p}</b> (toda la clase de tierra del modelo):<br>${u.join('<br>')}` : 'Sin uso productivo en el plan.';
      return `<h4>${pr.nombre}</h4><b>${fmt(pr.ha, 2)} ha</b>. ${GRUPOS[pr.grupo][0]}.<br>${txt}<br><span style="color:#4A535B">Confianza del relevamiento: ${pr.confianza}</span>`; }) });
  C.sitio = L.geoJSON(G.sitio_sse, { style: () => ({ color: PEND, weight: 2.5, dashArray: '7 5', fillColor: PEND, fillOpacity: .12 }) })
    .bindPopup(l => `<h4>Sitio de granjas sur-sudeste</h4>${l.feature.properties.nombre}: ${fmt(+l.feature.properties.ha, 2)} ha, estimado.<br>Tiene bosque. Pendiente de decisión de la Orden y de permiso ambiental.`);
  const SU = seccionesUsadas(D, pid); C.galpones = L.layerGroup(); let n = 0;
  const tercios = f => { const c = f.geometry.coordinates[0], l = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    return [0, 1, 2].map(k => [l(c[0], c[1], k / 3), l(c[0], c[1], (k + 1) / 3), l(c[3], c[2], (k + 1) / 3), l(c[3], c[2], k / 3)].map(q => [q[1], q[0]])); };
  G.galpones.features.filter(f => f.properties.tipo === 'galpon').flatMap(tercios).forEach(poly => {
    n++; const usa = n <= SU.n;
    L.polygon(poly, { color: PROY, weight: 1.5, dashArray: '4 3', fillColor: usa ? COLP[pid] : '#FFFFFF', fillOpacity: usa ? .9 : .25 })
      .bindPopup(`<h4>Sección ${n} de 12 × 30 m</h4>Proyectada y condicionada. ${usa ? `La usa la estrategia ${pid}.` : `No la usa la estrategia ${pid}.`}<br>La estrategia ${pid} necesita unos ${fmt(SU.m2)} m² de galpón, ${SU.n} secciones de las 9 que admite el diseño del sitio.`).addTo(C.galpones);
  });
  C.sitio2 = L.geoJSON(G.sitio_cerdos, { style: f => f.properties.tipo === 'zona' ? { color: PEND, weight: 2.5, dashArray: '7 5', fillColor: PEND, fillOpacity: .12 } : { color: PEND, weight: 1, fillColor: PEND, fillOpacity: .5 } })
    .bindPopup(l => { const p = l.feature.properties; return `<h4>${p.nombre}</h4>${fmt(p.ha, 2)} ha, estimado. ${p.nota}<br><span style="color:#4A535B">${p.fuente}</span>`; });
  const pop = l => { const p = l.feature.properties; return `<h4>${p.nombre}</h4>${p.ha ? `${fmt(p.ha, 2)} ha. ` : p.m ? `${fmt(p.m)} m. ` : ''}${p.nota}${p.fuente ? `<br><span style="color:#4A535B">${p.fuente}</span>` : ''}`; };
  C.uso = L.geoJSON(G.uso_hoy, { style: f => ({ color: USO_HOY[f.properties.tipo][1], weight: 2.5, dashArray: f.properties.tipo === 'desmonte' ? '6 4' : null, fillColor: USO_HOY[f.properties.tipo][1], fillOpacity: f.properties.tipo === 'desmonte' ? .25 : .55 }) }).bindPopup(pop);
  C.camino = L.geoJSON(G.caminos, { style: { color: '#5A4632', weight: 4.5, opacity: .95 },
    pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 6, color: '#FFFFFF', weight: 2, fillColor: AGUA, fillOpacity: 1 }) }).bindPopup(pop);
  C.santuario = L.geoJSON(G.santuario, { style: { color: PROY, weight: 2, dashArray: '6 5', fillColor: PROY, fillOpacity: .14 },
    pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 5, color: '#1A1F24', weight: 2, fillColor: PROY, fillOpacity: 1 })
      .bindTooltip('Santuario a San José', { permanent: true, direction: 'right', offset: [8, 0], className: 'et-mapa' }) }).bindPopup(pop);
  C.cauces = L.geoJSON(G.cauces, { style: f => ({ color: AGUA, weight: { arroyo: 3.5, quebrada: 2.5, escurrimiento: 1.5 }[f.properties.clase], opacity: .95, dashArray: f.properties.relieve === 'estimado' ? '4 4' : null }) })
    .bindTooltip(l => `${l.feature.properties.nombre}, cuenca de ${fmt(l.feature.properties.cuenca_ha, 1)} ha. Relieve ${l.feature.properties.relieve}.`, { sticky: true });
  // sectores que cambian en las ampliadas: zonas medidas con la grilla de terreno; la parcela exacta se marca en el terreno
  const AMF = D.am.meta.familias, cafeHa = { A: 2, B: 1, C: 0 }[pid], rotOrig = pid !== 'B';
  const zona = (id, txt) => L.geoJSON({ type: 'FeatureCollection', features: G.ampliadas.features.filter(f => f.properties.id === id) },
    { style: () => ({ color: PROY, weight: 2, dashArray: '5 4', fillColor: COLP[pid], fillOpacity: .78 }) }).bindPopup(l => `<h4>${l.feature.properties.nombre}</h4><b>${fmt(l.feature.properties.ha, 2)} ha</b> medidas en la grilla de terreno de 2025. ${txt()}`);
  C.amp_norte = zona('norte_rotacion', () => `${pid} ampliada: ${AMF[pid].cambios[0]} El recorrido con GPS de 2027 confirma el estado y los límites. ${rotOrig ? `${pid} original usa 2,75 ha de esta zona para rotar el maní de la ladera abierta.` : 'B original no usa esta zona.'}`);
  // rotación del maní de A y C originales: 2,75 ha dentro de la zona del norte, a marcar en el terreno
  C.rot_norte = L.geoJSON({ type: 'FeatureCollection', features: G.ampliadas.features.filter(f => f.properties.id === 'norte_rotacion') },
    { style: () => ({ color: PROY, weight: 2, dashArray: '5 4', fillColor: COLP[pid], fillOpacity: .35 }) }).bindPopup(l => `<h4>Bloque de rotación del maní</h4><b>2,75 ha</b> dentro de las ${fmt(l.feature.properties.ha, 2)} ha de vegetación secundaria con menos de 15° medidas en la grilla de terreno de 2025. ${rotOrig ? `En ${pid} alterna cada año con el maní de la ladera abierta desde 2028, con ${pid === 'C' ? 'maíz para las granjas' : 'una cobertura de leguminosa'}.` : 'B no rota maní: no tiene maní en la ladera abierta.'} El recorrido con GPS de 2027 marca la parcela.`);
  C.amp_sur = zona('sur_cafe', () => cafeHa ? `${pid} ampliada: ${fmt(cafeHa, 0)} ha de café con manejo técnico bajo sombra dentro de esta zona, con la ubicación exacta a marcar en el terreno. El café y el cacao del plan aprobado también están en la vegetación secundaria.` : 'La ampliada de C no agrega café con manejo técnico.');
  C.amp_bajo = L.geoJSON({ type: 'FeatureCollection', features: G.unidades.features.filter(f => f.properties.nombre === 'Borde del bajo') },
    { style: () => ({ color: PROY, weight: 2, dashArray: '5 4', fillColor: COLP[pid], fillOpacity: .78 }) }).bindPopup(() => `<h4>Borde del bajo</h4><b>1,00 ha</b>. ${pid} original: 0,95 ha de arroz y una franja de 0,05 ha de maíz. ${pid} ampliada: arroz en toda la hectárea.`);
  const ampCapas = () => ['amp_norte', 'amp_bajo', ...(cafeHa ? ['amp_sur'] : [])];
  map.createPane('fondo').style.zIndex = 350;
  C.pendiente = L.imageOverlay('data/img/pendiente.png', G.lim.BG, { opacity: .85, pane: 'fondo' });
  C.zonas = L.geoJSON(G.zonas, { style: f => ({ color: PEND, weight: 1.5, dashArray: '2 6', fill: false }) }).bindTooltip(l => `${l.feature.properties.nombre}. ${l.feature.properties.nota}`, { sticky: true });
  C.teca = L.geoJSON(G.teca, { style: { color: PROY, weight: 3, dashArray: '8 6' } }).bindTooltip('Teca en línea sobre el lindero (proyectada)');
  const refs = G.puntos.features.filter(f => f.properties.tipo === 'referencia');
  C.ref = L.geoJSON({ type: 'FeatureCollection', features: refs }, { pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 6, color: '#1A1F24', weight: 2, fillColor: '#FFFFFF', fillOpacity: 1 })
    .bindTooltip(f.properties.nombre, { permanent: true, direction: DIR[f.properties.nombre] || 'right', offset: DIR[f.properties.nombre] === 'left' ? [-8, 0] : [8, 0], className: 'et-mapa' }) })
    .bindPopup(l => `<h4>${l.feature.properties.nombre}</h4>${l.feature.properties.nota || 'Existente.'}`);
  C.obs = L.geoJSON({ type: 'FeatureCollection', features: G.puntos.features.filter(f => f.properties.tipo === 'observacion') }, { pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 4.5, color: '#FFFFFF', weight: 1.5, fillColor: '#2A86B8', fillOpacity: 1 }) })
    .bindPopup(l => `<h4>${l.feature.properties.nombre}</h4>${l.feature.properties.subtipo}<br>${l.feature.properties.nota}`);
  C.fotos = L.layerGroup(G.fotos.filter(f => f.coord).map(f => L.circleMarker([f.coord[1], f.coord[0]], { radius: 6, color: '#FFFFFF', weight: 2, fillColor: '#1A1F24', fillOpacity: 1 })
    .bindPopup(`<h4>${f.titulo}</h4>${f.lote}<br><img src="${f.min}" alt="${f.titulo}" style="max-width:220px;margin:6px 0"><br><a href="#" data-foto="${f.id}">Ver grande</a>`)));
  C.curvas = L.geoJSON(G.curvas, { style: f => ({ color: '#FFFFFF', weight: f.properties.z % 10 === 0 ? 1.1 : .5, opacity: .8 }), interactive: false });
  const imgs = Object.fromEntries(IMG.map(([f, , b]) => [f, L.imageOverlay('data/img/' + f, G.lim[b], { opacity: .8 })]));
  map.on('popupopen', e => { const a = e.popup.getElement().querySelector('[data-foto]'); if (a) a.addEventListener('click', ev => { ev.preventDefault(); lightbox(G.fotos.find(f => f.id === a.dataset.foto)); }); });

  // capas y modos
  const casillas = {};
  const capa = (k, txt, muestra, nota2) => { const cb = h('input', { type: 'checkbox' }); casillas[k] = cb; cb.addEventListener('change', () => cb.checked ? C[k].addTo(map) : map.removeLayer(C[k]));
    return h('label', { class: 'capa' }, cb, muestra, h('span', {}, txt, nota2 ? h('small', {}, nota2) : null)); };
  Object.entries(imgs).forEach(([f, l]) => { C['img:' + f] = l; });
  const mm = (estilo) => h('span', { class: 'mm', style: estilo, 'aria-hidden': 'true' });
  const MODOS = {
    existe: ['unidades', 'uso', 'camino', 'ref'], proyecta: ['unidades', 'camino', 'galpones', 'teca', 'santuario', 'ref', ...(D.variante === 'a' ? ampCapas() : rotOrig ? ['rot_norte'] : [])], decidir: ['sitio', 'sitio2', 'zonas', 'ref'],
    relevamiento: ['cauces', 'fotos', 'obs', 'curvas', 'ref'], compara: ['unidades', 'ref', ...ampCapas()] };
  const aplicar = m => { C.unidades.setStyle(f => ({ fillOpacity: m === 'compara' ? .22 : .62 }));
    Object.keys(casillas).forEach(k => { const on = MODOS[m].includes(k); casillas[k].checked = on; if (on) C[k].addTo(map); else map.removeLayer(C[k]); });
    [C.camino, C.santuario, C.ref].forEach(c => { if (c._map) c.bringToFront(); }); explic.replaceChildren(...EXPL[m]()); };
  const EXPL = {
    existe: () => [h('p', {}, 'Uso actual de la tierra según el levantamiento de 2025 y las imágenes satelitales. Los puntos blancos son construcciones existentes.'), h('p', {}, 'El maíz, el plátano, el desmonte y el camino los marcó la Orden el 16 de diciembre de 2026, con formas aproximadas. El camino va sobre un terraplén de piedra y tierra y no se inunda.')],
    proyecta: () => [h('p', {}, `Lo que el plan construye con la estrategia ${pid}. Las secciones de galpón en color son las que usa ${pid}; las claras completan el diseño del sitio y no se construyen. Todo lo proyectado se dibuja con borde blanco punteado.`), h('p', {}, 'El santuario a San José es un proyecto de la Orden con ubicación aproximada.')],
    decidir: () => [h('p', {}, 'El amarillo punteado marca lo que espera una decisión de la Orden o un permiso. El segundo sitio de cerdos queda junto a los galpones, dentro del bosque. El relleno amarillo es la parte que la cobertura de noviembre de 2026 no clasifica como bosque.'), h('p', {}, h('b', {}, 'Sin ubicación definida, no se dibujan: '), 'reservorios, albarrada y camino al sitio de granjas. El lote anexado de 11 ha que usa C tampoco se dibuja: no tiene relevamiento.')],
    compara: () => [h('p', {}, `Sectores que cambian entre ${pid} original y ${pid} ampliada, con borde blanco punteado. ${AMF[pid].cambios.join(' ')}`), h('p', {}, 'Las zonas salen de la grilla de terreno de 2025: vegetación secundaria con menos de 15° al norte y al sur de Lepanto. La parcela exacta dentro de cada zona se marca en el terreno. El lote anexado de C no está dibujado y no cambia.')],
    relevamiento: () => [h('p', {}, 'Fotos de las recorridas del 7 y del 9 de diciembre de 2026, observaciones de campo y curvas de nivel cada 2 m del bloque norte.'), h('p', {}, 'Los cauces salen del relieve con una cuenca de 1 ha o más. Los del bloque sur van punteados porque su relieve es estimado.')] };
  const explic = h('div', { class: 'atlas-ex' }); let capasDet;
  const base = h('select', { 'aria-label': 'Imagen de base' }, h('option', { value: 's' }, 'Imagen satelital atenuada'), h('option', { value: 'o' }, 'OpenStreetMap'), h('option', { value: 'n' }, 'Sin imagen de base'));
  base.addEventListener('change', () => { [sat, osm].forEach(l => map.removeLayer(l)); if (base.value === 's') sat.addTo(map); if (base.value === 'o') osm.addTo(map); });
  lado.append(h('h3', {}, 'Qué mostrar'),
    seg([{ k: 'existe', t: 'Existe' }, { k: 'proyecta', t: 'Se proyecta' }, { k: 'decidir', t: 'Falta decidir' }, { k: 'relevamiento', t: 'Relevamiento' }, { k: 'compara', t: 'Original y ampliada' }], 'existe', aplicar, 'Modo del mapa'),
    explic,
    capasDet = h('details', { class: 'capas-det', open: window.innerWidth > 860 || null }, h('summary', {}, 'Capas del mapa'),
    h('div', { class: 'atlas-g' }, h('h4', {}, 'Existe'), capa('unidades', 'Unidades de terreno', mm('background:linear-gradient(90deg,#E2CC85 0 33%,#86A36F 33% 66%,#3C5A44 66%)')),
      h('div', { class: 'ley-uso' }, Object.values(GRUPOS).flatMap(([t, c]) => [h('i', { class: 'mm', style: `background:${c}` }), h('span', {}, t)])),
      capa('uso', 'Cultivos y desmonte marcados por la Orden', mm(`background:${USO_HOY.maiz[1]}`), 'Formas aproximadas.'),
      h('div', { class: 'ley-uso' }, Object.values(USO_HOY).flatMap(([t, c]) => [h('i', { class: 'mm', style: `background:${c}` }), h('span', {}, t)])),
      capa('camino', 'Camino en terraplén y sus cruces con escurrimientos', mm('background:transparent;border-top:4px solid #5A4632;height:0;margin-top:8px')),
      capa('ref', 'Seminario, obra de Lepanto, bomba y entrada', mm('background:#fff;border:2px solid #1A1F24;border-radius:50%'))),
    h('div', { class: 'atlas-g' }, h('h4', {}, 'Se proyecta'), capa('galpones', `Galpones: secciones que usa ${pid}`, mm(`background:${COLP[pid]};outline:1.5px dashed #fff;outline-offset:-3px`), 'Condicionados a la decisión de 2036.'),
      capa('teca', 'Teca en el lindero', mm('background:transparent;border-top:3px dashed #1A1F24;height:0;margin-top:8px')),
      capa('santuario', 'Santuario a San José', mm('background:#fff;border:2px dashed #1A1F24;border-radius:50%'), 'Proyecto de la Orden, ubicación aproximada.'),
      capa('rot_norte', 'Bloque de rotación del maní', mm(`background:${COLP[pid]};opacity:.5;outline:1.5px dashed #fff;outline-offset:-3px`), 'A y C originales: 2,75 ha dentro de la zona.'),
      capa('amp_norte', 'Rotación del bloque norte', mm(`background:${COLP[pid]};outline:1.5px dashed #fff;outline-offset:-3px`), 'Solo en las ampliadas.'),
      capa('amp_sur', 'Zona del café con manejo técnico', mm(`background:${COLP[pid]};outline:1.5px dashed #fff;outline-offset:-3px`), 'Solo en las ampliadas de A y B.'),
      capa('amp_bajo', 'Arroz en todo el borde del bajo', mm(`background:${COLP[pid]};outline:1.5px dashed #fff;outline-offset:-3px`), 'Solo en las ampliadas.')),
    h('div', { class: 'atlas-g' }, h('h4', {}, 'Falta decidir'), capa('sitio', 'Sitio de granjas sur-sudeste, con bosque', mm(`background:transparent;border:2px dashed ${PEND}`)),
      capa('sitio2', 'Segundo sitio de cerdos, junto a los galpones', mm(`background:${PEND};opacity:.6;border:2px dashed ${PEND}`), 'Dentro del bosque. A confirmar con GPS.'),
      capa('zonas', 'Distancias mínimas por olor', mm(`background:transparent;border:2px dotted ${PEND};border-radius:50%`))),
    h('div', { class: 'atlas-g' }, h('h4', {}, 'Relevamiento'), capa('fotos', 'Fotos de las recorridas', mm('background:#1A1F24;border:2px solid #fff;border-radius:50%')),
      capa('obs', 'Observaciones de campo', mm('background:#2A86B8;border:1.5px solid #fff;border-radius:50%')), capa('curvas', 'Curvas de nivel cada 2 m', mm('background:transparent;border-top:1px solid #1A1F24;height:0;margin-top:8px')),
      capa('cauces', 'Arroyos, quebradas y escurrimientos', mm(`background:transparent;border-top:3px solid ${AGUA};height:0;margin-top:8px`), 'Punteados donde el relieve es estimado.'),
      capa('pendiente', 'Pendiente de las laderas', mm(`background:linear-gradient(90deg,${PENDIENTE.map(x => x[1]).join(',')})`)),
      h('div', { class: 'ley-uso' }, PENDIENTE.flatMap(([t, c]) => [h('i', { class: 'mm', style: `background:${c}` }), h('span', {}, t)]))),
    h('div', { class: 'atlas-g' }, h('h4', {}, 'Imágenes satelitales'), ...IMG.map(([f, t]) => capa('img:' + f, t, null)), h('h4', {}, 'Imagen de base'), base)));
  aplicar('existe');

  // ---------------- superficies
  const cls = Object.entries(D.territorio.clases).filter(([, v]) => v.disponible > 0 && !v.anexo), anx = D.territorio.anexo, lan = D.territorio.clases.LAN;
  const tot = q => fmt(cls.reduce((a, [, v]) => a + (q ? v.usada[q] : v.disponible), 0), 2);
  el.append(bloque('superficies', 'Superficies',
    prosa('La tabla usa las clases de tierra del modelo. Cada clase suma partes de varias unidades del mapa. La superficie usada es la del régimen.'),
    figSup(cls),
    tabla([{ t: 'Clase de tierra' }, { t: 'Disponible (ha)', n: 1 }, { t: 'Usada por A', n: 1 }, { t: 'Usada por B', n: 1 }, { t: 'Usada por C', n: 1 }],
      [...cls.map(([, v]) => [v.n, fmt(v.disponible, 2), fmt(v.usada.A, 2), fmt(v.usada.B, 2), fmt(v.usada.C, 2)]),
        ['Total de las clases productivas', tot(), tot('A'), tot('B'), tot('C')]], { total: true, caption: 'Tierra disponible y usada por clase dentro del lindero medido, régimen' }),
    anx ? nota('', h('b', {}, `Lote anexado de ${fmt(anx.ha, 0)} ha. `), `${anx.nota} ${anx.alambrado ? anx.alambrado + ' ' : ''}Solo C lo usa, entero, para la cría bovina. El modelo supone ${pct(anx.aprovechable_central, 0)} aprovechable, ${fmt(anx.ha * anx.aprovechable_central, 1)} ha. A y B no lo usan.`) : null,
    sitiosC(D),
    mas('Unidades de terreno del relevamiento', tabla([{ t: 'Unidad del mapa' }, { t: 'ha', n: 1 }, { t: 'Destino' }, { t: 'Confianza del relevamiento' }],
      G.unidades.features.map(f => f.properties).sort((a, b) => b.ha - a.ha).map(u => [u.nombre, fmt(u.ha, 2), GRUPOS[u.grupo][0], u.confianza]), { caption: 'Unidades de terreno del relevamiento' }))));

  el.append(usoTerritorio(D));

  // ---------------- pendientes
  el.append(bloque('pendientes', 'Lo que todavía no tiene ubicación o autorización',
    prosa(`El modelo cierra su balance de tierra. El terreno todavía no lo confirma en ${['', 'un punto', 'dos puntos', 'tres puntos', 'cuatro puntos', 'cinco puntos', 'seis puntos'][D.territorio.incompatibilidades.length] || D.territorio.incompatibilidades.length + ' puntos'}. Ninguno se resuelve inventando una ubicación.`),
    h('dl', { class: 'dl-filas riesgos' }, D.territorio.incompatibilidades.flatMap(x => [h('dt', {}, x.n), h('dd', {}, h('p', {}, x.detalle), estado('pend', x.estado))])),
    nota('riesgo', h('b', {}, 'Bosque. '), D.territorio.autorizacion.institucional, ' ', D.territorio.autorizacion.ambiental)));

  // ---------------- relieve 3D
  let limpiar3d = null;
  const v3 = h('div', { id: 'vista3d', class: 'v3-espera' }, h('button', { class: 'btn', onclick: async () => { v3.innerHTML = ''; v3.classList.remove('v3-espera'); const m = await import('./relieve3d.js'); limpiar3d = await m.montar(v3, D); } }, 'Cargar el relieve en 3D'));
  el.append(bloque('relieve', 'Relieve en tres dimensiones', prosa('El bloque norte usa el levantamiento topográfico de 2025. El relieve del bloque sur es estimado, con error de varios metros. Donde no hay dato el terreno no se dibuja.'), v3));

  // ---------------- fotos
  const gal = h('div', { class: 'galeria' });
  G.fotos.forEach(f => gal.append(h('button', { type: 'button', onclick: () => lightbox(f, G.fotos), 'aria-label': 'Ampliar: ' + f.titulo }, h('img', { src: f.min, alt: '', loading: 'lazy' }), h('span', {}, f.titulo))));
  el.append(bloque('fotos', 'Fotografías de las recorridas', prosa('Recorridas de la Orden del 7 y del 9 de diciembre de 2026, en la estación de lluvias. Muestran el bajo anegado, el maíz sembrado, el gallinero existente y la obra de Lepanto.'), gal,
    siguiente(['Producción', 'Qué se produce en cada parte del predio', 'produccion'], ['Implementación', 'Validaciones territoriales y calendario', 'implementacion'])));
  return () => { map.remove(); if (limpiar3d) limpiar3d(); };
}

// tierra disponible y usada por clase
// los dos sitios de cerdos de C: corrales, superficie construida y zona
function sitiosC(D) {
  const S = D.territorio.sitios_cerdos_C; if (!S) return null;
  const a = S.sitio1, b = S.sitio2;
  return h('div', {},
    tabla([{ t: 'Sitio de cerdos de C' }, { t: 'Desde', n: 1 }, { t: 'Madres' }, { t: 'Corrales (m²)', n: 1 }, { t: 'Construida (m²)', n: 1 }, { t: 'Zona' }, { t: 'Estado' }],
      [[a.n, String(a.desde), a.madres, fmt(a.corrales_m2, 0), fmt(a.construida_m2, 0), 'Dentro del sitio sur-sudeste', 'Pendiente de decisión de la Orden'],
        [b.n, String(b.desde), b.madres, fmt(b.corrales_m2, 0), fmt(b.construida_m2, 0), `Zona propuesta de ${fmt(b.zona_ha, 2)} ha, ${fmt(b.zona_sin_bosque_ha, 2)} ha sin bosque`, b.estado]],
      { caption: 'Superficie de los dos sitios de cerdos de C, máximo del horizonte' }),
    h('p', { class: 'chico' }, S.nota));
}

function figSup(cls) {
  const CL = { PL: '#E2CC85', LAD: '#B59A52', BAJ: '#86B6D1', BJD: '#86B6D1', RIP: '#5E9C96', REC: '#A7A99E', SEC: '#86A36F', GRJ: '#7A7F78', GR2: '#7A7F78' };
  const filas = cls.slice().sort((a, b) => b[1].disponible - a[1].disponible);
  const libre = filas.find(([k]) => k === 'SEC');
  const minLibre = libre ? Math.min(...PROPS.map(q => libre[1].disponible - libre[1].usada[q])) : 0;
  return figura({ titulo: `La tierra abierta, el bajo, las laderas y las riberas se usan casi por completo${libre ? `; la vegetación secundaria conserva al menos ${fmt(minLibre, 1)} ha libres` : ''}`,
    bajada: 'Hectáreas disponibles (barra clara) y usadas en régimen por A, B y C, por clase de tierra del modelo, dentro del lindero medido.', alto: w => filas.length * (w < 640 ? 56 : 40) + 30,
    leyenda: [{ t: 'Disponible', color: T.piedra2 }, ...PROPS.map(q => ({ t: `Usada por ${q}`, color: COLP[q] }))],
    datos: { cols: ['Clase', 'Disponible', 'A', 'B', 'C'], filas: filas.map(([, v]) => [v.n, v.disponible, v.usada.A, v.usada.B, v.usada.C]) }, fuente: 'Fuente: modelo del proyecto y levantamiento de 2025.' },
  ({ svg, w, tip }) => {
    const angosto = w < 640, lab = angosto ? 0 : 230, fh = angosto ? 56 : 40, x = scaleLinear().domain([0, Math.max(...filas.map(([, v]) => v.disponible))]).range([lab + 4, w - 120]);
    filas.forEach(([k, v], i) => { const y = i * fh + (angosto ? 22 : 6);
      svg.append(s('rect', { x: 0, y: angosto ? y - 13 : y + 4, width: 10, height: 10, fill: CL[k] || '#A7A99E' }));
      svg.append(s('text', { x: 16, y: angosto ? y - 4 : y + 13, 'font-size': 13, fill: T.tinta }, !angosto && v.n.length > 30 ? v.n.split(',')[0] : v.n));
      svg.append(s('rect', { x: x(0), y, width: x(v.disponible) - x(0), height: 26, fill: T.piedra2 }));
      PROPS.forEach((q, j) => svg.append(s('rect', { x: x(0), y: y + 2 + j * 8, width: Math.max(0, x(v.usada[q]) - x(0)), height: 6, fill: COLP[q] })));
      svg.append(s('text', { x: x(v.disponible) + 8, y: y + 15, 'font-size': 13, fill: T.tinta }, `${fmt(v.disponible, v.disponible < 1 ? 2 : 1)} ha`));
      const hit = s('rect', { class: 'g-hit', x: 0, y, width: w, height: fh - 4 });
      hit.addEventListener('mousemove', () => tip.mostrar(`<b>${v.n}</b><div class="f"><span>Disponible</span><span>${fmt(v.disponible, 2)} ha</span></div>${PROPS.map(q => `<div class="f"><span>${q}</span><span>${fmt(v.usada[q], 2)} ha</span></div>`).join('')}`, x(v.disponible), y)); hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
  });
}
