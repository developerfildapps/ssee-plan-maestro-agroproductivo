import { h, fmt, usd, pct, ANIOS, PROPS, COLP, cabecera, p as P } from '../util.js';
import { dibujar, ejeUSD, ejePct, ejeAnios, COL } from '../charts.js';
export const ancha = true;

export function slides(D) {
  const pr = D.props, A = pr.A.ind, B = pr.B.ind, C = pr.C.ind, BA = D.comparacion.BA, R = D.escenarios.resumen, M = D.meta;
  const k = (v, t) => h('div', {}, h('b', {}, v), h('span', {}, t));
  const acum = p => { let s = 0; return pr[p].anual.aporte_externo.map(v => (s += v)); };
  return [
    { cls: 'foto', bg: 'fotos/f3-10.jpg', c: [h('div', { class: 'eyebrow', style: 'color:#e8d9a8' }, 'Orden de San Elías · Jipijapa, Manabí'), h('h2', { style: 'color:#fff;font-size:2.6em;margin-top:auto;max-width:18ch' }, 'Plan Maestro Agroproductivo del Seminario de Pedro Pablo Gómez'),
      P('Producción propia, trabajo y sostenimiento de largo plazo. Diciembre de 2026.')] },
    { c: [h('div', { class: 'eyebrow' }, 'La necesidad'), h('h2', {}, `El gasto de la comunidad crece de ${usd(M.gasto_actual)} a ${usd(M.gasto_regimen)} por año`),
      P('Ingresan ocho seminaristas por año y la formación dura nueve años. El gasto se estabiliza hacia 2035.'),
      h('div', { class: 'g', 'data-g': 'gasto' })] },
    { c: [h('div', { class: 'eyebrow' }, 'El predio'), h('h2', {}, `${fmt(D.territorio.total_ha, 2)} ha, poca tierra abierta`),
      h('div', { style: 'display:flex;gap:4%;align-items:flex-start' },
        h('div', { style: 'flex:1.2' }, h('ul', {}, h('li', {}, '48,8 ha de bosque que se conserva.'), h('li', {}, '7,3 ha de tierra abierta para cultivos anuales.'), h('li', {}, 'Laderas fuertes, riberas y un bajo anegable aptos para guadua.'),
          h('li', {}, 'Agua comprobada: bomba de 2 HP, nuevos pozos posibles y un arroyo casi permanente.'), h('li', {}, 'Siete personas de la Orden trabajan en la explotación.'))),
        h('img', { src: 'data/img/color_real_20261107.png', alt: 'Imagen satelital del predio', style: 'flex:1;height:17em;width:auto;max-width:40%;object-fit:contain;background:#d8d2c2;border-radius:6px' }))] },
    { c: [h('div', { class: 'eyebrow' }, 'El sistema productivo'), h('h2', {}, 'Primero guadua y cultivos; las granjas, solo si se cumplen condiciones'),
      h('div', { class: 'gk', style: 'grid-template-columns:1fr 1fr 1fr' }, k('2027-2031', 'cultivos, huerta, café, cacao, apicultura y 17,5 ha de guadua'), k('2032-2034', 'cosecha de caña y planta de preservado'),
        k('2036', 'antes de julio, la Orden decide si ejecuta la etapa pecuaria: pollos, cerdos, faena y chacinados')),
      P('Todo lo que se vende es producción propia. El maíz comprado es insumo de las granjas, no se revende.')] },
    { c: [h('div', { class: 'eyebrow' }, 'Tres estrategias'), h('h2', {}, 'La misma tierra, tres niveles de capital'),
      h('table', { class: 'tabla', style: 'font-size:.82em;background:#fff' }, h('thead', {}, h('tr', {}, h('th', {}, ''), PROPS.map(p => h('th', { class: 'n', style: `color:${COLP[p]}` }, `${p} · ${pr[p].nombre}`)))),
        h('tbody', {}, [['Presupuesto autorizado', p => usd(pr[p].tope)], ['Aporte de la Orden', p => usd(pr[p].ind.ext)], ['Transferencia anual en régimen', p => usd(pr[p].ind.treg)],
          ['Cobertura del gasto en régimen', p => pct(pr[p].ind.cobT)], ['Primera transferencia', p => String(pr[p].ind.prim)], ['VAN económico', p => usd(pr[p].ind.e20)], ['Puestos contratados', p => fmt(pr[p].ind.emp, 1)]]
          .map(([n, f]) => h('tr', {}, h('th', {}, n), PROPS.map(p => h('td', { class: 'n' }, f(p)))))))] },
    { c: [h('div', { class: 'eyebrow', style: `color:${COLP.A}` }, 'Estrategia A'), h('h2', {}, 'A pide menos capital y devuelve antes'),
      h('div', { class: 'gk' }, k(usd(A.ext), 'aporte de la Orden, hasta 2032'), k(String(A.prim), 'primera transferencia'), k(usd(A.bind), 'beneficio institucional neto descontado')),
      P(`Tiene el mayor VAN económico, ${usd(A.e20)}, y la mayor TIR monetaria institucional, ${pct(A.tir_mon)}.`)] },
    { c: [h('div', { class: 'eyebrow', style: `color:${COLP.B}` }, 'Estrategias B y C'), h('h2', {}, 'B cubre más gasto y emplea más; C le suma respaldo'),
      h('div', { class: 'gk' }, k(pct(B.cobT), 'del gasto cubierto en régimen'), k(fmt(B.emp, 1), 'puestos contratados'), k(usd(C.sin_comprometer), 'sin comprometer en C')),
      P(`B aporta ${usd(B.ext)} y transfiere desde ${B.prim}. C opera la misma explotación con un presupuesto de USD 300.000. El margen es respaldo y no agranda la explotación.`)] },
    { c: [h('div', { class: 'eyebrow' }, 'De A a B'), h('h2', {}, `${usd(BA.capital)} más de capital por ${usd(BA.transferencia)} más por año`),
      h('div', { class: 'gk' }, k('+' + fmt(BA.empleo, 1), 'puestos'), k('+' + fmt(BA.cobertura * 100, 1) + ' puntos', 'de cobertura en régimen'), k(pct(BA.tir_inst), 'rentabilidad incremental por año')),
      P(`El capital adicional rinde menos que la tasa de descuento de 10 %. B se justifica por cobertura y empleo, no por rendimiento: su beneficio institucional descontado es ${usd(-BA.bind)} menor.`)] },
    { c: [h('div', { class: 'eyebrow' }, 'Cobertura en el tiempo'), h('h2', {}, 'Los primeros quince años cubren poco'),
      P(`Hasta 2041: ${pct(A.cob41)} en A y ${pct(B.cob41)} en B y C. En régimen, desde 2042: ${pct(A.cobT)} y ${pct(B.cobT)}.`), h('div', { class: 'g', 'data-g': 'cobertura' })] },
    { c: [h('div', { class: 'eyebrow' }, 'El capital'), h('h2', {}, 'La Orden aporta por etapas, no todo al comienzo'),
      P(`Aporte acumulado de la Orden. A termina en 2032 con ${usd(A.ext)}; B y C, en 2038 con ${usd(B.ext)}.`), h('div', { class: 'g', 'data-g': 'capital' })] },
    { c: [h('div', { class: 'eyebrow' }, 'Riesgos'), h('h2', {}, '23 escenarios adversos'),
      h('div', { class: 'gk', style: 'grid-template-columns:repeat(4,1fr)' }, k(`${R.A.cumplen_todos} de 23`, 'A cumple todos los criterios'), k(`${R.B.cumplen_todos} de 23`, 'B'), k(`${R.C.cumplen_todos} de 23`, 'C'), k(`${R.A200.cumplen_todos} de 23`, 'A con USD 200.000')),
      P('Los escenarios no son probabilidades. Sin impuesto a la renta confirmado, el caso central puede sobrestimar el valor: con una renta de 25 % el VAN económico de las tres estrategias es negativo.')] },
    { c: [h('div', { class: 'eyebrow' }, 'Guadua'), h('h2', {}, 'La base del plan todavía no está probada'),
      h('ul', {}, h('li', {}, 'El precio de USD 7 por caña y el rendimiento de 850 unidades por ha son supuestos.'), h('li', {}, 'El comprador de hasta 17.000 cañas por año es potencial, sin contrato.'),
        h('li', {}, 'Antes de ampliar la plantación: acuerdo sobre la unidad, carta de intención y venta de prueba.'), h('li', {}, 'Antes de construir la planta: cosecha de prueba, ensayo de preservado y acuerdo de compra.'))] },
    { cls: 'osc', c: [h('div', { class: 'eyebrow' }, 'Decisiones'), h('h2', {}, 'Lo que tiene que decidir la Orden'),
      h('ol', {}, h('li', {}, 'El presupuesto: USD 100.000, 200.000 o 300.000.'), h('li', {}, 'La prioridad: eficiencia económica o cobertura y empleo.'),
        h('li', {}, 'El sitio de las granjas: hoy tiene bosque.'), h('li', {}, 'El inicio de las validaciones de 2027: régimen tributario e inventario del guadual.'))] },
    { c: [h('div', { class: 'eyebrow' }, 'Próximos pasos'), h('h2', {}, 'Qué hacer en 2027'),
      h('ul', {}, h('li', {}, 'Dictamen tributario antes de la primera venta.'), h('li', {}, 'Inventario del guadual existente y venta de prueba.'), h('li', {}, 'Siembras en la tierra abierta, huerta, apicultura y primeras obras del núcleo.'),
        h('li', {}, 'Ubicación física de reservorios y albarrada.'), h('li', {}, 'Seguimiento anual de lo observado frente a lo previsto.')),
      P('Plataforma completa: developerfildapps.github.io/ssee-plan-maestro-agroproductivo')] }];
}
export function graficos(D, el) {
  const pr = D.props, acum = p => { let s = 0; return pr[p].anual.aporte_externo.map(v => (s += v)); };
  const G = {
    gasto: { grid: { top: 10 }, legend: { show: false }, xAxis: ejeAnios(ANIOS), yAxis: ejeUSD(), series: [{ type: 'bar', data: D.meta.gasto_serie, itemStyle: { color: COL.tierra }, barMaxWidth: 22 }] },
    cobertura: { xAxis: ejeAnios(ANIOS), yAxis: ejePct(), series: ['A', 'B'].map(p => ({ name: p === 'A' ? 'A' : 'B y C', type: 'line', symbol: 'none', lineStyle: { width: 3 }, itemStyle: { color: COLP[p] }, data: pr[p].anual.cobertura })) },
    capital: { xAxis: ejeAnios(ANIOS), yAxis: ejeUSD(), series: [...['A', 'B'].map(p => ({ name: p === 'A' ? 'Aporte acumulado A' : 'Aporte acumulado B y C', type: 'line', step: 'end', symbol: 'none', lineStyle: { width: 3 }, itemStyle: { color: COLP[p] }, data: acum(p) })),
      ...PROPS.map(p => ({ name: 'Presupuesto ' + p, type: 'line', symbol: 'none', lineStyle: { type: 'dashed', width: 1.5 }, itemStyle: { color: COLP[p] }, data: ANIOS.map(() => pr[p].tope) }))] } };
  el.querySelectorAll('[data-g]').forEach(g => { if (!g.dataset.ok && g.clientWidth > 0) { g.dataset.ok = 1; dibujar(g, G[g.dataset.g]); } });
}
export function render(el, { D, q }) {
  const S = slides(D), imprimir = q.get('imprimir') === '1';
  el.append(cabecera('Presentación', 'Presentación ejecutiva', 'Una idea por diapositiva. Usá las flechas del teclado o los botones. La versión en PDF está en el botón Descargar PDF.'));
  const deck = h('div', { class: 'deck', role: 'region', 'aria-roledescription': 'presentación', 'aria-label': 'Presentación ejecutiva', tabindex: 0 });
  const nodos = S.map((s, i) => h('section', { class: 'slide ' + (s.cls || ''), style: s.bg ? `background-image:url(${s.bg})` : null, 'aria-roledescription': 'diapositiva', 'aria-label': `${i + 1} de ${S.length}` },
    ...s.c, h('div', { class: 'pie' }, `Plan Maestro Agroproductivo · Seminario de Pedro Pablo Gómez · ${i + 1} de ${S.length}`)));
  nodos.forEach(n => deck.append(n));
  let k = 0; const cont = h('span', { 'aria-live': 'polite' });
  const ir = i => { k = (i + S.length) % S.length; nodos.forEach((n, j) => n.classList.toggle('on', j === k)); cont.textContent = `${k + 1} de ${S.length}`; requestAnimationFrame(() => graficos(D, nodos[k])); };
  const ctl = h('div', { class: 'deck-ctl' }, h('button', { class: 'btn sec', onclick: () => ir(k - 1) }, 'Anterior'), h('button', { class: 'btn', onclick: () => ir(k + 1) }, 'Siguiente'), cont,
    h('button', { class: 'btn sec', style: 'margin-left:auto', onclick: () => deck.requestFullscreen && deck.requestFullscreen() }, 'Pantalla completa'),
    h('a', { class: 'btn sec', href: 'descargas/Plan Maestro Agroproductivo presentacion ejecutiva.pdf', download: '' }, 'Descargar PDF'));
  deck.addEventListener('keydown', e => { if (e.key === 'ArrowRight' || e.key === 'PageDown') { e.preventDefault(); ir(k + 1); } if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); ir(k - 1); } });
  el.append(ctl, deck);
  if (imprimir) { document.body.classList.add('imprimir'); nodos.forEach(n => n.classList.add('on')); deck.classList.add('todo'); requestAnimationFrame(() => setTimeout(() => graficos(D, deck), 50)); }
  else ir(0);
  const fs = () => requestAnimationFrame(() => graficos(D, nodos[k])); document.addEventListener('fullscreenchange', fs);
  return () => document.removeEventListener('fullscreenchange', fs);
}
