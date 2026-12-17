import { h, s, fmt, usd, pct, ruta, ANIOS, apertura, bloque, mas, prosa, margen, nota, listaReglada, lista } from '../util.js';
import { columnas, T } from '../graf.js';
import { siguiente } from './comun.js';

export function render(el, { D }) {
  const M = D.meta, dm = D.demografia, pa = dm.param, an = dm.central.anual;
  el.append(apertura('El proyecto', 'La institución, su necesidad y sus recursos',
    'Antes de las cifras: quién es la Orden, cuánto gasta la comunidad del seminario, con qué cuenta para producir y qué límites se fijó.'));

  el.append(bloque('institucion', 'La institución',
    prosa('La Orden de San Elías forma sacerdotes en el Seminario de Pedro Pablo Gómez, en el sitio San Plácido, parroquia Pedro Pablo Gómez, cantón Jipijapa, provincia de Manabí, Ecuador. El seminario está dentro de un predio propio.',
      `Hoy viven en el seminario ${pa.seminaristas0} seminaristas y ${pa.padres} padres. La Orden prevé el ingreso de ${pa.ingreso} seminaristas por año y una formación de ${pa.duracion} años.`)));

  const gasto = M.gasto_serie, pers = ANIOS.map((a, k) => an.seminaristas[k] + an.padres[k]);
  const kEst = gasto.findIndex((v, k) => k > 0 && gasto.slice(k).every(x => Math.abs(x - gasto[24]) / gasto[24] < .02));
  el.append(bloque('necesidad', 'La necesidad: un gasto que crece',
    prosa(`La Orden estima un gasto de ${usd(pa.gasto_mes)} por persona y por mes durante ${pa.meses} meses: ${usd(pa.gasto_persona)} por persona y por año. En diciembre la casa queda vacía por vacaciones.`,
      `Con los ingresos previstos, la comunidad pasa de 20 personas a ${fmt(an.seminaristas[24] + an.padres[24])} en régimen, y el gasto anual de ${usd(M.gasto_actual)} a un promedio de ${usd(M.gasto_regimen)} entre 2042 y 2051.`),
    margen(h('p', {}, h('b', {}, 'Igual en las tres estrategias. '), 'El gasto depende de la comunidad, no de la estrategia que se elija.')),
    columnas({ titulo: `El gasto se estabiliza cuando se completan las nueve cohortes de formación${kEst > 0 ? ', desde ' + ANIOS[kEst] : ''}`, bajada: 'Gasto anual de la comunidad del seminario, en dólares por año. Igual para las tres estrategias.',
      series: [{ nombre: 'Gasto', valores: gasto, color: T.tinta }], fuente: 'Fuente: datos de la Orden y proyección demográfica del proyecto.',
      datos: { cols: ['Año', 'Gasto (USD)', 'Seminaristas', 'Padres'], filas: ANIOS.map((a, k) => [String(a), gasto[k], an.seminaristas[k], an.padres[k]]) },
      anotaciones: [{ anio: 2051, valor: gasto[24], texto: `${fmt(pers[24])} personas en régimen`, dy: 18, ancla: 'end' }], alto: 300 }),
    mas('Supuestos demográficos', lista(dm.supuestos))));

  el.append(bloque('recursos', 'Los recursos con que cuenta',
    h('dl', { class: 'dl-filas' },
      h('dt', {}, 'Tierra'), h('dd', {}, h('span', { class: 'dato' }, `${fmt(D.territorio.total_ha, 2)} ha, 7,3 de tierra abierta`),
        h('p', {}, `${fmt(D.territorio.total_ha, 2)} ha medidas en el levantamiento topográfico de 2025. La mayor parte es bosque, vegetación secundaria, laderas fuertes y riberas. La tierra abierta apta para cultivos anuales suma 7,3 ha: 1,9 ha de plano junto al núcleo, 4,4 ha de ladera abierta y 1,0 ha en el borde del bajo. A eso se suman 6,1 ha de vegetación secundaria del bloque norte con menos de 15°. El plan pone 6,0 ha en rotación anual.`),
        h('p', {}, 'La Orden suma un lote anexado de 11 ha, cercado e independiente, sin relevamiento. Solo la estrategia C lo usa, para la cría bovina. No forma parte de las superficies medidas.'),
        h('a', { href: ruta('predio'), class: 'chico' }, 'Ver el predio')),
      h('dt', {}, 'Agua'), h('dd', {}, h('span', { class: 'dato' }, 'Comprobada'),
        h('p', {}, 'La bomba existente de 2 HP llena en unas 3 horas dos tanques que suman 10.000 litros. El predio admite nuevas perforaciones y lo cruza un arroyo casi permanente.'),
        h('p', {}, 'El agua está comprobada. Lo que falta definir es dónde van los reservorios y la albarrada previstos.'),
        h('a', { href: ruta('produccion', { v: 'agua' }), class: 'chico' }, 'Ver el balance de agua')),
      h('dt', {}, 'Trabajo'), h('dd', {}, h('span', { class: 'dato' }, `${M.orden_personas} personas de la Orden, ${fmt(M.jornales_orden)} jornales por año`),
        h('p', {}, `${M.orden_personas} personas de la Orden trabajan en la explotación: ${fmt(M.jornales_orden)} jornales por año. Su trabajo se valora a ${usd(M.jornal)} por jornal, igual que el jornal contratado. No se lo considera gratuito ni ilimitado.`),
        h('p', {}, 'La transformación (preservado de caña, faena, chacinados, maní) y la venta usan personal contratado.')),
      h('dt', {}, 'Capital'), h('dd', {}, h('span', { class: 'dato' }, 'USD 100.000 o 200.000'),
        h('p', {}, 'La Orden decide cuánto autoriza: USD 100.000 para A o USD 200.000 para B o para C. El capital se aporta a medida que la explotación lo necesita, no todo al comienzo.'),
        h('a', { href: ruta('economia', { v: 'capital' }), class: 'chico' }, 'Ver cuándo aporta la Orden')))));

  el.append(bloque('limites', 'Los límites que se fijó la Orden',
    listaReglada([
      'El bosque del bloque sur se conserva. Solo el sitio de granjas, si la Orden lo autoriza, requeriría intervenir una parte.',
      'Todo lo que se vende es producción propia o transformación de producción propia. No hay compra y reventa.',
      'La caña que se usa en obras propias no se cuenta además como caña vendida.',
      'La mano de obra de la Orden tiene un costo y un tope. Los ahorros en alimentos no se cuentan como ingresos de dinero.',
      'La tecnificación no tiene como fin reemplazar trabajadores.']),
    nota('', 'El plan cubre una parte del gasto. Ninguna estrategia cubre todo: en régimen, A cubre ', pct(D.props.A.ind.cobT), ', B cubre ', pct(D.props.B.ind.cobT), ' y C cubre ', pct(D.props.C.ind.cobT), '.')));

  el.append(bloque('posibilidades', 'Qué permite el predio',
    h('dl', { class: 'dl-filas' }, [
      ['Guadua', 'Ocupa laderas fuertes, riberas y el bajo, donde no hay cultivos anuales. Da caña para vender preservada y para las obras propias.'],
      ['Cultivos y frutales', 'Maíz, arroz, maní, fréjol, plátano, yuca y frutales en la tierra abierta. Café bajo sombra y cacao con riego en la vegetación secundaria; en A y B, además, café con manejo técnico. Las tres usan 6,0 ha de vegetación secundaria del bloque norte en rotación anual: maní y descanso con abono verde en A y B, maní y maíz para las granjas en C.'],
      ['Huerta, apicultura y tilapia', 'Huerta con riego para el seminario, colmenas en el borde del bosque y estanques de tilapia en el bajo.'],
      ['Granjas condicionadas', 'Pollos parrilleros, cerdos y chacinados, en un sitio alejado del seminario y de Lepanto, solo si se cumplen las condiciones de la regla de crecimiento.'],
      ['Cría bovina, solo en C', 'Dos vacas Cebú con sus crías en el lote anexado de 11 ha. El rodeo crece con sus propias crías y produce carne para la casa. No hay lechería ni quesería.'],
      ['Alimentos para la casa', 'Huevos, hortalizas, frutas, granos, miel, pescado y carne para el comedor del seminario.'],
      ['Trabajo para la zona', 'Puestos contratados en la producción, la transformación y la venta.']].flatMap(([t, d]) => [h('dt', {}, t), h('dd', {}, h('p', {}, d))])),
    siguiente(['El predio', 'Mapa, superficies, relieve y fotos', 'predio'], ['Producción', 'Cómo se relacionan las actividades', 'produccion'], ['Estrategias', 'Las tres opciones de inversión', 'estrategias'])));
}
