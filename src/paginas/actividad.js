import { h, fmt, usd, state, ruta, ANIOS, cabecera, bloque, tabla, aviso, p as P, COLP, sum } from '../util.js';
import { figura, ejeAnios } from '../charts.js';
import { estadoAct } from './produccion.js';
import { siguiente } from './comun.js';

const VALID = { Guadua: [2, 3, 4, 5], Avicultura: [7, 8, 9, 10], Porcicultura: [7, 8, 9, 10], Acuicultura: [6], Agroindustria: [] };
const FUNCION = {
  Guadua: 'Produce caña para vender preservada y para las obras propias. Ocupa tierra que no admite cultivos anuales y protege laderas y riberas.',
  Cultivos: 'Produce alimentos para el comedor del seminario y vende el excedente.',
  'Café y cacao': 'Usa la vegetación secundaria con cultivos perennes. El café va al comedor y el cacao se vende.',
  Apicultura: 'Produce miel con colmenas en el borde del bosque, sin intervenirlo.',
  Acuicultura: 'Produce pescado para el comedor y para la venta en estanques del bajo.',
  Avicultura: 'Produce carne de pollo para la venta y huevos para el comedor.',
  Porcicultura: 'Produce carne de cerdo para la venta y para los chacinados.',
  Agroindustria: 'Transforma producción propia para venderla con más valor.' };

