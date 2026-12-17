import { h, s, fmt, usd, pct, state, ruta, ANIOS, PROPS, COLP, apertura, bloque, tabla, mas, prosa, margen, lista, cifra, cifras, mesTxt, regimen, miles } from '../util.js';
import { figura, columnas, serieTiempo, scaleLinear, T, ancho } from '../graf.js';
import { enVista, figSerie, siguiente, FUENTE, nombreP } from './comun.js';
import { caja, trabajo } from './ampliadas.js';
import { selectorCmp, siguiendo, barrasCfg, tablaCmp, indK, cfgP, empata } from '../comparar.js';
import { evolucion } from './comparador.js';

// cascada horizontal: los totales parten de cero; los pasos flotan desde el acumulado
function cascada(titulo, bajada, pasos) {
  return figura({ titulo, bajada, fuente: FUENTE, alto: pasos.length * 34 + 30, datos: { cols: ['Concepto', 'USD por año'], filas: pasos.map(([e, v]) => [e, v]) } },
  ({ svg, w, tip }) => {
    const angosto = w < 640, lab = angosto ? Math.min(150, w * .42) : 250, der = angosto ? 70 : 110;
    let acum = 0; const filas = pasos.map(([e, v, t]) => { let a, b; if (t === 'total') { a = 0; b = v; acum = v; } else { a = acum; b = acum + v; acum = b; } return { e, v, t, a, b }; });
    const max = Math.max(...filas.map(f => Math.max(f.a, f.b))), min = Math.min(0, ...filas.map(f => Math.min(f.a, f.b)));
    const x = scaleLinear().domain([min, max]).range([lab + 4, w - der]);
    svg.append(s('line', { x1: x(0), x2: x(0), y1: 4, y2: filas.length * 34 + 6, stroke: T.tinta }));
    filas.forEach((f, i) => { const y = 8 + i * 34, x0 = x(Math.min(f.a, f.b)), x1 = x(Math.max(f.a, f.b));
      const color = f.t === 'total' ? T.tinta : f.v >= 0 ? T.entra : T.sale;
      if (f.t === 'total' && i) svg.append(s('line', { x1: 0, x2: w, y1: y - 6, y2: y - 6, stroke: T.piedra2 }));
      const et = s('text', { x: 0, y: y + 15, 'font-size': angosto ? 13 : 15, 'font-weight': f.t === 'total' ? 600 : 400, fill: T.tinta }, f.e);
      svg.append(et);
      if (angosto && ancho(f.e, 13, f.t === 'total' ? 600 : 400) > lab - 6) { et.textContent = ''; const pal = f.e.split(' '); let l1 = ''; while (pal.length && ancho(l1 + ' ' + pal[0], 13) < lab - 6) l1 = (l1 + ' ' + pal.shift()).trim();
        et.append(s('tspan', { x: 0, dy: -6 }, l1), s('tspan', { x: 0, dy: 14 }, pal.join(' '))); }
      const r = s('rect', { x: x0, y, width: Math.max(1.5, x1 - x0), height: 22, fill: color });
      r.addEventListener('mousemove', () => tip.mostrar(`<b>${f.e}</b>${usd(f.v)} por año`, x1, y)); r.addEventListener('mouseleave', () => tip.ocultar()); svg.append(r);
      if (i < filas.length - 1 && f.t !== 'total') svg.append(s('line', { x1: x(f.b), x2: x(f.b), y1: y + 22, y2: y + 34, stroke: T.tinta3, 'stroke-dasharray': '2 2' }));
      if (i < filas.length - 1 && f.t === 'total') svg.append(s('line', { x1: x(f.b), x2: x(f.b), y1: y + 22, y2: y + 34, stroke: T.tinta3, 'stroke-dasharray': '2 2' }));
      svg.append(s('text', { x: x1 + 8, y: y + 16, 'font-size': 13, 'font-weight': f.t === 'total' ? 600 : 400, fill: T.tinta }, (f.t === 'total' ? '' : f.v >= 0 ? '+' : '−') + miles(Math.abs(f.v)))); });
  });
}

