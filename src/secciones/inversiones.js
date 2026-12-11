import { h, fmt, usd, pct, state, seccion, nota, tabla, sum, enlace } from '../util.js';
import { grafico, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS } from './comun.js';

const GN = { pollos: 'Pollos', cerdos: 'Cerdos', chacinados: 'Chacinados', lecheria: 'Lechería y queso', guadua: 'Guadua', tilapia: 'Tilapia', cultivos: 'Cultivos y otros', comercial: 'Venta por pedidos', granjas: 'Sitio de granjas, camino, bodega y planta', agua: 'Obras de agua', otros: 'Otros' };
export function render(main, { D }) {
  const i = state.impl, d = D.impl[i], anios = D.meta.anios, r = d.resumen;
  main.append(h('div', { class: 'eyebrow' }, 'Inversiones y financiación'), h('h1', {}, `Qué se compra, cuándo y con qué plata · ${i}`));
  const inv = anios.map((_, k) => sum(d.partidas.map(p => p.v[k]))), ct = anios.map((_, k) => sum(d.partidas.map(p => p.ct[k])));
  let acc = 0; const invAc = inv.map(x => (acc += x)); const tot10 = sum(inv.slice(0, 10));
  main.append(h('p', { class: 'lede' }, `Inversión de 2027 a 2036: ${usd(tot10)}, con ${usd(sum(ct.slice(0, 10)))} de capital de trabajo. El efectivo externo máximo es ${usd(r.ext)}. El resto se paga con los excedentes de la propia explotación.`));
  const el = h('div', { class: 'chart alto' });
  main.append(seccion('Inversión por año y por línea', null, el));
  const grupos = [...new Set(d.partidas.map(p => p.grupo))];
  grafico(el, { aria: 'Inversión por año y línea', xAxis: { type: 'category', data: anios }, yAxis: [ejeUSD(), { ...ejeUSD('acumulada'), splitLine: { show: false } }],
    series: [...grupos.map(g => ({ name: GN[g] || g, type: 'bar', stack: 'i', data: anios.map((_, k) => sum(d.partidas.filter(p => p.grupo === g).map(p => p.v[k]))) })),
      { name: 'Inversión acumulada', type: 'line', yAxisIndex: 1, data: invAc, color: '#111', symbol: 'none' }, { name: 'Efectivo externo máximo', type: 'line', yAxisIndex: 1, data: anios.map(() => r.ext), color: '#9b3b2f', symbol: 'none', lineStyle: { type: 'dashed' } }] });
  // financiación propia vs externa por año
  const cum = d.mensual.acumulado; let extPrev = 0; const fin = [];
  anios.slice(0, 10).forEach((y, k) => { const extk = -Math.min(0, ...cum.slice(0, (k + 1) * 12)); const nuevo = extk - extPrev; extPrev = extk; fin.push([y, usd(inv[k]), usd(nuevo), usd(Math.max(0, inv[k] - nuevo)), usd(cum[k * 12 + 11])]); });
  main.append(seccion('Con qué se financia cada año', 'Efectivo externo nuevo es lo que el déficit acumulado crece ese año. Lo demás lo cubren ventas del año y excedentes anteriores.', tabla(['Año', 'Inversión', 'Efectivo externo nuevo', 'Pagado con la explotación', 'Caja acumulada a fin de año'], fin, { num: [1, 2, 3, 4] })));
  // explorador por partida
  const w = h('div'), fg = h('select', { 'aria-label': 'Línea' }, h('option', { value: '' }, 'Todas las líneas'), ...grupos.map(g => h('option', { value: g }, GN[g] || g)));
  const pinta = () => {
    const ps = d.partidas.filter(p => !fg.value || p.grupo === fg.value).sort((a, b) => sum(b.v) - sum(a.v));
    w.innerHTML = '';
    w.append(tabla(['Partida', 'Línea', 'Tipo', 'Total 20 años', 'Capital de trabajo', ...anios.slice(0, 10)], ps.map(p => [p.tipo === 'actividad' ? `<a href="${enlace('actividades', p.k)}">${p.n}</a>` : p.n, GN[p.grupo] || p.grupo, p.tipo, usd(sum(p.v)), usd(sum(p.ct)), ...p.v.slice(0, 10).map(x => x ? fmt(x) : '')]),
      { num: [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14], ordenable: true, caption: 'Montos en USD por año de 2027 a 2036' }));
  };
  fg.addEventListener('change', pinta);
  main.append(seccion('Cada obra, equipo, animal y plantación', 'Las actividades incluyen su capital de trabajo. Las obras de agua y las instalaciones tienen costo fijo.', fg, w)); pinta();
  // comparación
  main.append(seccion('Inversión acumulada de las cuatro implementaciones', null, (() => { const e = h('div', { class: 'chart' }); setTimeout(() => grafico(e, { aria: 'Inversión acumulada por implementación', xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(),
    series: IMPLS.map(x => { let s = 0; const dd = D.impl[x]; return { name: `${x} · ${dd.corto}`, type: 'line', color: IMPLCOL[x], symbol: 'none', data: anios.map((_, k) => (s += sum(dd.partidas.map(p => p.v[k])))) }; }) }), 0); return e; })(),
    h('p', {}, h('a', { href: enlace('comparador') }, 'Ver en el comparador qué inversiones explican las diferencias de efectivo →'))));
  main.append(nota('El modelo decide por año. El mes de cada obra dentro del año se fija en el plan de ejecución: el modelo carga la inversión del año en el primer trimestre. Esa carga temprana da un efectivo externo prudente.'));
}