export function render(el, { D, args }) {
  const a = D.actividades_def[args[0]];
  if (!a) { el.append(cabecera('Producción', 'Actividad no encontrada'), P(h('a', { href: ruta('produccion') }, 'Volver al sistema productivo'))); return; }
  const p = state.p, x = D.props[p].actividades[a.a], e = estadoAct(D, a.a, p);
  el.append(h('p', { class: 'peq' }, h('a', { href: ruta('produccion', { v: 'actividades' }) }, 'Producción'), ' / ', a.grupo));
  el.append(cabecera(a.grupo, a.n, FUNCION[a.grupo] || ''));
  el.append(h('p', {}, h('span', { class: 'chip ' + (e.k === 'si' ? 'ok' : e.k === 'cond' ? 'pend' : '') }, `Estrategia ${p}: ${e.t}`)));

  const filas = [['Ubicación', a.ubicacion || a.clase_n || 'Núcleo'], ['Unidad de escala', a.u]];
  ['A', 'B'].forEach(q => { const y = D.props[q].actividades[a.a]; filas.push([`Escala en régimen, ${q}${q === 'B' ? ' y C' : ''}`, y && y.nivel_reg > 1e-6 ? `${fmt(y.nivel_reg, y.nivel_reg < 10 ? 2 : 1)} ${a.u}, desde ${y.inicio}` : 'No incluida']); });
  if (a.curva && a.curva.some(v => v > 0)) { const k = a.curva.findIndex(v => v >= 1); filas.push(['Calendario productivo', k > 0 ? `Sin cosecha los primeros ${a.curva.findIndex(v => v > 0)} años; producción plena desde el año ${k + 1} de la plantación` : 'Produce desde el primer año']); }
  filas.push(['Inversión por unidad', usd(a.inv)], ['Costo directo por unidad y año', usd(a.costo)], ['Jornales por unidad y año', fmt(a.jor, 1)]);
  if (a.agua) filas.push(['Agua por unidad', fmt(a.agua, 1) + ' m³ por mes']);
  if (a.maiz) filas.push(['Maíz por unidad', fmt(a.maiz) + ' kg por año']);
  if (a.salida && Object.keys(a.salida).length) filas.push(['Producción por unidad y año', Object.entries(a.salida).map(([k, v]) => `${fmt(v, v < 10 ? 2 : 0)} ${(D.productos_def[k] || {}).u || ''} de ${((D.productos_def[k] || {}).n || k).toLowerCase()}`).join('; ')]);
  if (a.vida && a.vida < 99) filas.push(['Vida útil', a.vida + ' años']);
  el.append(bloque('ficha', 'Ficha', tabla([{ t: 'Aspecto' }, { t: 'Valor' }], filas, { caption: 'Parámetros de la actividad en el modelo' }),
    h('p', { class: 'peq mute' }, 'Parámetros del modelo del proyecto. Precios y rendimientos son referencias o hipótesis a validar, salvo los informados por la Orden.')));

  // mercado
  const prods = (a.productos || []).map(k => [k, D.productos_def[k]]).filter(([, d]) => d);
  if (prods.length) {
    el.append(bloque('mercado', 'Producto y mercado', tabla([{ t: 'Producto' }, { t: 'Unidad' }, { t: 'Precio de venta local', n: 1 }, { t: 'Precio en otros canales', n: 1 }, { t: 'Valor en el comedor', n: 1 }],
      prods.map(([, d]) => [d.n, d.u_txt || d.u, d.precio_local ? usd(d.precio_local, 2) : 'sin dato', d.precio_otro ? usd(d.precio_otro, 2) : 'sin dato', d.precio_compra ? usd(d.precio_compra, 2) : 'no va al comedor']), { caption: 'Precios por unidad usados en el modelo' }),
    ...prods.map(([k, d]) => { const v = D.props[p].productos[k]; if (!v || v.produccion[24] < 0.5) return null;
      const t = v.produccion[24]; return P(`En 2051, con la estrategia ${p}: ${fmt(t)} ${d.u} producidos; ${fmt(v.autoconsumo[24] / t * 100)} % al comedor y ${fmt(v.venta[24] / t * 100)} % a la venta.`); })));
  }

  // series
  if (x) {
    el.append(bloque('serie', 'Escala, ingreso y costo en el tiempo',
      figura({ titulo: `Escala de la actividad`, sub: `2027-2051 · ${a.u} · A y B (C coincide con B)`, fuente: 'Fuente: modelo del proyecto, caso central.',
        datos: { cols: ['Año', 'A', 'B'], filas: ANIOS.map((y, k) => [String(y), (D.props.A.actividades[a.a] || { nivel: [] }).nivel[k] || 0, (D.props.B.actividades[a.a] || { nivel: [] }).nivel[k] || 0]) } },
      { xAxis: ejeAnios(ANIOS), yAxis: { type: 'value', axisLabel: { formatter: v => fmt(v) } }, tooltip: { valueFormatter: v => fmt(v, 2) },
        series: ['A', 'B'].map(q => ({ name: `Estrategia ${q}`, type: 'line', step: 'end', symbol: 'none', data: (D.props[q].actividades[a.a] || { nivel: ANIOS.map(() => 0) }).nivel, itemStyle: { color: COLP[q] }, lineStyle: { width: q === p || (p === 'C' && q === 'B') ? 3 : 2 } })) }),
      tabla([{ t: `Estrategia ${p}` }, { t: '2027-2041', n: 1 }, { t: '2042-2051', n: 1 }], [
        ['Facturación directa', usd(sum(x.ingreso.slice(0, 15))), usd(sum(x.ingreso.slice(15)))],
        ['Costo directo sin maíz', usd(sum(x.nivel.slice(0, 15)) * a.costo), usd(sum(x.nivel.slice(15)) * a.costo)],
        ['Inversión', usd(sum(x.inversion.slice(0, 15))), usd(sum(x.inversion.slice(15)))],
        ['Jornales', fmt(sum(x.jornales.slice(0, 15))), fmt(sum(x.jornales.slice(15)))]], { caption: 'Totales por período' }),
      h('p', { class: 'peq mute' }, 'La facturación directa de la actividad no incluye el valor de lo que va al comedor ni el de los productos que se transforman en otra actividad.')));
  }

  // validaciones
  const vs = [1, ...(VALID[a.grupo] || [])].map(n => D.validaciones.find(v => v.n === n)).filter(Boolean);
  if (a.a === 'CHP') vs.push(...[8, 10].map(n => D.validaciones.find(v => v.n === n)));
  el.append(bloque('validaciones', 'Qué hay que validar', h('ul', {}, vs.map(v => h('li', {}, h('a', { href: ruta('implementacion', { v: 'val-' + v.n }) }, v.tema), `. ${v.etapa}.`))),
    siguiente(['Todas las actividades', 'Volver al sistema productivo', 'produccion'], ['Validaciones', 'Matriz completa por etapa', 'implementacion'])));
}
