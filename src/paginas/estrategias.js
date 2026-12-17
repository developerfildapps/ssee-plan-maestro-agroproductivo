import { h, s, fmt, usd, usdS, pct, pp, state, ruta, ANIOS, PROPS, COLP, NOMBRE_CORTO, apertura, bloque, tabla, mas, prosa, margen, lista, ep, acumular } from '../util.js';
import { figura, serieTiempo, filasPuntos, scaleLinear, T, ancho as anchoTxt } from '../graf.js';
import { FILAS_CONTROL, valor, glosK, figSerie, siguiente, FUENTE, enVista } from './comun.js';
import { resumenAmpliadas } from './ampliadas.js';
import { selectorCmp, siguiendo, barrasCfg, panelesTiempo, tablaCmp, indK, cfgP, cfgE, cfgR, famDe, leyendaVar, nombreSel } from '../comparar.js';
import { CONFIGS, COLA, esAmp, nomCfg, epc } from '../util.js';

export function render(el, { D }) {
  const pr = D.props, BA = D.comparacion.BA, CA = D.comparacion.CA, R = D.escenarios.resumen;
  el.append(apertura('Estrategias', 'Tres estrategias sobre el mismo predio',
    'A busca eficiencia económica. B busca más cobertura del gasto y más empleo. C empieza antes con granjas de reproducción propia y cría ganado vacuno para la casa. La elección depende del capital que autorice la Orden y de lo que priorice.'));

  // cuándo conviene cada una
  el.append(bloque('tres', 'Cuándo conviene cada una',
    h('dl', { class: 'dl-filas' }, PROPS.flatMap(p => [h('dt', {}, h('span', { style: 'display:flex;gap:10px;align-items:flex-start' }, ep(p), pr[p].nombre)),
      h('dd', {}, h('p', {}, texto[p].que), h('p', { class: 'chico' }, `Conviene si ${texto[p].si}`))]))));

  el.append(resumenAmpliadas(D));
  if (D.variante === 'a') el.append(enVista(D, 'Desde aquí la página compara las tres ampliadas.'));

  // capital, lo que devuelve y los hitos: las configuraciones elegidas en el comparador
  const figCap = sel => figura({ titulo: `Aportes en el caso central: ${sel.map(k => `${nomCfg(k)} ${usd(cfgP(D, k).ind.ext)}`).join('; ')}`,
    bajada: 'Presupuesto autorizado (contorno) y efectivo que la Orden aporta en el caso central (relleno), en dólares. Original: relleno lleno; ampliada: relleno claro con borde punteado.', fuente: FUENTE,
    datos: { cols: ['Configuración', 'Presupuesto', 'Aporte', 'Sin comprometer'], filas: sel.map(k => [nomCfg(k), cfgP(D, k).tope, cfgP(D, k).ind.ext, cfgP(D, k).ind.sin_comprometer]) }, alto: sel.length * 44 + 40 },
  ({ svg, w, tip }) => {
    const lab = w < 560 ? 0 : 150, x = scaleLinear().domain([0, 200000]).range([lab, w - 8]), H = sel.length * 44 + 8;
    [0, 50000, 100000, 150000, 200000].forEach(v => { svg.append(s('line', { x1: x(v), x2: x(v), y1: 6, y2: H - 4, stroke: v ? T.piedra2 : T.tinta })); svg.append(s('text', { class: 'g-et', x: x(v), y: H + 16, 'text-anchor': v === 200000 ? 'end' : v ? 'middle' : 'start' }, v ? `${fmt(v / 1000)} mil` : '0')); });
    sel.forEach((k, i) => { const P = cfgP(D, k), y = 14 + i * 44 + (w < 560 ? 8 : 0), c = COLP[k[0]], amp = esAmp(k);
      svg.append(s('text', { x: 0, y: w < 560 ? y - 6 : y + 14, 'font-size': 14, 'font-weight': amp ? 500 : 600, fill: T.tinta }, nomCfg(k)));
      svg.append(s('rect', { x: x(0), y, width: x(P.tope) - x(0), height: 20, fill: 'none', stroke: c, 'stroke-width': 1.5 }));
      svg.append(s('rect', { x: x(0), y, width: x(P.ind.ext) - x(0), height: 20, fill: amp ? COLA[k[0]] : c, stroke: amp ? c : 'none', 'stroke-dasharray': amp ? '4 2' : null }));
      const t1 = `aporta ${usd(P.ind.ext)}`, cabe = anchoTxt(t1, 13, 500) + 16 < x(P.ind.ext) - x(0);
      svg.append(s('text', { x: cabe ? x(P.ind.ext) - 8 : x(P.ind.ext) + 8, y: y + 14, 'text-anchor': cabe ? 'end' : 'start', 'font-size': 13, 'font-weight': 500, fill: cabe && !amp ? '#fff' : T.tinta }, t1));
      const hit = s('rect', { class: 'g-hit', x: 0, y: y - 4, width: w, height: 28 });
      hit.addEventListener('mousemove', ev => tip.mostrar(`<b>${nomCfg(k)}</b><div class="f"><span>Presupuesto</span><span>${usd(P.tope)}</span></div><div class="f"><span>Aporte</span><span>${usd(P.ind.ext)}</span></div><div class="f"><span>Sin comprometer</span><span>${usd(P.ind.sin_comprometer)}</span></div>`, ev.clientX - svg.getBoundingClientRect().left, y));
      hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
  });
  el.append(bloque('capital', 'Capital autorizado y capital aportado',
    prosa('El presupuesto autorizado es un techo. El efectivo externo es lo que la Orden aporta de verdad, a medida que la explotación lo necesita. La diferencia queda sin comprometer. Los gráficos de esta sección muestran las configuraciones elegidas en el comparador.'),
    margen(h('p', {}, h('b', {}, 'Capital autorizado no es capital aportado. '), 'La Orden aporta mes a mes lo que hace falta para mantener la reserva operativa. Lo que no se usa no sale de la Orden.')),
    selectorCmp({ pegado: true }),
    siguiendo(sel => [figCap(sel),
      panelesTiempo(D, sel, { titulo: `El último aporte de la Orden llega entre ${Math.min(...sel.map(k => cfgP(D, k).ind.ultimo_aporte))} y ${Math.max(...sel.map(k => cfgP(D, k).ind.ultimo_aporte))}`,
        bajada: 'Aporte acumulado de la Orden y presupuesto autorizado de cada estrategia, en dólares. Cada panel es una estrategia, con la misma escala.', valores: k => acumular(cfgP(D, k).anual.aporte_externo), paso: true, refs: p => D.base.props[p].tope, fuente: FUENTE })])));

  // lo que devuelve
  const DEV = ['treg', 'evit', 'cobT', 'cob41', 'emp', 'e20', 'bind', 'tir_inst'].map(indK);
  el.append(bloque('devuelve', 'Lo que devuelve cada configuración',
    prosa('Cada panel tiene su propia escala y su unidad.'),
    siguiendo(sel => [barrasCfg(D, sel, DEV, { titulo: 'A rinde más por dólar. B cubre más gasto en régimen y C cubre más hasta 2041', bajada: 'Valores del caso central. Régimen: promedio de 2042 a 2051. Cobertura y TIR en porcentaje.', fuente: FUENTE }),
      hitos(D, sel)])));

  // más capital
  const tramos = [
    ['Efectivo externo', usdS(BA.capital)], ['Transferencia anual en régimen', usdS(BA.transferencia)], ['Empleo contratado', '+' + fmt(BA.empleo, 1) + ' puestos'],
    ['Cobertura de régimen', pp(BA.cobertura)], ['Cobertura acumulada 2027-2041', pp(BA.cob41)], ['Primera transferencia', `de ${pr.A.ind.prim} a ${pr.B.ind.prim}`],
    ['VAN económico', usdS(BA.e20)], ['Beneficio institucional neto descontado', usdS(BA.bind)],
    ['Rentabilidad incremental institucional, en dinero', pct(BA.tir_mon) + ' por año'], ['Rentabilidad incremental institucional, con autoconsumo', pct(BA.tir_inst) + ' por año']];
  el.append(bloque('comparar', 'Qué obtiene la Orden con más capital',
    prosa(`Pasar de A a B pide ${usd(BA.capital)} más de aporte. A cambio, la transferencia de régimen sube ${usd(BA.transferencia)} por año y el empleo sube ${fmt(BA.empleo, 1)} puestos.`,
      `Pasar de A a C pide ${usd(CA.capital)} más de aporte. C adelanta la primera transferencia a ${pr.C.ind.prim} y produce carne para la casa. En régimen transfiere ${usd(-CA.transferencia)} menos por año que A.`),
    h('div', { class: 'cols2' },
      h('div', {}, h('h3', { style: 'margin-bottom:12px' }, 'De A a B'), tabla([{ t: 'Cambio' }, { t: 'Diferencia', n: 1 }], tramos, { caption: 'Diferencias de B respecto de A' })),
      h('div', {}, h('h3', { style: 'margin-bottom:12px' }, 'De A a C'), tabla([{ t: 'Cambio' }, { t: 'Diferencia', n: 1 }], [
        ['Efectivo externo', usdS(CA.capital)], ['Transferencia anual en régimen', usdS(CA.transferencia)], ['Empleo contratado', (CA.empleo >= 0 ? '+' : '') + fmt(CA.empleo, 1) + ' puestos'],
        ['Cobertura de régimen', pp(CA.cobertura)], ['Cobertura acumulada 2027-2041', pp(CA.cob41)], ['Primera transferencia', `de ${pr.A.ind.prim} a ${pr.C.ind.prim}`],
        ['VAN económico', usdS(CA.e20)], ['Beneficio institucional neto descontado', usdS(CA.bind)], ['Carne vacuna propia, 2037 a 2051', pct(pr.C.rodeo.auto_37_51)]], { caption: 'Diferencias de C respecto de A' }))),
    bala(BA),
    prosa(`Hasta 2041 la ventaja es de A: cubre ${pct(pr.A.ind.cob41)} del gasto acumulado frente a ${pct(pr.B.ind.cob41)} de B. B demora su primera transferencia hasta ${pr.B.ind.prim} para financiar granjas más grandes.`),
    h('div', { class: 'nota' }, h('p', {}, `El capital adicional de C no se recupera en valor: su beneficio institucional descontado es ${usd(-CA.bind)} menor que el de A. C tiene sentido si la Orden prioriza producir sus propios animales y la carne de la casa.`)),
    h('div', { class: 'nota' }, h('p', {}, `El capital adicional de B rinde ${pct(BA.tir_mon) === pct(BA.tir_inst) ? pct(BA.tir_mon) + ' por año, en dinero y con autoconsumo' : 'entre ' + pct(BA.tir_mon) + ' y ' + pct(BA.tir_inst) + ' por año'}, muy por debajo de la tasa de descuento de 10 %. Por eso el beneficio institucional descontado de B es ${usd(-BA.bind)} menor que el de A. B tiene sentido si la Orden prioriza la cobertura del gasto en régimen y el empleo por encima del rendimiento del capital.`)),
    figSerie(D, { campo: 'transferencia', titulo: `C transfiere desde ${pr.C.ind.prim} y A desde ${pr.A.ind.prim}. B empieza en ${pr.B.ind.prim} y en régimen transfiere más que las dos`, bajada: 'Transferencia anual de la explotación al seminario, en dólares por año.' }),
    mas('Qué actividades cambian entre las estrategias', tabla([{ t: 'Actividad' }, { t: 'A en régimen', n: 1 }, { t: 'B en régimen', n: 1 }, { t: 'C en régimen', n: 1 }],
      Object.entries(D.comparacion.actividades).filter(([, v]) => v.cambia || v.cambia_C).map(([k, v]) => [D.actividades_def[k].n + ' (' + D.actividades_def[k].u + ')', fmt(v.A, 2), fmt(v.B, 2), fmt(v.C, 2)]), { caption: 'Escala de las actividades que difieren' }))));

  // riesgos asumidos
  el.append(bloque('respaldo', 'Qué riesgo asume cada una',
    prosa(`Cada cuadro es uno de los ${D.escenarios.lista.length} escenarios adversos. Relleno: la estrategia cumple todos los criterios en ese escenario. Es un conteo de escenarios, no una probabilidad.`),
    siguiendo(sel => unidades(D, sel)),
    h('p', {}, h('a', { href: ruta('riesgos') }, 'Ver cada escenario y qué decide la regla de crecimiento'))));

  // tabla de control
  el.append(bloque('cifras', 'Las cifras de cada estrategia',
    prosa('Caso central del modelo. Régimen es el promedio de 2042 a 2051. El nombre de cada indicador lleva a su definición.'),
    siguiendo(sel => tablaCmp(D, sel, FILAS_CONTROL.map(([k, n, t]) => ({ n, gl: glosK[k], t, v: (D, c) => k === 'tope' ? cfgP(D, c).tope : cfgP(D, c).ind[k] })),
      { caption: `Indicadores de ${nombreSel(sel).toLowerCase()}, caso central` })),
    h('p', { class: 'chico' }, 'El empleo cuenta puestos contratados equivalentes de 250 jornales por año, además de las siete personas de la Orden. La TIR monetaria institucional mide lo que la Orden recibe en dinero frente a lo que aporta; la TIR institucional con autoconsumo suma los alimentos que el seminario deja de comprar.')));

  // alternativas
  const AL = D.alternativas;
  if (D.variante === 'a') { el.append(bloque('alternativas', 'Alternativas complementarias',
    prosa('Las alternativas complementarias se evaluaron sobre las configuraciones originales. Elegí la variante original en la barra superior para verlas.'),
    siguiente(['Economía', 'De la facturación a la transferencia', 'economia'], ['Riesgos', 'Cómo responde cada estrategia a 23 escenarios', 'riesgos'], ['Implementación', 'Qué validar antes de invertir', 'implementacion']))); return; }
  el.append(bloque('alternativas', 'Alternativas complementarias',
    prosa('Variantes de las tres estrategias evaluadas con el mismo modelo. No reemplazan a A, B ni C: muestran qué se gana y qué se arriesga con otras combinaciones.'),
    tabla([{ t: 'Alternativa' }, { t: 'Efectivo externo', n: 1 }, { t: 'Cabe en', n: 1 }, { t: 'Transferencia de régimen', n: 1 }, { t: 'Cobertura de régimen', n: 1 }, { t: 'VAN económico', n: 1 }, { t: 'Puestos', n: 1 }, { t: 'Primera transferencia', n: 1 }],
      AL.map(a => [h('a', { href: '#alt-' + a.id, onclick: e => { e.preventDefault(); const d = document.getElementById('alt-' + a.id); d.open = true; d.scrollIntoView(); } }, a.nombre), usd(a.ind.ext), a.cabe_en, usd(a.ind.treg), pct(a.ind.cobT), usd(a.ind.e20), fmt(a.ind.emp, 1), String(a.ind.prim)]), { caption: 'Alternativas evaluadas, caso central' }),
    ...AL.map((a, k) => h('details', { class: 'mas', id: 'alt-' + a.id, open: k === 0 || null },
      h('summary', {}, a.nombre + (k === 0 ? ', alternativa destacada' : '')),
      h('div', { class: 'cont' }, prosa(a.que), h('div', { class: 'cols2' }, h('div', {}, h('h4', { style: 'margin-bottom:6px' }, 'A favor'), lista(a.ventajas)), h('div', {}, h('h4', { style: 'margin-bottom:6px' }, 'Cuidados'), lista(a.cuidados))),
        h('p', { class: 'chico' }, `Presupuesto con que se puede ejecutar: ${a.cabe_en}. Cobertura acumulada hasta 2041: ${pct(a.ind.cob41)}.`)))),
    mas('Por qué conviene considerar el piloto temprano de autoconsumo',
      prosa('El piloto cría pollos y cerdos para la casa entre 2028 y 2036, con faena básica. Produce alimentos desde el segundo año y forma al personal antes de la etapa comercial. Permite medir mortalidad, conversión alimenticia y costos reales con animales del predio antes de decidir la ampliación de 2036.',
        'Necesita más capital que A. Cabe en un presupuesto de USD 200.000. Por eso queda como alternativa financiable y no como parte central de A.')),
    siguiente(['Economía', 'De la facturación a la transferencia', 'economia'], ['Riesgos', 'Cómo responde cada estrategia a 23 escenarios', 'riesgos'], ['Implementación', 'Qué validar antes de invertir', 'implementacion'])));
}

// hitos de cada configuración en el tiempo: círculo vacío, último aporte; lleno, primera transferencia; rombo, maduración
function hitos(D, sel) {
  const filas = sel.map(k => [k, cfgP(D, k).ind]), FH = 40;
  const prim = Math.min(...filas.map(f => f[1].prim)), primeras = filas.filter(f => f[1].prim === prim);
  return figura({ titulo: `${primeras.map(f => nomCfg(f[0])).join(' y ')} empieza${primeras.length > 1 ? 'n' : ''} a transferir en ${prim}`, bajada: 'Último aporte de la Orden, primera transferencia y maduración de las transferencias.', fuente: FUENTE, alto: sel.length * FH + 70,
    leyenda: [{ t: 'Último aporte', color: T.tinta, tipo: 'hueco' }, { t: 'Primera transferencia', color: T.tinta, tipo: 'punto' }, { t: 'Maduración', color: T.tinta, tipo: 'rombo' }],
    datos: { cols: ['Hito', ...sel.map(nomCfg)], filas: [['Último aporte', 'ultimo_aporte'], ['Primera transferencia', 'prim'], ['Transferencias todos los años', 'prims'], ['Maduración', 'madur']].map(([n, k]) => [n, ...filas.map(f => String(f[1][k]))]) } },
  ({ svg, w }) => {
    const lab = w < 560 ? 70 : 120, x = scaleLinear().domain([2027, 2051]).range([lab, w - 14]), H = sel.length * FH + 30;
    svg.append(s('rect', { x: x(2042), y: 0, width: x(2051) - x(2042), height: H, fill: T.piedra }));
    svg.append(s('text', { class: 'g-et', x: x(2051) - 4, y: 14, 'text-anchor': 'end' }, 'régimen'));
    [2027, 2036, 2051].forEach(a => svg.append(s('text', { class: 'g-et', x: x(a), y: H + 18, 'text-anchor': a === 2027 ? 'start' : a === 2051 ? 'end' : 'middle' }, String(a))));
    svg.append(s('line', { x1: x(2036), x2: x(2036), y1: 0, y2: H, stroke: T.tinta, 'stroke-dasharray': '2 3' }));
    filas.forEach(([k, I], i) => { const y = 40 + i * FH, c = COLP[k[0]], amp = esAmp(k);
      svg.append(s('text', { x: 0, y: y + 5, 'font-size': 14, 'font-weight': amp ? 500 : 600, fill: T.tinta }, w < 560 ? `${k[0]} ${amp ? 'ampl.' : 'orig.'}` : nomCfg(k)));
      svg.append(s('line', { x1: x(2027), x2: x(2051), y1: y, y2: y, stroke: T.linea }));
      svg.append(s('line', { x1: x(I.prim), x2: x(2051), y1: y, y2: y, stroke: amp ? COLA[k[0]] : c, 'stroke-width': 3, 'stroke-dasharray': amp ? '6 3' : null }));
      svg.append(s('circle', { cx: x(I.ultimo_aporte), cy: y, r: 6, fill: T.papel, stroke: c, 'stroke-width': 2 }));
      svg.append(s('circle', { cx: x(I.prim), cy: y, r: I.prim === I.ultimo_aporte ? 3.5 : 5.5, fill: c }));
      const xm = x(I.madur); svg.append(s('path', { d: `M${xm},${y - 7} L${xm + 7},${y} L${xm},${y + 7} L${xm - 7},${y} Z`, fill: c, stroke: T.papel, 'stroke-width': 1.5 }));
      const anios = [...new Set([I.ultimo_aporte, I.prim, I.madur])], usados = [];
      anios.forEach(a => { let xx = x(a); if (usados.some(u => Math.abs(u - xx) < 34)) xx = usados[usados.length - 1] + 34; usados.push(xx); svg.append(s('text', { class: 'g-anot', x: xx, y: y - 11, 'text-anchor': 'middle' }, String(a))); });
    });
  });
}

// la rentabilidad del capital adicional contra la tasa de descuento
function bala(BA) {
  return figura({ titulo: `El capital adicional de B rinde ${pct(BA.tir_mon)} por año en dinero; la referencia es 10 %`, bajada: 'Rentabilidad incremental de pasar de A a B, por año. La línea marca la tasa de descuento del plan.', alto: 120, fuente: FUENTE,
    datos: { cols: ['Medida', '% por año'], filas: [['En dinero', BA.tir_mon * 100], ['Con autoconsumo', BA.tir_inst * 100], ['Tasa de descuento', 10]] } },
  ({ svg, w }) => {
    const lab = w < 560 ? 120 : 190, x = scaleLinear().domain([0, .12]).range([lab, w - 40]);
    [['En dinero', BA.tir_mon], ['Con autoconsumo', BA.tir_inst]].forEach(([n, v], i) => { const y = 12 + i * 40;
      svg.append(s('text', { x: 0, y: y + 13, 'font-size': 15, fill: T.tinta }, n));
      svg.append(s('rect', { x: x(0), y, width: x(.12) - x(0), height: 18, fill: T.piedra }));
      svg.append(s('rect', { x: x(0), y, width: Math.max(2, x(v) - x(0)), height: 18, fill: COLP.B }));
      svg.append(s('text', { x: x(v) + 8, y: y + 14, 'font-size': 13, 'font-weight': 600, fill: T.tinta }, pct(v))); });
    svg.append(s('line', { x1: x(.10), x2: x(.10), y1: 4, y2: 78, stroke: T.tinta, 'stroke-width': 2 }));
    svg.append(s('text', { class: 'g-anot', x: x(.10) + (w < 560 ? -6 : 6), y: 100, 'text-anchor': w < 560 ? 'end' : 'start' }, 'tasa de descuento, 10 %'));
  });
}

// 23 cuadros por configuración: cumple todos los criterios o no. A con USD 200.000 acompaña a A cuando A está elegida.
function unidades(D, sel) {
  const L = D.escenarios.lista;
  const V = sel.flatMap(k => { const r = [{ k, n: nomCfg(k), res: cfgE(D, k), resu: cfgR(D, k), c: COLP[k[0]], amp: esAmp(k) }];
    if (k[0] === 'A') r.push({ k: k + '200', n: `${nomCfg(k)} con USD 200.000`, res: esAmp(k) ? D.am.escenarios.resultados.A200 : D.base.escenarios.resultados.A200, resu: esAmp(k) ? D.am.escenarios.resumen.A200 : D.base.escenarios.resumen.A200, c: COLP.A, amp: esAmp(k) });
    return r; });
  const FH = 40, FHa = 64, mejor = Math.max(...V.map(v => v.resu.cumplen_todos));
  return figura({ titulo: `${V.filter(v => v.resu.cumplen_todos === mejor).map(v => v.n).join(' y ')} cumple${V.filter(v => v.resu.cumplen_todos === mejor).length > 1 ? 'n' : ''} todos los criterios en ${mejor} de ${L.length} escenarios`,
    bajada: 'Política adaptativa. Cada cuadro es un escenario adverso; relleno si la configuración cumple los seis criterios. Ampliada: relleno claro.', alto: w => V.length * (w < 560 ? FHa : FH) + 8, fuente: 'Fuente: modelo del proyecto, 23 escenarios adversos.',
    datos: { cols: ['Escenario', ...V.map(v => v.n)], filas: L.map(e => [e.nombre, ...V.map(v => Object.values(v.res[e.k].criterios).every(Boolean) ? 'cumple todo' : 'no cumple todo')]) } },
  ({ svg, w, tip }) => {
    const angosto = w < 560, lab = angosto ? 0 : 230, lado = Math.min(22, ((angosto ? w - 70 : w - lab - 80) - (L.length - 1) * 3) / L.length);
    V.forEach((v, i) => { const y = i * (angosto ? FHa : FH) + (angosto ? 20 : 6), fill = v.amp ? COLA[v.k[0]] : v.c;
      svg.append(s('text', { x: 0, y: angosto ? y - 6 : y + lado - 6, 'font-size': 14, fill: T.tinta, 'font-weight': v.amp ? 400 : 500 }, v.n));
      L.forEach((e, j) => { const ok = Object.values(v.res[e.k].criterios).every(Boolean), xx = lab + j * (lado + 3);
        const r = s('rect', { x: xx, y, width: lado, height: lado, fill: ok ? fill : T.papel, stroke: v.c, 'stroke-width': 1.5, 'stroke-dasharray': v.amp ? '3 2' : null });
        r.addEventListener('mousemove', () => tip.mostrar(`<b>${e.nombre}</b>${v.n}: ${ok ? 'cumple todos los criterios' : 'no cumple todos los criterios'}`, xx, y));
        r.addEventListener('mouseleave', () => tip.ocultar()); svg.append(r); });
      svg.append(s('text', { x: lab + L.length * (lado + 3) + 6, y: y + lado - 6, 'font-size': 15, 'font-weight': 600, fill: T.tinta }, `${v.resu.cumplen_todos} de ${L.length}`));
    });
  });
}

const texto = {
  A: { que: 'Pide el menor aporte y es la más eficiente: tiene el mayor VAN económico y el mayor beneficio institucional descontado, y transfiere desde 2032.', si: 'la Orden quiere arriesgar poco capital y recibir dinero pronto.' },
  B: { que: 'Granjas de pollos y cerdos más grandes y un segundo local de venta. Cubre más gasto en régimen y da más empleo contratado.', si: 'la Orden prioriza la cobertura del gasto en régimen y el empleo, y puede aportar casi el doble de capital.' },
  C: { que: 'Granja porcina con reproducción propia desde 2028 y cría bovina en el lote anexado de 11 ha. Transfiere desde 2031 y desde 2038 produce la mitad de la carne vacuna de la casa. Tiene el menor VAN económico de las tres.', si: 'la Orden prioriza criar sus propios animales y abastecer de carne a la casa, y acepta resignar valor económico frente a A.' } };
