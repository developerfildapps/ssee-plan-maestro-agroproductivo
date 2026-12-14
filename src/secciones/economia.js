import { h, fmt, usd, usdS, pct, state, seccion, nota, tabla, sum, mesCorto, mesTxt } from '../util.js';
import { grafico, cascada, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS, info } from './comun.js';

const GN = { pollos: 'Pollos', cerdos: 'Cerdos', chacinados: 'Chacinados', guadua: 'Guadua', tilapia: 'Tilapia', cultivos: 'Cultivos y otros', comercial: 'Sistema comercial', granjas: 'Granjas', agua: 'Agua' };
export function render(main, { D }) {
  const i = state.impl, d = D.impl[i], r = d.resumen, A = d.anual, anios = D.meta.anios;
  main.append(h('div', { class: 'eyebrow' }, 'Economía y rentabilidad'), h('h1', {}, `Los números de la propuesta ${i}`));
  main.append(h('p', { class: 'lede' }, 'Facturación → costos directos → excedente operativo → inversiones y reposiciones → flujo monetario de explotación → transferencias al seminario. El autoconsumo se suma aparte y no es dinero. El flujo monetario tampoco es todo dinero disponible: la explotación guarda una reserva y un fondo de reposición antes de transferir.'));
  main.append(h('div', { class: 'kpis' }, ...[[usd(r.ventas), 'Facturación en régimen', 'ventas'], [usd(r.caja), 'Flujo monetario', 'caja'], [usd(r.excedente), 'Excedente operativo'], [usd(r.e20), 'VAN económico', 'e20'],
    [usd(r.vancj), 'VAN monetario'], [r.tir ? pct(r.tir, 1) : 'no tiene', 'Tasa interna de la caja'], [usd(r.treg), 'Transferencia anual', 'treg'], [usd(r.ext), 'Efectivo externo', 'ext']]
    .map(([v, l, k]) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, v), h('div', { class: 'kpi-l' }, l, k ? info(D, k) : null)))));
  const c = d.cascada, el0 = h('div', { class: 'chart' });
  main.append(seccion('Cascada del régimen', `Valores anuales en régimen: ${D.meta.regimen}.`, el0));
  cascada(el0, [{ n: 'Facturación', v: c.ventas, tipo: 'total' }, { n: 'Costos', v: -c.costos }, { n: 'Mano de obra contratada', v: -c.mano_obra }, { n: 'Estructura y coordinación', v: -c.estructura }, { n: 'Inversión', v: -c.inversion }, { n: 'Reposiciones', v: -c.reposicion }, { n: 'Flujo monetario', v: c.caja, tipo: 'total' }, { n: 'Autoconsumo', v: c.evitado }, { n: 'Aporte de explotación con autoconsumo', v: c.aporte, tipo: 'total' }], 'Cascada del régimen');
  main.append(nota('El ahorro alimentario no se puede gastar: es comida propia que la casa no compra. El VAN económico descuenta además el trabajo de las siete personas de la Orden valuado a USD 20 por jornal. La transferencia al seminario es menor que el flujo monetario porque la explotación guarda la reserva y el fondo de reposición.'));
  // anual
  const el1 = h('div', { class: 'chart alto' });
  main.append(seccion('Año por año', null, el1));
  grafico(el1, { aria: 'Ventas, costos, inversión y flujo por año', xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(), series: [
    { name: 'Facturación', type: 'bar', data: A.ventas, color: '#6b7a3a' }, { name: 'Costos y mano de obra', type: 'bar', data: A.costos.map((x, k) => -(x + A.mo_contratada[k] + A.estructura[k] + A.coord[k])), color: '#9b3b2f' },
    { name: 'Inversión y reposición', type: 'bar', data: A.inversion.map((x, k) => -(x + A.reposicion[k])), color: '#8b5e3c' }, { name: 'Flujo monetario', type: 'line', data: A.caja_unidad, color: '#1f3d2b', lineStyle: { width: 3 } },
    { name: 'Aporte de explotación con autoconsumo', type: 'line', data: A.aporte, color: '#b8913a', lineStyle: { width: 2, type: 'dashed' } }] });
  // ventas por grupo
  const el2 = h('div', { class: 'chart' });
  main.append(seccion('Ventas por línea', null, el2));
  grafico(el2, { aria: 'Ventas por línea y año', xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(), series: Object.entries(d.ventas_grupo).map(([g, v]) => ({ name: GN[g] || g, type: 'bar', stack: 'v', data: v })) });
  // caja mensual
  const el3 = h('div', { class: 'chart' });
  main.append(seccion('Caja mensual acumulada', `El punto más bajo es ${usd(-r.ext_sin_reserva)} en ${mesTxt(r.mes_ext)}. Con un mes de reserva de egresos operativos, el efectivo externo es ${usd(r.ext)}.`, el3));
  grafico(el3, { aria: 'Caja acumulada mensual', xAxis: { type: 'category', data: Array.from({ length: d.mensual.acumulado.length }, (_, k) => mesCorto(k + 1)) }, yAxis: ejeUSD(), dataZoom: [{ type: 'inside', start: 0, end: 45 }, { type: 'slider', start: 0, end: 45, height: 18 }],
    series: [{ name: 'Caja acumulada', type: 'line', symbol: 'none', areaStyle: { opacity: .12 }, color: IMPLCOL[i], data: d.mensual.acumulado }, { name: 'Caja del mes', type: 'bar', data: d.mensual.total, color: '#b9b2a2' }] });
  // por actividad
  const EA = Object.entries(d.econ_act).map(([a, e]) => ({ n: (D.actividades.find(x => x.a === a) || {}).n || a, ...e.reg })).filter(x => x.facturacion + x.ahorro + x.costo_directo > 1).sort((a, b) => b.facturacion - a.facturacion);
  main.append(seccion('Resultado por actividad', 'Valores de régimen. El margen monetario es la facturación menos el costo directo de la actividad. La mano de obra contratada, la estructura, la coordinación, las inversiones y las reposiciones son comunes y se restan una sola vez en la cascada de arriba. La conciliación completa está en Actividades.',
    tabla(['Actividad', 'Facturación', 'Costo directo', 'Margen monetario', 'Consumo propio valuado', 'Jornales'], EA.map(f => [f.n, usd(f.facturacion), usd(f.costo_directo), usd(f.margen), usd(f.ahorro), fmt(f.jornales)]), { num: [1, 2, 3, 4, 5], ordenable: true })));
  // comparación de las propuestas
  main.append(seccion('Las tres propuestas', null, tabla(['Indicador', ...IMPLS.map(x => `${x} · ${D.impl[x].corto}`)], [
    ['Facturación', ...IMPLS.map(x => usd(D.impl[x].resumen.ventas))], ['Excedente operativo', ...IMPLS.map(x => usd(D.impl[x].resumen.excedente))], ['Flujo monetario de explotación', ...IMPLS.map(x => usd(D.impl[x].resumen.caja))], ['Autoconsumo', ...IMPLS.map(x => usd(D.impl[x].resumen.evitado))],
    ['Aporte de explotación con autoconsumo', ...IMPLS.map(x => usd(D.impl[x].resumen.aporte))], ['Transferencia anual', ...IMPLS.map(x => usd(D.impl[x].resumen.treg))], ['Cobertura institucional', ...IMPLS.map(x => pct(D.impl[x].resumen.cobT))],
    ['VAN económico', ...IMPLS.map(x => usd(D.impl[x].resumen.e20))], ['VAN monetario', ...IMPLS.map(x => usd(D.impl[x].resumen.vancj))], ['Valor actual del aporte de explotación, sin descontar el trabajo de la Orden', ...IMPLS.map(x => usd(D.impl[x].resumen.van))], ['Beneficio institucional neto descontado', ...IMPLS.map(x => usd(D.impl[x].resumen.beneficio))],
    ['Tasa interna', ...IMPLS.map(x => D.impl[x].resumen.tir ? pct(D.impl[x].resumen.tir) : 'no tiene')], ['Aporte acumulado a 10 años', ...IMPLS.map(x => usd(D.impl[x].resumen.ac10))], ['Efectivo externo', ...IMPLS.map(x => usd(D.impl[x].resumen.ext))]], { num: [1, 2, 3, 4] })));
  simulador(main, D);
}