export function render(el, { D }) {
  const p = state.p, PR = D.props[p], I = PR.ind, a = PR.anual, r = k => regimen(a[k]);
  el.append(apertura('Economía', 'Cómo se genera y adónde va el dinero',
    'Cómo la venta de la producción paga los costos y las inversiones, cuánto aporta la Orden y cuándo, cuánto recibe el seminario y qué significan VAN, TIR y cobertura.'));

  // ---------------- las configuraciones elegidas, lado a lado
  el.append(bloque('evolucion', 'Las configuraciones lado a lado',
    prosa('Flujo de caja, aportes de la Orden, transferencias, cobertura, facturación, excedente y empleo de las configuraciones elegidas, de 2027 a 2051. Cada familia va en su panel, con la misma escala. Más abajo, cada sección estudia en detalle una sola configuración: la que se elige arriba, en Explorar una configuración.'),
    selectorCmp({ pegado: true }),
    ...evolucion(D)));
  const REN = ['vancj', 'e20', 'bind', 'tir_mon', 'tir_inst', 'ext'].map(indK);
  el.append(bloque('rentabilidad', 'Rentabilidad de las configuraciones',
    siguiendo(sel => { const mx = k => { const f = indK(k), b = Math.max(...sel.map(x => f.v(D, x))); return sel.filter(x => empata(f.v(D, x), b, f.t)).map(x => x.length > 1 ? x[0] + ' ampliada' : x + ' original').join(' y '); };
      return [barrasCfg(D, sel, REN, { titulo: `Mayor VAN económico: ${mx('e20')}. Mayor TIR institucional en dinero: ${mx('tir_mon')}`, bajada: 'VAN y beneficio institucional de 2027 a 2051 con tasa de 10 %, en dólares; TIR en porcentaje por año; efectivo externo en dólares. Cada panel tiene su propia escala.' })]; })));
  el.append(enVista(D));

  // ---------------- cascada de régimen
  const retencion = r('transferencia') - r('flujo');
  el.append(bloque('cascada', 'De la facturación a la transferencia',
    prosa(`Promedio anual de 2042 a 2051, con la estrategia ${p}. De cada dólar facturado, la mayor parte se va en insumos, alimento y mano de obra. Lo que queda paga la reposición de equipos y se transfiere al seminario.`),
    margen(h('p', {}, h('b', {}, 'Colores. '), 'Gris oscuro: subtotales. Verde azulado: lo que suma. Ocre: lo que resta.')),
    cascada(`El excedente operativo es ${pct(r('excedente') / r('ventas'))} de la facturación; la transferencia de régimen es ${usd(r('transferencia'))} por año`,
      `Promedio anual de 2042 a 2051, en dólares por año. ${nombreP(D, p)}.`, [
      ['Facturación', r('ventas'), 'total'], ['Costos directos', -r('costos'), 'delta'], ['Mano de obra contratada', -r('mano_obra'), 'delta'], ['Estructura y coordinación', -r('estructura'), 'delta'],
      ['Faena porcina contratada', -r('camal'), 'delta'], ['Excedente operativo', r('excedente'), 'total'], ['Reposición de equipos', -r('reposicion'), 'delta'],
      ['Inversión y capital de trabajo', -(r('inversion') + r('capital_trabajo')), 'delta'], ['Flujo monetario de la explotación', r('flujo'), 'total'],
      [retencion >= 0 ? 'Liberación de caja retenida' : 'Retención en caja', retencion, 'delta'], ['Transferencia al seminario', r('transferencia'), 'total']]),
    mas('Qué es cada concepto', h('dl', { class: 'dl-filas compacta' }, ...D.glosario.filter(g => ['ventas', 'costos', 'mano_obra', 'excedente', 'reposicion', 'capital_trabajo', 'flujo', 'transferencia', 'reserva', 'fondo_reposicion'].includes(g.k))
      .flatMap(g => [h('dt', {}, g.n), h('dd', {}, g.d, h('small', { class: 'chico', style: 'display:block;margin-top:4px' }, 'Cálculo: ' + g.f))])))));

  // ---------------- cómo se financian las inversiones: la explotación y la Orden, con la misma escala
  const salen = ANIOS.map((y, k) => -(a.inversion[k] + a.reposicion[k] + a.capital_trabajo[k]));
  const lo = Math.min(...salen, ...a.aporte_externo.map(v => -v)), hi = Math.max(...a.excedente, ...a.transferencia);
  el.append(bloque('capital', 'Cómo se financian las inversiones',
    prosa(`Las inversiones se pagan con el excedente de la propia explotación. Los aportes de la Orden cubren los años en que el excedente no alcanza. La Orden aporta ${usd(I.ext)} en total y su último aporte es en ${mesTxt(I.mes_ultimo_aporte)}. Desde entonces las ventas pagan todas las inversiones y reposiciones.`),
    margen(h('p', {}, h('b', {}, 'Capital autorizado no es capital aportado. '), 'El efectivo externo es la suma de los aportes que la Orden hace mes a mes para mantener la reserva operativa. El capital sin comprometer no se usa en el caso central.')),
    h('div', { class: 'cols2 par-fig' },
      columnas({ titulo: 'La explotación', bajada: 'Excedente operativo (arriba) e inversión, reposición y capital de trabajo (abajo), en dólares por año.', ymin: lo, ymax: hi, decision: p !== 'C',
        series: [{ nombre: 'Excedente operativo', valores: a.excedente, color: T.entra }, { nombre: 'Inversión, reposición y capital de trabajo', valores: salen, color: T.sale }], fuente: FUENTE,
        leyenda: [{ t: 'Excedente operativo', color: T.entra }, { t: 'Inversión, reposición y capital de trabajo', color: T.sale }] }),
      columnas({ titulo: 'La Orden y el seminario', bajada: 'Transferencia al seminario (arriba) y aporte de la Orden (abajo), en dólares por año. Misma escala.', ymin: lo, ymax: hi, decision: p !== 'C',
        series: [{ nombre: 'Transferencia al seminario', valores: a.transferencia, color: T.entra }, { nombre: 'Aporte de la Orden', valores: a.aporte_externo.map(v => -v), color: T.sale }], fuente: FUENTE,
        leyenda: [{ t: 'Transferencia al seminario', color: T.entra }, { t: 'Aporte de la Orden', color: T.sale }],
        anotaciones: [{ anio: I.ultimo_aporte, valor: 0, texto: `último aporte, ${I.ultimo_aporte}`, dy: -40, dx: 8 }] })),
    h('p', { class: 'chico' }, p === 'C' ? `Los aportes cubren la puesta en marcha de las granjas, de 2027 a ${I.ultimo_aporte}. Desde ${I.ultimo_aporte + 1}, el excedente paga las obras siguientes, incluido el segundo sitio de cerdos de 2039 y sus corrales de 2040.` : I.ultimo_aporte < 2037 ? `Los aportes se concentran entre 2027 y ${I.ultimo_aporte}. La etapa pecuaria de 2037 se paga con el excedente acumulado.` : `Los aportes cubren los primeros años y la etapa pecuaria, hasta ${I.ultimo_aporte}. Después, el excedente paga inversiones y reposición.`),
    cifras(cifra(usd(PR.tope), 'presupuesto autorizado'), cifra(usd(I.ext), 'efectivo externo aportado'), cifra(usd(I.sin_comprometer), 'sin comprometer'),
      cifra(usd(I.inversion_total), 'inversión total 2027-2051', 'Incluye las obras pagadas con el excedente. Desde 2028, cada obra se paga en la estación seca anterior a su puesta en marcha.'), cifra(usd(I.reposicion_total), 'reposición total 2027-2051'))));

  el.append(caja(D));

  // ---------------- cobertura
  const pctEje = v => fmt(v * 100, 0) + ' %';
  el.append(bloque('cobertura', 'Cobertura del gasto a lo largo del tiempo',
    prosa('La cobertura compara lo que recibe el seminario, en dinero y en alimentos, con su gasto. Cambia mucho según el período que se mire.',
      `Las cifras de ${pct(D.props.A.ind.cobT)}, ${pct(D.props.B.ind.cobT)} y ${pct(D.props.C.ind.cobT)} describen el régimen de A, B y C. En los primeros quince años la cobertura es mucho menor: ${pct(D.props.A.ind.cob41)} en A, ${pct(D.props.B.ind.cob41)} en B y ${pct(D.props.C.ind.cob41)} en C.`),
    figSerie(D, { campo: 'cobertura', titulo: 'C cubre más hasta 2041 porque sus granjas empiezan en 2028. Desde 2042 B cubre más que A y que C', bajada: 'Cobertura anual del gasto del seminario, en porcentaje del gasto de cada año. Transferencias más alimentos propios.', fmtV: v => pct(v), fmtEje: pctEje }),
    siguiendo(sel => tablaCmp(D, sel, [
      { n: 'Acumulada 2027-2041', t: 'pct', v: (D, k) => cfgP(D, k).ind.cob41, dir: 'max' }, { n: 'Acumulada 2027-2051', t: 'pct', v: (D, k) => cfgP(D, k).ind.cob51, dir: 'max' }, { n: 'Régimen, promedio 2042-2051', t: 'pct', v: (D, k) => cfgP(D, k).ind.cobT, dir: 'max' },
      { n: 'Primera transferencia', t: 'anio', v: (D, k) => cfgP(D, k).ind.prim, dir: 'min' }, { n: 'Transferencias todos los años desde', t: 'anio', v: (D, k) => cfgP(D, k).ind.prims, dir: 'min' }, { n: 'Maduración', t: 'anio', v: (D, k) => cfgP(D, k).ind.madur, dir: 'min' }],
      { caption: 'Cobertura del gasto e hitos de las configuraciones elegidas', primera: 'Período o hito' })),
    mas('Primera transferencia, transferencias sostenidas y maduración', lista([
      'Primera transferencia: el primer año con una transferencia mayor que cero.', 'Transferencias sostenidas: el año desde el cual hay transferencia todos los años.',
      'Maduración: el año desde el cual cada transferencia llega al menos al 90 % de su promedio de régimen.']))));

  // ---------------- autoconsumo
  el.append(bloque('autoconsumo', 'Alimentos para el seminario',
    prosa(`El seminario consume alimentos propios por ${usd(I.evit)} por año en régimen, valuados a precio de compra. Es un ahorro del presupuesto de alimentos y no un ingreso de dinero: no paga inversiones ni se suma a las transferencias.`),
    figSerie(D, { campo: 'autoconsumo', titulo: 'En régimen el autoconsumo es casi igual en las tres. Con C se acerca a ese nivel en 2036, dos años antes', bajada: 'Valor de los alimentos propios que consume el seminario, a precio de compra, en dólares por año.' })));

  // ---------------- VAN y TIR
  const df = ANIOS.map((y, k) => 1 / 1.1 ** (k + 1));
  el.append(bloque('van', 'VAN y TIR, explicados',
    prosa('Un dólar disponible hoy vale más que el mismo dólar dentro de veinte años. El valor actual neto, VAN, suma todos los flujos del horizonte después de descontarlos al 10 % anual. Si es positivo, el proyecto devuelve más de lo que consume, en valor de hoy.',
      'La tasa interna de retorno, TIR, es la tasa de descuento que haría el VAN igual a cero. Se compara con el 10 %: si la supera, el dinero rinde más que esa referencia.'),
    margen(h('p', {}, h('b', {}, 'Dos TIR distintas. '), 'La TIR monetaria institucional mira el bolsillo de la Orden: lo que pone y lo que recibe. La TIR de la explotación mira la explotación como negocio, antes de decidir cuánto se retiene en caja y cuánto se transfiere.')),
    serieTiempo({ titulo: `Al 10 % anual, un dólar de 2051 vale ${usd(df[24], 2)} de hoy`, bajada: 'Valor de hoy de un dólar recibido en cada año, con la tasa de descuento del plan.', alto: w => w < 560 ? 220 : 240,
      series: [{ nombre: 'Valor de hoy de un dólar', etiqueta: `${usd(df[24], 2)} en 2051`, corto: usd(df[24], 2), valores: df, color: T.tinta, ancho: 2 }], fmtV: v => usd(v, 2), fmtEje: v => usd(v, 2), regimen: false, decision: false, ymin: 0, ymax: 1,
      marcas: [{ anio: 2036, texto: `${usd(df[9], 2)} en 2036`, dy: 30 }], fuente: 'Factor de descuento 1 / 1,1 elevado a los años desde 2026.' }),
    tabla([{ t: 'Indicador' }, { t: 'Qué mide' }, { t: `Estrategia ${p}`, n: 1 }], [
      ['VAN monetario', 'El dinero que genera la explotación frente al que consume.', usd(I.vancj)],
      ['VAN económico', 'El VAN monetario más los alimentos propios y menos el valor del trabajo de la Orden.', usd(I.e20)],
      ['Beneficio institucional neto descontado', 'Lo que recibe el seminario en dinero y alimentos menos lo que aporta la Orden.', usd(I.bind)],
      ['TIR monetaria institucional', 'El rendimiento del dinero que aporta la Orden, medido con las transferencias que recibe.', pct(I.tir_mon)],
      ['TIR institucional con autoconsumo', 'La misma tasa sumando los alimentos propios.', pct(I.tir_inst)],
      ['TIR de la explotación', 'El rendimiento del flujo monetario de la explotación, sin la política de reserva y transferencias.', pct(I.tir_explotacion)]], { caption: 'Indicadores de valor, 2027-2051, tasa de descuento de 10 %' })));

  // ---------------- reserva y reposición
  el.append(bloque('reserva', 'Reserva y fondo de reposición',
    prosa(`Antes de transferir, la explotación guarda en caja un mes de egresos operativos y un fondo para reemplazar equipos. En régimen la reserva promedio es de ${usd(r('reserva'))} y el fondo de reposición de ${usd(r('fondo_reposicion'))}.`),
    serieTiempo({ titulo: `La caja retiene en régimen ${usd(r('reserva') + r('fondo_reposicion'))} entre reserva y fondo de reposición`, bajada: `Saldo al cierre de cada año, en dólares. ${nombreP(D, p)}.`,
      series: [{ nombre: 'Reserva operativa', corto: 'reserva', valores: a.reserva, color: T.tinta, ancho: 2 }, { nombre: 'Fondo de reposición', corto: 'fondo', valores: a.fondo_reposicion, color: '#7A7F78', ancho: 2, guion: true }], decision: p !== 'C', fuente: FUENTE })));

  // ---------------- empleo
  el.append(bloque('empleo', 'Empleo',
    prosa(`La estrategia ${p} crea ${fmt(I.emp, 1)} puestos contratados equivalentes de tiempo completo en régimen: ${fmt(I.emp_prod, 1)} en producción y transformación y ${fmt(I.emp_com, 1)} en la venta. Las siete personas de la Orden trabajan además, con ${fmt(D.meta.jornales_orden)} jornales por año.`),
    figSerie(D, { campo: 'empleo', titulo: `El empleo crece con las granjas. B suma unos ${fmt(D.props.B.ind.emp - D.props.A.ind.emp, 0)} puestos equivalentes más que A. C tiene casi los mismos que A y empieza antes`, bajada: 'Puestos contratados equivalentes de tiempo completo, de 250 jornales por año cada uno.', fmtV: v => fmt(v, 1) + ' puestos', fmtEje: v => fmt(v) }),
    ));
  el.append(trabajo(D));
  el.append(h('div', {}, siguiente(['Datos anuales', 'Todas las series del modelo', 'verificar'], ['Riesgos', 'Cómo cambian estas cifras con escenarios adversos', 'riesgos'], ['Estrategias', 'Comparar A, B y C', 'estrategias'])));
}
