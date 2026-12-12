import { h, fmt, usd, usdS, pct, state, seccion, nota, tabla, kpi, sum, cert, MES3 } from '../util.js';
import { grafico, COL } from '../charts.js';
import { IMPLS } from './comun.js';

// Suero de la quesería en la ración porcina (11/12/2026): balance, circuito, raciones, logística y comparación
let catSel = 'crecimiento';
const OTROS = ['polvillo', 'aceite', 'nucleo', 'carbonato'];

function caja(x, y, w, hh, t1, t2, t3, cls = '') {
  return `<g><rect class="caja ${cls}" x="${x}" y="${y}" width="${w}" height="${hh}" rx="8"/><text class="t1" x="${x + 10}" y="${y + 20}">${t1}</text>` +
    (t2 ? `<text class="t2" x="${x + 10}" y="${y + 38}">${t2}</text>` : '') + (t3 ? `<text class="t3" x="${x + 10}" y="${y + 54}">${t3}</text>` : '') + '</g>';
}
const dUSD = (v, d) => `${v >= 0 ? '+' : '−'}USD ${fmt(Math.abs(v), d)}`;
const fl = (x1, y1, x2, y2) => `<path class="flecha" d="M${x1},${y1} C${(x1 + x2) / 2},${y1} ${(x1 + x2) / 2},${y2} ${x2},${y2}" marker-end="url(#pt)"/>`;

