import { h, fmt, usd, usdS, pct, state, seccion, nota, tabla, kpi, MESES } from '../util.js';
import { grafico, IMPLCOL, ejeUSD } from '../charts.js';
import { IMPLS, tag } from './comun.js';

const anio = (v, alt = 'no llega') => v ? String(v) : alt;

export function render(main, { D }) {
  const DM = D.demografia, P = DM.param, C = DM.central, A = C.anual, anios = D.meta.anios;
  const y = state.anio, k = y - 2027, i = state.impl, im = D.impl[i], CA = im.cobertura_anual;
  const reg = A.residentes[20], primerEgreso = anios[A.egresos.findIndex(v => v > 0)];

  main.append(h('div', { class: 'eyebrow' }, 'El seminario'), h('h1', {}, 'Evolución del seminario y de su gasto'));
  main.append(h('p', { class: 'lede' }, `Hoy viven en el seminario ${P.seminaristas0 + P.padres} personas: ${P.seminaristas0} seminaristas y ${P.padres} padres. Entran ${P.ingreso} seminaristas por año y cada uno se forma durante ${P.duracion} años. Desde ${primerEgreso} egresa por año la misma cantidad que entra y la casa queda en ${fmt(reg)} residentes. El gasto de ese régimen es ${usd(P.gasto_reg)} por año. Los ${P.tope} residentes son la capacidad máxima de la casa y no una meta: con 100 personas el gasto sería ${usd(P.gasto_max)}.`));

  const SI = D.definitivo.props[i].serie, TI = SI.transf.map((t, j) => t + SI.autoconsumo[j]);
  const kp = [[fmt(A.seminaristas[k], 1), `Seminaristas activos en ${y}`], [fmt(A.padres[k]), 'Padres residentes'], [fmt(A.ingresos[k]), `Ingresos en ${y}`], [fmt(A.egresos[k]), `Egresos en ${y}`],
    [fmt(A.residentes[k], 1), `Población de ${y}, promedio de los meses con la casa ocupada`], [usd(A.gasto[k]), `Gasto institucional de ${y}`],
    [usd(TI[k]), `Transferencia más autoconsumo de ${i} en ${y}`], [pct(SI.cobertura[k]), `Cobertura institucional de ${i} en ${y}`], [usd(Math.max(0, A.gasto[k] - TI[k])), `Gasto restante por cubrir en ${y}`]];
  main.append(h('div', { class: 'kpis' }, ...kp.map(([a, b]) => kpi(a, b))));
  main.append(nota(`El gasto de cada año es la población por ${usd(P.gasto_mes)} por persona y por mes durante ${P.meses} meses. En ${MESES[P.mes_vacaciones - 1]} la casa está vacía por vacaciones: ese mes no tiene gasto y no cuenta como egreso. El año y la implementación se cambian arriba.`));

  // población por año
  const el = h('div', { class: 'chart' }), el1 = h('div', { class: 'chart bajo' });
  main.append(seccion('Población por año', `Seminaristas y padres, promedio de los ${P.meses} meses con la casa ocupada. La escala llega a ${P.tope} residentes, la capacidad máxima de la casa.`, el));
  grafico(el, { aria: 'Seminaristas y padres por año', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', name: 'residentes', max: P.tope },
    series: [{ name: 'Seminaristas', type: 'bar', stack: 'p', data: A.seminaristas, color: '#1f3d2b' }, { name: 'Padres', type: 'bar', stack: 'p', data: A.padres, color: '#b8913a' }] });
  main.append(seccion('Ingresos y egresos por año', `Barras hacia arriba: seminaristas que ingresan. Barras hacia abajo: seminaristas que egresan al completar ${P.duracion} años.`, el1));
  grafico(el1, { aria: 'Ingresos y egresos de seminaristas por año', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', name: 'personas' },
    series: [{ name: 'Ingresos', type: 'bar', stack: 'm', data: A.ingresos, color: '#2f6f9f' }, { name: 'Egresos', type: 'bar', stack: 'm', data: A.egresos.map(v => -v), color: '#9b3b2f' }] });

  // gasto y aporte
  const el2 = h('div', { class: 'chart' });
  main.append(seccion('Gasto institucional y aporte de las tres propuestas', `Barras: gasto de cada año con la población de ese año. Líneas: transferencia al seminario más autoconsumo de cada propuesta. Las tres usan la misma evolución del seminario.`, el2));
  grafico(el2, { aria: 'Gasto anual del seminario y aporte de cada implementación', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(),
    series: [{ name: 'Gasto del seminario', type: 'bar', data: A.gasto, color: '#d9d2c3' }, { name: '60 % del gasto', type: 'line', data: A.gasto.map(g => 0.6 * g), color: '#8a8a80', lineStyle: { type: 'dashed' }, symbol: 'none' },
      ...IMPLS.map(x => ({ name: `${x} · ${D.impl[x].corto}`, type: 'line', data: anios.map((_, j) => D.definitivo.props[x].serie.transf[j] + D.definitivo.props[x].serie.autoconsumo[j]), color: IMPLCOL[x], symbolSize: 4 }))] });

  // tabla por año
  const filas = anios.map((a, j) => Object.assign([a, fmt(A.seminaristas[j], 1), fmt(A.padres[j]), fmt(A.ingresos[j]), fmt(A.egresos[j]), fmt(A.residentes[j], 1), usd(A.gasto[j]), usd(SI.transf[j]), usd(SI.autoconsumo[j]), pct(SI.cobertura[j]), usd(im.anual.aporte[j]), pct(CA.economica[j]), usd(Math.max(0, A.gasto[j] - TI[j]))], j === k ? { _cls: 'hl' } : {}));
  const t = tabla(['Año', 'Seminaristas', 'Padres', 'Ingresos', 'Egresos', 'Población', 'Gasto', 'Transferencia', 'Autoconsumo', 'Cobertura institucional', 'Aporte económico', 'Cobertura económica', 'Gasto restante'], filas, { num: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] });
  main.append(seccion(`Año por año con la propuesta ${i}`, `La fila de ${y} aparece marcada. La cobertura institucional suma la transferencia y el autoconsumo. El aporte económico es el flujo de caja de la explotación más el autoconsumo, antes de la reserva y del fondo de reposición.`, t));

  // meses del año elegido
  const el3 = h('div', { class: 'chart bajo' }), M = C.mensual, m0 = 12 * k;
  main.append(seccion(`Los meses de ${y}`, `Residentes de cada mes y gasto mensual. Los ingresos y egresos ocurren en ${MESES[P.mes_ingreso - 1]}, un supuesto provisional. En ${MESES[P.mes_vacaciones - 1]} la casa está vacía.`, el3));
  grafico(el3, { aria: `Residentes y gasto por mes de ${y}`, legend: {}, xAxis: { type: 'category', data: MESES.map(x => x.slice(0, 3)) }, yAxis: [{ type: 'value', name: 'residentes' }, { ...ejeUSD(), splitLine: { show: false } }],
    series: [{ name: 'Residentes presentes', type: 'bar', data: M.presentes.slice(m0, m0 + 12), color: '#1f3d2b' }, { name: 'Gasto del mes', type: 'line', yAxisIndex: 1, data: M.gasto.slice(m0, m0 + 12), color: '#b8913a' }] });

  // cohortes
  const co = C.cohortes.filter(c => c.ingreso <= anios[anios.length - 1]).map(c => [c.ingreso, fmt(c.personas), c.egreso, c.ingreso < 2027 ? 'Seminaristas actuales, antigüedad supuesta' : 'Ingreso proyectado']);
  main.append(seccion('Cohortes', `Cada cohorte egresa al completar ${P.duracion} años. Los egresados no se quedan como padres residentes.`, tabla(['Ingreso', 'Personas', 'Egreso', 'Origen'], co, { num: [1] })));

  // hipótesis alternativa
  const AL = DM.alternativa.anual, el4 = h('div', { class: 'chart bajo' });
  main.append(seccion('Antigüedad de los 16 seminaristas actuales', `La Orden no informó cuándo ingresó cada uno. La hipótesis central los toma como dos cohortes de 8 de 2025 y 2026. La alternativa los reparte en los nueve años de formación: los primeros egresos llegan antes y el gasto crece más despacio. Las dos llegan al mismo régimen de ${fmt(reg)} residentes.`, el4));
  grafico(el4, { aria: 'Gasto anual con las dos hipótesis de antigüedad', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(),
    series: [{ name: 'Hipótesis central', type: 'line', data: A.gasto, color: '#1f3d2b' }, { name: 'Alternativa', type: 'line', data: AL.gasto, color: '#b8913a', lineStyle: { type: 'dashed' } }] });

  // antes y después
  main.append(seccion('Qué cambió con la corrección del 11/12/2026', 'Antes el modelo comparaba todo con un gasto fijo de USD 495.000, el de 100 residentes, y suponía una casa que crecía hasta llenarse. El cálculo A deja los flujos productivos como estaban y solo cambia el gasto. El cálculo B suma los efectos directos de la nueva población: menos consumo de la casa desde 2034, más producto para vender y menos ahorro alimentario. Las decisiones productivas son las mismas en los tres casos.', comparacion(D, i)));
  main.append(resumenImpl3(D));
  main.append(seccion('Supuestos de la evolución demográfica', null, h('ul', {}, ...DM.supuestos.map(s => h('li', {}, s)))));
}

