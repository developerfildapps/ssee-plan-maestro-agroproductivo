import { h, fmt, usd, state, tabla, seccion, nota, enlace, cert } from '../util.js';
import { IMPLS } from './comun.js';
import { grafico } from '../charts.js';
import L from 'leaflet';

export const USO132 = (D, i, id) => {
  const map = { NUC: ['PL'], GRP: ['PL'], LAD: ['LAD'], GRB: ['BAJ'], SAF: ['SEC'], BAJ: ['BJD'], REC: ['REC'], RIB: ['RIP'], BOS: ['GRJ', 'GR2'], HUE: [], VAL: [], PRO: [] };
  const cls = map[id] || [];
  return D.actividades.filter(a => cls.includes(a.clase) && a.por_impl[i] && a.por_impl[i].superficie > 0.005).map(a => ({ n: a.n, ha: a.por_impl[i].superficie, a: a.a }));
};
export async function cargarGeo() {
  const nombres = ['limite', 'unidades', 'curvas', 'galpones', 'sitio_sse', 'puntos', 'zonas', 'teca'];
  const r = await Promise.all(nombres.map(n => fetch(`./data/geo/${n}.geojson`).then(x => x.json())));
  const fotos = await fetch('./data/fotos.json').then(x => x.json());
  const lim = await fetch('./data/img/limites.json').then(x => x.json());
  return { ...Object.fromEntries(nombres.map((n, k) => [n, r[k]])), fotos, lim };
}
export function lightbox(f) {
  const lb = h('div', { class: 'lightbox', role: 'dialog', 'aria-label': f.titulo, onclick: e => { if (e.target === lb) lb.remove(); } },
    h('button', { 'aria-label': 'Cerrar', onclick: () => lb.remove() }, '×'), h('img', { src: f.archivo, alt: f.titulo }),
    h('p', {}, `${f.titulo}. ${f.descripcion || ''} ${f.lectura ? 'Lectura: ' + f.lectura : ''} ${f.fecha.split('-').reverse().join('/')}${f.hora ? ' ' + f.hora : ''}. ${f.coord ? 'Ubicación por GPS del teléfono.' : 'Sin georreferenciar.'}`));
  document.body.append(lb); lb.querySelector('button').focus();
  const k = e => { if (e.key === 'Escape') { lb.remove(); document.removeEventListener('keydown', k); } }; document.addEventListener('keydown', k);
}

