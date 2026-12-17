import { h, s, fmt, usd, pct, state, ruta, COLP, apertura, bloque, tabla, mas, prosa, margen, listaReglada, estado, miles, marginal } from '../util.js';
import { figura, scaleLinear, T, ancho } from '../graf.js';
import { siguiente } from './comun.js';
import { avisoAmpliadas } from './ampliadas.js';
import { sensibilidades } from './ampliadas.js';
import { selectorCmp, siguiendo, cabecera, cfgE, cfgR, cfgP, famDe, esMarginal, difTxt, fmtInd } from '../comparar.js';
import { esAmp, nomCfg, COLA, seg } from '../util.js';

const VAR = [['A', 'A', 100000], ['B', 'B', 200000], ['C', 'C', 200000], ['A200', 'A con USD 200.000', 200000]];
const COLV = { A: COLP.A, B: COLP.B, C: COLP.C, A200: COLP.A };
const DEC = d => d.startsWith('se ejecuta') ? 'Se ejecuta' : d.startsWith('se posterga') ? 'Se posterga' : 'No se ejecuta';
const DECL = d => d.startsWith('se posterga') ? 'Se posterga ' + d.slice(12) : DEC(d);
const DEC_COL = { 'Se ejecuta': '#0B8DA0', 'Se posterga': '#C2872A', 'No se ejecuta': '#B8BEB6' };
const ABREV = ['P', 'VM', 'VE', 'F', 'T', 'S'];
const enMiles = v => (v < 0 ? '−' : '') + fmt(Math.abs(v) / 1000, Math.abs(v) < 9950 ? 1 : 0) + '\u00a0mil';

