import { state, ruta, h, s, fmt, usd, pct, ANIOS, PROPS, COLP, apertura, miles, acumular } from '../util.js';
import { scaleLinear, scaleBand, line, curveStepAfter, T } from '../graf.js';
import { mapaCurvas } from './inicio.js';
export const ancha = true;

const p = (...k) => h('p', {}, ...k);
const r = t => h('p', { class: 'sl-r' }, t);
const cif = (...xs) => h('div', { class: 'sl-cifras', style: `grid-template-columns:repeat(${xs.length},1fr)` }, ...xs.map(([v, t]) => h('div', {}, h('b', {}, v), h('span', {}, t))));

export function slides(D) {
  const pr = D.props, A = pr.A.ind, B = pr.B.ind, C = pr.C.ind, BA = D.comparacion.BA, CA = D.comparacion.CA, RO = pr.C.rodeo, R = D.escenarios.resumen, M = D.meta;
  return [
    { cls: 'osc portada-sl', mapa: true, c: [r('Orden de San Elías. Jipijapa, Manabí, Ecuador'), h('h2', { class: 'sl-h1' }, 'Plan Maestro Agroproductivo del Seminario de Pedro Pablo Gómez'),
      p('Producción propia, trabajo y sostenimiento de largo plazo. Diciembre de 2026.')] },
    { c: [r('La necesidad'), h('h2', {}, `El gasto de la comunidad crece de ${usd(M.gasto_actual)} a ${usd(M.gasto_regimen)} por año`),
      p('Ingresan ocho seminaristas por año y la formación dura nueve años. El gasto se estabiliza cuando se completan las cohortes.'), h('div', { class: 'sl-g', 'data-g': 'gasto' })] },
    { cls: 'dos', c: [h('div', {}, r('El predio'), h('h2', {}, `${fmt(D.territorio.total_ha, 2)} ha, poca tierra abierta`),
      h('ul', {}, h('li', {}, '48,8 ha de bosque que se conserva.'), h('li', {}, '7,3 ha de tierra abierta para cultivos anuales.'), h('li', {}, 'Laderas fuertes, riberas y un bajo anegable aptos para guadua.'),
        h('li', {}, 'Agua comprobada: bomba de 2 HP, nuevos pozos posibles y un arroyo casi permanente.'), h('li', {}, 'Un lote anexado de 11 ha, cercado y sin relevamiento, que solo usa C.'), h('li', {}, 'Siete personas de la Orden trabajan en la explotación.'))),
      h('img', { src: 'data/img/color_real_20261107.png', alt: 'Imagen satelital en color real del predio, 7 de noviembre de 2026' })] },
    { c: [r('El sistema productivo'), h('h2', {}, 'Guadua y cultivos desde 2027; las granjas, solo si se cumplen condiciones'),
      h('div', { class: 'sl-etapas' }, [['2027 a 2031', 'Cultivos, huerta, café, cacao, apicultura y 17,5 ha de guadua. Con C, además, granja porcina desde 2028 y cría bovina en el lote anexado.'], ['2032 a 2034', 'Cosecha de caña y planta de preservado.'],
        ['2036', 'Con A o B, antes de julio, la Orden decide si ejecuta la etapa pecuaria: pollos, cerdos, faena y chacinados. Con C esa decisión se toma a fines de 2027.', 'dec'], ['2042 a 2051', 'Régimen: todas las actividades en marcha.']].map(([a, t, c]) => h('div', { class: c || '' }, h('b', {}, a), h('span', {}, t)))),
      p('Todo lo que se vende es producción propia. El maíz comprado es insumo de las granjas, no se revende.')] },
    { c: [r('Tres estrategias'), h('h2', {}, 'El mismo predio, tres formas de producir'), h('div', { class: 'sl-g', 'data-g': 'capitalBarras' }),
      h('table', { class: 'sl-tabla' }, h('thead', {}, h('tr', {}, h('th', {}, ''), PROPS.map(q => h('th', { class: 'n' }, `${q}, ${pr[q].nombre.toLowerCase()}`)))),
        h('tbody', {}, [['Transferencia anual en régimen', q => usd(pr[q].ind.treg)], ['Cobertura del gasto en régimen', q => pct(pr[q].ind.cobT)], ['Primera transferencia', q => String(pr[q].ind.prim)],
          ['VAN económico', q => usd(pr[q].ind.e20)], ['Puestos contratados', q => fmt(pr[q].ind.emp, 1)]].map(([n, f]) => h('tr', {}, h('th', {}, n), PROPS.map(q => h('td', { class: 'n' }, f(q)))))))] },
    { c: [r('Estrategia A'), h('h2', {}, 'A pide menos capital y devuelve antes'),
      cif([usd(A.ext), `aporte de la Orden, hasta ${A.ultimo_aporte}`], [String(A.prim), 'primera transferencia'], [usd(A.bind), 'beneficio institucional neto descontado']),
      p(`Tiene el mayor VAN económico, ${usd(A.e20)}, y la mayor TIR monetaria institucional, ${pct(A.tir_mon)}.`)], acento: COLP.A },
    { c: [r('Estrategia B'), h('h2', {}, 'B cubre más gasto y emplea más'),
      cif([pct(B.cobT), 'del gasto cubierto en régimen'], [fmt(B.emp, 1), 'puestos contratados'], [usd(B.ext), `aporte de la Orden, hasta ${B.ultimo_aporte}`]),
      p(`B transfiere desde ${B.prim} y en régimen entrega ${usd(B.treg)} por año, la transferencia más alta de las tres.`)], acento: COLP.B },
    { c: [r('Estrategia C'), h('h2', {}, 'C cría sus propios animales y produce carne para la casa'),
      cif([String(C.prim), 'primera transferencia'], [pct(RO.auto_37_51, 0), 'de la carne vacuna de la casa, de 2037 a 2051'], [usd(C.ext), `aporte de la Orden, hasta ${C.ultimo_aporte}`]),
      p(`Granja porcina con reproducción propia desde 2028, núcleo de aves para la casa y dos vacas Cebú con sus crías en el lote anexado de ${fmt(RO.lote_ha)} ha. Vende solo el ganado que sobra y no produce leche ni queso para la venta. Tiene el menor VAN económico de las tres, ${usd(C.e20)}.`)], acento: COLP.C },
    { c: [r('De A a B'), h('h2', {}, `${usd(BA.capital)} más de capital por ${usd(BA.transferencia)} más por año`),
      cif(['+' + fmt(BA.empleo, 1), 'puestos'], ['+' + fmt(BA.cobertura * 100, 1) + ' puntos', 'de cobertura en régimen'], [pct(BA.tir_inst), 'rentabilidad incremental por año']),
      h('div', { class: 'sl-g corto', 'data-g': 'bala' }),
      p(`El capital adicional rinde menos que la tasa de descuento de 10 %. B se justifica por cobertura y empleo, no por rendimiento: su beneficio institucional descontado es ${usd(-BA.bind)} menor.`)] },
    { c: [r('De A a C'), h('h2', {}, `${usd(CA.capital)} más de capital por una transferencia ${usd(-CA.transferencia)} menor por año`),
      cif([`de ${A.prim} a ${C.prim}`, 'primera transferencia'], ['+' + fmt(CA.cob41 * 100, 1) + ' puntos', 'de cobertura hasta 2041'], [usd(-CA.bind), 'menos de beneficio institucional descontado']),
      p('El capital adicional de C no se recupera en valor. C se justifica si la Orden prioriza criar sus propios animales y abastecer de carne a la casa.')] },
    { c: [r('Cobertura en el tiempo'), h('h2', {}, 'Los primeros quince años cubren poco'),
      p(`Hasta 2041: ${pct(A.cob41)} en A, ${pct(B.cob41)} en B y ${pct(C.cob41)} en C. En régimen, desde 2042: ${pct(A.cobT)}, ${pct(B.cobT)} y ${pct(C.cobT)}.`), h('div', { class: 'sl-g', 'data-g': 'cobertura' })] },
    { c: [r('El capital'), h('h2', {}, 'La Orden aporta por etapas, no todo al comienzo'),
      p(`Aporte acumulado de la Orden. C termina en ${C.ultimo_aporte} con ${usd(C.ext)}, A en ${A.ultimo_aporte} con ${usd(A.ext)} y B en ${B.ultimo_aporte} con ${usd(B.ext)}.`), h('div', { class: 'sl-g', 'data-g': 'capital' })] },
    { c: [r('Riesgos'), h('h2', {}, '23 escenarios adversos'), h('div', { class: 'sl-g', 'data-g': 'riesgos' }),
      p('Cada cuadro es un escenario; lleno, si la estrategia cumple todos los criterios. Los escenarios no son probabilidades. Sin impuesto a la renta confirmado, el caso central puede sobrestimar el valor: con una renta de 25 % el VAN económico de las tres estrategias es negativo.')] },
    { c: [r('Guadua'), h('h2', {}, 'La base del plan todavía no está probada'),
      h('ul', {}, h('li', {}, 'El precio de USD 7 por caña y el rendimiento de 850 unidades por ha son supuestos.'), h('li', {}, 'El comprador de hasta 17.000 cañas por año es potencial, sin contrato.'),
        h('li', {}, 'Antes de ampliar la plantación: acuerdo sobre la unidad, carta de intención y venta de prueba.'), h('li', {}, 'Antes de construir la planta: cosecha de prueba, ensayo de preservado y acuerdo de compra.'))] },
    { cls: 'osc', c: [r('Decisiones'), h('h2', {}, 'Lo que tiene que decidir la Orden'),
      h('ol', {}, h('li', {}, 'El presupuesto: USD 100.000 para A o USD 200.000 para B o para C.'), h('li', {}, 'La prioridad: eficiencia económica, cobertura y empleo, o animales propios y carne para la casa.'),
        h('li', {}, 'El sitio de las granjas: hoy tiene bosque. Con C se decide a fines de 2027.'), h('li', {}, 'El inicio de las validaciones de 2027: régimen tributario e inventario del guadual.'))] },
    { c: [r('Próximos pasos'), h('h2', {}, 'Qué hacer en 2027'),
      h('ul', {}, h('li', {}, 'Dictamen tributario antes de la primera venta.'), h('li', {}, 'Inventario del guadual existente y venta de prueba.'), h('li', {}, 'Siembras en la tierra abierta, huerta, apicultura y primeras obras del núcleo.'),
        h('li', {}, 'Ubicación física de reservorios y albarrada.'), h('li', {}, 'Si la Orden elige C: registro del rodeo inicial, cotización de la genética porcina y compradores de cerdo en pie.'), h('li', {}, 'Seguimiento anual de lo observado frente a lo previsto.')),
      p('Plataforma completa: developerfildapps.github.io/ssee-plan-maestro-agroproductivo')] }];
}

