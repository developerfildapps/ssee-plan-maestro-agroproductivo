import { h, fmt, usd, usdS, pct, state, seccion, nota, tabla, sum, mesCorto, mesTxt } from '../util.js';
import { grafico, cascada, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS, info } from './comun.js';

const GN = { pollos: 'Pollos', cerdos: 'Cerdos', chacinados: 'Chacinados', lecheria: 'Lechería y queso', guadua: 'Guadua', tilapia: 'Tilapia', cultivos: 'Cultivos y otros', comercial: 'Venta por pedidos', granjas: 'Granjas', agua: 'Agua' };
export function render(main, { D }) {
  const i = state.impl, d = D.impl[i], r = d.resumen, A = d.anual, anios = D.meta.anios;
  main.append(h('div', { class: 'eyebrow' }, 'Economía y rentabilidad'), h('h1', {}, `Los números de la implementación ${i}`));
  main.append(h('p', { class: 'lede' }, 'Facturación → costos → excedente operativo → inversiones y reposiciones → flujo monetario → ahorro alimentario → aporte económico. El flujo monetario ya descuenta lo que se reinvierte: es el dinero que puede ir al seminario.'));
  main.append(h('div', { class: 'kpis' }, ...[[usd(r.ventas), 'Facturación en régimen', 'ventas'], [usd(r.caja), 'Flujo monetario', 'caja'], [usd(r.aporte), 'Aporte económico', 'aporte'], [usd(r.econ), 'Resultado con todo el trabajo valuado'],
    [usd(r.van), 'Valor actual del aporte al 10 %'], [r.tir ? pct(r.tir, 1) : '—', 'Tasa interna de la caja'], [r.primer_transferible, 'Primer excedente transferible'], [usd(r.ext), 'Efectivo externo máximo', 'ext']]
    .map(([v, l, k]) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, v), h('div', { class: 'kpi-l' }, l, k ? info(D, k) : null)))));
  const c = d.cascada, el0 = h('div', { class: 'chart' });
  main.append(seccion('Cascada del régimen', `Valores anuales en régimen: ${D.meta.regimen}.`, el0));
  cascada(el0, [{ n: 'Facturación', v: c.ventas, tipo: 'total' }, { n: 'Costos', v: -c.costos }, { n: 'Mano de obra contratada', v: -c.mano_obra }, { n: 'Estructura y coordinación', v: -c.estructura }, { n: 'Inversión', v: -c.inversion }, { n: 'Reposiciones', v: -c.reposicion }, { n: 'Flujo monetario', v: c.caja, tipo: 'total' }, { n: 'Ahorro alimentario', v: c.evitado }, { n: 'Aporte', v: c.aporte, tipo: 'total' }], 'Cascada del régimen');
  main.append(nota('El ahorro alimentario no se puede gastar: es comida propia que la casa no compra. La contabilidad económica descuenta además el trabajo de la Orden a USD 25 por jornal.'));
  // anual
  const el1 = h('div', { class: 'chart alto' });
  main.append(seccion('Año por año', null, el1));
  grafico(el1, { aria: 'Ventas, costos, inversión y flujo por año', xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(), series: [
    { name: 'Facturación', type: 'bar', data: A.ventas, color: '#6b7a3a' }, { name: 'Costos y mano de obra', type: 'bar', data: A.costos.map((x, k) => -(x + A.mo_contratada[k] + A.estructura[k] + A.coord[k])), color: '#9b3b2f' },
    { name: 'Inversión y reposición', type: 'bar', data: A.inversion.map((x, k) => -(x + A.reposicion[k])), color: '#8b5e3c' }, { name: 'Flujo monetario', type: 'line', data: A.caja_unidad, color: '#1f3d2b', lineStyle: { width: 3 } },
    { name: 'Aporte', type: 'line', data: A.aporte, color: '#b8913a', lineStyle: { width: 2, type: 'dashed' } }] });
  // ventas por grupo
  const el2 = h('div', { class: 'chart' });
  main.append(seccion('Ventas por línea', null, el2));
  grafico(el2, { aria: 'Ventas por línea y año', xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(), series: Object.entries(d.ventas_grupo).map(([g, v]) => ({ name: GN[g] || g, type: 'bar', stack: 'v', data: v })) });
  // caja mensual
  const el3 = h('div', { class: 'chart' });
  main.append(seccion('Caja mensual acumulada', `El punto más bajo, ${usd(-r.ext)} en ${mesTxt(r.mes_ext)}, es el efectivo externo.`, el3));
  grafico(el3, { aria: 'Caja acumulada mensual', xAxis: { type: 'category', data: Array.from({ length: 240 }, (_, k) => mesCorto(k + 1)) }, yAxis: ejeUSD(), dataZoom: [{ type: 'inside', start: 0, end: 45 }, { type: 'slider', start: 0, end: 45, height: 18 }],
    series: [{ name: 'Caja acumulada', type: 'line', symbol: 'none', areaStyle: { opacity: .12 }, color: IMPLCOL[i], data: d.mensual.acumulado }, { name: 'Caja del mes', type: 'bar', data: d.mensual.total, color: '#b9b2a2' }] });
  // por actividad
  main.append(seccion('Resultado por actividad', 'Valores de régimen. La ganancia de cada actividad no descuenta estructura ni coordinación comunes.',
    tabla(['Actividad', 'Facturación', 'Consumo propio', 'Costos', 'Ganancia', 'Inversión', 'Jornales'], d.fichas.filter(f => f.escala > 1e-6).sort((a, b) => b.facturacion - a.facturacion).map(f => [f.n, usd(f.facturacion), usd(f.ahorro), usd(f.costo), usd(f.ganancia), usd(f.inversion), fmt(f.jornales)]), { num: [1, 2, 3, 4, 5, 6], ordenable: true })));
  // comparación de las cuatro
  main.append(seccion('Las cuatro implementaciones', null, tabla(['Indicador', ...IMPLS.map(x => `${x} · ${D.impl[x].corto}`)], [
    ['Facturación', ...IMPLS.map(x => usd(D.impl[x].resumen.ventas))], ['Flujo monetario', ...IMPLS.map(x => usd(D.impl[x].resumen.caja))], ['Ahorro alimentario', ...IMPLS.map(x => usd(D.impl[x].resumen.evitado))],
    ['Aporte', ...IMPLS.map(x => usd(D.impl[x].resumen.aporte))], ['Resultado económico', ...IMPLS.map(x => usd(D.impl[x].resumen.econ))], ['Valor actual del aporte', ...IMPLS.map(x => usd(D.impl[x].resumen.van))],
    ['Tasa interna', ...IMPLS.map(x => D.impl[x].resumen.tir ? pct(D.impl[x].resumen.tir) : '—')], ['Aporte acumulado a 10 años', ...IMPLS.map(x => usd(D.impl[x].resumen.ac10))], ['Efectivo externo', ...IMPLS.map(x => usd(D.impl[x].resumen.ext))]], { num: [1, 2, 3, 4] })));
  simulador(main, D);
}

