import { h, fmt, usd, state, ruta, cabecera, bloque, tabla, aviso, mas, p as P, MES3, COLP, sum } from '../util.js';
import { figura, ejeAnios, COL } from '../charts.js';
import { enVista, siguiente, FUENTE } from './comun.js';

export const CONDICIONADAS = ['POC', 'CEC', 'CEK', 'CER', 'CHP', 'POL'];
export function estadoAct(D, a, p) {
  const x = D.props[p].actividades[a];
  if (!x || x.nivel_reg <= 1e-6) return { k: 'no', t: `No forma parte de la estrategia ${p}` };
  if (CONDICIONADAS.includes(a)) return { k: 'cond', t: `Condicionada a la regla de crecimiento, desde ${x.inicio}` };
  return { k: 'si', t: `Incluida desde ${x.inicio}` };
}

function diagrama(D, p) {
  const ok = a => [].concat(a).some(x => D.props[p].actividades[x] && D.props[p].actividades[x].nivel_reg > 1e-6);
  const W = 1100, wN = 226, hN = 46, cols = [14, 296, 596, 862];
  const N = {
    tierra: [0, 120, 'Tierra del predio', 'base'], agua: [0, 300, 'Agua comprobada', 'base'], maizc: [0, 470, 'Maíz comprado', 'base'],
    guadua: [1, 20, 'Guadua', 'act', ['GUR', 'GUL', 'GUB']], granos: [1, 82, 'Maíz, arroz, maní y fréjol', 'act', ['MZP', 'ARR', 'MNI', 'LEG']], huerta: [1, 144, 'Huerta, frutales y plátano', 'act', ['HUE', 'FRU', 'PLA']],
    cafe: [1, 206, 'Café y cacao', 'act', ['CAF', 'CAC']], miel: [1, 268, 'Apicultura', 'act', ['MIE']], tilapia: [1, 330, 'Tilapia', 'act', ['TIL']], gallinas: [1, 392, 'Gallinas ponedoras', 'act', ['GAP']],
    pollos: [1, 454, 'Pollos parrilleros', 'cond', ['POC']], cerdos: [1, 516, 'Cerdos de ciclo completo', 'cond', ['CEC', 'CEK']],
    preservado: [2, 20, 'Preservado de caña', 'act', ['PRE']], molino: [2, 150, 'Molino de balanceado', 'act', ['POC', 'CEC', 'CEK', 'GAP']], tostado: [2, 250, 'Tostado de maní', 'act', ['MAN']],
    faena: [2, 454, 'Faena de pollos y cerdos', 'cond', ['POC', 'CEC']], chacinados: [2, 516, 'Chorizo artesanal', 'cond', ['CHP']],
    obras: [3, 40, 'Obras propias con caña', 'dest'], comedor: [3, 230, 'Comedor del seminario', 'dest'], venta: [3, 410, 'Venta', 'dest'] };
  const E = [['tierra', 'guadua'], ['tierra', 'granos'], ['tierra', 'huerta'], ['tierra', 'cafe'], ['agua', 'huerta'], ['agua', 'cafe'], ['agua', 'tilapia'], ['agua', 'pollos'], ['agua', 'cerdos'],
    ['guadua', 'preservado'], ['preservado', 'venta'], ['preservado', 'obras'], ['granos', 'molino'], ['maizc', 'molino'], ['granos', 'comedor'], ['granos', 'tostado'], ['tostado', 'venta'],
    ['molino', 'pollos'], ['molino', 'cerdos'], ['molino', 'gallinas'], ['huerta', 'comedor'], ['huerta', 'venta'], ['cafe', 'comedor'], ['cafe', 'venta'], ['miel', 'comedor'], ['miel', 'venta'],
    ['tilapia', 'comedor'], ['tilapia', 'venta'], ['gallinas', 'comedor'], ['pollos', 'faena'], ['cerdos', 'faena'], ['faena', 'venta'], ['faena', 'comedor'], ['faena', 'chacinados'], ['chacinados', 'venta']];
  const activo = k => { const n = N[k]; return !n[4] || ok(n[4]); };
  const pos = k => { const n = N[k]; return { x: cols[n[0]], y: n[1] }; };
  let s = `<svg viewBox="0 0 ${W} 580" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="dg-t dg-d"><title id="dg-t">Cómo se relacionan las actividades en la estrategia ${p}</title><desc id="dg-d">La tierra y el agua alimentan la producción primaria. La guadua pasa al preservado y se vende o se usa en obras propias. Los granos y el maíz comprado van al molino de balanceado que alimenta aves y cerdos. La faena y los chacinados dependen de la regla de crecimiento. Los destinos son el comedor del seminario y la venta.</desc>`;
  s += `<defs><marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="#8a877c"/></marker></defs>`;
  [['Recursos', 0], ['Producción primaria', 1], ['Transformación', 2], ['Destino', 3]].forEach(([t, c]) => { s += `<text x="${cols[c]}" y="12" font-family="Public Sans,sans-serif" font-size="12" font-weight="700" fill="#5a574e" letter-spacing=".08em">${t.toUpperCase()}</text>`; });
  E.forEach(([a, b]) => { if (!activo(a) || !activo(b)) return; const A = pos(a), B = pos(b), x1 = A.x + wN, y1 = A.y + hN / 2 + 8, x2 = B.x - 4, y2 = B.y + hN / 2 + 8, mx = (x1 + x2) / 2;
    const cond = N[a][3] === 'cond' || N[b][3] === 'cond';
    s += `<path d="M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}" fill="none" stroke="${cond ? '#c49a52' : '#a9a497'}" stroke-width="1.4" ${cond ? 'stroke-dasharray="5 4"' : ''} marker-end="url(#fl)"/>`; });
  Object.entries(N).forEach(([k, n]) => { const { x, y } = pos(k), on = activo(k), tipo = n[3];
    const fill = !on ? '#f3f1ec' : tipo === 'base' ? '#e7f0f6' : tipo === 'dest' ? '#1f3d2b' : tipo === 'cond' ? '#fbf2df' : '#eef3e6';
    const stroke = !on ? '#cfcac0' : tipo === 'cond' ? '#a87f2a' : tipo === 'dest' ? '#1f3d2b' : tipo === 'base' ? '#2f6f9f' : '#5f6f2e';
    const color = tipo === 'dest' && on ? '#fff' : on ? '#26261f' : '#5a574e';
    s += `<g><rect x="${x}" y="${y + 8}" width="${wN}" height="${hN}" rx="7" fill="${fill}" stroke="${stroke}" stroke-width="1.5" ${tipo === 'cond' ? 'stroke-dasharray="6 3"' : ''}/>`;
    s += `<text x="${x + 12}" y="${y + 8 + (tipo === 'cond' || !on ? 20 : 28)}" font-family="Public Sans,sans-serif" font-size="13.5" font-weight="600" fill="${color}">${n[2]}</text>`;
    if (tipo === 'cond' && on) s += `<text x="${x + 12}" y="${y + 8 + 37}" font-family="Public Sans,sans-serif" font-size="12" fill="#6b4f12">Condicionada a la regla de 2036</text>`;
    if (!on) s += `<text x="${x + 12}" y="${y + 8 + 37}" font-family="Public Sans,sans-serif" font-size="12" fill="#5a574e">No forma parte de ${p}</text>`;
    s += '</g>'; });
  return s + '</svg>';
}

