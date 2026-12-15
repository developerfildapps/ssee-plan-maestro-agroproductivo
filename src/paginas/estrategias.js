import { h, fmt, usd, usdS, pct, pp, state, ruta, ANIOS, PROPS, COLP, cabecera, bloque, tabla, aviso, mas, p as P, lista, lp } from '../util.js';
import { figura, ejeUSD, ejeAnios } from '../charts.js';
import { FILAS_CONTROL, valor, glosK, figSerie, siguiente, nombreP, FUENTE } from './comun.js';

export function render(el, { D }) {
  const pr = D.props, BA = D.comparacion.BA;
  el.append(cabecera('Estrategias', 'Tres estrategias, una misma tierra',
    'A busca eficiencia económica. B busca más cobertura del gasto y más empleo. C repite la explotación de B con más respaldo financiero. La elección depende de cuánto capital autorice la Orden y de qué priorice.'));

  el.append(bloque('tres', 'Las tres estrategias',
    h('div', { class: 'tres' }, PROPS.map(p => h('article', { class: 'prop-card', style: `border-top-color:${COLP[p]}` },
      h('div', { class: 'eyebrow', style: `color:${COLP[p]}` }, `Estrategia ${p}`), h('h3', {}, pr[p].nombre),
      P(texto[p].que), h('p', { class: 'peq' }, h('b', {}, 'Conviene si '), texto[p].si),
      h('button', { class: 'btn' + (state.p === p ? '' : ' sec'), onclick: () => { location.hash = `#/economia?p=${p}`; } }, `Ver la economía de ${p}`))))));

  // tabla de control
  el.append(bloque('cifras', 'Las cifras de cada estrategia',
    P('Caso central del modelo. Régimen es el promedio de 2042 a 2051. Los nombres de los indicadores llevan a su definición.'),
    tabla([{ t: 'Indicador' }, ...PROPS.map(p => ({ t: `${p} · ${pr[p].nombre}`, n: 1 }))],
      FILAS_CONTROL.map(([k, n, t]) => [glosK[k] ? h('a', { href: ruta('verificar', { v: 'g-' + glosK[k] }) }, n) : n, ...PROPS.map(p => valor(k === 'tope' ? pr[p].tope : pr[p].ind[k], t))]),
      { caption: 'Indicadores de las tres estrategias, caso central' }),
    h('p', { class: 'peq mute' }, 'El empleo cuenta puestos contratados equivalentes de 250 jornales por año, además de las siete personas de la Orden. La TIR monetaria institucional mide lo que la Orden recibe en dinero frente a lo que aporta; la TIR institucional con autoconsumo suma los alimentos que el seminario deja de comprar.')));

  // capital y presupuesto
  const acumExt = p => { let s = 0; return pr[p].anual.aporte_externo.map(v => (s += v)); };
  el.append(bloque('capital', 'Capital autorizado y capital aportado',
    P('El presupuesto autorizado es un techo. El efectivo externo es lo que la Orden aporta de verdad, a medida que la explotación lo necesita. La diferencia queda sin comprometer.'),
    figura({ titulo: 'Aporte acumulado de la Orden frente al presupuesto autorizado', sub: '2027-2051 · USD acumulados · A, B y C', fuente: FUENTE,
      concl: `A aporta ${usd(pr.A.ind.ext)} hasta ${pr.A.ind.ultimo_aporte}. B y C aportan ${usd(pr.B.ind.ext)} hasta ${pr.B.ind.ultimo_aporte}. Después la explotación se financia sola.`,
      datos: { cols: ['Año', 'A', 'B', 'C'], filas: ANIOS.map((a, k) => [String(a), ...PROPS.map(p => acumExt(p)[k])]) } },
    { xAxis: ejeAnios(ANIOS), yAxis: ejeUSD({ max: 320000 }), series: [
      ...['A', 'B'].map(p => ({ name: `Aporte acumulado ${p === 'B' ? 'B y C' : 'A'}`, type: 'line', step: 'end', symbol: 'none', data: acumExt(p), itemStyle: { color: COLP[p] }, lineStyle: { width: 3 } })),
      ...PROPS.map(p => ({ name: `Presupuesto ${p}`, type: 'line', symbol: 'none', data: ANIOS.map(() => pr[p].tope), itemStyle: { color: COLP[p] }, lineStyle: { type: 'dashed', width: 1.5 } }))] }),
    tabla([{ t: '' }, ...PROPS.map(p => ({ t: p, n: 1 }))], [
      ['Presupuesto autorizado', ...PROPS.map(p => usd(pr[p].tope))], ['Efectivo externo necesario', ...PROPS.map(p => usd(pr[p].ind.ext))],
      ['Capital sin comprometer', ...PROPS.map(p => usd(pr[p].ind.sin_comprometer))], ['Último aporte', ...PROPS.map(p => String(pr[p].ind.ultimo_aporte))]], { caption: 'Capital autorizado, aportado y sin comprometer' })));

  // A -> B
  el.append(bloque('comparar', 'Qué obtiene la Orden con más capital',
    P(`Pasar de A a B pide ${usd(BA.capital)} más de aporte. A cambio, la transferencia de régimen sube ${usd(BA.transferencia)} por año y el empleo sube ${fmt(BA.empleo, 1)} puestos.`),
    tabla([{ t: 'De A a B' }, { t: 'Diferencia', n: 1 }], [
      ['Efectivo externo', usdS(BA.capital)], ['Transferencia anual en régimen', usdS(BA.transferencia)], ['Empleo contratado', '+' + fmt(BA.empleo, 1) + ' puestos'],
      ['Cobertura de régimen', pp(BA.cobertura)], ['Cobertura acumulada 2027-2041', pp(BA.cob41)], ['Primera transferencia', `${pr.A.ind.prim} → ${pr.B.ind.prim}`],
      ['VAN económico', usdS(BA.e20)], ['Beneficio institucional neto descontado', usdS(BA.bind)], ['Rentabilidad incremental institucional, en dinero', pct(BA.tir_mon) + ' por año'], ['Rentabilidad incremental institucional, con autoconsumo', pct(BA.tir_inst) + ' por año']], { caption: 'Diferencias de B respecto de A' }),
    aviso('', `El capital adicional de B rinde entre ${pct(BA.tir_mon)} y ${pct(BA.tir_inst)} por año, muy por debajo de la tasa de descuento de 10 %. Por eso el beneficio institucional descontado de B es ${usd(-BA.bind)} menor que el de A. B tiene sentido si la Orden prioriza cobertura del gasto en régimen y empleo por encima del rendimiento del capital.`),
    P(`Hasta 2041 la ventaja es de A: cubre ${pct(pr.A.ind.cob41)} del gasto acumulado frente a ${pct(pr.B.ind.cob41)} de B. B demora su primera transferencia hasta ${pr.B.ind.prim} para financiar granjas más grandes.`),
    figSerie(D, { campo: 'transferencia', titulo: 'Transferencia anual a la Orden', concl: `A transfiere desde ${pr.A.ind.prim}. B transfiere desde ${pr.B.ind.prim} y en régimen supera a A.` }),
    mas('Qué actividades cambian entre A y B', tabla([{ t: 'Actividad' }, { t: 'A en régimen', n: 1 }, { t: 'B y C en régimen', n: 1 }],
      Object.entries(D.comparacion.actividades).filter(([, v]) => v.cambia).map(([k, v]) => [D.actividades_def[k].n + ' (' + D.actividades_def[k].u + ')', fmt(v.A, 2), fmt(v.B, 2)]), { caption: 'Escala de las actividades que difieren' }))));

  // C
  const R = D.escenarios.resumen;
  el.append(bloque('respaldo', 'C: el mismo plan que B con respaldo',
    P(`C opera exactamente la misma explotación que B. Su presupuesto de USD 300.000 deja ${usd(pr.C.ind.sin_comprometer)} sin comprometer en el caso central. El plan no supone que ese dinero se use.`),
    lista([`El respaldo da margen ante escenarios adversos: C queda dentro del presupuesto en ${R.C.cumplen.presupuesto} de 23 escenarios y B en ${R.B.cumplen.presupuesto}.`,
      `El respaldo no vuelve rentable una actividad que no lo es: el VAN económico de C es positivo en ${R.C.cumplen.van_economico} de 23 escenarios, igual que B.`,
      'El respaldo no agranda la explotación ni aumenta las transferencias.']),
    aviso('dato', 'Capital autorizado no es capital aportado. La Orden aporta solo lo que la explotación necesita, hasta el techo que autoriza.')));

  // alternativas
  const AL = D.alternativas;
  el.append(bloque('alternativas', 'Alternativas complementarias',
    P('Variantes de las tres estrategias evaluadas con el mismo modelo. No reemplazan a A, B ni C: muestran qué se gana y qué se arriesga con otras combinaciones.'),
    ...AL.map((a, k) => h('article', { class: 'tarjeta' + (k === 0 ? ' acento' : ''), id: 'alt-' + a.id, style: 'margin:16px 0' + (k === 0 ? ';border-top-color:var(--oro);background:#fffdf6' : '') },
      k === 0 ? h('div', { class: 'eyebrow', style: 'color:#6b4f12' }, 'Alternativa destacada') : null,
      h('h3', {}, a.nombre), P(a.que),
      h('div', { class: 'kpis', style: 'grid-template-columns:repeat(auto-fit,minmax(140px,1fr))' },
        mini(usd(a.ind.ext), 'efectivo externo'), mini(usd(a.ind.treg), 'transferencia de régimen'), mini(pct(a.ind.cobT), 'cobertura de régimen'),
        mini(pct(a.ind.cob41), 'cobertura 2027-2041'), mini(usd(a.ind.e20), 'VAN económico'), mini(fmt(a.ind.emp, 1), 'puestos'), mini(String(a.ind.prim), 'primera transferencia')),
      h('div', { class: 'grid2' }, h('div', {}, h('h4', {}, 'A favor'), lista(a.ventajas)), h('div', {}, h('h4', {}, 'Cuidados'), lista(a.cuidados))),
      h('p', { class: 'peq mute' }, `Presupuesto con que se puede ejecutar: ${a.cabe_en}.`))),
    mas('Por qué conviene considerar el piloto temprano de autoconsumo',
      P('El piloto cría pollos y cerdos para la casa entre 2028 y 2036, con faena básica. Produce alimentos desde el segundo año y forma al personal antes de la etapa comercial. Permite medir mortalidad, conversión alimenticia y costos reales con animales del predio antes de decidir la ampliación de 2036.'),
      P('Necesita más capital que A. Cabe en el presupuesto de B o de C. Por eso queda como alternativa financiable y no como parte central de A.')),
    siguiente(['Economía', 'De la facturación a la transferencia', 'economia'], ['Riesgos', 'Cómo responde cada estrategia a 23 escenarios', 'riesgos'], ['Implementación', 'Qué validar antes de invertir', 'implementacion'])));
}
const mini = (v, t) => h('div', { class: 'kpi', style: 'padding:10px 12px' }, h('b', { style: 'font-size:20px' }, v), h('span', { style: 'font-size:13px' }, t));
const texto = {
  A: { que: 'Pide el menor aporte y es la más eficiente: tiene el mayor VAN económico, el mayor beneficio institucional descontado y transfiere desde 2032.', si: 'la Orden quiere arriesgar poco capital y recibir dinero pronto.' },
  B: { que: 'Granjas de pollos y cerdos más grandes y un segundo local de venta. Cubre más gasto en régimen y emplea más personas.', si: 'la Orden prioriza la cobertura del gasto en régimen y el empleo, y puede aportar casi el doble de capital.' },
  C: { que: 'La misma explotación que B con un presupuesto autorizado de USD 300.000. El margen es respaldo ante escenarios adversos.', si: 'la Orden elige B y quiere un margen financiero amplio para imprevistos.' } };