// tinte divergente para el VAN económico: claret si es negativo, verde azulado si es positivo, gris en cero
const mezcla = (a, b, t) => { const p = x => [1, 3, 5].map(i => parseInt(x.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join(''); };
const tinte = (v, max) => v >= 0 ? mezcla('#ECEEEA', '#0B8DA0', Math.min(1, v / max) * .42) : mezcla('#ECEEEA', '#A3324F', Math.min(1, -v / max) * .42);

function glifoDec(d) {
  const k = DEC(d), c = DEC_COL[k];
  return s('svg', { class: 'mz-dec', viewBox: '0 0 14 14', 'aria-hidden': 'true' },
    k === 'Se ejecuta' ? s('circle', { cx: 7, cy: 7, r: 6, fill: c }) : k === 'Se posterga' ? s('g', {}, s('circle', { cx: 7, cy: 7, r: 5.5, fill: 'none', stroke: c, 'stroke-width': 1.5 }), s('path', { d: 'M7,1.5 A5.5,5.5 0 0 1 7,12.5 Z', fill: c })) : s('circle', { cx: 7, cy: 7, r: 5.5, fill: 'none', stroke: '#5E676F', 'stroke-width': 1.5 }));
}

// casos de precio de la caña en los que C supera su presupuesto: la regla de fines de 2027 no los puede anticipar
function canaC(D) {
  const tope = D.props.C.tope, fuera = D.guadua.precios.filas.filter(f => f.variante === 'C' && f.adaptativa.ext > tope + 0.5);
  if (!fuera.length) return [];
  const nom = k => (D.guadua.precios.escenarios.find(e => e.k === k) || { nombre: k }).nombre;
  return [['Caña barata con C', `Con la caña a ${fuera.map(f => nom(f.escenario)).join(' o ')}, C necesita hasta ${usd(Math.max(...fuera.map(f => f.adaptativa.ext)))} de efectivo externo, más que su presupuesto de ${usd(tope)}. C decide a fines de 2027 y esos precios se conocen después.`,
    'Validar unidad comercial, precio y comprador de la caña y medir el rendimiento antes de construir la planta de preservado.', 'guadua']];
}

// escenarios en que C pasa su presupuesto, con el tamaño del exceso
function presupuestoC(D) {
  const tope = D.props.C.tope, R = D.escenarios.resumen.C, res = D.escenarios.resultados.C;
  const fuera = D.escenarios.lista.filter(e => !res[e.k].criterios.presupuesto).map(e => [e.nombre, res[e.k].adaptativa.ext]);
  const txt = fuera.map(([n, x]) => `${n.toLowerCase()}: necesita ${usd(x)}, ${usd(x - tope)} más que su presupuesto${marginal(x - tope, tope) ? ', un exceso dentro del margen de incertidumbre de los parámetros' : ''}`).join('; ');
  return `C queda dentro del presupuesto en ${R.cumplen.presupuesto} de los 23 escenarios. Lo excede con ${txt}.`;
}

export function render(el, { D }) {
  const E = D.escenarios, R = E.resumen, crit = E.criterios, L = E.lista;
  el.append(apertura('Riesgos', 'Qué pasa si algo sale peor',
    'Cada estrategia se calculó de nuevo con 23 escenarios adversos. Cada escenario cambia un solo supuesto: la guadua rinde menos, el mercado compra menos, las inversiones cuestan más, aparece un impuesto o un choque imprevisto.'));
  { const av = avisoAmpliadas(D, 'riesgos'); if (av) el.append(av); }
  el.append(bloque('leer', 'Cómo leer estos resultados', listaReglada([
    'Los escenarios no son probabilidades. Muestran qué tan lejos puede ir un supuesto antes de que la estrategia deje de cumplir un criterio.',
    'Plan fijo: la explotación sigue el calendario central pase lo que pase. Plan adaptativo de A y B: en 2036, antes de julio y de los primeros pagos de la etapa, la regla de crecimiento decide si ejecuta, posterga o no ejecuta la etapa pecuaria con lo que ya se observó. Si no la ejecuta, se eliminan las obras, rutas de reparto y costos que solo servían a esa etapa; lo ya pagado se conserva.',
    'En C la regla decide a fines de 2027, antes de acondicionar el sitio de granjas y de comprar la primera cerda. A esa fecha la Orden conoce el régimen tributario y las validaciones de 2027. Los supuestos que cambian los escenarios se conocen después. La regla da el mismo resultado en todos ellos y el plan adaptativo de C coincide con su plan fijo.',
    'Que una estrategia sea factible en el modelo no prueba que lo sea en el terreno ni ante Agrocalidad. El modelo verifica su balance de tierra y sus reglas productivas; la ubicación de obras y los permisos se validan aparte.',
    'Los criterios se evalúan por separado. Una estrategia puede quedar dentro del presupuesto y tener VAN económico negativo en el mismo escenario.',
    'Los precios de la caña a USD 6 y USD 5 forman un conjunto aparte, en la página de guadua. No se suman a estos 23.'])));

  // ---------------- resumen: plan fijo frente a plan adaptativo
  el.append(bloque('resumen', 'Cuántos escenarios cumple cada estrategia',
    prosa(`${debil(D, 'A')} ${debil(D, 'B')} La regla de crecimiento recupera escenarios porque deja de invertir en la etapa pecuaria cuando lo observado no la justifica. A con USD 200.000 cumple todos los criterios en ${R.A200.cumplen_todos} de los 23 escenarios.`,
      `${R.C.cumplen.presupuesto === 23 ? `C queda dentro del presupuesto en los 23 escenarios, con un máximo de ${usd(R.C.ext_max)}.` : presupuestoC(D)} ${debil(D, 'C')}`),
    margen(h('p', {}, h('b', {}, 'Es un conteo, no una probabilidad. '), 'Cada escenario pesa lo mismo; no dice qué tan posible es.')),
    pesas(D),
    decisiones(D),
    mas('Ver los conteos como tabla',
      tabla([{ t: 'Criterio' }, ...VAR.map(([, n]) => ({ t: n, n: 1 }))],
        [...crit.map(c => [c.n, ...VAR.map(([k]) => `${R[k].cumplen[c.k]} (${R[k].plan_fijo[c.k]})`)]), ['Todos los criterios a la vez', ...VAR.map(([k]) => `${R[k].cumplen_todos} (${R[k].plan_fijo_todos})`)]],
        { total: true, caption: 'Escenarios que cumplen cada criterio, de 23. Plan adaptativo y, entre paréntesis, plan fijo' }),
      tabla([{ t: 'Rango en los 23 escenarios' }, ...VAR.map(([, n]) => ({ t: n, n: 1 }))], [
        ['Efectivo externo máximo', ...VAR.map(([k]) => usd(R[k].ext_max))], ['Cobertura de régimen mínima', ...VAR.map(([k]) => pct(R[k].cob_min))], ['Cobertura de régimen máxima', ...VAR.map(([k]) => pct(R[k].cob_max))]], { caption: 'Plan adaptativo' }))));

  el.append(matrizSeis(D));

  // ---------------- matriz de escenarios
  const det = h('div', { class: 'mz-det-env', 'aria-live': 'polite' });
  const maxV = Math.max(...VAR.flatMap(([k]) => L.map(e => Math.abs(E.resultados[k][e.k].adaptativa.e20))));
  let elegida = null;
  const celda = (k, eK, x) => { const ad = x.adaptativa, cr = x.criterios, todos = Object.values(cr).every(Boolean);
    const b = h('button', { type: 'button', class: 'mz-c', style: `--celda:${tinte(ad.e20, maxV)}`, 'aria-pressed': 'false',
      'aria-label': `${VAR.find(v => v[0] === k)[1]}: etapa pecuaria ${DECL(x.decision).toLowerCase()}, VAN económico ${usd(ad.e20)}, ${todos ? 'cumple todos los criterios' : 'no cumple ' + E.criterios.filter(c => !cr[c.k]).map(c => c.n.toLowerCase()).join(', ')}`,
      onclick: () => { document.querySelectorAll('.mz-c[aria-pressed="true"]').forEach(z => z.setAttribute('aria-pressed', 'false'));
        if (elegida === b) { elegida = null; det.replaceChildren(); return; } elegida = b; b.setAttribute('aria-pressed', 'true'); det.replaceChildren(detalle(D, k, eK)); } },
      glifoDec(x.decision), h('span', { class: 'mz-crit', 'aria-hidden': 'true' }, E.criterios.map(c => h('i', { class: cr[c.k] ? '' : 'x' }))), h('span', { class: 'v' }, enMiles(ad.e20)));
    return b; };
  const grupos = {}; L.forEach(e => (grupos[e.grupo_n] = grupos[e.grupo_n] || []).push(e));
  const filas = [h('div', { class: 'mz-f' }, h('div', { class: 'mz-n' }, h('b', {}, 'Caso central')), VAR.map(([k]) => celda(k, 'central', E.resultados[k].central)))];
  Object.entries(grupos).forEach(([g, es]) => { filas.push(h('div', { class: 'mz-f grupo' }, g));
    es.forEach(e => filas.push(h('div', { class: 'mz-f' }, h('div', { class: 'mz-n' }, e.nombre, e.observable ? null : h('small', {}, 'No se puede observar antes de 2036')), VAR.map(([k]) => celda(k, e.k, E.resultados[k][e.k]))))); });
  el.append(bloque('detalle', 'Escenario por escenario',
    prosa('Cada celda es una estrategia en un escenario, con el plan adaptativo. El color de fondo es el VAN económico; el círculo dice qué hace la regla con la etapa pecuaria; las seis barras son los criterios. Elegí una celda para comparar el plan fijo con el adaptativo.'),
    margen(claveMatriz(maxV)),
    h('div', { class: 'matriz', role: 'group', 'aria-label': 'Resultado de cada estrategia en cada escenario' },
      h('div', { class: 'mz-f cab' }, h('div', {}, 'Escenario'), VAR.map(([k, n]) => h('div', {}, h('span', { class: 'mz-largo' }, h('span', { class: 'ep ' + (k === 'A200' ? 'A' : k), style: `background:${COLV[k]}`, 'aria-hidden': 'true' }, k === 'A200' ? 'A' : k), ' ', n), h('span', { class: 'mz-corto' }, k === 'A200' ? 'A 200 mil' : k)))),
      filas), det,
    h('p', { class: 'chico' }, 'Criterios, en el orden de las barras: dentro del presupuesto; VAN monetario positivo; VAN económico positivo; reglas productivas; balance de tierra; transferencias sostenidas dentro del horizonte.')));

  // ---------------- exposición: capital y valor
  el.append(bloque('exposicion', 'Cuánto capital pide cada escenario y cuánto valor deja',
    prosa('Cada punto es un escenario. A la derecha de la línea vertical el escenario pide más efectivo que el presupuesto autorizado. Debajo de la línea de cero el VAN económico es negativo. El punto con anillo es el caso central.'),
    dispersion(D)));

  // ---------------- riesgos principales
  const lista = [
    ['Guadua', 'Rendimiento, unidad comercial, precio de USD 7 y comprador sin probar.', `Validaciones antes de ampliar la plantación y antes de la planta de preservado. Con caña a USD 5, el VAN económico de A queda en ${usd(precio(D, 'A', 'precio_cana_5').e20)} con la regla de crecimiento.`, 'guadua'],
    ['Mercado de carnes', 'Participación en el mercado, precio del pollo y compradores de chorizo. No se pueden observar antes de 2036.', `La regla de crecimiento no ejecuta la etapa pecuaria de A o B si pierde valor. No la ejecuta en ${noEjec(D, 'A')} escenarios de A y ${noEjec(D, 'B')} de B. C decide en 2027, antes de observar el mercado.`, 'estrategias'],
    ['Venta de cerdo en pie', 'C vende cerdos en pie de 2029 a 2034, antes de tener camal y chorizo. No hay compradores confirmados ni precios cotizados para esa venta.', 'Validar compradores y precio del cerdo en pie antes de comprar la primera cerda, a fines de 2027.', 'implementacion'],
    ['Cría bovina en el lote anexado', `El lote anexado de 11 ha no tiene relevamiento de superficie aprovechable, agua, pastoreo ni capacidad de carga. El rodeo pide unos ${fmt(D.props.C.rodeo.jornales[24])} jornales por año en régimen y cubre ${pct(D.props.C.rodeo.auto_37_51, 0)} de la carne vacuna de la casa entre 2037 y 2051.`, 'Relevar el lote en el primer semestre de 2027, antes de las obras de 2028, y registrar los jornales del rodeo antes de la decisión de fines de 2031 sobre la mejora de pasturas. La variante de C sin cría bovina está entre las alternativas.', 'estrategias'],
    ...canaC(D),
    ['Régimen tributario', 'El caso central no incluye impuesto a la renta. Con una renta de 25 %, el VAN económico de las tres estrategias es negativo.', 'Dictamen tributario antes de la primera venta. Es la primera validación del plan.', 'implementacion'],
    ['Faena porcina', 'La tarifa de USD 8 por cerdo es un supuesto del modelo. Las tarifas públicas de camales de la región van de USD 3 por cerdo a USD 13,35 (2,77 % del salario básico unificado).', 'El escenario con USD 13,35 está entre los 23 evaluados. Hay que cotizar con el camal antes de la etapa pecuaria.', 'implementacion'],
    ['Sitio de granjas y bosque', 'El sitio sur-sudeste tiene bosque. No hay autorización de la Orden ni permiso ambiental. El segundo sitio de cerdos de C se construye en 2039, recibe madres desde 2040 y va junto a los galpones, en una zona con bosque.', 'La Orden decide antes de la primera obra de granjas: a fines de 2027 con C, antes de 2036 con A o B. Sin sitio autorizado no hay granjas.', 'predio'],
    ['Permisos sanitarios', 'Las exenciones de distancia de Agrocalidad para granjas del mismo propietario deben confirmarse por escrito.', 'Consulta a Agrocalidad con la ubicación definida. Los permisos pendientes no son autorizaciones.', 'implementacion'],
    ['Choques imprevistos', 'Pérdida de un mes de pollo, seis meses sin vender cerdo o un año sin tilapia.', 'En los tres choques evaluados las tres estrategias llegan a transferencias sostenidas dentro del horizonte.', 'economia'],
    ['Costos e inversiones', 'Inversiones 10 % o 20 % más caras, costos 10 % más altos, maíz 20 % más caro, costos fijos nuevos.', presupuestoTxt(D), 'estrategias']];
  el.append(sensibilidades(D));
  el.append(bloque('principales', 'Riesgos principales y cómo se manejan',
    h('dl', { class: 'dl-filas riesgos' }, lista.flatMap(([t, q, m, r]) => [h('dt', {}, t), h('dd', {}, h('p', {}, q), h('p', {}, h('b', { style: 'font-family:var(--sans);font-size:var(--t2)' }, 'Manejo. '), m), h('a', { href: ruta(r), class: 'chico' }, 'Ver más'))])),
    siguiente(['Guadua', 'Sensibilidad de rendimiento y maduración', 'guadua'], ['Implementación', 'Validaciones y calendario', 'implementacion'], ['Estrategias', 'Comparar las tres estrategias', 'estrategias'])));
}

// criterio que más se rompe en cada estrategia, con la política adaptativa
function debil(D, k) {
  const c = D.escenarios.resumen[k].cumplen, L = D.escenarios.criterios, min = Math.min(...L.map(x => c[x.k])), d = L.filter(x => c[x.k] === min);
  const nm = x => ({ presupuesto: 'quedar dentro del presupuesto', van_monetario: 'el VAN monetario positivo', van_economico: 'el VAN económico positivo' }[x.k] || x.n.toLowerCase());
  return `En ${k} el criterio que más se rompe es ${d.map(nm).join(' y ')}: se cumple en ${min} de 23.`;
}

// presupuesto en los 23 escenarios: A con USD 200.000 y C
function presupuestoTxt(D) {
  const R = D.escenarios.resumen, res = D.escenarios.resultados, n = D.escenarios.lista.length;
  const fuera = k => D.escenarios.lista.filter(e => !res[k][e.k].criterios.presupuesto);
  if (!fuera('A200').length && !fuera('C').length) return `A con USD 200.000 y C quedan dentro de su presupuesto en los ${n} escenarios.`;
  return [['A200', 'A con USD 200.000'], ['C', 'C']].map(([k, nm]) => { const f = fuera(k);
    return f.length ? `${nm} queda dentro de su presupuesto en ${n - f.length} de los ${n} escenarios; ${f.map(e => `con ${e.nombre.toLowerCase()} necesita ${usd(res[k][e.k].adaptativa.ext)}, ${usd(res[k][e.k].adaptativa.ext - 200000)} por encima`).join('; ')}.` : `${nm} queda dentro de su presupuesto en los ${n} escenarios.`; }).join(' ');
}

// plan fijo y plan adaptativo por criterio, en pequeños múltiplos por estrategia
function pesas(D) {
  const E = D.escenarios, R = E.resumen, crit = [...E.criterios.map(c => ({ k: c.k, n: c.n })), { k: 'todos', n: 'Todos los criterios a la vez' }];
  const val = (k, c, fijo) => c === 'todos' ? (fijo ? R[k].plan_fijo_todos : R[k].cumplen_todos) : (fijo ? R[k].plan_fijo[c] : R[k].cumplen[c]);
  const FA = 46, FE = 30;
  const mejora = ['A', 'B'].every(k => R[k].cumplen_todos > R[k].plan_fijo_todos);
  return figura({ titulo: `${mejora ? 'Con la regla de crecimiento, A y B cumplen más criterios' : 'La regla de crecimiento cambia poco los criterios que cumplen A y B'}. En C la regla no cambia el plan. A con USD 200.000 llega a ${R.A200.cumplen_todos} de 23 escenarios`,
    bajada: 'Escenarios que cumplen cada criterio, de 23. Círculo vacío: plan fijo. Círculo lleno: plan adaptativo.',
    leyenda: [{ t: 'Plan fijo', color: T.tinta, tipo: 'hueco' }, { t: 'Plan adaptativo', color: T.tinta, tipo: 'punto' }],
    datos: { cols: ['Criterio', ...VAR.flatMap(([, n]) => [n + ', fijo', n + ', adaptativo'])], filas: crit.map(c => [c.n, ...VAR.flatMap(([k]) => [val(k, c.k, true), val(k, c.k, false)])]) },
    fuente: 'Fuente: modelo del proyecto, 23 escenarios adversos.', alto: w => w < 760 ? 4 * (crit.length * FA + 40) : crit.length * FE + 54 },
  ({ svg, w }) => {
    const angosto = w < 760, lab = angosto ? 0 : Math.min(250, w * .24), gap = 24, pw = angosto ? w : (w - lab - gap * 3) / 4;
    VAR.forEach(([k, n], i) => {
      const cx = angosto ? 0 : lab + i * (pw + gap), cy = angosto ? i * (crit.length * FA + 40) : 0, c = COLV[k], fh = angosto ? FA : FE;
      const x = scaleLinear().domain([0, 23]).range([cx + 6, cx + pw - 26]);
      svg.append(s('text', { x: cx, y: cy + 14, 'font-size': 15, 'font-weight': 600, fill: T.tinta }, n));
      svg.append(s('text', { class: 'g-et', x: x(23), y: cy + 14, 'text-anchor': 'middle' }, '23'));
      crit.forEach((cr, j) => { const y = cy + (angosto ? 52 : 40) + j * fh, f = val(k, cr.k, true), a = val(k, cr.k, false);
        if (cr.k === 'todos') svg.append(s('line', { x1: angosto ? cx : (i === 0 ? 0 : cx), x2: cx + pw, y1: y - fh / 2, y2: y - fh / 2, stroke: T.tinta3 }));
        if (angosto || i === 0) svg.append(s('text', { x: angosto ? cx : 0, y: angosto ? y - 10 : y + 4, 'font-size': 13, fill: cr.k === 'todos' ? T.tinta : T.tinta2, 'font-weight': cr.k === 'todos' ? 600 : 400 }, cr.n));
        svg.append(s('line', { x1: x(0), x2: x(23), y1: y, y2: y, stroke: T.piedra2 }));
        svg.append(s('line', { x1: x(f), x2: x(a), y1: y, y2: y, stroke: c, 'stroke-width': 3 }));
        svg.append(s('circle', { cx: x(f), cy: y, r: 5, fill: T.papel, stroke: c, 'stroke-width': 2 }));
        svg.append(s('circle', { cx: x(a), cy: y, r: 5.5, fill: c, stroke: T.papel, 'stroke-width': 1.5 }));
        svg.append(s('text', { x: x(Math.max(a, f)) + 10, y: y + 4, 'font-size': 13, 'font-weight': 600, fill: T.tinta }, String(a))); });
    });
  });
}

// qué decide la regla en 2036
function decisiones(D) {
  const R = D.escenarios.resumen, ks = ['Se ejecuta', 'Se posterga', 'No se ejecuta'];
  const cuenta = (k, d) => Object.entries(R[k].decisiones).filter(([x]) => DEC(x) === d).reduce((s2, [, n]) => s2 + n, 0);
  const pos = k => cuenta(k, 'Se posterga');
  return figura({ titulo: `La regla ejecuta las granjas en ${cuenta('A', 'Se ejecuta')} escenarios de A${pos('A') ? ` y las posterga en ${pos('A')}` : ''}; en B las ejecuta en ${cuenta('B', 'Se ejecuta')}${pos('B') ? ` y las posterga en ${pos('B')}` : ''}. En C las ejecuta en ${cuenta('C', 'Se ejecuta') === 23 ? 'los 23' : cuenta('C', 'Se ejecuta')}`,
    bajada: 'Decisión de la regla de crecimiento, en número de escenarios de 23. A y B deciden en 2036; C decide a fines de 2027.', alto: 4 * 34 + 16,
    leyenda: ks.map(d => ({ t: d, color: DEC_COL[d] })),
    datos: { cols: ['Decisión', ...VAR.map(v => v[1])], filas: ks.map(d => [d, ...VAR.map(([k]) => cuenta(k, d))]) }, fuente: 'Fuente: modelo del proyecto, 23 escenarios adversos.' },
  ({ svg, w, tip }) => {
    const lab = w < 560 ? 148 : 170, x = scaleLinear().domain([0, 23]).range([lab, w - 4]);
    VAR.forEach(([k, n], i) => { const y = 6 + i * 34; let a = 0;
      svg.append(s('text', { x: 0, y: y + 15, 'font-size': 15, fill: T.tinta }, n));
      ks.forEach(d => { const v = cuenta(k, d); if (!v) return; const x0 = x(a), x1 = x(a + v);
        const r = s('rect', { x: x0, y, width: Math.max(1, x1 - x0 - 2), height: 22, fill: DEC_COL[d] });
        r.addEventListener('mousemove', () => tip.mostrar(`<b>${n}</b>${d}: ${v} escenarios`, x0 + (x1 - x0) / 2, y)); r.addEventListener('mouseleave', () => tip.ocultar());
        svg.append(r);
        if (x1 - x0 > 24) svg.append(s('text', { x: x0 + 7, y: y + 16, 'font-size': 13, 'font-weight': 600, fill: d === 'No se ejecuta' ? T.tinta : '#fff', 'pointer-events': 'none' }, String(v)));
        a += v; }); });
  });
}

function claveMatriz(maxV) {
  const paso = [-1, -.5, 0, .5, 1].map(t => t * maxV);
  return h('div', {},
    h('p', {}, h('b', {}, 'Fondo. '), 'VAN económico, de negativo a positivo.'),
    h('div', { style: 'display:flex;gap:2px;margin:0 0 4px' }, paso.map(v => h('i', { style: `display:block;flex:1;height:14px;background:${tinte(v, maxV)}` }))),
    h('div', { style: 'display:flex;justify-content:space-between;margin:0 0 var(--e3)' }, h('span', {}, miles(-maxV)), h('span', {}, '0'), h('span', {}, miles(maxV))),
    h('p', {}, h('b', {}, 'Círculo. '), 'Lleno: la etapa pecuaria se ejecuta. Medio: se posterga. Vacío: no se ejecuta.'),
    h('p', {}, h('b', {}, 'Barras. '), 'Llenas: cumple el criterio. Con borde rojo: no lo cumple.'));
}

function detalle(D, k, eK) {
  const E = D.escenarios, x = E.resultados[k][eK], esc = eK === 'central' ? { nombre: 'Caso central', grupo_n: '', observable: true } : E.lista.find(e => e.k === eK);
  const fi = x.fijo, ad = x.adaptativa, n = VAR.find(v => v[0] === k)[1];
  const fila = (t, f, fmtF) => [t, fmtF(f(fi)), fmtF(f(ad))];
  return h('div', { class: 'mz-det' }, h('p', { class: 'rotulo' }, `${n}${esc.grupo_n ? ', ' + esc.grupo_n.toLowerCase() : ''}`), h('h3', {}, esc.nombre),
    h('p', {}, `La regla de crecimiento: ${DECL(x.decision).toLowerCase()}.${esc.observable ? '' : ' Es un supuesto que no se puede observar antes de 2036: la regla decide sin saberlo.'}`),
    h('div', { class: 'cols2' },
      tabla([{ t: '' }, { t: 'Plan fijo', n: 1 }, { t: 'Plan adaptativo', n: 1 }], [
        fila('Efectivo externo', z => z.ext, usd), fila('VAN económico', z => z.e20, usd), fila('VAN monetario de la explotación', z => z.vancj, usd), fila('Transferencia de régimen', z => z.treg, usd),
        fila('Cobertura de régimen', z => z.cobT, pct), fila('Primera transferencia', z => z.prim, String), fila('Transferencias sostenidas desde', z => z.prims, v => v ? String(v) : 'fuera del horizonte'), fila('Empleo, puestos', z => z.emp, v => fmt(v, 1))],
        { caption: 'Plan fijo y plan adaptativo' }),
      h('div', {}, h('p', { class: 'rotulo' }, 'Criterios con el plan adaptativo'), h('ul', { class: 'crit-l' }, E.criterios.map(c => h('li', {}, estado(x.criterios[c.k] ? 'si' : 'falla', c.n),
        x.criterios_fijo[c.k] !== x.criterios[c.k] ? h('span', { class: 'chico' }, x.criterios_fijo[c.k] ? ' Con el plan fijo sí se cumple.' : ' Con el plan fijo no se cumple.') : null))))));
}

// exposición: efectivo externo y VAN económico de cada escenario
function dispersion(D) {
  const E = D.escenarios, L = E.lista;
  const todos = VAR.flatMap(([k]) => [...L.map(e => E.resultados[k][e.k].adaptativa), E.resultados[k].central.adaptativa]);
  const xmax = 240000, ymin = Math.min(...todos.map(a => a.e20)), ymax = Math.max(...todos.map(a => a.e20));
  return figura({ titulo: `Con más presupuesto el capital pedido crece. El VAN económico de C queda negativo en ${L.length - E.resumen.C.cumplen.van_economico} de ${L.length} escenarios`,
    bajada: 'Efectivo externo (horizontal) y VAN económico (vertical) de cada escenario, plan adaptativo, en dólares. Lleno: cumple todos los criterios.',
    datos: { cols: ['Escenario', ...VAR.flatMap(([, n]) => [n + ', efectivo externo', n + ', VAN económico'])], filas: [['Caso central', ...VAR.flatMap(([k]) => [E.resultados[k].central.adaptativa.ext, E.resultados[k].central.adaptativa.e20])], ...L.map(e => [e.nombre, ...VAR.flatMap(([k]) => [E.resultados[k][e.k].adaptativa.ext, E.resultados[k][e.k].adaptativa.e20])])] },
    fuente: 'Fuente: modelo del proyecto, 23 escenarios adversos.', alto: w => w < 760 ? 2 * 250 + 30 : 270 },
  ({ svg, w, tip }) => {
    const angosto = w < 760, cols = angosto ? 2 : 4, gap = 22, pw = (w - gap * (cols - 1)) / cols, ph = 230;
    VAR.forEach(([k, n, tope], i) => {
      const cx = (i % cols) * (pw + gap), cy = Math.floor(i / cols) * (ph + 30), c = COLV[k];
      const x = scaleLinear().domain([0, xmax]).range([cx + 4, cx + pw - 8]), y = scaleLinear().domain([ymin, ymax]).nice(4).range([cy + ph - 24, cy + 46]);
      svg.append(s('text', { x: cx, y: cy + 14, 'font-size': 15, 'font-weight': 600, fill: T.tinta }, n));
      y.ticks(4).forEach(v => { svg.append(s('line', { x1: cx, x2: cx + pw, y1: y(v), y2: y(v), stroke: v === 0 ? T.tinta : T.piedra2 }));
        if (i % cols === 0) svg.append(s('text', { class: 'g-et', x: cx, y: y(v) - 4 }, miles(v))); });
      svg.append(s('line', { class: 'g-ref', x1: x(tope), x2: x(tope), y1: cy + 24, y2: cy + ph - 24 }));
      const der = x(tope) > cx + pw * .6;
      svg.append(s('text', { class: 'g-et', x: x(tope) + (der ? -5 : 5), y: cy + 34, 'text-anchor': der ? 'end' : 'start' }, `presupuesto ${miles(tope)}`));
      [0, 100000, 200000].forEach(v => svg.append(s('text', { class: 'g-et', x: x(v), y: cy + ph - 6, 'text-anchor': v === 0 ? 'start' : 'middle' }, v ? miles(v) : '0')));
      [...L.map(e => ({ e, r: E.resultados[k][e.k] })), { e: { nombre: 'Caso central' }, r: E.resultados[k].central, central: true }].forEach(({ e, r, central }) => {
        const a = r.adaptativa, ok = Object.values(r.criterios).every(Boolean);
        const dot = s('circle', { cx: x(a.ext), cy: y(a.e20), r: central ? 6 : 5, fill: ok ? c : T.papel, stroke: c, 'stroke-width': 1.75, 'fill-opacity': ok ? .85 : 1 });
        dot.addEventListener('mousemove', () => tip.mostrar(`<b>${e.nombre}</b>${n}<div class="f"><span>Efectivo externo</span><span>${usd(a.ext)}</span></div><div class="f"><span>VAN económico</span><span>${usd(a.e20)}</span></div><div>${ok ? 'Cumple todos los criterios' : 'No cumple todos los criterios'}</div>`, x(a.ext), y(a.e20)));
        dot.addEventListener('mouseleave', () => tip.ocultar()); svg.append(dot);
        if (central) { svg.append(s('circle', { cx: x(a.ext), cy: y(a.e20), r: 10, fill: 'none', stroke: T.tinta, 'stroke-width': 1 }));
          const izq = x(a.ext) + 14 + ancho('caso central', 13) > cx + pw; svg.append(s('text', { class: 'g-anot', x: x(a.ext) + (izq ? -14 : 14), y: y(a.e20) - 8, 'text-anchor': izq ? 'end' : 'start' }, 'caso central')); } });
    });
  });
}

const noEjec = (D, k) => Object.entries(D.escenarios.resumen[k].decisiones).filter(([x]) => x.startsWith('no se ejecuta')).reduce((s2, [, n]) => s2 + n, 0);
const precio = (D, v, e) => D.guadua.precios.filas.find(x => x.variante === v && x.escenario === e).adaptativa;

// ---------------- las configuraciones elegidas frente a los mismos 23 escenarios, con la regla de crecimiento
function matrizSeis(D) {
  const L = D.escenarios.lista, CR = D.escenarios.criterios;
  const MET = [
    { k: 'todos', t: 'Criterios', n: 'criterios cumplidos, de 6' },
    { k: 'ext', t: 'Efectivo externo', n: 'efectivo externo', usd: true },
    { k: 'e20', t: 'VAN económico', n: 'VAN económico', usd: true },
    { k: 'bind', t: 'Beneficio institucional', n: 'beneficio institucional descontado', usd: true }];
  let met = 'todos', modo = 'valores';
  const ordenG = [...new Set(L.map(e => e.grupo_n))];
  const filasEsc = [{ k: 'central', nombre: 'Caso central', grupo_n: '' }, ...ordenG.flatMap(g => L.filter(e => e.grupo_n === g))];
  const celda = (D, k, eK) => { const x = cfgE(D, k)[eK], cr = x.criterios, ok = CR.filter(c => cr[c.k]).length, falla = CR.filter(c => !cr[c.k]).map(c => c.n.toLowerCase());
    if (met === 'todos') return h('td', { class: 'n mz6' + (ok === CR.length ? ' ok' : ''), style: `--fam:${esAmp(k) ? COLA[k[0]] : COLP[k[0]]}`, title: falla.length ? 'No cumple: ' + falla.join(', ') : 'Cumple los seis criterios' },
      ok === CR.length ? 'cumple' : `${ok} de 6`);
    const v = x.adaptativa[met], tope = cfgP(D, k).tope, pasa = met === 'ext' && v > tope + .5;
    return h('td', { class: 'n' + (pasa ? ' excede' : '') + (met !== 'ext' && v < 0 ? ' negativo' : ''), title: pasa ? `Pasa el presupuesto de ${usd(tope)}` : null }, usd(v)); };
  const cont = h('div');
  const pintar = () => cont.replaceChildren(siguiendo(sel => {
    const M = MET.find(x => x.k === met);
    if (modo === 'dif' && met !== 'todos') {
      const fams = famDe(sel);
      const tb = h('tbody', {}, filasEsc.flatMap((e, i) => { const fila = h('tr', {}, h('th', { scope: 'row' }, e.nombre), fams.map(p => { const o = cfgE(D, p)[e.k].adaptativa[met], a = cfgE(D, p + 'a')[e.k].adaptativa[met], d = a - o, m = esMarginal(d, o, 'usd');
        return h('td', { class: 'n dif' + (m ? ' igual' : '') }, m ? 'prácticamente igual' : difTxt(d, 'usd')); }));
        return i > 0 && e.grupo_n !== filasEsc[i - 1].grupo_n ? [h('tr', { class: 'grupo' }, h('td', { colspan: fams.length + 1 }, e.grupo_n)), fila] : [fila]; }));
      return [h('div', { class: 'tabla-env cmp-env', tabindex: 0, role: 'region', 'aria-label': 'Ampliada menos original por escenario' }, h('table', { class: 'tabla cmp-tabla' }, h('caption', {}, `${M.n.replace(/^./, c => c.toUpperCase())}: ampliada menos original en cada escenario, con la regla de crecimiento`),
        h('thead', {}, h('tr', { class: 'cmp-vh' }, h('th', { scope: 'col' }, 'Escenario'), fams.map(p => h('th', { scope: 'col', class: 'n', style: `border-top:3px solid ${COLP[p]}` }, `${p}: ampliada menos original`)))), tb)),
        h('p', { class: 'chico' }, 'Prácticamente igual: la diferencia queda dentro del umbral de materialidad, el mayor entre USD 1.000 y el 1 % del valor de la original.')];
    }
    const tb = h('tbody', {}, filasEsc.flatMap((e, i) => { const fila = h('tr', {}, h('th', { scope: 'row' }, e.nombre), sel.map(k => celda(D, k, e.k)));
      return i > 0 && e.grupo_n !== filasEsc[i - 1].grupo_n ? [h('tr', { class: 'grupo' }, h('td', { colspan: sel.length + 1 }, e.grupo_n)), fila] : [fila]; }));
    const res = [
      ['Escenarios en que cumple los seis criterios', k => `${cfgR(D, k).cumplen_todos} de 23`],
      ['Escenarios dentro del presupuesto', k => `${cfgR(D, k).cumplen.presupuesto} de 23`],
      ['Escenarios con VAN económico positivo', k => `${cfgR(D, k).cumplen.van_economico} de 23`],
      ['Efectivo externo máximo', k => usd(cfgR(D, k).ext_max)]];
    const tf = h('tbody', { class: 'mz6-res' }, h('tr', { class: 'grupo' }, h('td', { colspan: sel.length + 1 }, 'Resumen de los 23 escenarios')), res.map(([n, f]) => h('tr', {}, h('th', { scope: 'row' }, n), sel.map(k => h('td', { class: 'n' }, f(k))))));
    return [h('div', { class: 'tabla-env cmp-env', tabindex: 0, role: 'region', 'aria-label': 'Configuraciones frente a los escenarios' },
      h('table', { class: 'tabla cmp-tabla mz6-t' }, h('caption', {}, `${M.n.replace(/^./, c => c.toUpperCase())} en cada escenario, con la regla de crecimiento`), cabecera(sel, 'Escenario'), tb, tf)),
      h('p', { class: 'chico' }, met === 'todos' ? 'Cumple: los seis criterios a la vez. Si no, cuántos de los seis cumple; al pasar el puntero se ven los que fallan. Criterios: presupuesto, VAN monetario, VAN económico, reglas productivas, balance de tierra y transferencias sostenidas.'
        : met === 'ext' ? 'En rojo, los escenarios en que la configuración pasa su presupuesto.' : 'En rojo, los valores negativos.')];
  }));
  pintar();
  const segModo = seg([{ k: 'valores', t: 'Valores' }, { k: 'dif', t: 'Ampliada menos original' }], modo, k => { modo = k; pintar(); }, 'Modo de la tabla');
  return bloque('matriz-seis', 'Las configuraciones frente a los mismos 23 escenarios',
    prosa('Cada fila es un escenario adverso y cada columna una configuración. Las seis enfrentan los mismos escenarios, con la misma regla de crecimiento. La tabla compara el cumplimiento de los criterios, el efectivo externo y la rentabilidad.'),
    selectorCmp({ pegado: true }),
    h('div', { class: 'controles' }, h('label', {}, 'Medida'), seg(MET.map(x => ({ k: x.k, t: x.t })), met, k => { met = k; pintar(); }, 'Medida de la matriz'), h('label', {}, 'Ver'), segModo),
    cont);
}
