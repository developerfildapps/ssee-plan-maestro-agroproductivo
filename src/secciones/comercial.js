import { h, fmt, usd, state, seccion, nota, tabla } from '../util.js';
import { grafico, IMPLCOL } from '../charts.js';
import { IMPLS } from './comun.js';
import L from 'leaflet';

export async function render(main, { D }) {
  const i = state.impl, d = D.impl[i];
  main.append(h('div', { class: 'eyebrow' }, 'Comercialización'), h('h1', {}, 'Se vende solo lo que se produce'));
  main.append(h('p', { class: 'lede' }, 'La venta es por pedidos con entrega en puntos fijos de Pedro Pablo Gómez, Jipijapa y Paján (nivel A) y después Puerto López y otros destinos (nivel B). Cada pedido se arma con producción propia: no se compra producto terminado para revender.'));
  main.append(nota(D.mercado.consumidor_equivalente));
  const y = state.anio, k = y - 2027, P = D.productos, F = d.flujos;
  const tablaProd = reg => {
    const v = arr => !arr ? 0 : reg ? arr.slice(15, 25).reduce((s, x) => s + x, 0) / 10 : (arr[k] || 0);
    const filas = Object.keys(F).map(p => { const f = Object.fromEntries(Object.entries(F[p]).map(([kk, a]) => [kk, v(a)])), pr = P[p] || {};
      return { p, f, pr, fac: f.v1 * (pr.precio_local || 0) + f.v2 * (pr.precio_otro || 0) }; }).filter(x => x.f.bruto > 0.5).sort((a, b) => b.fac - a.fac);
    return tabla(['Producto', 'Unidad', 'Producido', 'A transformación u obra propia', 'Uso interno', 'Consumo del seminario', 'Venta por pedidos', 'Venta a otros compradores', 'Merma', 'Precio por pedidos', 'Facturación'],
      filas.map(({ p, f, pr, fac }) => [pr.n || p, pr.u_txt || '', fmt(f.bruto), fmt(f.proceso + f.obra), fmt(f.uso || 0), fmt(f.auto), fmt(f.v1), fmt(f.v2), fmt(f.merma || 0), pr.precio_local ? usd(pr.precio_local, 2) : 'no se vende', usd(fac)]),
      { num: [2, 3, 4, 5, 6, 7, 8, 9, 10], ordenable: true, caption: reg ? 'Promedio anual de 2042 a 2051' : `Año ${y}` });
  };
  main.append(seccion('Productos y volúmenes', `Implementación ${i} · ${d.nombre}. Cada producto en su unidad. Lo que va a transformación propia, como la leche a queso o el cerdo a chacinados, no se vende como materia prima. La venta a otros compradores del pollo, las legumbres y el maní en cáscara es una proyección condicionada a conseguirlos.`, tablaProd(true), tablaProd(false),
    nota(`El transporte de los pedidos está en el costo del canal, que se paga por consumidor equivalente. Las hortalizas, la fruta, el plátano y las legumbres suman además un costo de acondicionamiento por kilo y una merma. El detalle está en <a href="#/destino">Destino de la producción</a>.`)));
  const el = h('div', { class: 'chart' });
  main.append(seccion('Consumidores equivalentes por año', 'La escala comercial crece con la producción. Son clientes a conseguir.', el));
  grafico(el, { aria: 'Consumidores equivalentes por implementación', xAxis: { type: 'category', data: D.meta.anios }, yAxis: { type: 'value', name: 'consumidores' }, series: IMPLS.map(x => ({ name: `${x} · ${D.impl[x].corto}`, type: 'line', step: 'end', symbol: 'none', color: IMPLCOL[x], data: D.mercado.consumidores[x] })) });
  const m = h('div', { style: 'height:380px;border-radius:10px;border:1px solid var(--linea)' });
  main.append(seccion('Mercado regional', 'Ciudades con su población del censo 2022 y su nivel. Las rutas de reparto no están verificadas.', m, tabla(['Lugar', 'Población', 'Nivel', 'Relación con el cantón', 'Estado'], D.mercado.tabla.map(r => r.slice(0, 5).concat([r[5] || ''])).map(r => [r[0], r[1], r[2], r[3], r[5]]))));
  const lim = await fetch('./data/geo/limite.geojson').then(x => x.json()), pts = await fetch('./data/geo/puntos.geojson').then(x => x.json());
  const map = L.map(m, { scrollWheelZoom: false }).setView([-1.5, -80.6], 10);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© <a href="https://www.openstreetmap.org/copyright">colaboradores de OpenStreetMap</a>' }).addTo(map);
  const pred = L.geoJSON(lim, { style: { color: '#9b3b2f', weight: 2 } }).addTo(map); const c = pred.getBounds().getCenter();
  D.mercado.lugares.forEach(l => { let ll = l.lat ? [l.lat, l.lon] : null; if (!ll) { const p = pts.features.find(f => f.properties.nombre.startsWith('Casa parroquial')); ll = p && [p.geometry.coordinates[1], p.geometry.coordinates[0]]; }
    if (!ll) return; L.polyline([c, ll], { color: l.nivel === 'A' ? '#1f3d2b' : '#b8913a', dashArray: '6 6', weight: 2 }).addTo(map);
    L.circleMarker(ll, { radius: 6 + Math.sqrt(l.pob) / 40, color: '#1f3d2b', fillColor: l.nivel === 'A' ? '#6b7a3a' : '#b8913a', fillOpacity: .85 }).bindTooltip(`${l.n}: ${fmt(l.pob)} habitantes, nivel ${l.nivel}`).addTo(map); });
  main.append(seccion('Coordinación entre pedidos y lotes', null, h('p', {}, `Las nueve secciones de galpón reciben un lote cada 6,7 días. La faena trabaja ${D.avicola.conj.faena.dias_anio} días por año y la carne semanal varía entre ${fmt(D.avicola.conf.medio[1].kg_sem_min)} y ${fmt(D.avicola.conf.medio[1].kg_sem_max)} kg. Los pedidos de cada semana se toman sobre el calendario de lotes. El frío guarda dos días de faena en fresco y una semana en congelado.`),
    nota('Costo del canal por pedidos: toma de pedidos, armado, bolsas, reparto y comisiones según el modelo. Los precios son los relevados por la Orden en la planilla OSE Precios del 10/12/2026. Con precios de carnicería de ciudad el proyecto no cierra: ver riesgos.')));
  return () => map.remove();
}
