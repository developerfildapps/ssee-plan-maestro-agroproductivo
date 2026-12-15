import { h, fmt, usd, pct, state, ruta, ANIOS, PROPS, COLP, cabecera, bloque, tabla, aviso, mas, p as P, lista, mesTxt, sum, regimen } from '../util.js';
import { figura, ejeUSD, ejePct, ejeAnios, bandaRegimen, COL } from '../charts.js';
import { enVista, figSerie, siguiente, FUENTE, nombreP } from './comun.js';

function cascada(titulo, sub, pasos, concl) {
  // pasos: [etiqueta, valor, 'total' | 'delta']
  let acum = 0; const base = [], pos = [], neg = [], tot = [];
  pasos.forEach(([, v, t]) => {
    if (t === 'total') { base.push(0); tot.push(v); pos.push('-'); neg.push('-'); acum = v; }
    else if (v >= 0) { base.push(acum); pos.push(v); neg.push('-'); tot.push('-'); acum += v; }
    else { acum += v; base.push(acum); neg.push(-v); pos.push('-'); tot.push('-'); }
  });
  const angosto = window.innerWidth < 760, et = pasos.map(x => x[0]);
  const lbl = (pos, signo) => ({ show: true, position: pos, formatter: p => p.value === '-' ? '' : signo + fmt(p.value / 1000) + ' mil', fontSize: 12 });
  const cat = { type: 'category', data: et, inverse: angosto, axisLabel: angosto ? { width: 120, overflow: 'break', fontSize: 12 } : { interval: 0, width: 92, overflow: 'break', fontSize: 11.5 } };
  return figura({ titulo, sub, concl, fuente: FUENTE, alto: angosto ? 460 : 380, datos: { cols: ['Concepto', 'USD por año'], filas: pasos.map(([e, v]) => [e, v]) } },
    { grid: { left: 8, right: angosto ? 46 : 18, top: 16, bottom: 8, containLabel: true }, legend: { show: false }, tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, formatter: ps => { const k = ps[0].dataIndex; return `${pasos[k][0]}<br><b>${usd(pasos[k][1])}</b>`; } },
      xAxis: angosto ? ejeUSD() : cat, yAxis: angosto ? cat : ejeUSD(),
      series: [{ type: 'bar', stack: 's', data: base, itemStyle: { color: 'transparent' }, silent: true },
        { type: 'bar', stack: 's', data: tot, itemStyle: { color: COL.bosque }, label: lbl(angosto ? 'right' : 'top', '') },
        { type: 'bar', stack: 's', data: pos, itemStyle: { color: COL.oliva }, label: lbl(angosto ? 'right' : 'top', '+') },
        { type: 'bar', stack: 's', data: neg, itemStyle: { color: COL.tierra }, label: lbl(angosto ? 'right' : 'bottom', '−') }] });
}