export function render(main, { D }) {
  const i = state.impl, y = state.anio, k = y - 2027, im = D.impl[i], S = im.suero, SU = D.suero, P = S.param;
  const neto = j => S.ahorro[j] - S.costo[j] - S.jornales[j] * P.jornal;
  const primer = S.usado.findIndex(v => v > 0.5), reg = key => sum(S[key].slice(15, 20)) / 5;
  const nomCat = c => (SU.cat.find(x => x.k === c) || {}).n || c;

  main.append(h('div', { class: 'eyebrow' }, 'La producción'), h('h1', {}, 'Suero de la quesería en la ración porcina'));
  main.append(h('p', { class: 'lede' }, 'El suero sale de la leche que procesa la planta láctea. Entra líquido y en el día a la ración de las categorías que lo admiten y reemplaza parte del maíz, la soya y los demás insumos por formulación de mínimo costo. Las raciones cumplen energía, proteína, lisina y calcio de la dieta aprobada sin superar su materia seca. Lo que no se usa va a la compostera del sitio de granjas.'));
  main.append(nota(`Implementación ${i} · ${im.nombre}, año ${y}. ${primer >= 0 ? `El suero entra en la ración desde ${2027 + primer}. Antes el ahorro no cubre el manejo y los jornales y el suero va a la compostera.` : 'En esta implementación el ahorro nunca cubre el manejo y el suero va a la compostera.'} El suero es una transferencia interna: la quesería no lo factura y el ahorro aparece como menor costo de la ración. ${cert('proyectado').outerHTML} calculado por el modelo · ${cert('referencia').outerHTML} dato publicado · ${cert('hipotesis').outerHTML} a medir.`));

  const kp = [[`${fmt(S.leche[k])} L`, 'Leche procesada en la planta láctea'], [`${fmt(S.queso_kg[k])} kg`, 'Queso elaborado'], [`${fmt(S.generado[k])} L`, 'Suero generado'], [`${fmt(S.usado[k])} L`, 'Suero en la ración'],
    [`${fmt(S.no_usado[k])} L`, 'Suero a la compostera'], [`${fmt(S.dmaiz[k])} kg`, 'Maíz que se deja de dar'], [usd(S.dresto[k]), 'Soya y demás insumos que se dejan de comprar'], [usd(S.ahorro[k]), 'Ahorro bruto de la ración'],
    [usd(S.costo[k]), 'Costo de manejo: colorante, transporte y limpieza'], [`${fmt(S.jornales[k], 1)}`, 'Jornales de manejo'], [usd(neto(k)), 'Ahorro neto con los jornales valuados']];
  main.append(h('div', { class: 'kpis' }, ...kp.map(([a, b]) => kpi(a, b))));

  // ---- circuito
  const cats = Object.entries(S.uso_cat).filter(([, v]) => v[k] > 0.5).map(([c, v]) => `${nomCat(c).split(' de ')[0].toLowerCase()} ${fmt(v[k])} L`);
  const svg = `<svg class="circuito" viewBox="0 0 980 300" role="img" aria-label="Circuito del suero en ${y}"><defs><marker id="pt" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#6b6b63"/></marker></defs>` +
    caja(10, 110, 150, 64, 'Leche procesada', `${fmt(S.leche[k])} L`, 'planta láctea del núcleo') +
    caja(200, 30, 150, 64, 'Queso', `${fmt(S.queso_kg[k])} kg`, 'se vende y va a la casa') +
    caja(200, 190, 150, 64, 'Suero generado', `${fmt(S.generado[k])} L`, `pérdida de manejo ${fmt(S.perdida[k])} L`, 'centro') +
    caja(395, 110, 190, 64, 'Ración de los cerdos', `${fmt(S.usado[k])} L en el día`, cats.join(' · ') || 'sin uso este año', 'centro') +
    caja(395, 220, 190, 64, 'Compostera', `${fmt(S.no_usado[k])} L`, 'sitio de granjas, sin valor', 'fin') +
    caja(625, 110, 175, 64, 'Alimento sustituido', `maíz ${fmt(S.dmaiz[k])} kg`, `soya y otros ${usd(S.dresto[k])}`) +
    caja(830, 110, 140, 64, 'Ahorro neto', usd(neto(k)), `manejo ${usd(S.costo[k] + S.jornales[k] * P.jornal)}`, 'fin') +
    fl(160, 142, 200, 62) + fl(160, 142, 200, 222) + fl(350, 222, 395, 142) + fl(350, 222, 395, 252) + fl(585, 142, 625, 142) + fl(800, 142, 830, 142) + '</svg>';
  main.append(seccion(`Circuito del suero en ${y}`, 'Suero generado = leche procesada − queso elaborado, unos 7 litros por kilo de queso. Se pierde el 2 % en el traslado y la limpieza.', h('div', { html: svg })));

  // ---- comparación de raciones
  const catsA = Object.keys(S.comparacion);
  if (!catsA.includes(catSel)) catSel = catsA[0];
  const sel = h('select', { 'aria-label': 'Categoría' }, ...catsA.map(c => h('option', { value: c, selected: c === catSel ? true : null }, nomCat(c))));
  sel.addEventListener('change', () => { catSel = sel.value; main.innerHTML = ''; render(main, { D }); });
  const r = S.comparacion[catSel].anios[k], cat = SU.cat.find(x => x.k === catSel), dias = r.dias;
  const otros = o => sum(OTROS.map(z => o[z] || 0)), uC = S.uso_cat[catSel][k], sh = S.usado[k] > 0.5 ? uC / S.usado[k] : 0;
  const man = (S.costo[k] + S.jornales[k] * P.jornal) * sh, ahC = (r.costo0 - r.costo1) * dias;
  const fila = (n, a, b, d = 2, u = '') => [n, `${fmt(a, d)}${u}`, `${fmt(b, d)}${u}`, `${b - a >= 0 ? '+' : '−'}${fmt(Math.abs(b - a), d)}${u}`];
  const filas = [fila('Maíz, kg por día', r.base.maiz, r.suero.maiz, 3), fila('Soya, kg por día', r.base.soya, r.suero.soya, 3), fila('Otros ingredientes, kg por día', otros(r.base), otros(r.suero), 3),
    fila('Suero líquido, L por día', 0, r.W, 2), fila('Materia seca total, kg por día', r.ms0, r.ms1, 3), fila('Energía metabolizable, kcal por día', r.em0, r.em1, 0),
    fila('Proteína bruta, g por día', r.pb0 * 10, r.pb1 * 10, 0), fila('Lisina digestible, g por día', r.lys0 * 10, r.lys1 * 10, 1),
    ['Costo diario por animal', usd(r.costo0, 3), usd(r.costo1, 3), dUSD(r.costo1 - r.costo0, 3)],
    ['Costo por cerdo en la categoría', usd(r.costo0 * cat.dias, 2), usd(r.costo1 * cat.dias, 2), dUSD((r.costo1 - r.costo0) * cat.dias, 2)],
    ['Costo alimenticio anual de la categoría', usd(r.costo0 * dias), usd(r.costo1 * dias), usdS(-ahC)],
    ['Costos de manejo del suero', '', usd(man), usdS(man)], Object.assign(['<b>Ahorro neto</b>', '', '', `<b>${usdS(ahC - man)}</b>`], { _cls: 'total' })];
  main.append(seccion('Dieta actual y dieta con suero', `Ración media por animal y día de la categoría en ${y}, con el suero que le asigna el modelo. Requerimientos de la categoría: ${fmt(cat.req.em)} kcal, ${fmt(cat.req.pb * 10)} g de proteína y ${fmt(cat.req.lys * 10, 1)} g de lisina digestible por día, con ${fmt(cat.dia, 2)} kg de alimento seco.`,
    h('div', { class: 'fila' }, h('span', { class: 'nota', style: 'margin:0' }, 'Categoría:'), sel),
    tabla(['Indicador', 'Dieta actual', 'Dieta con suero', 'Diferencia'], filas, { num: [1, 2, 3] }),
    nota(`${fmt(dias)} animales-día de la categoría en el año. El suero se cuenta por su materia seca (${fmt(SU.comp_valores.ms * 100, 1)} %): un litro reemplaza unos ${fmt(SU.comp_valores.ms * 1000)} g de materia seca de alimento seco, no un kilo. Tope de suero: ${pct(cat.smax, 0)} de la materia seca de la ración y ${fmt(cat.lmax)} L por día. Costos de manejo de la categoría en proporción a los litros que recibe.`)));

  // ---- consolidado anual
  const ahLP = sum(catsA.map(c => (S.comparacion[c].anios[k].costo0 - S.comparacion[c].anios[k].costo1) * S.comparacion[c].anios[k].dias));
  main.append(seccion(`Consolidado del año ${y}`, 'Asignación mensual del modelo: cada mes el suero de ese mes va a las categorías con mayor ahorro por litro, sin guardar de un mes para otro.',
    tabla(['Indicador', 'Valor'], [['Suero en la ración', `${fmt(S.usado[k])} L`], ['Maíz que se deja de dar', `${fmt(S.dmaiz[k])} kg`], ['Soya y demás insumos que se dejan de comprar', usd(S.dresto[k])], ['Ahorro bruto de la ración', usd(S.ahorro[k])],
      ['Costo de manejo: colorante, transporte y limpieza', usd(S.costo[k])], [`Jornales de manejo, ${fmt(S.jornales[k], 1)} a ${usd(P.jornal)}`, usd(S.jornales[k] * P.jornal)], ['Equipo: tanques, canoas y accesorios', usd(S.inversion[k])],
      Object.assign(['<b>Ahorro neto del año</b>', `<b>${usd(neto(k) - S.inversion[k])}</b>`], { _cls: 'total' })], { num: [1] }),
    nota(`Ahorro bruto con la ración media de cada categoría: ${usd(ahLP)}; con la asignación mensual del modelo: ${usd(S.ahorro[k])}. El maíz que se deja de dar baja primero el maíz comprado. El equipo dura ${fmt(SU.log.vida)} años.`)));

  // ---- meses y años
  const elM = h('div', { class: 'chart' }), elY = h('div', { class: 'chart' });
  main.append(seccion('Suero de cada mes', `Año ${y}. La leche varía entre meses y el suero se usa en el mes en que sale: no se guarda.`, elM),
    seccion('Suero por año', 'Generado, usado y enviado a la compostera, con el ahorro neto de cada año.', elY));
  grafico(elM, { aria: 'Suero mensual', legend: {}, xAxis: { type: 'category', data: MES3 }, yAxis: { type: 'value', name: 'L' },
    series: [{ name: 'Suero disponible', type: 'bar', data: S.mes_disp_anios[y] || [], color: COL.claro }, { name: 'Suero en la ración', type: 'bar', data: S.mes_uso_anios[y] || [], color: COL.bosque, barGap: '-100%' }] });
  grafico(elY, { aria: 'Suero por año', legend: {}, xAxis: { type: 'category', data: D.meta.anios }, yAxis: [{ type: 'value', name: 'L' }, { type: 'value', name: 'USD', splitLine: { show: false } }],
    series: [{ name: 'En la ración', type: 'bar', stack: 's', data: S.usado, color: COL.bosque }, { name: 'A la compostera', type: 'bar', stack: 's', data: S.no_usado, color: COL.tierra },
      { name: 'Ahorro neto', type: 'line', yAxisIndex: 1, data: S.usado.map((_, j) => Math.round(neto(j))), color: COL.oro }] });

  // ---- categorías y composición
  main.append(seccion('Qué categorías reciben suero', null, tabla(['Categoría', 'Recibe suero', 'Motivo', 'Máximo por día', 'Tope en la materia seca', 'Alimento seco por día', 'Días por cerdo'],
    SU.cat.map(c => [c.n, c.apto ? 'sí' : 'no', c.motivo, c.apto ? `${fmt(c.lmax)} L` : 'no recibe', c.apto ? pct(c.smax, 0) : 'no recibe', `${fmt(c.dia, 2)} kg`, fmt(c.dias, 1)]), { num: [3, 4, 5, 6] }),
    nota(`${cert('referencia').outerHTML} Categorías y máximos por día: Iowa State. ${cert('hipotesis').outerHTML} Tope del 25 % de la materia seca: prudente frente al 25 a 30 % de los ensayos de Bauza y otros (2011), a confirmar con la prueba de consumo de la validación V10.`)));
  main.append(seccion('Composición del suero', 'Suero dulce líquido de quesería. Los datos del suero en polvo no se usan para el líquido.',
    tabla(['Componente', 'Valor', 'Fuente'], SU.comp.map(c => [c.n, c.v, c.f])),
    nota(`${cert('hipotesis').outerHTML} La composición del suero propio no está medida. La validación V10 analiza dos muestras antes del primer año de uso. Si la quesería sala la cuajada en la tina, el sodio limita el suero y hay que volver a formular.`)));

  // ---- logística y bioseguridad
  main.append(seccion('Logística y bioseguridad', `Equipo: ${Object.entries(SU.log.inv).map(([a, b]) => `${a.replace(/_/g, ' ')} ${usd(b)}`).join(', ')}; total ${usd(SU.log.inv_total)}. Transporte en el viaje diario al sitio de granjas: ${fmt(SU.log.km_dia, 1)} km adicionales y ${usd(SU.log.usd_dia, 2)} por día de colorante y limpieza. Trabajo: ${fmt(SU.log.jor_dia, 2)} jornales por día de uso.`,
    h('ul', {}, ...SU.manejo.map(t => h('li', {}, t))), nota(SU.no_aptas)));

  // ---- antes y después
  const ab = IMPLS.map(j => { const s = D.impl[j].suero, r = D.impl[j].resumen, b = D.impl[j].antes_agro, p = s.param, rg = key => sum(s[key].slice(15, 20)) / 5, n = sum(s.ahorro.slice(15, 20).map((a, z) => a - s.costo[15 + z] - s.jornales[15 + z] * p.jornal)) / 5;
    const pj = s.usado.findIndex(v => v > 0.5);
    return [`<span class="impl-tag i${j.toLowerCase()}" aria-hidden="true">${j}</span>${D.impl[j].corto}`, fmt(rg('generado')), fmt(rg('usado')), fmt(rg('dmaiz')), usd(rg('dresto')), usd(rg('ahorro')), usd(rg('costo') + rg('jornales') * p.jornal), usd(n), pj >= 0 ? String(2027 + pj) : 'no se usa'];
  });
  main.append(seccion('Suero en las cuatro implementaciones', 'Promedio de 2042 a 2046. Antes de esta versión el suero figuraba como destino sin efecto en la ración. El efecto en el aporte, la caja y el efectivo externo está en «Qué cambió» de Huerta y frutales.',
    tabla(['Implementación', 'Suero generado, L', 'En la ración, L', 'Maíz sustituido, kg', 'Soya y otros', 'Ahorro bruto', 'Manejo y jornales', 'Ahorro neto', 'Desde'], ab, { num: [1, 2, 3, 4, 5, 6, 7] })));
  main.append(seccion('Fuentes', null, h('ul', {}, ...SU.fuentes.map(f => h('li', { html: `<a href="${f.u}" target="_blank" rel="noopener">${f.n}</a>` })))));
}

export function actualiza(st, p, ctx) { ctx.main.innerHTML = ''; render(ctx.main, ctx); }