function comparacion(D, i) {
  const im = D.impl[i], a = im.antes_demo, ca = im.calculo_a, b = (im.hist || im).resumen;
  const filas = [
    ['Gasto de comparación', usd(a.gasto), usd(ca.gasto), usd(b.gasto), 'El gasto pasa de 100 residentes a los 76 del régimen.'],
    ['Facturación por año en régimen', usd(a.ventas), usd(ca.ventas), usd(b.ventas), 'Lo que la casa deja de consumir se vende en el mercado local.'],
    ['Flujo monetario por año en régimen', usd(a.caja), usd(ca.caja), usd(b.caja), 'Sube con las ventas adicionales.'],
    ['Ahorro alimentario por año en régimen', usd(a.evitado), usd(ca.evitado), usd(b.evitado), 'Baja porque comen 76 personas en lugar de 100.'],
    ['Aporte económico por año en régimen', usd(a.aporte), usd(ca.aporte), usd(b.aporte), 'Baja apenas: el producto que se vende vale menos que el que se consumía.'],
    ['Cobertura económica', pct(a.cobertura), pct(ca.cobertura), pct(b.cobertura), 'Sube porque el gasto de comparación bajó.'],
    ['Cobertura monetaria', pct(a.cobertura_caja), pct(ca.cobertura_caja), pct(b.cobertura_caja), 'Sube por el gasto menor y por las ventas adicionales.'],
    ['Efectivo transferible 2027 a 2046', usd(a.retiros_20), usd(ca.retiros_20), usd(b.retiros_20), 'Cambia solo por las ventas adicionales; el menor gasto no se convierte en efectivo.'],
    ['Primer año con efectivo transferible', anio(a.primer_retiro), anio(ca.primer_retiro), anio(b.primer_retiro), 'Sin cambio.'],
    ['Efectivo externo necesario', usd(a.ext), usd(ca.ext), usd(b.ext), 'Sube un poco: entre 2027 y 2033 la nueva serie tiene unas 2 personas más que la anterior y la casa consume más.'],
    ['Empleo remunerado, puestos', fmt(a.emp, 1), fmt(ca.emp, 1), fmt(b.emp, 1), 'Sin cambio: el trabajo de la Orden no depende de la cantidad de seminaristas.'],
    ['Valor actual neto', usd(a.van), usd(ca.van), usd(b.van), 'Baja por el menor ahorro alimentario.'],
    ['Año del primer aporte positivo', anio(a.primer_aporte), anio(ca.primer_aporte), anio(b.primer_aporte), 'Sin cambio.'],
    ['Año del 60 % del gasto', anio(a.anio60), anio(ca.anio60), anio(b.anio60), 'Ahora se compara con el gasto de cada año.'],
    ['Año del 100 % del gasto', anio(a.anio100), anio(ca.anio100), anio(b.anio100), 'Antes no se alcanzaba con USD 495.000.']];
  return h('div', {}, h('div', { class: 'fila' }, tag(i), h('b', {}, (im.hist || im).nombre + ' (versión del 11/12/2026)')), tabla(['Indicador', 'Antes', 'Cálculo A', 'Cálculo B', 'Causa'], filas, { num: [1, 2, 3] }),
    nota('Valores de régimen, promedio de 2042 a 2051, de las implementaciones publicadas el 11/12/2026. La corrección demográfica sigue vigente en las propuestas de la reoptimización.'));
}

function resumenImpl3(D) {
  const filas = IMPLS.map(x => { const im = D.impl[x], a = im.antes_demo, ca = im.calculo_a, b = (im.hist || im).resumen;
    return [`<span class="impl-tag i${x.toLowerCase()}" aria-hidden="true">${x}</span>${(im.hist || im).corto}`, pct(a.cobertura), pct(ca.cobertura), pct(b.cobertura), pct(b.cobertura_caja), `${anio(a.anio60)} → ${anio(b.anio60)}`, `${anio(a.anio100)} → ${anio(b.anio100)}`, usdS(b.ext - a.ext)]; });
  return seccion('Las tres implementaciones del 11/12/2026', 'Historial: cobertura económica antes, con el cálculo A y con el cálculo B, en las implementaciones publicadas antes de la reoptimización.',
    tabla(['Implementación', 'Antes', 'Cálculo A', 'Cálculo B', 'Monetaria B', 'Año del 60 %', 'Año del 100 %', 'Cambio del efectivo externo'], filas, { num: [1, 2, 3, 4, 7] }));
}

export function actualiza(st, p, ctx) { ctx.main.innerHTML = ''; render(ctx.main, ctx); }
