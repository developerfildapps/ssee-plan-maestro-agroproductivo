import { h, fmt, usd, state, seccion, nota, tabla, MESES } from '../util.js';
import { IMPLS } from './comun.js';
import { grafico } from '../charts.js';
import { balanceAgua, nivelesFinales } from '../sim/agua.js';

export function render(main, { D }) {
  const i = state.impl, P = D.agua.param, L = nivelesFinales(D, i), wat = D.impl[i].wat, m3 = MESES.map(m => m.slice(0, 3));
  main.append(h('div', { class: 'eyebrow' }, 'El establecimiento'), h('h1', {}, 'Agua'));
  main.append(h('p', { class: 'lede' }, `La comunidad tiene prioridad. El balance mensual del año de régimen suma la demanda de la casa, los animales, la faena, el riego y los estanques, y la compara con los pozos, la albarrada, los techos y el almacenamiento de los reservorios. Propuesta ${i}.`));
  const lluvia = h('div', { class: 'chart' });
  main.append(seccion('Lluvia y evaporación', 'Precipitación y evapotranspiración de referencia por mes del modelo. La estación seca va de junio a noviembre.', lluvia));
  grafico(lluvia, { aria: 'Lluvia y evapotranspiración mensual', xAxis: { type: 'category', data: m3 }, yAxis: { type: 'value', name: 'mm' }, series: [{ name: 'Lluvia', type: 'bar', data: P.LLU, color: '#2f6f9f' }, { name: 'Evapotranspiración', type: 'line', data: P.ET0, color: '#9b3b2f' }] });
  // fuentes existentes
  const p1 = P.pozo_m3h * P.pozo_horas * 30, fs = x => (x === 'ALB' ? P.f_seco_alb : P.f_seco_pozo2);
  main.append(seccion('Fuentes existentes', 'La bomba de 2 HP del pozo actual llena los 10.000 litros de los dos tanques en unas 3 horas. El agua del pozo actual está comprobada. El modelo usa la bomba 8 horas por día y, como margen, cuenta en la seca el 70 % de ese caudal. Se pueden hacer más perforaciones: el plan suma dos pozos nuevos, cuyo caudal es una proyección hasta perforarlos. El arroyo casi permanente que cruza el predio queda fuera del balance como margen.',
    tabla(['Fuente', 'Caudal', 'Por mes (m³)', 'Por mes en la seca (m³)', 'Uso en el modelo'], [
      ['Pozo actual con bomba de 2 HP', `${fmt(P.pozo_m3h, 1)} m³ por hora, 8 horas por día`, fmt(p1), fmt(p1 * P.f_seco_pozo), 'Abastece primero a la casa'],
      ['Arroyo casi permanente', 'Casi todo el año', '0', '0', 'Margen fuera del balance'],
      ['Cisterna junto al camino de Lepanto', 'Hasta 5 m de profundidad', 'No calculado', 'No calculado', 'No entra en el balance']], { num: [2, 3] })));
  // balance del año seco
  { const W = D.impl[i].agua, dmax = Math.max(...W.demanda), omin = Math.min(...W.oferta), nmin = Math.min(...W.nivel);
    main.append(seccion(`Balance del año seco en régimen · propuesta ${i}`, 'Las fuentes dan agua cada mes; los reservorios y la cisterna de techos la guardan de la época de lluvias para la seca. El balance se hace mes a mes con un año seco.',
      tabla(['Concepto', 'Valor'], [['Demanda del mes más seco', fmt(dmax) + ' m³'], ['Oferta de las fuentes en el mes más seco', fmt(omin) + ' m³'], ['Capacidad de almacenamiento', fmt(W.capacidad) + ' m³'],
        ['Mínimo almacenado del año', fmt(nmin) + ' m³'], ['Consumo de la casa por mes', fmt(W.comunidad) + ' m³'], ['Faltante anual', fmt(W.faltante_anual) + ' m³'],
        ['Margen de seguridad', 'la oferta y el almacenamiento cubren 1,1 veces la demanda de cada mes'], ['Pérdidas', 'evaporación e infiltración de los estanques y pérdida de riego, incluidas en la demanda'],
        ['Pruebas pendientes', 'infiltración del bajo para los estanques y licencia de agua para los pozos nuevos']], { num: [1] }))); }
  // obras
  main.append(seccion('Obras de agua', 'En la seca los pozos nuevos rinden el 80 % y la albarrada el 60 % de su aporte por mes.', tabla(['Obra', 'Costo', 'Aporte por mes (m³)', 'Aporte en la seca (m³ por mes)', ...IMPLS.map(x => 'Año ' + x), 'Estado'],
    D.instalaciones.filter(x => x.tipo === 'agua').map(x => [x.n, usd(x.c), fmt(x.m3mes), /^(POZO|ALB)/.test(x.k) ? fmt(x.m3mes * fs(x.k)) : 'Almacenado en lluvias', ...IMPLS.map(k => x.anios[k] || 'no se construye'), x.estado]), { num: [1, 2, 3] })));
  // simulador
  const ctr = { lluvia: 1, pozos: 1, infil: P.til_infiltracion, repo: P.til_reposicion, til: L.TIL || 0, res: ['RES1', 'RES2'].filter(k => wat[k]).length };
  const ref = { ...ctr };
  const defs = [['lluvia', 'Lluvia del año (fracción de la media)', .5, 1.3, .05, 2], ['pozos', 'Caudal de los pozos (fracción)', .4, 1.2, .05, 2], ['infil', 'Infiltración del bajo (mm por día)', .5, 6, .25, 2], ['repo', 'Reposición de estanques en seca (m³ por ha y mes)', 0, 3000, 50, 0],
    ['til', 'Superficie de estanques (ha)', 0, 3, .25, 2], ['res', 'Reservorios de 6.000 m³', 0, 3, 1, 0]];
  const grid = h('div', { class: 'grid g3' }), el1 = h('div', { class: 'chart' }), el2 = h('div', { class: 'chart bajo' }), res = h('div');
  const ins = {};
  defs.forEach(([k, t, a, b, s, d]) => { const o = h('output', {}, fmt(ctr[k], d)), r = h('input', { type: 'range', min: a, max: b, step: s, value: ctr[k], 'aria-label': t }); ins[k] = [r, o, d];
    r.addEventListener('input', () => { ctr[k] = +r.value; o.textContent = fmt(ctr[k], d); calc(); }); grid.append(h('label', { class: 'ctrl' }, h('span', {}, t, ' ', o), r)); });
  const reset = h('button', { class: 'btn sec', onclick: () => { Object.assign(ctr, ref); Object.entries(ins).forEach(([k, [r, o, d]]) => { r.value = ctr[k]; o.textContent = fmt(ctr[k], d); }); calc(); } }, 'Restaurar los valores del modelo');
  main.append(seccion('Simulador hídrico', 'Usa las mismas ecuaciones del modelo, traducidas al navegador y verificadas contra el modelo en las tres propuestas. Con los valores iniciales reproduce el balance del modelo.', grid, reset, el1, el2, res));
  const c1 = grafico(el1, { aria: 'Balance mensual', xAxis: { type: 'category', data: m3 }, yAxis: { type: 'value', name: 'm³' }, series: [] });
  const c2 = grafico(el2, { aria: 'Nivel de los estanques', xAxis: { type: 'category', data: m3 }, yAxis: { type: 'value', name: 'm' }, series: [] });
  const calc = () => {
    const r = balanceAgua(L, wat, P, ctr);
    c1.setOption({ series: [{ name: 'Demanda', type: 'bar', data: r.demanda.map(Math.round), color: '#9b3b2f' }, { name: 'Oferta', type: 'bar', data: r.oferta.map(Math.round), color: '#2f6f9f' }, { name: 'Almacenado al fin del mes', type: 'line', data: r.nivel.map(Math.round), color: '#1f3d2b' }, { name: 'Faltante', type: 'line', data: r.falta.map(Math.round), color: '#b8913a', lineStyle: { type: 'dashed' } }] });
    c2.setOption({ series: [{ name: 'Nivel del agua en los estanques', type: 'line', data: r.estanque_nivel.map(x => +x.toFixed(2)), color: '#2f6f9f', areaStyle: { opacity: .15 }, markLine: { symbol: 'none', data: [{ yAxis: 1.0, name: 'mínimo de cultivo' }, { yAxis: 0 }], lineStyle: { color: '#9b3b2f', type: 'dashed' } } }] });
    res.innerHTML = '';
    res.append(h('div', { class: 'kpis' }, ...[[fmt(r.faltante_anual) + ' m³', 'Faltante del año'], [fmt(r.capacidad) + ' m³', 'Almacenamiento'], [fmt(r.estanque_min, 2) + ' m', 'Nivel mínimo de los estanques'], [fmt(r.comunidad) + ' m³', `Consumo de la casa por mes con ${fmt(D.agua.param.residentes)} residentes; en diciembre la casa está vacía`]].map(([a, b]) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, a), h('div', { class: 'kpi-l' }, b)))));
    res.append(h('div', { class: 'aviso ' + (r.faltante_anual > 50 ? 'mal' : r.estanque_min < 1 ? 'med' : 'ok') }, r.faltante_anual > 50 ? 'El balance no cierra: hace falta más almacenamiento, más caudal o menos demanda.' : r.estanque_min < 0.3 ? 'Los estanques se secan: hay que revestirlos o reponer más agua.' : r.estanque_min < 1 ? 'Los estanques bajan de 1 m: la producción de tilapia corre riesgo.' : 'El balance cierra con estos supuestos.'));
  };
  calc();
  main.append(nota('El agua está comprobada. Los estanques dependen de la prueba de infiltración del bajo en junio de 2027 y los pozos nuevos de la licencia de uso del agua.', 'cond'));
  // tilapia
  const E = D.agua.estanque;
  main.append(seccion('Las 2 ha de tilapia', null, tabla(['Concepto', 'Valor'], [['Superficie de espejo', fmt(E.ha) + ' ha'], ['Profundidad', fmt(E.prof, 1) + ' m'], ['Volumen', fmt(E.volumen) + ' m³'], ['Cuenca que escurre al bajo', fmt(E.cuenca_ha, 1) + ' ha (medida)'],
    ['Coeficiente de escorrentía', fmt(E.escorrentia, 2) + ' (supuesto)'], ['Infiltración de referencia', fmt(E.infiltracion_mm, 1) + ' mm por día (a medir)'], ['Reposición en seca', fmt(E.reposicion_m3_ha_mes) + ' m³ por ha y mes']]),
    tabla(['Infiltración (mm por día)', 'Nivel mínimo sin revestir (m)', 'Reposición necesaria (m³ por mes)'], D.agua.tabla_infiltracion.map(r => [r[0], r[1] === null ? 'se seca' : fmt(r[1], 2), fmt(r[2])])),
    nota(`Producción de tilapia de la propuesta ${i} en régimen: ${fmt(((D.impl[i].flujos.tilapia || {}).bruto || []).slice(15, 25).reduce((a, b) => a + b, 0) / 10 / 1000, 1)} t por año. Con más de 2,5 mm por día de infiltración los estanques necesitan revestimiento o menos superficie.`)));
  main.append(seccion('Suelo, bosque y efluentes', null, h('ul', {}, ...[
    'El bosque del bloque sur no se tala, salvo el claro del sitio de granjas y su camino, que necesitan autorización.', 'Las laderas de más de 30 % quedan con cobertura permanente o en protección.', 'La ladera abierta se siembra en contorno con barreras vivas.',
    'Las riberas y los fondos de valle se protegen; la guadua se planta en claros de ribera.', 'Los efluentes de faena pasan por trampa de sólidos, biodigestor y humedal (previsto, sin valor en el modelo).',
    'La gallinaza y la cama se compostan y vuelven a los cultivos (previsto, sin valor en el modelo).'].map(t => h('li', {}, t)))));
}