function simulador(main, D) {
  const PRODS = [['pollo', 'Precio del pollo'], ['cerdo', 'Precio del cerdo'], ['chac', 'Precio de los chacinados'], ['queso', 'Precio del queso'], ['tilapia', 'Precio de la tilapia'], ['canap', 'Precio de la caña preservada'], ['huevo', 'Precio del huevo']];
  const v = { pollo: 100, cerdo: 100, chac: 100, queso: 100, tilapia: 100, canap: 100, huevo: 100, maiz: 100, jornal: 25, pago: false };
  const box = h('div', { class: 'grid g4' }), out = h('div'), ins = {};
  const add = (k, t, a, b, s, suf) => { const o = h('output', {}, fmt(v[k]) + suf), r = h('input', { type: 'range', min: a, max: b, step: s, value: v[k], 'aria-label': t }); ins[k] = [r, o, suf];
    r.addEventListener('input', () => { v[k] = +r.value; o.textContent = fmt(v[k]) + suf; calc(); }); box.append(h('label', { class: 'ctrl' }, h('span', {}, t, ' ', o), r)); };
  PRODS.forEach(([k, t]) => add(k, t, 70, 130, 1, ' %')); add('maiz', 'Precio del maíz comprado', 70, 150, 1, ' %'); add('jornal', 'Valor del jornal', 15, 40, 1, ' USD');
  const pago = h('input', { type: 'checkbox' }); pago.addEventListener('change', () => { v.pago = pago.checked; calc(); });
  box.append(h('label', { class: 'chip' }, pago, 'Pagar todo el trabajo de la Orden'));
  const reset = h('button', { class: 'btn sec', onclick: () => { Object.assign(v, { pollo: 100, cerdo: 100, chac: 100, queso: 100, tilapia: 100, canap: 100, huevo: 100, maiz: 100, jornal: 25, pago: false }); pago.checked = false; Object.entries(ins).forEach(([k, [r, o, suf]]) => { r.value = v[k]; o.textContent = fmt(v[k]) + suf; }); calc(); } }, 'Restaurar');
  main.append(seccion('Simulador económico con el proyecto fijo', 'Sensibilidad exacta del aporte de régimen con el plan de cada implementación sin cambios: la facturación de cada producto se multiplica por su precio y el maíz comprado por el suyo. Se verificó contra la corrida del modelo con precios −5 %: la diferencia es menor de USD 30.', box, reset, out));
  const calc = () => {
    const filas = IMPLS.map(i => {
      const s = D.sens[i], vp = s.ventas_producto, base = D.impl[i].resumen.aporte;
      const f = { pollo: v.pollo, cerdo: v.cerdo, chp: v.chac, chl: v.chac, chc: v.chac, queso: v.queso, tilapia: v.tilapia, canap: v.canap, huevo: v.huevo };
      let d = 0; for (const [p, val] of Object.entries(vp)) if (f[p] !== undefined) d += (f[p] / 100 - 1) * val;
      d -= (v.maiz / 100 - 1) * s.maiz_comp_t * 1000 * s.p_maiz;
      if (v.pago) d -= s.jor_orden * v.jornal; else d -= 0;
      const ap = base + d;
      // efectivo externo: solo existe precalculado para cambios uniformes de las carnes
      const unif = ['pollo', 'cerdo', 'chac', 'queso', 'tilapia', 'huevo'].every(k => v[k] === v.pollo) && v.canap === 100 && v.maiz === 100 && !v.pago;
      const g = { 85: 'p85', 90: 'p90', 95: 'p95', 100: 'p100', 105: 'p105' }[v.pollo];
      const ext = unif && g ? D.grid[i][g].ext : null, a60 = unif && g ? D.grid[i][g].anio60 : null;
      return [`${i} · ${D.impl[i].corto}`, usd(ap), pct(ap / D.meta.gasto), usdS(d), ext === null ? 'no calculado para esta combinación' : usd(ext), a60 === null ? '—' : (a60 || 'no llega')];
    });
    out.innerHTML = ''; out.append(tabla(['Implementación', 'Aporte de régimen', 'Cobertura', 'Cambio', 'Efectivo externo (corrida precalculada)', 'Año del 60 %'], filas, { num: [1, 2, 3, 4] }));
    out.append(nota('El aporte se calcula en el navegador con relaciones exactas para un plan fijo. El efectivo externo y el año del 60 % solo se muestran cuando la combinación coincide con una corrida del modelo: precios de carnes, queso, tilapia y huevo movidos juntos a −15, −10, −5, 0 o +5 %. Si el precio cambia mucho, el plan óptimo también cambiaría: esto no es una reoptimización.'));
  };
  calc();
  const est = D.estres;
  main.append(seccion('Escenarios precalculados sobre la recomendada', 'Corridas del modelo con el plan C fijo, un cambio por vez.', tabla(['Cambio', 'Aporte', 'Cobertura', 'Efectivo externo', 'Año del 60 %'], [['Sin cambios', usd(D.impl.C.resumen.aporte), pct(D.impl.C.resumen.cobertura), usd(D.impl.C.resumen.ext), D.impl.C.resumen.anio60], ...est.map(e => [e.cambio, usd(e.aporte), pct(e.aporte / D.meta.gasto), usd(e.ext), e.anio60 || 'no llega'])], { num: [1, 2, 3] })));
}