// gráficos de las diapositivas: sin marco de figura, con la letra de la diapositiva
const PINTORES = {
  gasto(svg, w, H, D, f) {
    const g = D.meta.gasto_serie, x = scaleBand().domain(ANIOS).range([f * 4, w]).paddingInner(.25), y = scaleLinear().domain([0, Math.max(...g)]).nice(4).range([H - f * 1.6, f]);
    y.ticks(4).forEach(v => { svg.append(s('line', { x1: 0, x2: w, y1: y(v), y2: y(v), stroke: v ? T.piedra2 : T.tinta })); if (v) svg.append(s('text', { x: 0, y: y(v) + f * .35, 'font-size': f, fill: T.tinta2 }, miles(v))); });
    g.forEach((v, k) => svg.append(s('rect', { x: x(ANIOS[k]), y: y(v), width: x.bandwidth(), height: y(0) - y(v), fill: T.tinta })));
    [2027, 2036, 2051].forEach(a => svg.append(s('text', { x: x(a) + x.bandwidth() / 2, y: H - f * .2, 'font-size': f, fill: T.tinta2, 'text-anchor': 'middle' }, String(a))));
  },
  cobertura(svg, w, H, D, f) { lineas(svg, w, H, f, PROPS.map(q => ({ v: D.props[q].anual.cobertura, c: COLP[q], n: q })), v => fmt(v * 100, 0) + ' %', { regimen: true }); },
  capital(svg, w, H, D, f) { lineas(svg, w, H, f, PROPS.map(q => ({ v: acumular(D.props[q].anual.aporte_externo), c: COLP[q], n: q, paso: true })), miles, { ymax: 210000, refs: [[100000, 'presupuesto de A, USD 100.000'], [200000, 'presupuesto de B y de C, USD 200.000']] }); },
  capitalBarras(svg, w, H, D, f) {
    const lab = f * 3, x = scaleLinear().domain([0, 200000]).range([lab, w - f * 19]), fh = H / 3;
    PROPS.forEach((q, i) => { const I = D.props[q].ind, y = i * fh + fh * .2, hh = fh * .5, c = COLP[q];
      svg.append(s('text', { x: 0, y: y + hh * .75, 'font-size': f * 1.1, 'font-weight': 600, fill: T.tinta }, q));
      svg.append(s('rect', { x: x(0), y, width: x(D.props[q].tope) - x(0), height: hh, fill: 'none', stroke: c, 'stroke-width': 2 }));
      svg.append(s('rect', { x: x(0), y, width: x(I.ext) - x(0), height: hh, fill: c }));
      svg.append(s('text', { x: x(D.props[q].tope) + f * .6, y: y + hh * .75, 'font-size': f, fill: T.tinta }, `aporta ${usd(I.ext)} de ${usd(D.props[q].tope)}`)); });
  },
  bala(svg, w, H, D, f) {
    const BA = D.comparacion.BA, lab = f * 12, x = scaleLinear().domain([0, .12]).range([lab, w - f * 4]), fh = H / 2;
    [['En dinero', BA.tir_mon], ['Con autoconsumo', BA.tir_inst]].forEach(([n, v], i) => { const y = i * fh + fh * .15, hh = fh * .5;
      svg.append(s('text', { x: 0, y: y + hh * .8, 'font-size': f, fill: T.tinta }, n));
      svg.append(s('rect', { x: x(0), y, width: x(.12) - x(0), height: hh, fill: T.piedra2 }));
      svg.append(s('rect', { x: x(0), y, width: Math.max(2, x(v) - x(0)), height: hh, fill: COLP.B }));
      svg.append(s('text', { x: x(v) + f * .5, y: y + hh * .8, 'font-size': f, 'font-weight': 600, fill: T.tinta }, pct(v))); });
    svg.append(s('line', { x1: x(.1), x2: x(.1), y1: 0, y2: H, stroke: T.tinta, 'stroke-width': 2 }));
    svg.append(s('text', { x: x(.1) - f * .4, y: H - f * .2, 'font-size': f, fill: T.tinta, 'text-anchor': 'end' }, 'tasa de descuento, 10 %'));
  },
  riesgos(svg, w, H, D, f) {
    const R = D.escenarios.resumen, L = D.escenarios.lista, V = [['A', 'A'], ['B', 'B'], ['C', 'C'], ['A200', 'A con USD 200.000']], lab = f * 10, fh = H / 4;
    const lado = Math.min(fh * .62, (w - lab - f * 6) / L.length - 3);
    V.forEach(([k, n], i) => { const y = i * fh + (fh - lado) / 2, c = k === 'A200' ? COLP.A : COLP[k];
      svg.append(s('text', { x: 0, y: y + lado * .8, 'font-size': f, fill: T.tinta }, n));
      L.forEach((e, j) => { const ok = Object.values(D.escenarios.resultados[k][e.k].criterios).every(Boolean);
        svg.append(s('rect', { x: lab + j * (lado + 3), y, width: lado, height: lado, fill: ok ? c : T.papel, stroke: c, 'stroke-width': 1.5 })); });
      svg.append(s('text', { x: lab + L.length * (lado + 3) + f * .5, y: y + lado * .8, 'font-size': f, 'font-weight': 600, fill: T.tinta }, `${R[k].cumplen_todos} de 23`)); });
  } };
