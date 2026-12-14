// transferencias al seminario, autoconsumo, aportes externos y cobertura institucional año por año.
import { h, fmt, usd, pct, state, seccion, nota, tabla, descargarCSV } from '../util.js';
import { grafico, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS, tag } from './comun.js';

export function render(main, { D }) {
  const F = D.definitivo, i = state.impl, P = F.props[i], m = P.m, s = P.serie, anios = D.meta.anios;
  main.append(h('div', { class: 'eyebrow' }, 'Aporte al seminario · propuesta ', tag(i), ' ', P.nombre), h('h1', {}, 'Cuánto recibe el seminario y cuándo'));
  main.append(h('p', { class: 'lede' }, 'El seminario recibe dos cosas de la explotación: dinero transferido y comida propia. La cobertura institucional suma las dos y las divide por el gasto anual. El ahorro alimentario no es dinero disponible.'));
  main.append(h('div', { class: 'kpis' }, kp(usd(m.treg), 'Transferencia anual en régimen'), kp(usd(m.evit), 'Autoconsumo anual en régimen'), kp(usd(m.apT), 'Contribución institucional anual'),
    kp(pct(m.cobT), 'Cobertura institucional'), kp(pct(m.cobM), 'Cobertura monetaria'), kp(String(m.prim || 'no llega'), 'Primera transferencia'),
    kp(String(m.prims || 'no llega'), 'Transferencias todos los años desde'), kp(String(m.madur || 'no llega'), 'Maduración')));
  main.append(seccion('Política de transferencias', null, h('ul', {},
    h('li', {}, 'La Orden aporta solo el déficit de la caja mensual y lo necesario para mantener un mes de egresos operativos como reserva.'),
    h('li', {}, 'Cada diciembre, desde que pasa el mínimo de la caja acumulada, se transfiere lo que excede la reserva, el fondo de reposición y los déficits que todavía vengan.'),
    h('li', {}, `El fondo de reposición se provisiona todos los años desde la primera reposición. En régimen la reserva de un mes es de ${usd(m.reserva_reg)} y se arma con fondos propios.`),
    h('li', {}, 'Los aportes externos y las transferencias no se compensan: se informan por separado.')),
    h('h3', {}, 'Ejemplo'),
    h('p', {}, 'Al 31 de diciembre la caja tiene USD 60.000. La reserva de un mes es de USD 30.000, el fondo de reposición debe tener USD 10.000 y los meses que vienen tienen un déficit previsto de USD 5.000. Se transfieren USD 15.000: 60.000 − 30.000 − 10.000 − 5.000. Si el resultado es negativo, no se transfiere y la Orden no aporta salvo que la caja quede por debajo de la reserva.'),
    nota('Las cifras del ejemplo son ilustrativas. Las de cada propuesta están en la tabla año por año.')));

  const el = h('div', { class: 'chart alto' });
  main.append(seccion('Año por año', `Transferencias y autoconsumo en barras apiladas, aportes externos de la Orden en negativo y 60 % del gasto en línea. Hasta ${(m.prims || 2052) - 1} las ventas financian el crecimiento de la explotación; desde ${m.prims || 'ningún año'} las transferencias son anuales y sostenidas.`, el));
  grafico(el, { aria: 'Transferencias, autoconsumo y aportes por año', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(), series: [
    { name: 'Transferencia al seminario', type: 'bar', stack: 'a', data: s.transf, color: '#1f3d2b', markArea: m.prims ? { silent: true, itemStyle: { color: 'rgba(184,145,58,.08)' }, label: { color: '#6b6b63', fontSize: 11 }, data: [[{ name: 'La explotación reinvierte', xAxis: String(2027) }, { xAxis: String(m.prims - 1) }], [{ name: 'Transferencias sostenidas', xAxis: String(m.prims) }, { xAxis: String(anios[anios.length - 1]) }]] } : undefined },
    { name: 'Autoconsumo', type: 'bar', stack: 'a', data: s.autoconsumo, color: '#b8c4a0' },
    { name: 'Aporte externo de la Orden', type: 'bar', stack: 'b', data: s.aporte_ext.map(v => -v), color: '#9b3b2f' },
    { name: '60 % del gasto', type: 'line', showSymbol: false, data: s.gasto.map(g => 0.6 * g), color: '#b8913a', lineStyle: { type: 'dashed' } }] });
  const filas = s.transf.map((_, k) => [2027 + k, usd(s.aporte_ext[k]), usd(s.aporte_ext_acum[k]), usd(s.inversion[k]), usd(s.caja[k]), usd(s.transf[k]), usd(s.autoconsumo[k]), usd(s.gasto[k]), pct(s.cobertura[k]), fmt(s.contratados[k], 1)]);
  const vis = [0, 1, 4, 5, 6, 7, 8];   // la tabla de pantalla muestra las columnas principales; el CSV las trae todas
  const cols = ['Año', 'Aporte externo', 'Aporte acumulado', 'Inversión y reposición', 'Flujo de caja de la explotación', 'Transferencia', 'Autoconsumo', 'Gasto del seminario', 'Cobertura institucional', 'Puestos contratados'];
  const bt = h('button', { class: 'btn sec', onclick: () => descargarCSV(`transferencias_${i}.csv`, [cols, ...filas]) }, 'Descargar CSV');
  main.append(tabla(vis.map(k => cols[k]), filas.map(f => vis.map(k => f[k])), { num: [1, 2, 3, 4, 5, 6], cls: 'densa' }), bt);

  const el2 = h('div', { class: 'chart' });
  main.append(seccion('Cobertura institucional de las tres propuestas', 'Transferencia más autoconsumo de cada año dividido por el gasto de ese año.', el2,
    tabla(['Propuesta', 'Transferencia', 'Autoconsumo', 'Contribución institucional', 'Cobertura', 'Primera transferencia', 'Sostenidas desde', 'Valor actual de transferencias', 'Valor actual del autoconsumo', 'Valor actual de aportes', 'Beneficio institucional neto descontado'],
      IMPLS.map(x => { const q = F.props[x].m; return [`${x} · ${D.impl[x].corto}`, usd(q.treg), usd(q.evit), usd(q.apT), pct(q.cobT), q.prim || 'no aplica', q.prims || 'no aplica', usd(q.vaT), usd(q.vaev), usd(q.vainj), usd(q.bind)]; }), { num: [1, 2, 3, 4, 7, 8, 9, 10] }),
    nota('Beneficio institucional neto descontado: valor actual de transferencias y autoconsumo menos el valor actual de los aportes de la Orden, a 10 % de 2027 a 2051.')));
  grafico(el2, { aria: 'Cobertura institucional por año', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', axisLabel: { formatter: v => fmt(v * 100) + ' %' } },
    series: [...IMPLS.map(x => ({ name: `${x} · ${D.impl[x].corto}`, type: 'line', symbol: 'none', color: IMPLCOL[x], lineStyle: { width: x === i ? 4 : 2 }, data: F.props[x].serie.cobertura })),
      { name: 'Piso del 60 %', type: 'line', symbol: 'none', color: '#9b3b2f', lineStyle: { type: 'dashed' }, data: anios.map(() => 0.6) }] });
  main.append(nota(`Ninguna propuesta llega al 60 % con las restricciones vigentes. A la propuesta ${i} le faltan ${usd(m.falta60)} por año. Las oportunidades que podrían cerrar la brecha están en Tres propuestas según el presupuesto y no se suman a estas cifras.`, 'alerta'));
}
const kp = (v, l) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, v), h('div', { class: 'kpi-l' }, l));
export function actualiza(st, p, ctx) { const y = window.scrollY; ctx.main.innerHTML = ''; render(ctx.main, ctx); window.scrollTo(0, y); }