function simulador(main, D) {
  const PRODS = [['pollo', 'Precio del pollo'], ['cerdo', 'Precio del cerdo'], ['chac', 'Precio de los chacinados'], ['tilapia', 'Precio de la tilapia'], ['canap', 'Precio de la caña preservada'], ['huevo', 'Precio del huevo']];
  const v = { pollo: 100, cerdo: 100, chac: 100, queso: 100, tilapia: 100, canap: 100, huevo: 100, maiz: 100, jornal: 20, pago: false };
  const box = h('div', { class: 'grid g4' }), out = h('div'), ins = {};
  const add = (k, t, a, b, s, suf) => { const o = h('output', {}, fmt(v[k]) + suf), r = h('input', { type: 'range', min: a, max: b, step: s, value: v[k], 'aria-label': t }); ins[k] = [r, o, suf];
    r.addEventListener('input', () => { v[k] = +r.value; o.textContent = fmt(v[k]) + suf; calc(); }); box.append(h('label', { class: 'ctrl' }, h('span', {}, t, ' ', o), r)); };
  PRODS.forEach(([k, t]) => add(k, t, 70, 130, 1, ' %')); add('maiz', 'Precio del maíz comprado', 70, 150, 1, ' %'); add('jornal', 'Valor del jornal', 15, 40, 1, ' USD');
  const pago = h('input', { type: 'checkbox' }); pago.addEventListener('change', () => { v.pago = pago.checked; calc(); });
  box.append(h('label', { class: 'chip' }, pago, 'Pagar todo el trabajo de la Orden'));
  const reset = h('button', { class: 'btn sec', onclick: () => { Object.assign(v, { pollo: 100, cerdo: 100, chac: 100, queso: 100, tilapia: 100, canap: 100, huevo: 100, maiz: 100, jornal: 20, pago: false }); pago.checked = false; Object.entries(ins).forEach(([k, [r, o, suf]]) => { r.value = v[k]; o.textContent = fmt(v[k]) + suf; }); calc(); } }, 'Restaurar');
  main.append(seccion('Simulador económico con el proyecto fijo', `Sensibilidad lineal del aporte de régimen con el plan de cada propuesta sin cambios. Cada control mueve el precio de su producto en todos sus canales de venta, neto de incobrables, y en el valor del consumo propio. Con la red comercial el modelo pierde menos que este cálculo lineal. La red reacomoda canales y locales: con las carnes 5 % más baratas la propuesta seleccionada pierde ${usd(Math.abs(D.sens[state.impl].control_p95.modelo))} por año y el cálculo lineal da ${usd(Math.abs(D.sens[state.impl].control_p95.lineal))}. El maíz comprado se mueve con su precio. El escenario del modelo con precios −5 % baja solo el precio local de carnes, queso, tilapia y huevo y el de los chacinados: con esa misma definición, el cálculo lineal difiere del modelo en ${usd(Math.max(...IMPLS.map(i => Math.abs(D.sens[i].control_p95.modelo - D.sens[i].control_p95.lineal))), 2)} como máximo.`, box, reset, out));
  IMPLS.filter(i => D.sens[i].aviso).forEach(i => main.append(nota(D.sens[i].aviso, 'alerta')));
  const calc = () => {
    const filas = IMPLS.map(i => {
      const s = D.sens[i], vp = s.ventas_producto, base = D.impl[i].resumen.aporte;
      const f = { pollo: v.pollo, cerdo: v.cerdo, chp: v.chac, chl: v.chac, chc: v.chac, queso: v.queso, tilapia: v.tilapia, canap: v.canap, huevo: v.huevo };
      // facturación local, venta en otros destinos y consumo propio valuado de cada producto
      const prods = new Set([...Object.keys(s.ventas_local), ...Object.keys(s.ventas_otros), ...Object.keys(s.ahorro_producto)]);
      let d = 0; for (const p of prods) if (f[p] !== undefined) d += (f[p] / 100 - 1) * ((s.ventas_local[p] || 0) + (s.ventas_otros[p] || 0) + (s.ahorro_producto[p] || 0));
      d -= (v.maiz / 100 - 1) * s.maiz_comp_t * 1000 * s.p_maiz;
      if (v.pago) d -= s.jor_orden * v.jornal; else d -= 0;
      const ap = base + d;
      // efectivo externo: solo existe precalculado para cambios uniformes de las carnes
      const unif = ['pollo', 'cerdo', 'chac', 'queso', 'tilapia', 'huevo'].every(k => v[k] === v.pollo) && v.canap === 100 && v.maiz === 100 && !v.pago;
      const g = { 85: 'p85', 90: 'p90', 95: 'p95', 100: 'p100', 105: 'p105' }[v.pollo];
      const ext = unif && g ? D.grid[i][g].ext : null, a60 = unif && g ? D.grid[i][g].anio60 : null;
      return [`${i} · ${D.impl[i].corto}`, usd(ap), pct(ap / D.meta.gasto), usdS(d), ext === null ? 'no calculado para esta combinación' : usd(ext), a60 === null ? 'no calculado' : (a60 || 'no llega')];
    });
    out.innerHTML = ''; out.append(tabla(['Propuesta', 'Aporte de régimen', 'Cobertura', 'Cambio', 'Efectivo externo (escenario calculado con el modelo)', 'Año del 60 %'], filas, { num: [1, 2, 3, 4] }));
    out.append(nota('El aporte se calcula en el navegador con relaciones exactas para un plan fijo. El efectivo externo y el año del 60 % solo se muestran cuando la combinación coincide con un escenario calculado con el modelo: precios de carnes, tilapia y huevo movidos juntos a −15, −10, −5, 0 o +5 %. Esos escenarios bajan solo el precio local; el aporte de la tabla baja además la venta a otros destinos y el consumo propio. Si el precio cambia mucho, convendría revisar el plan: este cálculo mantiene las escalas fijas.'));
  };
  calc();
  const i0 = state.impl, F0 = D.definitivo.robustez.filas[i0];
  main.append(seccion(`Escenarios precalculados de la propuesta ${i0}`, 'Escenarios calculados con el modelo, con el plan fijo y un cambio por vez. La tabla completa con combinaciones y escenarios laborales está en Riesgos y validaciones.',
    tabla(['Cambio', 'Efectivo externo', 'Dentro del presupuesto', 'VAN económico', 'Transferencia anual', 'Cobertura institucional'],
      D.definitivo.robustez.escenarios.filter(e => (e.tipo === 'simple' || e.tipo === 'central') && F0[e.id]).map(e => [e.n, usd(F0[e.id].ext), F0[e.id].dentro ? 'sí' : 'no', usd(F0[e.id].e20), usd(F0[e.id].treg), pct(F0[e.id].cobT)]), { num: [1, 3, 4, 5] })));
}