export function render(el, { D }) {
  const p = state.p, PR = D.props[p];
  el.append(cabecera('Producción', 'El sistema productivo', 'Qué se produce, cómo se relacionan las actividades, adónde va cada producto y qué agua necesita.'));
  el.append(enVista(D));
  el.append(bloque('sistema', 'Cómo se relacionan las actividades',
    P('La guadua y los cultivos empiezan en los primeros años. El molino de balanceado usa maíz propio y comprado para alimentar las aves y los cerdos. Las granjas, la faena y los chacinados empiezan en 2037 solo si la regla de crecimiento lo permite en 2036.'),
    h('div', { class: 'diagrama', html: diagrama(D, p) }),
    h('p', { class: 'peq mute' }, 'Borde continuo: actividad incluida. Borde punteado: actividad condicionada. Gris: no forma parte de la estrategia en vista.')));

  // actividades por grupo
  const grupos = {}; Object.values(D.actividades_def).forEach(a => { (grupos[a.grupo] = grupos[a.grupo] || []).push(a); });
  const orden = ['Guadua', 'Cultivos', 'Café y cacao', 'Apicultura', 'Acuicultura', 'Avicultura', 'Porcicultura', 'Agroindustria'];
  el.append(bloque('actividades', 'Las actividades',
    P('Cada actividad tiene una ficha con su función, escala, ubicación, calendario, costos, trabajo, agua, mercado y validaciones.'),
    ...orden.filter(g => grupos[g]).map(g => h('div', { class: 'sub' }, h('h3', {}, g), h('div', { class: 'grid3' }, grupos[g].map(a => {
      const e = estadoAct(D, a.a, p), x = PR.actividades[a.a];
      return h('a', { class: 'ruta', href: ruta('actividad/' + a.a), style: e.k === 'no' ? 'background:#f3f1ec;border-style:dashed' : null },
        h('b', { style: 'font-size:17px' }, a.n), h('span', { class: 'chip ' + (e.k === 'si' ? 'ok' : e.k === 'cond' ? 'pend' : '') }, e.t),
        x && x.nivel_reg > 1e-6 ? h('span', { style: 'display:block;margin-top:6px;font-size:14px' }, `Escala en régimen: ${fmt(x.nivel_reg, x.nivel_reg < 10 ? 2 : 0)} ${a.u}`) : null); }))))));

  el.append(h('p', {}, h('a', { class: 'btn sec', href: ruta('guadua') }, 'Guadua: unidades, rendimiento y crecimiento condicionado')));

  // destino
  const prods = Object.entries(PR.productos).filter(([, v]) => v.produccion[24] > 0.5);
  const filas = prods.map(([k, v]) => { const d = D.productos_def[k] || { n: k, u: '' }, i = 24;
    return [d.n, d.u_txt || d.u, fmt(v.produccion[i]), fmt(v.autoconsumo[i]), fmt(v.venta[i]), fmt(v.uso_interno[i] + v.sobrante[i]), fmt(v.residuo[i]), usd(v.ingreso[i])]; });
  filas.push(['Total facturado', '', '', '', '', '', '', usd(sum(prods.map(([, v]) => v.ingreso[24])))]);
  el.append(bloque('destino', 'Adónde va cada producto',
    P(`Balance físico de 2051, un año de régimen, para la estrategia ${p}. La producción neta es igual a lo que va al comedor, más lo vendido, más lo usado dentro de la explotación o sin destino, más la merma. La venta se hace en locales propios, tiendas y mayoristas.`),
    P('El cerdo, el maní en cáscara y la caña rolliza se muestran netos: lo que pasa a chorizo, maní tostado y caña preservada se cuenta en esos productos.'),
    tabla([{ t: 'Producto' }, { t: 'Unidad' }, { t: 'Producción neta', n: 1 }, { t: 'Comedor', n: 1 }, { t: 'Venta', n: 1 }, { t: 'Uso interno o sin destino', n: 1 }, { t: 'Merma', n: 1 }, { t: 'Facturación', n: 1 }], filas, { total: true, caption: `Destino de la producción, estrategia ${p}, 2051` }),
    aviso('dato', 'La caña rolliza sin destino es la que no pasa por la planta de preservado. La caña usada en obras propias no se cuenta como vendida.'),
    mas('Maíz para balanceado', P(`El molino usa ${fmt(PR.anual.maiz_prod[24])} kg de maíz propio y compra ${fmt(PR.anual.maiz_comp[24])} kg por año en régimen. El maíz comprado es un insumo de las granjas: no se revende.`))));

  // agua
  const ag = PR.agua;
  el.append(bloque('agua', 'Agua',
    aviso('ok', 'El agua está comprobada. La bomba existente de 2 HP llena en unas 3 horas dos tanques de 10.000 litros en total; el predio admite nuevas perforaciones y lo cruza un arroyo casi permanente. Lo pendiente es la ubicación de reservorios y albarrada.'),
    P(`En la estación seca la demanda del mes supera el agua que entra ese mes. La diferencia sale del agua almacenada en reservorios y albarrada, con ${fmt(ag.capacidad)} m³ de capacidad en la estrategia ${p}. El modelo no registra faltantes.`),
    figura({ titulo: `Agua por mes en régimen, estrategia ${p}`, sub: 'Enero a diciembre · m³ por mes y m³ almacenados', fuente: 'Fuente: modelo del proyecto, lluvia y evapotranspiración de referencia ERA5 2021-2025.',
      concl: 'El almacenamiento se llena entre enero y mayo y se usa de junio a noviembre.',
      datos: { cols: ['Mes', 'Oferta (m³)', 'Demanda (m³)', 'Almacenado (m³)'], filas: MES3.map((m, k) => [m, ag.oferta[k], ag.demanda[k], ag.nivel[k]]) } },
    { xAxis: { type: 'category', data: MES3 }, yAxis: { type: 'value', name: 'm³', axisLabel: { formatter: v => fmt(v) } },
      series: [{ name: 'Oferta del mes', type: 'bar', data: ag.oferta, itemStyle: { color: COL.agua }, barMaxWidth: 18 }, { name: 'Demanda del mes', type: 'bar', data: ag.demanda, itemStyle: { color: COL.tierra }, barMaxWidth: 18 },
        { name: 'Agua almacenada', type: 'line', data: ag.nivel, itemStyle: { color: COL.bosque }, symbol: 'circle', symbolSize: 5 }] }),
    siguiente(['Guadua', 'Unidades, precio y regla de crecimiento', 'guadua'], ['Economía', 'Facturación, costos y transferencias', 'economia'], ['El predio', 'Dónde va cada actividad', 'predio'])));
}
