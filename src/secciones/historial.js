import { h, fmt, usd, usdS, pct, state, seccion, nota, tabla, mesCorto } from '../util.js';
import { grafico, IMPLCOL, ejeUSD } from '../charts.js';
import { IMPLS, tag } from './comun.js';

const C19 = { A: 'Hasta USD 200.000', B: 'Hasta USD 300.000', C: 'Hasta USD 400.000' };
const vfmt = (t, v) => v === null || v === undefined ? (t === 'anio' ? 'no llega' : 'no aplica') : t === 'usd' ? usd(v) : t === 'pct' ? pct(v) : t === 'anio' ? String(v) : t === 'n1' ? fmt(v, 1) : t === 'n0' ? fmt(v) : String(v);
const par = p => Array.isArray(p) ? `${fmt(p[0])} → ${fmt(p[1])}` : 'no aplica';

export function render(main, { D }) {
  const R = D.reopt, i = state.impl, rec = R.recomendada, anios = D.meta.anios;
  main.append(h('div', { class: 'eyebrow' }, 'Historial · propuestas de la versión 19 del 12/12/2026'), h('h1', {}, 'Propuestas de la versión 19, reemplazadas por el proyecto definitivo'));
  main.append(nota('Esta sección conserva sin cambios las propuestas publicadas el 12/12/2026, con topes de USD 200.000, 300.000 y 400.000 y el modelo de entonces. Las letras A, B y C de esta página se refieren a esas propuestas. Las cifras vigentes están en Proyecto definitivo.', 'alerta'));
  main.append(h('p', { class: 'lede' }, 'Producción, infraestructura, transformación, red comercial y financiamiento se decidieron en un mismo problema. Cada propuesta respeta su tope sobre la caja mensual acumulada de 2027 a 2046, con la inversión, el capital de trabajo, las reposiciones y el costo comercial completos.'));
  main.append(h('div', { class: 'cards3' }, ...IMPLS.map(x => {
    const c = R.cumplimiento[x], m = R.metricas[x];
    return h('div', { class: 'card' + (x === rec ? ' rec' : '') }, h('div', { class: 'card-t' }, tag(x), ({ A: 'Hasta USD 200.000', B: 'Hasta USD 300.000', C: 'Hasta USD 400.000' })[x] + (x === rec ? ' · recomendada en la versión 19' : '')),
      h('div', { class: 'kv' }, h('b', {}, usd(c.ext)), h('span', {}, `efectivo externo máximo, en ${c.mes_txt}; holgura de ${usd(c.holgura)} bajo el tope`)),
      h('div', { class: 'kv' }, h('b', {}, usd(m.aporte)), h('span', {}, `aporte de régimen por año, ${pct(m.cobertura)} del gasto`)),
      h('div', { class: 'kv' }, h('b', {}, usd(m.van_explotacion)), h('span', {}, `VAN de la explotación a 10 %, TIR ${m.tir === null ? 'no definida' : pct(m.tir)}`)),
      h('div', { class: 'kv' }, h('b', {}, m.anio60 || 'ningún año'), h('span', {}, 'año en que el aporte cubre el 60 % del gasto')));
  })));

  main.append(seccion(`Recomendación: propuesta ${rec}`, null, h('ul', {}, ...R.recomendacion.puntos.map(t => h('li', {}, t)))));
  main.append(seccion('Comparación de las tres propuestas', 'Régimen: promedio de 2042 a 2051. Las inyecciones externas siguen la política de transferencias: no se transfiere al seminario hasta pasar el mínimo de la caja acumulada; desde entonces, cada diciembre se transfiere lo que excede una reserva de dos meses de egresos y lo que hará falta para los saldos negativos que todavía vengan.',
    tabla(['Indicador', ...IMPLS.map(x => `${x} · ${C19[x]}`)], R.comparacion.map(f => [f.n, ...IMPLS.map(x => vfmt(f.t, f.v[x]))]))));

  const el = h('div', { class: 'chart alto' });
  main.append(seccion('Caja mensual acumulada frente a cada tope', 'Saldo acumulado de la explotación mes a mes, de enero de 2027 a diciembre de 2038. Las líneas punteadas marcan cada tope con signo negativo.', el));
  const meses = R.series.A.acum_mes.map((_, k) => mesCorto(k + 1));
  grafico(el, { aria: 'Caja mensual acumulada y topes', legend: {}, xAxis: { type: 'category', data: meses }, yAxis: ejeUSD(),
    series: IMPLS.flatMap(x => [{ name: `${x} · ${C19[x]}`, type: 'line', showSymbol: false, data: R.series[x].acum_mes, color: IMPLCOL[x] },
      { name: `Tope de ${x}`, type: 'line', showSymbol: false, data: meses.map(() => -R.tope[x]), color: IMPLCOL[x], lineStyle: { type: 'dashed', width: 1 } }]) });

  const el2 = h('div', { class: 'chart' });
  main.append(seccion('Aporte, ganancia monetaria y transferencias', 'Propuesta seleccionada. El ahorro alimentario es comida propia valuada a precio de compra: no es efectivo y no se transfiere.', el2));
  const s = R.series[i];
  grafico(el2, { aria: 'Aporte, caja y transferencias por año', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(), series: [
    { name: 'Ganancia monetaria', type: 'bar', data: s.cj.slice(0, 20), color: '#1f3d2b' }, { name: 'Ahorro alimentario', type: 'bar', data: s.ev.slice(0, 20), color: '#b8c4a0' },
    { name: 'Transferencia al seminario', type: 'line', data: R.cumplimiento[i].transf, color: '#b8913a' }, { name: '60 % del gasto', type: 'line', showSymbol: false, data: s.gasto.slice(0, 20).map(g => 0.6 * g), color: '#9b3b2f', lineStyle: { type: 'dashed' } }] });

  // crecimiento
  const C = R.crecimiento[i];
  const g1 = h('div', { class: 'chart' }), g2 = h('div', { class: 'chart' }), g3 = h('div', { class: 'chart' }), g4 = h('div', { class: 'chart' });
  main.append(seccion(`Crecimiento de la propuesta ${i}`, `Los planteles crecen con reproducción propia. Vacas: ${fmt(C.vacas_fundacion[0])} de fundación en 2027 y las vaquillonas retenidas del propio rodeo. Cerdas: ${fmt(C.compras_cerdas, 1)} cerdas de genética inicial compradas en total; el resto son cachorras retenidas. Los pollitos BB y los alevines se compran porque el proyecto no tiene reproductoras ni hatchery.`, g1, g2, g3, g4));
  grafico(g1, { aria: 'Vacas por origen', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', name: 'vacas' }, series: [
    { name: 'Vacas de fundación', type: 'bar', stack: 'v', data: C.vacas_fundacion, color: '#8b5e3c' }, { name: 'Vacas criadas en el predio', type: 'bar', stack: 'v', data: C.vacas_propias, color: '#6b7a3a' }] });
  grafico(g2, { aria: 'Cerdas madres por origen', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', name: 'cerdas' }, series: [
    { name: 'Cerdas compradas (genética inicial)', type: 'bar', stack: 'c', data: C.madres_compradas, color: '#8b5e3c' }, { name: 'Cerdas retenidas del plantel', type: 'bar', stack: 'c', data: C.madres_propias, color: '#6b7a3a' }] });
  grafico(g3, { aria: 'Galpón y pollitos por año', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: [{ type: 'value', name: 'm² de galpón' }, { type: 'value', name: 'pollitos' }], series: [
    { name: 'Galpón construido (m²)', type: 'bar', data: C.galpon_m2, color: '#1f3d2b' }, { name: 'Pollitos por año', type: 'line', yAxisIndex: 1, data: C.pollitos, color: '#b8913a' }] });
  grafico(g4, { aria: 'Plantaciones por año', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', name: 'ha' }, series: [
    { name: 'Guadua', type: 'line', data: C.guadua_ha, color: '#3f7a5a' }, { name: 'Frutales', type: 'line', data: C.frutales_ha, color: '#b8913a' },
    { name: 'Café', type: 'line', data: C.cafe_ha, color: '#8b5e3c' }, { name: 'Cacao', type: 'line', data: C.cacao_ha, color: '#9b3b2f' }, { name: 'Huerta', type: 'line', data: C.huerta_ha, color: '#6b7a3a' }] });
  const srv = Object.entries(C.srv).sort((a, b) => a[1] - b[1]).map(([l, y]) => `${(D.comercial.localidades.find(x => x.id === l) || {}).n || l} desde ${2027 + y}`).join(', ') || 'ninguna';
  const loc = Object.entries(C.apertura).map(([l, y]) => `${(D.comercial.localidades.find(x => x.id === l) || {}).n || l} en ${2027 + y}`).join(', ') || 'ninguno';
  main.append(nota(`Red comercial de ${i}: localidades atendidas con frecuencia fija: ${srv}. Locales propios: ${loc}. Camiones propios: ${C.camiones[19] || 0}; el resto del reparto va con flete contratado.`));
  main.append(tabla(['Año', 'Vacas', 'Cerdas', 'Pollitos', 'Galpón m²', 'Guadua ha', 'Locales', 'Clientes', 'Personal comercial', 'Maíz propio kg', 'Maíz comprado kg'],
    C.anios.map((y, k) => [y, fmt(C.vacas[k]), fmt(C.madres[k], 1), fmt(C.pollitos[k]), fmt(C.galpon_m2[k]), fmt(C.guadua_ha[k], 2), fmt(C.locales[k]), fmt(C.clientes[k]), fmt(C.personal_comercial[k], 1), fmt(C.maiz_prod[k]), fmt(C.maiz_comp[k])]), { cls: 'densa' }));

  main.append(seccion(`Aporte de cada actividad en la propuesta ${i}`, 'Régimen 2042 a 2051. El costo comercial de cada actividad es la tasa de costo de cada canal aplicada a lo que esa actividad vende por ese canal. El riesgo comercial mide qué parte de la facturación depende de canales nuevos a validar (comercios, instituciones y locales).',
    tabla(['Actividad', 'Inversión 20 años', 'Capital de trabajo', 'Facturación', 'Ahorro', 'Costo directo', 'Costo comercial', 'Aporte neto', 'Inicio', 'Plena', 'Recupero (años)', 'Agua m³ mes seco', 'Jornales', 'ha', 'Insumos externos', 'Riesgo comercial'],
      R.actividades[i].map(a => [a.g, usd(a.inversion), usd(a.capital_trabajo), usd(a.facturacion), usd(a.ahorro), usd(a.costo_directo), usd(a.costo_comercial), usd(a.aporte), a.inicio || 'no aplica', a.pleno || 'no aplica', a.recupero === null ? ((a.inversion || 0) > 0 ? 'no recupera' : 'sin inversión') : fmt(a.recupero, 1), fmt(a.agua_m3_mes_seco), fmt(a.jornales), fmt(a.ha, 2), a.dependencia, a.riesgo]), { cls: 'densa' })));

  main.append(seccion('Qué compra cada tramo de capital', 'Diferencias entre propuestas. El valor por dólar es el valor actual del aporte adicional dividido por el efectivo externo adicional.',
    tabla(['Tramo', 'Efectivo externo adicional', 'Aporte de régimen', 'Ganancia monetaria', 'VAN de la explotación', 'VA de transferencias', 'VA del aporte por dólar', 'Año 60 %', 'Pollitos 2030', 'Galpón 2030 (m²)', 'Cerdas 2032', 'Locales 2030'],
      R.marginal.map(m => [`${m.de} → ${m.a}`, usdS(m.capital), usdS(m.aporte), usdS(m.caja), usdS(m.van_explotacion), usdS(m.van_transf), m.van_por_dolar === null ? 'no aplica' : fmt(m.van_por_dolar, 2), `${m.a60[0] || 'no llega'} → ${m.a60[1] || 'no llega'}`,
        par(m.fisico.pollitos_2030), par(m.fisico.galpon_2030), par(m.fisico.madres_2032), par(m.fisico.locales_2030)]))));

  const E = R.equilibrio[i], fx = v => v === null ? 'fuera del rango probado (−20 % a +5 %)' : pct(v - 1);
  main.append(seccion(`Robustez de la propuesta ${i}`, `Plan fijo de la propuesta bajo cada cambio, con métricas completas. Margen bajo el tope: ${usd(E.margen_tope)} (${pct(E.margen_tope_pct)}). Cambio de precios de venta que agota el tope: ${fx(E.precio_tope)}. Que lleva el VAN de la explotación a cero: ${fx(E.precio_van0)}. Que deja la ganancia monetaria en cero: ${fx(E.precio_caja0)}. Que baja el aporte del 60 % del gasto: ${fx(E.precio_60)}.`,
    tabla(['Escenario', 'Efectivo externo', 'Dentro del tope', 'Aporte', 'Ganancia monetaria', 'VAN explotación', 'TIR', 'Año 60 %', 'Primera transferencia'],
      R.robustez[i].map(f => [f.n, usd(f.ext), f.cumple_tope ? 'sí' : 'no', usd(f.aporte), usd(f.caja), usd(f.van_explotacion), f.tir === null ? 'no definida' : pct(f.tir), f.anio60 || 'no llega', f.primer_aporte || 'ningún año']), { cls: 'densa' })));

  const K = R.conciliacion;
  main.append(seccion('Frente a la versión comercial del 11/12/2026', `Recomendada de la versión comercial (${K.antes.corrida}) frente a la propuesta ${rec} (${K.despues.corrida}). ${K.nota}`,
    tabla(['Indicador', 'Versión comercial', `Propuesta ${rec}`], [['Aporte de régimen', usd(K.antes.aporte), usd(K.despues.aporte)], ['Ganancia monetaria', usd(K.antes.caja), usd(K.despues.caja)],
      ['Efectivo externo máximo', usd(K.antes.ext), usd(K.despues.ext)], ['VAN del aporte a 10 %', usd(K.antes.van), usd(K.despues.van)], ['Facturación', usd(K.antes.ventas), usd(K.despues.ventas)],
      ['Año 60 %', K.antes.anio60 || 'ningún año', K.despues.anio60 || 'ningún año'], ['Empleo pagado (puestos)', fmt(K.antes.emp, 1), fmt(K.despues.emp, 1)]]),
    tabla(['Término de régimen', 'Versión comercial', `Propuesta ${rec}`, 'Diferencia'], K.terminos.map(t => [t.n, usd(t.antes), usd(t.despues), usdS(t.dif)])),
    tabla(['Ventas por grupo (2042 a 2046)', 'Versión comercial', `Propuesta ${rec}`, 'Diferencia'], K.ventas_grupo.map(t => [(D.grupos_n || {})[t.g] || t.g, usd(t.antes), usd(t.despues), usdS(t.dif)])),
    nota(`Controles de parámetros: precios por producto ${K.parametros.precios_iguales ? 'iguales' : 'distintos'} (${K.parametros.n_precios}); costos unitarios y jornales por actividad ${K.parametros.unidades_iguales ? 'iguales' : 'distintos'} (${K.parametros.n_unidades}); jornal, imprevistos, maíz y estructura ${K.parametros.generales_iguales ? 'iguales' : 'distintos'}; matriz de precios por canal ${K.parametros.matriz_canales_igual ? 'igual' : 'distinta'}.`)));

  const A = R.auditoria.C;
  main.append(seccion('Auditoría del deterioro de la versión comercial', `Implementación recomendada de la versión comercial frente a su versión previa al cambio comercial. Aporte de ${usd(A.met_antes.aporte)} a ${usd(A.met_despues.aporte)}; efectivo externo de ${usd(A.met_antes.ext)} a ${usd(A.met_despues.ext)}; VAN de ${usd(A.met_antes.van)} a ${usd(A.met_despues.van)}.`,
    tabla(['Componente de la caída del aporte de régimen', 'Efecto'], [...A.descomposicion.map(([n, v]) => [n, usdS(v)]), ['Total', usdS(A.descomposicion_total)]]),
    nota(`Pollo: precio neto de USD ${fmt(A.pollo.precio_antes, 2)} a USD ${fmt(A.pollo.precio_despues, 2)} por kg y ventas de ${usd(A.pollo.ventas_antes)} a ${usd(A.pollo.ventas_despues)} por año. ${A.conciliaciones.canales_vs_facturacion.explicacion}`)));

  const M = R.decisiones;
  const lista = (t, xs) => h('div', {}, h('h3', {}, t), tabla(['Decisión', 'Origen o detalle'], xs.map(x => [x[0], x[1]])));
  main.append(seccion('Matriz de decisiones', 'Qué quedó fijo, qué se verificó, qué sigue pendiente y qué podía cambiar la optimización.',
    lista('Restricciones obligatorias', M.obligatorias), lista('Decisiones técnicas aprobadas', M.aprobadas), lista('Hipótesis verificadas', M.verificadas),
    lista('Hipótesis pendientes', M.pendientes), lista('Decisiones modificables', M.modificables), lista('Alternativas descartadas', M.descartadas)));

  const O = R.optimizacion;
  main.append(seccion('Cómo se llegó a cada propuesta', 'Dos etapas. El optimizador decide año por año con la caja anual y una fracción del año para el primer trimestre; si la caja mensual simulada pasa el 95 % del tope, se vuelve a resolver con un tope interno más bajo. Después, una búsqueda local sobre la simulación mensual adelanta o posterga un año cada inversión y acepta solo los cambios que suben el valor actual del aporte, respetan el tope y pasan todas las pruebas del modelo.',
    tabla(['Propuesta', 'Etapa', 'Tope interno', 'Efectivo externo simulado', 'Aporte', 'Valor actual del aporte', 'Brecha del optimizador', 'Nota'],
      IMPLS.flatMap(x => (O[x].iteraciones || []).map(it => [x, it.etapa || 'optimizador', it.K === undefined || it.K === null ? 'no aplica' : usd(it.K), it.ext === undefined ? (it.error || 'sin plan') : usd(it.ext), it.aporte === undefined ? 'sin plan' : usd(it.aporte), it.van === undefined ? 'sin plan' : usd(it.van), it.brecha === undefined || it.brecha === null ? 'no aplica' : pct(it.brecha), it.nota || ''])), { cls: 'densa' })));
}

export function actualiza(st, p, ctx) { const y = window.scrollY; ctx.main.innerHTML = ''; render(ctx.main, ctx); window.scrollTo(0, y); }
