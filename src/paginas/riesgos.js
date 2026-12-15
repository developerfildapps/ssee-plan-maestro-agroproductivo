import { h, fmt, usd, pct, state, ruta, PROPS, COLP, cabecera, bloque, tabla, aviso, mas, p as P, lista, tabs } from '../util.js';
import { enVista, siguiente } from './comun.js';

const VAR = [['A', 'A'], ['B', 'B'], ['C', 'C'], ['A200', 'A con USD 200.000']];
const DEC = d => d.startsWith('se ejecuta') ? 'Se ejecuta' : d.startsWith('se posterga') ? 'Se posterga' : 'No se ejecuta';
const DECL = d => d.startsWith('se posterga') ? 'Se posterga ' + d.slice(12) : DEC(d);

export function render(el, { D }) {
  const E = D.escenarios, R = E.resumen, crit = E.criterios;
  el.append(cabecera('Riesgos', 'Qué pasa si algo sale peor',
    'Cada estrategia se calculó de nuevo con 23 escenarios adversos. Cada escenario cambia un solo supuesto: la guadua rinde menos, el mercado compra menos, las inversiones cuestan más, aparece un impuesto o un choque imprevisto.'));
  el.append(bloque('leer', 'Cómo leer estos resultados', lista([
    'Los escenarios no son probabilidades. Muestran qué tan lejos puede ir un supuesto antes de que la estrategia deje de cumplir un criterio.',
    'Plan fijo: la explotación sigue el calendario central pase lo que pase. Plan adaptativo: en 2036, antes de julio y de los primeros pagos de la etapa, la regla de crecimiento decide si ejecuta, posterga o no ejecuta la etapa pecuaria con lo que ya se observó. Si no la ejecuta, se eliminan las obras, rutas de reparto y costos que solo servían a esa etapa; lo ya pagado se conserva.',
    'Que una estrategia sea factible en el modelo no prueba que lo sea en el terreno ni ante Agrocalidad. El modelo verifica su balance de tierra y sus reglas productivas; la ubicación de obras y los permisos se validan aparte.',
    'Los criterios se evalúan por separado. Una estrategia puede quedar dentro del presupuesto y tener VAN económico negativo en el mismo escenario.',
    'Los precios de la caña a USD 6 y USD 5 forman un conjunto aparte, en la página de guadua. No se suman a estos 23.'])));

  el.append(bloque('resumen', 'Cuántos escenarios cumple cada estrategia',
    tabla([{ t: 'Criterio' }, ...VAR.map(([, n]) => ({ t: n, n: 1 }))],
      [...crit.map(c => [c.n, ...VAR.map(([k]) => `${R[k].cumplen[c.k]} (${R[k].plan_fijo[c.k]})`)]), ['Todos los criterios a la vez', ...VAR.map(([k]) => `${R[k].cumplen_todos} (${R[k].plan_fijo_todos})`)]],
      { total: true, caption: 'Escenarios que cumplen cada criterio, de 23. Plan adaptativo y, entre paréntesis, plan fijo' }),
    tabla([{ t: 'Decisión de la regla en 2036' }, ...VAR.map(([, n]) => ({ t: n, n: 1 }))], ['Se ejecuta', 'Se posterga', 'No se ejecuta'].map(d => [d, ...VAR.map(([k]) => String(Object.entries(R[k].decisiones).filter(([x]) => DEC(x) === d).reduce((s, [, n]) => s + n, 0)))]), { caption: 'Qué decide la regla de crecimiento en los 23 escenarios' }),
    tabla([{ t: 'Rango en los 23 escenarios' }, ...VAR.map(([, n]) => ({ t: n, n: 1 }))], [
      ['Efectivo externo máximo', ...VAR.map(([k]) => usd(R[k].ext_max))], ['Cobertura de régimen mínima', ...VAR.map(([k]) => pct(R[k].cob_min))], ['Cobertura de régimen máxima', ...VAR.map(([k]) => pct(R[k].cob_max))]], { caption: 'Plan adaptativo' }),
    aviso('ok', h('b', {}, 'A con USD 200.000. '), `La misma explotación que A, con un presupuesto autorizado de USD 200.000, cumple todos los criterios en ${R.A200.cumplen_todos} de los 23 escenarios. A, B y C los cumplen en ${R.A.cumplen_todos}, ${R.B.cumplen_todos} y ${R.C.cumplen_todos}.`)));

  // detalle
  const t = tabs(VAR.map(([k, n]) => ({ k, t: n, render: c => c.append(detalle(D, k)) })));
  el.append(bloque('detalle', 'Escenario por escenario', P('Elegí la estrategia. ✓ cumple el criterio; ✗ no lo cumple. Valores del plan adaptativo.'), t.el,
    h('p', { class: 'peq mute' }, 'Criterios: P, dentro del presupuesto; VM, VAN monetario positivo; VE, VAN económico positivo; F, reglas productivas; T, balance de tierra; S, transferencias sostenidas dentro del horizonte.')));
  t.ir(state.p);

  el.append(bloque('principales', 'Riesgos principales y cómo se manejan',
    h('div', { class: 'grid2' },
      riesgo('Guadua', 'Rendimiento, unidad comercial, precio de USD 7 y comprador sin probar.', `Validaciones antes de ampliar la plantación y antes de la planta de preservado. Con caña a USD 5, el VAN económico de A queda en ${usd(precio(D, 'A', 'precio_cana_5').e20)} con la regla de crecimiento.`, 'guadua'),
      riesgo('Mercado de carnes', 'Participación en el mercado, precio del pollo y compradores de chorizo. No se pueden observar antes de 2036.', `La regla de crecimiento no ejecuta la etapa pecuaria si pierde valor. La regla no la ejecuta en ${noEjec(D, 'A')} escenarios de A, ${noEjec(D, 'B')} de B y ${noEjec(D, 'C')} de C.`, 'estrategias'),
      riesgo('Régimen tributario', 'El caso central no incluye impuesto a la renta. Con una renta de 25 %, el VAN económico de las tres estrategias es negativo.', 'Dictamen tributario antes de la primera venta. Es la primera validación del plan.', 'implementacion'),
      riesgo('Faena porcina', 'La tarifa de USD 8 por cerdo es un supuesto del modelo. Las tarifas públicas de camales de la región van de USD 3 por cerdo a USD 13,35 (2,77 % del salario básico unificado).', 'El escenario con USD 13,35 está entre los 23 evaluados. Hay que cotizar con el camal antes de la etapa pecuaria.', 'implementacion'),
      riesgo('Sitio de granjas y bosque', 'El sitio sur-sudeste tiene bosque. No hay autorización de la Orden ni permiso ambiental.', 'La Orden decide antes de 2036. Sin sitio autorizado no hay etapa pecuaria.', 'predio'),
      riesgo('Permisos sanitarios', 'Las exenciones de distancia de Agrocalidad para granjas del mismo propietario deben confirmarse por escrito.', 'Consulta a Agrocalidad con la ubicación definida. Los permisos pendientes no son autorizaciones.', 'implementacion'),
      riesgo('Choques imprevistos', 'Pérdida de un mes de pollo, seis meses sin vender cerdo o un año sin tilapia.', 'En los tres choques evaluados las tres estrategias llegan a transferencias sostenidas dentro del horizonte.', 'economia'),
      riesgo('Costos e inversiones', 'Inversiones 10 % o 20 % más caras, costos 10 % más altos, maíz 20 % más caro, costos fijos nuevos.', 'El respaldo de presupuesto de A con USD 200.000 o de C cubre estos desvíos.', 'estrategias')),
    siguiente(['Guadua', 'Sensibilidad de rendimiento y maduración', 'guadua'], ['Implementación', 'Validaciones y calendario', 'implementacion'], ['Estrategias', 'Comparar el respaldo de cada estrategia', 'estrategias'])));
}
function detalle(D, k) {
  const E = D.escenarios, Rk = E.resultados[k], Cs = E.criterios.map(c => c.k), abrev = ['P', 'VM', 'VE', 'F', 'T', 'S'];
  const grupos = {}; E.lista.forEach(e => (grupos[e.grupo_n] = grupos[e.grupo_n] || []).push(e));
  const filas = [];
  const fila = (n, x, id) => { const ad = x.adaptativa, cr = x.criterios;
    return { c: [h('span', { id: id ? 'esc-' + id : null }, n), DECL(x.decision), usd(ad.ext), usd(ad.e20), usd(ad.treg), pct(ad.cobT), ...Cs.map(c => h('span', { class: cr[c] ? 'si' : 'no', 'aria-label': cr[c] ? 'cumple' : 'no cumple' }, cr[c] ? '✓' : '✗'))] }; };
  filas.push(fila('Caso central', Rk.central));
  Object.entries(grupos).forEach(([g, es]) => { filas.push({ grupo: g }); es.forEach(e => filas.push(fila(e.nombre + (e.observable ? '' : ' *'), Rk[e.k], e.k))); });
  return h('div', {}, tabla([{ t: 'Escenario' }, { t: 'Etapa pecuaria' }, { t: 'Efectivo externo', n: 1 }, { t: 'VAN económico', n: 1 }, { t: 'Transferencia de régimen', n: 1 }, { t: 'Cobertura', n: 1 }, ...abrev.map(a => ({ t: a, n: 1 }))], filas, { caption: 'Resultado de cada escenario', cls: 'mat' }),
    h('p', { class: 'peq mute' }, '* Supuesto que no se puede observar antes de la decisión de 2036: la regla decide sin saberlo.'));
}
const noEjec = (D, k) => Object.entries(D.escenarios.resumen[k].decisiones).filter(([x]) => x.startsWith('no se ejecuta')).reduce((s, [, n]) => s + n, 0);
const precio = (D, v, e) => D.guadua.precios.filas.find(x => x.variante === v && x.escenario === e).adaptativa;
const riesgo = (t, q, m, r) => h('div', { class: 'tarjeta' }, h('h3', {}, t), P(q), h('p', {}, h('b', {}, 'Manejo. '), m), h('a', { href: ruta(r) }, 'Ver más'));