export async function render(main, { D }) {
  const G = await cargarGeo(); const i = state.impl;
  main.append(h('div', { class: 'eyebrow' }, 'El establecimiento'), h('h1', {}, 'Territorio y diagnóstico'));
  main.append(h('p', { class: 'lede' }, `Predio de ${fmt(D.territorio.total_ha, 2)} ha de la Orden de San Elías en el sitio San Plácido, parroquia Pedro Pablo Gómez, cantón Jipijapa, Manabí. Tiene un bloque norte con el seminario, el núcleo y el bajo, y un bloque sur cubierto de bosque. El proyecto lo nombra como un predio de unas 100 ha; la superficie medida en el relevamiento de febrero de 2025 es de ${fmt(D.territorio.total_ha, 2)} ha. No toda esa superficie es agrícola: la mayor parte es bosque, vegetación secundaria, laderas muy fuertes y riberas.`));
  { const U = Object.fromEntries(G.unidades.features.map(f => [f.properties.id, f.properties.ha])), T = D.territorio, sumU = ids => ids.reduce((a, k) => a + (U[k] || 0), 0);
    main.append(seccion('Superficies del predio', 'Cada superficie del relevamiento y su relación con la producción. La superficie productiva disponible es la que el modelo puede usar fuera de las áreas excluidas.',
      tabla(['Superficie', 'ha', 'Qué incluye'], [
        ['Superficie total relevada', fmt(T.total_ha, 2), 'Polígono del levantamiento de febrero de 2025'],
        ['Bosque del bloque sur', fmt(U.BOS || 0, 2), 'Conservación y apicultura. El sitio de granjas ocupa 0,68 ha con autorización de desmonte'],
        ['Vegetación secundaria', fmt(U.SAF || 0, 2), 'Café bajo sombra en una parte; el resto queda como reserva'],
        ['Laderas muy fuertes y fondos de valle', fmt(sumU(['PRO', 'VAL']), 2), 'Protección permanente'],
        ['Riberas y corredores húmedos', fmt(U.RIB || 0, 2), 'Guadua en riberas y protección'],
        ['Bajo anegable junto a Lepanto', fmt(U.BAJ || 0, 2), 'Se satura con lluvias intensas. Guadua y estanques de tilapia, estos condicionados a la prueba de infiltración'],
        ['Laderas fuertes del bloque norte', fmt(U.REC || 0, 2), 'Guadua y cobertura permanente'],
        ['Tierra abierta del bloque norte', fmt(sumU(['LAD', 'GRP', 'GRB']), 2), 'Ladera abierta, plano y borde del bajo: cultivos, frutales y cacao'],
        ['Núcleo, huerta e infraestructura existente', fmt(sumU(['NUC', 'HUE']), 2), 'Seminario, obra de Lepanto, bomba, tanques, gallinero y huerta'],
        ['Superficie productiva disponible', fmt(T.disponible_produccion, 1), 'Suma de las clases de tierra que el modelo puede usar'],
        ...IMPLS.map(x => [`Superficie usada por la propuesta ${x}`, fmt(T.usada_produccion[x], 1), 'Promedio de régimen']),
        ['Áreas cuya aptitud requiere validación', 'no medido', 'Segundo sitio de granjas, relieve del bloque sur y la vegetación secundaria libre que podría admitir frutales o pasturas']], { num: [1] }))); }
  //
  // contexto regional
  const m = h('div', { class: 'mapa', style: 'height:380px;border-radius:10px;border:1px solid var(--linea)' });
  main.append(seccion('Localización', 'El predio en su región, con las localidades de la red comercial estudiada. Las ciudades se marcan en su ubicación aproximada.', m));
  const map = L.map(m, { scrollWheelZoom: false }).setView([-1.55, -80.6], 10);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© <a href="https://www.openstreetmap.org/copyright">colaboradores de OpenStreetMap</a>', maxZoom: 18 }).addTo(map);
  L.geoJSON(G.limite, { style: { color: '#9b3b2f', weight: 2, fillOpacity: .2 } }).bindTooltip('Predio del seminario').addTo(map);
  D.mercado.lugares.forEach(l => {
    let ll = l.lat ? [l.lat, l.lon] : null;
    if (!ll) { const p = G.puntos.features.find(f => f.properties.nombre.startsWith('Casa parroquial')); if (p) ll = [p.geometry.coordinates[1], p.geometry.coordinates[0]]; }
    if (ll) L.circleMarker(ll, { radius: 7, color: '#1f3d2b', fillColor: '#b8913a', fillOpacity: .9 }).bindTooltip(`${l.n} · ${fmt(l.pob)} habitantes (censo 2022)`).addTo(map);
  });
  // distribución
  const polys = G.unidades.features.map(f => f.properties).sort((a, b) => b.ha - a.ha);
  const el = h('div', { class: 'chart' });
  main.append(seccion('Cómo se reparte el predio', `Unidades de terreno del relevamiento, sin superposiciones. La propuesta ${i} usa ${fmt(D.territorio.usada_produccion[i], 1)} de las ${fmt(D.territorio.disponible_produccion, 1)} ha aptas fuera de las áreas excluidas.`, el));
  grafico(el, { aria: 'Superficie por unidad de terreno', legend: { show: false }, grid: { left: 260 }, tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } }, xAxis: { type: 'value', name: 'ha' }, yAxis: { type: 'category', data: polys.map(p => p.nombre).reverse() },
    series: [{ type: 'bar', data: polys.map(p => ({ value: p.ha, itemStyle: { color: p.color } })).reverse(), label: { show: true, position: 'right', formatter: p => fmt(p.value, 2) + ' ha' } }] });
  const filas = polys.map(p => { const u = USO132(D, i, p.id); return [p.nombre, fmt(p.ha, 2), u.length ? u.map(x => `${x.n} (${fmt(x.ha, 2)} ha)`).join('; ') : (['VAL', 'PRO', 'RIB'].includes(p.id) ? 'Protección' : p.id === 'BOS' ? 'Conservación y apiario' : 'sin uso productivo')]; });
  main.append(tabla(['Unidad', 'ha', `Uso en régimen, propuesta ${i}`], filas, { num: [1], caption: 'Unidades de terreno y su uso' }));
  main.append(tabla(['Clase de tierra del modelo', 'Disponible (ha)', ...IMPLS.map(x => 'Usada ' + x)], Object.entries(D.territorio.clases.C).map(([k, v]) => [D.territorio.clase_n[k] || k, fmt(v.disponible, 2), ...IMPLS.map(x => fmt((D.territorio.clases[x][k] || {}).usada, 2))]), { num: [1, 2, 3, 4], caption: 'Tierra disponible y usada por clase' }));
  main.append(nota(D.territorio.nota_bosque, 'cond'));
  // relieve, agua y cobertura
  main.append(seccion('Relieve, agua y cobertura', null, h('div', { class: 'grid g3' },
    h('div', { class: 'card' }, h('h3', {}, 'Relieve'), h('p', {}, 'El bloque norte tiene levantamiento topográfico de 2025 con curvas cada metro. El bloque sur solo tiene relieve estimado por color en FinnApp Agro, con error de varios metros.'), cert('medido'), cert('estimado'), h('p', {}, h('a', { href: enlace('mapa', '3d') }, 'Ver la vista 3D →'))),
    h('div', { class: 'card' }, h('h3', {}, 'Agua'), h('p', {}, 'El bajo junto a Lepanto recibe la escorrentía de 6,3 ha y se satura en lluvias. Un arroyo casi permanente cruza el predio. La bomba de 2 HP del pozo actual llena los 10.000 litros de los dos tanques en unas 3 horas. Se pueden hacer más perforaciones. Hay una cisterna junto al camino nuevo.'), cert('medido'), h('p', {}, h('a', { href: enlace('agua') }, 'Ver el balance de agua →'))),
    h('div', { class: 'card' }, h('h3', {}, 'Cobertura'), h('p', {}, 'Sentinel-2 en FinnApp Agro: color real, NDVI de seca y de lluvias, NDMI y NDWI. El bloque sur es bosque. El bloque norte combina núcleo, ladera abierta y vegetación secundaria.'), cert('medido'), h('p', {}, h('a', { href: enlace('mapa') }, 'Ver las capas en el mapa →'))))));
  // estado de la infraestructura
  main.append(seccion('Qué existe y qué se proyecta', null, tabla(['Elemento', 'Estado'], [
    ['Seminario, obra de Lepanto, bomba, tanques y gallinero actual', 'Existente'], ['Camino nuevo de Lepanto y cisterna formada al extraer tierra', 'Existente'], ['Maíz y plátano junto a Lepanto', 'Existente'],
    ['Sitio de granjas sur-sudeste, camino, galpones, bodega, planta y faena', 'Proyectado, condicionado a Agrocalidad y al desmonte'], ['Segundo sitio para la granja porcina comercial', 'Condicionado: zona de búsqueda sin coordenadas confirmadas'],
    ['Estanques de tilapia y reservorios', 'Proyectados, condicionados a la prueba de infiltración'], ['Pozos 2 y 3', 'Condicionados a la licencia de agua'], ['Albarrada en la garganta del bajo', 'Condicionada a estudio hidráulico y autorización'],
    ['Lindero sur-este y casas vecinas', 'Pendiente de recorrida con GPS']])));
  // fotos
  const gal = h('div', { class: 'galeria' });
  G.fotos.forEach(f => gal.append(h('figure', { tabindex: 0, onclick: () => lightbox(f), onkeydown: e => { if (e.key === 'Enter') lightbox(f); } }, h('img', { src: f.min, alt: f.titulo, loading: 'lazy' }), h('figcaption', {}, `${f.fecha.split('-').reverse().join('/')} · ${f.titulo}`))));
  main.append(seccion('Fotos de campo', `${G.fotos.length} fotos tomadas por la Orden el 7 y el 9 de diciembre de 2026. ${G.fotos.filter(f => f.coord).length} tienen ubicación por GPS y aparecen en el mapa. Las fotos se publican sin metadatos.`, gal));
  const obs = G.puntos.features.filter(f => f.properties.tipo === 'observacion');
  main.append(h('details', { class: 'mas' }, h('summary', {}, `Observaciones de campo (${obs.length})`), tabla(['Punto', 'Tipo', 'Descripción'], obs.map(f => [f.properties.nombre, f.properties.subtipo, f.properties.nota]))));
  return () => map.remove();
}