export function render(el, { D }) {
  const p = state.p, PR = D.props[p], I = PR.ind, a = PR.anual, r = k => regimen(a[k]);
  el.append(cabecera('Economía', 'Cómo se genera y adónde va el dinero',
    'Cómo la venta de la producción paga los costos y las inversiones, cuánto aporta la Orden y cuándo, cuánto recibe el seminario y qué significan VAN, TIR y cobertura.'));
  el.append(enVista(D));

  // cascada de régimen
  const retencion = r('transferencia') - r('flujo');
  el.append(bloque('cascada', 'De la facturación a la transferencia',
    P(`Promedio anual de 2042 a 2051, con la estrategia ${p}. De cada dólar facturado, la mayor parte se va en insumos, alimento y mano de obra. Lo que queda paga la reposición de equipos y se transfiere al seminario.`),
    cascada(`Facturación, costos y transferencia en régimen, estrategia ${p}`, '2042-2051 · USD por año, promedio · ' + nombreP(D, p), [
      ['Facturación', r('ventas'), 'total'], ['Costos directos', -r('costos'), 'delta'], ['Mano de obra contratada', -r('mano_obra'), 'delta'], ['Estructura y coordinación', -r('estructura'), 'delta'],
      ['Faena porcina contratada', -r('camal'), 'delta'], ['Excedente operativo', r('excedente'), 'total'], ['Reposición de equipos', -r('reposicion'), 'delta'],
      ['Inversión y capital de trabajo', -(r('inversion') + r('capital_trabajo')), 'delta'], ['Flujo monetario de la explotación', r('flujo'), 'total'],
      [retencion >= 0 ? 'Liberación de caja retenida' : 'Retención en caja', retencion, 'delta'], ['Transferencia al seminario', r('transferencia'), 'total']],
    `El excedente operativo es ${pct(r('excedente') / r('ventas'))} de la facturación. La transferencia de régimen es ${usd(r('transferencia'))} por año.`),
    mas('Qué es cada concepto', h('dl', {}, ...D.glosario.filter(g => ['ventas', 'costos', 'mano_obra', 'excedente', 'reposicion', 'capital_trabajo', 'flujo', 'transferencia', 'reserva', 'fondo_reposicion'].includes(g.k))
      .flatMap(g => [h('dt', { style: 'font-weight:600;margin-top:10px' }, g.n), h('dd', { style: 'margin:2px 0 0' }, g.d, h('br'), h('small', { class: 'mute' }, 'Cálculo: ' + g.f))])))));

  // cómo se financian las inversiones
  el.append(bloque('capital', 'Cómo se financian las inversiones',
    P(`Las inversiones se pagan con el excedente de la propia explotación. Los aportes de la Orden cubren los años en que el excedente no alcanza. La Orden aporta ${usd(I.ext)} en total y su último aporte es en ${mesTxt(I.mes_ultimo_aporte)}. Desde entonces las ventas pagan todas las inversiones y reposiciones.`),
    figura({ titulo: `Excedente, inversiones y aportes, estrategia ${p}`, sub: '2027-2051 · USD por año · ' + nombreP(D, p), fuente: FUENTE,
      concl: I.ultimo_aporte < 2037 ? `Los aportes se concentran entre 2027 y ${I.ultimo_aporte}. La etapa pecuaria de 2037 se paga con el excedente acumulado.` : `Los aportes cubren los primeros años y la etapa pecuaria, hasta ${I.ultimo_aporte}. Después, el excedente paga inversiones y reposición.`,
      datos: { cols: ['Año', 'Excedente operativo', 'Inversión + reposición + capital de trabajo', 'Aporte de la Orden', 'Transferencia'], filas: ANIOS.map((y, k) => [String(y), a.excedente[k], a.inversion[k] + a.reposicion[k] + a.capital_trabajo[k], a.aporte_externo[k], a.transferencia[k]]) } },
    { xAxis: ejeAnios(ANIOS), yAxis: ejeUSD(), series: [
      { name: 'Excedente operativo', type: 'bar', data: a.excedente, itemStyle: { color: COL.oliva }, barMaxWidth: 14 },
      { name: 'Inversión pagada, reposición y capital de trabajo', type: 'bar', data: ANIOS.map((y, k) => -(a.inversion[k] + a.reposicion[k] + a.capital_trabajo[k])), itemStyle: { color: COL.tierra }, barMaxWidth: 14 },
      { name: 'Aporte de la Orden', type: 'line', step: 'middle', data: a.aporte_externo, itemStyle: { color: COL.rojo }, symbol: 'none', lineStyle: { width: 2.5 } },
      { name: 'Transferencia al seminario', type: 'line', data: a.transferencia, itemStyle: { color: COL.bosque }, symbol: 'none', lineStyle: { width: 2.5 } }] }),
    h('div', { class: 'kpis' }, kp(usd(PR.tope), 'presupuesto autorizado'), kp(usd(I.ext), 'efectivo externo aportado'), kp(usd(I.sin_comprometer), 'sin comprometer'),
      kp(usd(I.inversion_total), 'inversión total 2027-2051', 'Incluye las obras pagadas con el excedente. Desde 2028, cada obra se paga en la estación seca anterior a su puesta en marcha'), kp(usd(I.reposicion_total), 'reposición total 2027-2051')),
    aviso('dato', 'Capital autorizado no es capital aportado. El efectivo externo es la suma de los aportes que la Orden hace mes a mes para mantener la reserva operativa. El capital sin comprometer no se usa en el caso central.')));

  // cobertura y horizonte
  el.append(bloque('cobertura', 'Cobertura del gasto a lo largo del tiempo',
    P('La cobertura compara lo que recibe el seminario, en dinero y en alimentos, con su gasto. Cambia mucho según el período que se mire.'),
    tabla([{ t: 'Período' }, ...PROPS.map(q => ({ t: q, n: 1 }))], [
      ['Acumulada 2027-2041', ...PROPS.map(q => pct(D.props[q].ind.cob41))], ['Acumulada 2027-2051', ...PROPS.map(q => pct(D.props[q].ind.cob51))], ['Régimen, promedio 2042-2051', ...PROPS.map(q => pct(D.props[q].ind.cobT))],
      ['Primera transferencia', ...PROPS.map(q => String(D.props[q].ind.prim))], ['Transferencias todos los años desde', ...PROPS.map(q => String(D.props[q].ind.prims))], ['Maduración', ...PROPS.map(q => String(D.props[q].ind.madur))]], { caption: 'Cobertura del gasto e hitos por estrategia' }),
    P(`Las cifras de ${pct(D.props.A.ind.cobT)} y ${pct(D.props.B.ind.cobT)} describen el régimen. En los primeros quince años la cobertura es mucho menor: ${pct(D.props.A.ind.cob41)} en A y ${pct(D.props.B.ind.cob41)} en B y C.`),
    figSerie(D, { campo: 'cobertura', titulo: 'Cobertura anual del gasto del seminario', unidad: '% del gasto del año', pctEje: true, concl: 'A sube antes porque transfiere desde 2032. B supera a A desde que sus granjas maduran.' }),
    mas('Primera transferencia, transferencias sostenidas y maduración', lista([
      'Primera transferencia: el primer año con una transferencia mayor que cero.', 'Transferencias sostenidas: el año desde el cual hay transferencia todos los años.',
      'Maduración: el año desde el cual cada transferencia llega al menos al 90 % de su promedio de régimen.']))));

  // autoconsumo
  el.append(bloque('autoconsumo', 'Alimentos para el seminario',
    P(`El seminario consume alimentos propios por ${usd(I.evit)} por año en régimen, valuados a precio de compra. Es un ahorro del presupuesto de alimentos y no un ingreso de dinero: no paga inversiones ni se suma a las transferencias.`),
    figSerie(D, { campo: 'autoconsumo', titulo: 'Valor de los alimentos propios que consume el seminario', concl: 'El autoconsumo crece con la comunidad y es casi igual en las tres estrategias.' })));

  // VAN y TIR
  el.append(bloque('van', 'VAN y TIR, explicados',
    P('Un dólar disponible hoy vale más que el mismo dólar dentro de veinte años. El valor actual neto, VAN, suma todos los flujos del horizonte después de descontarlos al 10 % anual. Si es positivo, el proyecto devuelve más de lo que consume, en valor de hoy.'),
    P('La tasa interna de retorno, TIR, es la tasa de descuento que haría el VAN igual a cero. Se compara con el 10 %: si la supera, el dinero rinde más que esa referencia.'),
    tabla([{ t: 'Indicador' }, { t: 'Qué mide' }, { t: `Estrategia ${p}`, n: 1 }], [
      ['VAN monetario', 'El dinero que genera la explotación frente al que consume.', usd(I.vancj)],
      ['VAN económico', 'El VAN monetario más los alimentos propios y menos el valor del trabajo de la Orden.', usd(I.e20)],
      ['Beneficio institucional neto descontado', 'Lo que recibe el seminario en dinero y alimentos menos lo que aporta la Orden.', usd(I.bind)],
      ['TIR monetaria institucional', 'El rendimiento del dinero que aporta la Orden, medido con las transferencias que recibe.', pct(I.tir_mon)],
      ['TIR institucional con autoconsumo', 'La misma tasa sumando los alimentos propios.', pct(I.tir_inst)],
      ['TIR de la explotación', 'El rendimiento del flujo monetario de la explotación, sin la política de reserva y transferencias.', pct(I.tir_explotacion)]], { caption: 'Indicadores de valor, 2027-2051, tasa de descuento de 10 %' }),
    aviso('', 'La TIR monetaria institucional y la TIR de la explotación miden cosas distintas. La primera mira el bolsillo de la Orden: lo que pone y lo que recibe. La segunda mira la explotación como negocio, antes de decidir cuánto se retiene en caja y cuánto se transfiere.')));

  // reserva y reposición
  el.append(bloque('reserva', 'Reserva y fondo de reposición',
    P(`Antes de transferir, la explotación guarda en caja un mes de egresos operativos y un fondo para reemplazar equipos. En régimen la reserva promedio es de ${usd(r('reserva'))} y el fondo de reposición de ${usd(r('fondo_reposicion'))}.`),
    figura({ titulo: `Reserva operativa y fondo de reposición, estrategia ${p}`, sub: '2027-2051 · USD al cierre de cada año · ' + nombreP(D, p), fuente: FUENTE,
      datos: { cols: ['Año', 'Reserva', 'Fondo de reposición'], filas: ANIOS.map((y, k) => [String(y), a.reserva[k], a.fondo_reposicion[k]]) } },
    { xAxis: ejeAnios(ANIOS), yAxis: ejeUSD(), series: [{ name: 'Reserva operativa', type: 'line', data: a.reserva, itemStyle: { color: COL.agua }, symbol: 'none', areaStyle: { opacity: .1 } },
      { name: 'Fondo de reposición', type: 'line', data: a.fondo_reposicion, itemStyle: { color: COL.oro }, symbol: 'none', areaStyle: { opacity: .1 } }] })));

  // empleo
  el.append(bloque('empleo', 'Empleo',
    P(`La estrategia ${p} crea ${fmt(I.emp, 1)} puestos contratados equivalentes de tiempo completo en régimen: ${fmt(I.emp_prod, 1)} en producción y transformación y ${fmt(I.emp_com, 1)} en la venta. Las siete personas de la Orden trabajan además, con ${fmt(D.meta.jornales_orden)} jornales por año.`),
    figSerie(D, { campo: 'empleo', titulo: 'Puestos contratados equivalentes de tiempo completo', unidad: 'puestos (250 jornales por año cada uno)', concl: 'El empleo crece con la etapa pecuaria. B y C emplean unas nueve personas más que A.' }),
    siguiente(['Datos anuales', 'Todas las series del modelo', 'verificar'], ['Riesgos', 'Cómo cambian estas cifras con escenarios adversos', 'riesgos'], ['Estrategias', 'Comparar A, B y C', 'estrategias'])));
}
const kp = (v, t, n) => h('div', { class: 'kpi' }, h('b', {}, v), h('span', {}, t), n ? h('small', {}, n) : null);