function lineas(svg, w, H, f, ser, fmtE, { regimen = false, ymax, refs = [] } = {}) {
  const m = { r: f * 6, b: f * 1.6, t: f * 1.4 }, x = scaleLinear().domain([2027, 2051]).range([0, w - m.r]);
  const y = scaleLinear().domain([0, ymax || Math.max(...ser.flatMap(z => z.v))]).nice(4).range([H - m.b, m.t]);
  if (regimen) svg.append(s('rect', { x: x(2042), y: m.t, width: x(2051) - x(2042), height: H - m.b - m.t, fill: T.piedra }));
  if (!refs.length) y.ticks(4).forEach(v => { svg.append(s('line', { x1: 0, x2: w - m.r, y1: y(v), y2: y(v), stroke: v ? T.piedra2 : T.tinta })); if (v) svg.append(s('text', { x: 0, y: y(v) - f * .3, 'font-size': f, fill: T.tinta2 }, fmtE(v))); });
  else svg.append(s('line', { x1: 0, x2: w - m.r, y1: y(0), y2: y(0), stroke: T.tinta }));
  refs.forEach(([v, t]) => { svg.append(s('line', { x1: 0, x2: w - m.r, y1: y(v), y2: y(v), stroke: T.tinta3, 'stroke-dasharray': '6 4', 'stroke-width': 1.2 })); svg.append(s('text', { x: 0, y: y(v) - f * .35, 'font-size': f, fill: T.tinta2 }, t)); });
  [2027, 2036, 2042, 2051].forEach(a => svg.append(s('text', { x: x(a), y: H - f * .2, 'font-size': f, fill: T.tinta2, 'text-anchor': a === 2027 ? 'start' : a === 2051 ? 'end' : 'middle' }, String(a))));
  const ets = [];
  ser.forEach(z => { svg.append(s('path', { d: (z.paso ? line().curve(curveStepAfter) : line())(z.v.map((v, k) => [x(2027 + k), y(v)])), fill: 'none', stroke: z.c, 'stroke-width': f * .22 })); ets.push({ z, y: y(z.v[24]) }); });
  ets.sort((a, b) => a.y - b.y); for (let i = 1; i < ets.length; i++) if (ets[i].y - ets[i - 1].y < f * 1.2) ets[i].y = ets[i - 1].y + f * 1.2;
  ets.forEach(e => svg.append(s('text', { x: w - m.r + f * .4, y: e.y + f * .35, 'font-size': f, 'font-weight': 600, fill: T.tinta }, e.z.n)));
}
export function graficos(D, el) {
  el.querySelectorAll('[data-g]').forEach(g => { const w = g.clientWidth, H = g.clientHeight; if (!w || !H || g.dataset.ok === `${w}x${H}`) return; g.dataset.ok = `${w}x${H}`;
    const f = parseFloat(getComputedStyle(g).fontSize) * .9;
    const svg = s('svg', { width: w, height: H, viewBox: `0 0 ${w} ${H}`, role: 'img', 'aria-label': g.closest('.slide').querySelector('h2').textContent });
    g.replaceChildren(svg); PINTORES[g.dataset.g](svg, w, H, D, f); });
}
export function render(el, { D, q }) {
  const S = slides(D), imprimir = q.get('imprimir') === '1';
  el.append(apertura('Presentación', 'Presentación ejecutiva', 'Una idea por diapositiva. Usá las flechas del teclado o los botones. La versión en PDF está en el botón Descargar PDF.'));
  if (state.v === 'a' && !imprimir) el.append(h('div', { class: 'banda-var no-print', role: 'note' }, h('p', { style: 'margin:0' }, 'La presentación ejecutiva es la aprobada y muestra las configuraciones originales. Las ampliadas están en ', h('a', { href: ruta('estrategias', { v: 'originales-ampliadas' }) }, 'Originales y ampliadas'), ' y en el documento complementario de Descargas.')));
  const deck = h('div', { class: 'deck', role: 'region', 'aria-roledescription': 'presentación', 'aria-label': 'Presentación ejecutiva', tabindex: 0 });
  const nodos = S.map((sl, i) => { const n = h('section', { class: 'slide ' + (sl.cls || ''), style: sl.acento ? `--acento:${sl.acento}` : null, 'aria-roledescription': 'diapositiva', 'aria-label': `${i + 1} de ${S.length}` },
    ...sl.c, h('div', { class: 'sl-pie' }, h('span', {}, 'Plan Maestro Agroproductivo, Seminario de Pedro Pablo Gómez'), h('span', {}, `${i + 1} de ${S.length}`)));
    if (sl.mapa) { const m = h('div', { class: 'sl-mapa', 'aria-hidden': 'true' }); n.prepend(m); mapaCurvas(m, { rotulos: false }).catch(() => {}); }
    return n; });
  nodos.forEach(n => deck.append(n));
  let k = 0; const cont = h('span', { 'aria-live': 'polite' });
  const ir = i => { k = (i + S.length) % S.length; nodos.forEach((n, j) => n.classList.toggle('on', j === k)); cont.textContent = `${k + 1} de ${S.length}`; requestAnimationFrame(() => graficos(D, nodos[k])); };
  const ctl = h('div', { class: 'deck-ctl' }, h('button', { class: 'btn sec', onclick: () => ir(k - 1) }, 'Anterior'), h('button', { class: 'btn', onclick: () => ir(k + 1) }, 'Siguiente'), cont,
    h('button', { class: 'btn sec', style: 'margin-left:auto', onclick: () => deck.requestFullscreen && deck.requestFullscreen() }, 'Pantalla completa'),
    h('a', { class: 'btn sec', href: 'descargas/Plan Maestro Agroproductivo presentacion ejecutiva.pdf', download: '' }, 'Descargar PDF'));
  deck.addEventListener('keydown', e => { if (e.key === 'ArrowRight' || e.key === 'PageDown') { e.preventDefault(); ir(k + 1); } if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); ir(k - 1); } });
  el.append(ctl, deck);
  if (imprimir) { document.body.classList.add('imprimir'); nodos.forEach(n => n.classList.add('on')); deck.classList.add('todo'); requestAnimationFrame(() => setTimeout(() => graficos(D, deck), 50));
    window.addEventListener('beforeprint', () => { deck.querySelectorAll('[data-g]').forEach(g => { g.dataset.ok = ''; }); graficos(D, deck); }); }
  else ir(0);
  const fs = () => requestAnimationFrame(() => graficos(D, nodos[k])); document.addEventListener('fullscreenchange', fs);
  const ro = new ResizeObserver(() => graficos(D, imprimir ? deck : nodos[k])); ro.observe(deck);
  return () => { document.removeEventListener('fullscreenchange', fs); ro.disconnect(); };
}
