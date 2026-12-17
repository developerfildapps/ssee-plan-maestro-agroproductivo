import { h, s, fmt, usd, state, ruta, COLP, apertura, bloque, tabla, mas, prosa, margen, nota, listaReglada, mesTxt, seg, MESES } from '../util.js';
import { figura, scaleLinear, T, ancho } from '../graf.js';
import { enVista, siguiente, nombreP } from './comun.js';
import { estadoAct, CORTO, OBRA_CORTA, CONDICIONADAS, reglaTxt } from '../cadenas.js';
import { selectorCmp, siguiendo, tablaCmp, cfgP, cfgADEF, famDe, leyendaVar } from '../comparar.js';
import { ANIOS, CONFIGS, COLA, esAmp, nomCfg, acumular, miles } from '../util.js';

const ETAPAS = [
  { a: 2027, b: 2028, t: 'Antes de comenzar', tc: 'Inicio' },
  { a: 2028, b: 2032, t: 'Plantación y agua', tc: 'Plantación' },
  { a: 2032, b: 2036, t: 'Primera cosecha y preservado', tc: 'Cosecha' },
  { a: 2036, b: 2037, t: 'Decisión de crecimiento', tc: '2036', dec: true },
  { a: 2037, b: 2042, t: 'Etapa pecuaria, si se aprueba', tc: 'Pecuaria', cond: true },
  { a: 2042, b: 2052, t: 'Régimen', tc: 'Régimen' }];
// en C las granjas empiezan en 2028 y la decisión se toma a fines de 2027
const ETAPAS_C = [
  { a: 2027, b: 2028, t: 'Comienzo y decisión', tc: '2027', dec: true },
  { a: 2028, b: 2032, t: 'Plantación, agua y granjas', tc: 'Granjas' },
  { a: 2032, b: 2035, t: 'Cosecha y preservado', tc: 'Cosecha' },
  { a: 2035, b: 2039, t: 'Camal, chorizo y pollos', tc: 'Carnes', cond: true },
  { a: 2039, b: 2042, t: 'Segundo sitio', tc: 'Sitio 2', cond: true },
  { a: 2042, b: 2052, t: 'Régimen', tc: 'Régimen' }];
const etapasDe = p => p === 'C' ? ETAPAS_C : ETAPAS;

const ETQ_ETAPA = { 'Antes de comenzar': 'Al comenzar', 'Antes de ampliar la plantación de guadua': 'Ampliar la guadua', 'Antes de construir la planta de preservado': 'Planta de preservado', 'Antes de las obras de agua': 'Obras de agua', 'Antes de la etapa pecuaria': 'Etapa pecuaria',
  'Antes de la primera venta en pie': 'Venta en pie', 'Antes de la primera cerda': 'Primera cerda', 'Antes de mejorar las pasturas': 'Pasturas', 'Antes del primer servicio': 'Primer servicio',
  'Antes de las obras del lote anexado': 'Lote anexado', 'Antes de la siembra de 2028': 'Rotación del maní' };
// "julio a octubre de 2036" → [año + mes inicial, año + mes final], en fracción de año.
// Las obras de C traen sus fases con el mes de cada pago, contado desde enero de 2027.
function ventanaPago(txt, fases) {
  if (fases && fases.length) { const ms = fases.map(f => f.mes); return [2027 + Math.min(...ms) / 12, 2027 + (Math.max(...ms) + 1) / 12]; }
  const m = /^(\w+) a (\w+) de (\d{4})$/.exec(txt || ''); if (!m) return null;
  const i = MESES.indexOf(m[1]), f = MESES.indexOf(m[2]), y = +m[3]; if (i < 0 || f < 0) return null;
  return [y + i / 12, y + (f + 1) / 12];
}

// obras de C con fases: un renglón por mes de pago
function pagosC(PR) {
  const filas = PR.obras.filter(o => o.fases).flatMap(o => o.fases.map(f => [f.mes, f.mes_txt, o.n, f.fase, usd(f.monto), o.puesta_en_marcha || String(o.anio)])).sort((a, b) => a[0] - b[0]).map(r => r.slice(1));
  return mas('Ver los pagos de C mes por mes', tabla([{ t: 'Mes' }, { t: 'Obra' }, { t: 'Fase' }, { t: 'Pago', n: 1 }, { t: 'En uso desde' }], filas, { caption: 'Pagos mensuales de las obras del lote anexado, la incubadora y el freezer de C' }));
}
function notaPagosC(PR) {
  const o = k => PR.obras.find(x => x.k === k) || {};
  return `Las obras de C se pagan en los meses en que se ejecutan, en partes iguales por mes. El sitio de granjas se paga de enero a marzo del año en que se pone en marcha, después de la regla de fines de 2027. Las obras del lote anexado se pagan después del relevamiento de 2027: el bebedero en ${o('BOVagu').pago}, el alambrado en ${o('BOVcer').pago} y las tranqueras en ${o('BOVtra').pago}. La subdivisión en potreros se paga en ${o('BOVdiv').pago}, antes del pastoreo rotativo de enero de 2035: la caja la registra en 2034 y el año de puesta en marcha es 2035.`;
}

export function render(el, { D }) {
  const p = state.p, PR = D.props[p], I = PR.ind;
  el.append(apertura('Implementación', 'Qué hacer, en qué orden y con qué condiciones',
    'Las etapas del plan, las validaciones que condicionan cada inversión, el calendario de obras y los hitos que permiten saber si el plan avanza como se previó.'));
  el.append(cronogramas(D));
  el.append(enVista(D));

  // ---------------- etapas: vista resumida
  el.append(bloque('etapas', 'Etapas',
    prosa(p === 'C' ? 'Seis etapas de 2027 a 2051. La granja porcina, los pollos parrilleros, el chorizo y el local de venta dependen de la regla de decisión de fines de 2027. Si la regla no los aprueba, C sigue sin ellos y conserva la cría bovina.'
      : 'Seis etapas de 2027 a 2051. La etapa pecuaria depende de la decisión de 2036: si la regla no la aprueba, el plan sigue con las actividades de las etapas anteriores.'),
    resumenEtapas(D, p),
    p === 'C' ? h('ol', { class: 'pasos' },
      h('li', {}, h('b', {}, '2027. Comienzo y decisión.'), h('span', {}, 'Régimen tributario, inventario del guadual y registro del rodeo inicial: dos vacas Cebú con sus crías en el lote anexado. En el primer semestre, relevamiento del lote: superficie aprovechable, agua, pastoreo, capacidad de carga y estado del alambrado perimetral. Cultivos, huerta, café, apicultura y núcleo de aves para la casa. Primeras obras del núcleo. A fines de 2027 la Orden aplica la regla de C con lo que se sabe en ese momento: sitio de granjas autorizado, permisos sanitarios, régimen tributario, presupuesto y valor.')),
      h('li', {}, h('b', {}, '2028 a 2031. Plantación, agua y granjas.'), h('span', {}, (D.variante === 'a' ? '' : 'Rotación del maní con 2,75 ha de vegetación secundaria del bloque norte desde 2028. ') + 'Plantación de 17,5 ha de guadua, cacao con riego, albarrada y nuevos pozos. Sitio de granjas en dos etapas, 2028 y 2030. Primera cerda en abril de 2028 y venta de cerdos en pie desde 2029. Bebedero, reparación del alambrado perimetral existente y tranqueras del lote anexado en 2028, después del relevamiento. C transfiere desde 2031.')),
      h('li', {}, h('b', {}, '2032 a 2034. Cosecha y preservado.'), h('span', {}, 'Cosecha de prueba y acuerdo de compra antes de construir la planta de preservado. Cisterna de techos y reservorio. Primera siembra de pastura mejorada en enero y febrero de 2032, si la decisión de fines de 2031 la aprueba. Corral bovino en 2034 y potreros con cerca eléctrica a fines de 2034.')),
      h('li', {}, h('b', {}, '2035 a 2038. Camal, chorizo y pollos.'), h('span', {}, 'Faena porcina en camal desde 2035. Chorizo, pollos parrilleros, sala de despiece, planta de balanceado y local en Jipijapa desde 2036. Tilapia en el bajo. Segunda siembra de pastura y pastoreo rotativo en potreros desde 2035.')),
      h('li', {}, h('b', {}, '2039 a 2041. Segundo sitio de cerdos.'), h('span', {}, 'Obra del sitio en 2039 y corrales en 2040, junto a los galpones. Las madres pasan de unas 6 a unas 18 desde 2040.')),
      h('li', {}, h('b', {}, '2042 a 2051. Régimen.'), h('span', {}, 'Todas las actividades en marcha. Transferencias estables y reposición de equipos con el fondo propio.')))
    : h('ol', { class: 'pasos' },
      h('li', {}, h('b', {}, '2027. Antes de comenzar.'), h('span', {}, 'Régimen tributario e inventario del guadual existente. Maíz, arroz, maní, plátano, huerta, café, apicultura y gallinero. Primeras obras del núcleo: bodega, molino, riego y vivero.')),
      h('li', {}, h('b', {}, '2028 a 2031. Plantación y agua.'), h('span', {}, 'Validación comercial de la caña antes de ampliar la plantación. Plantación de 17,5 ha de guadua, cacao con riego, albarrada y nuevos pozos.' + (p === 'A' && D.variante !== 'a' ? ' Rotación del maní con 2,75 ha de vegetación secundaria del bloque norte desde 2028.' : ''))),
      h('li', {}, h('b', {}, '2032 a 2035. Primera cosecha y preservado.'), h('span', {}, `Cosecha de prueba y acuerdo de compra antes de construir la planta. Planta de preservado por módulos entre 2032 y 2034. Reservorios y cisterna según la estrategia. ${p === 'A' ? 'A transfiere desde 2032.' : `${p} acumula caja para la etapa pecuaria.`}`)),
      h('li', {}, h('b', {}, '2036. Decisión de crecimiento.'), h('span', {}, 'Antes de julio, la Orden aplica la regla: sitio de granjas autorizado, permisos sanitarios, mercado, presupuesto y valor. Tilapia en el bajo.')),
      h('li', {}, h('b', {}, '2037 a 2041. Etapa pecuaria, si se aprueba.'), h('span', {}, 'Galpones de pollos, granja porcina, sala de faena y chacinados, molino de balanceado y locales de venta. Segundo sitio porcino en 2041.')),
      h('li', {}, h('b', {}, '2042 a 2051. Régimen.'), h('span', {}, 'Todas las actividades en marcha. Transferencias estables y reposición de equipos con el fondo propio.'))),
    D.variante === 'a' ? nota('', h('b', {}, `Lo que agrega ${p} ampliada. `), `2027: recorrido con GPS del bloque norte y arroz en toda la hectárea del borde del bajo. 2028: apertura de 6,0 ha del bloque norte en rotación${p === 'C' ? ' de maní y maíz para las granjas' : ' de maní y descanso'}.${p === 'A' ? ' 2030: parcela de prueba de café con manejo técnico. 2033 a 2035: 2 ha de café con manejo técnico.' : p === 'B' ? ' 2030: parcela de prueba de café con manejo técnico. 2032 y 2033: 1 ha de café con manejo técnico.' : ''}`) : null));

  // ---------------- validaciones: las propias de C se muestran solo con C en vista
  const VAL = D.validaciones.filter(v => (v.alcance !== 'C' || p === 'C') && (!v.familias || v.familias.includes(p))), nC = D.validaciones.length - D.validaciones.filter(v => v.alcance !== 'C').length;
  const etapas = [...new Set(VAL.map(v => v.etapa))];
  const listaV = h('div', { class: 'val-lista' });
  const pintarV = et => listaV.replaceChildren(...VAL.filter(v => et === 'todas' || v.etapa === et).map(v => h('details', { class: 'val', id: 'val-' + v.n },
    h('summary', {}, h('span', { class: 'nro' }, String(v.n)), h('h4', {}, v.tema), h('span', { class: 'meta' }, `${v.alcance === 'general' ? 'General' : v.alcance === 'C' ? 'Solo C' : v.alcance === 'ampliadas' ? 'Solo ampliadas' : v.alcance === 'AC' ? 'A y C' : 'De etapa'}, ${v.anio}. ${v.etapa}`)),
    h('dl', {}, ...[['Qué', v.que], ['Por qué', v.porque], ['Cómo', v.como], ['Quién', v.quien], ['Cuándo', v.cuando], ['Inversión condicionada', v.inversion], ['Si el resultado es desfavorable', v.desfavorable]].flatMap(([t, d]) => [h('dt', {}, t), h('dd', {}, d)])))));
  pintarV('todas');
  el.append(bloque('validaciones', 'Validaciones antes de invertir',
    prosa('Cada validación dice qué hay que confirmar, por qué, cómo, quién, cuándo, qué inversión condiciona y qué pasa si el resultado es desfavorable. Las generales afectan a todo el plan. Las de etapa condicionan una inversión puntual.',
      p === 'C' ? `Con C se suman ${nC} validaciones propias: cerdo en pie, genética porcina y cría bovina.` : `La estrategia C suma ${nC} validaciones propias. Se ven con C en vista.`,
      D.variante === 'a' ? `La ampliada suma ${VAL.filter(v => v.alcance === 'ampliadas').length} validaciones propias: estado del bloque norte, comprador del maní, secado y pilado${p === 'C' ? '' : ' y parcela de prueba del café'}.` : null),
    margen(h('p', {}, h('b', {}, 'El agua no figura entre las validaciones: está comprobada. '), 'Lo pendiente es la ubicación de reservorios y albarrada.')),
    h('div', { class: 'filtro' }, h('span', { class: 'chico' }, 'Etapa'), seg([{ k: 'todas', t: 'Todas' }, ...etapas.map(e => ({ k: e, t: ETQ_ETAPA[e] || e }))], 'todas', pintarV, 'Filtrar las validaciones por etapa')),
    listaV));

  // ---------------- calendario detallado
  el.append(bloque('calendario', 'Calendario',
    prosa(`Cada actividad, desde que empieza hasta 2051, con su crecimiento biológico. Cada obra, con la ventana en que se paga y el año en que se pone en marcha. Lo condicionado a ${reglaTxt(p)} lleva borde punteado.`),
    gantt(D, p),
    mas('Ver las obras como tabla', tabla([{ t: 'Puesta en marcha', n: 1 }, { t: 'Obra' }, { t: 'Pago' }, { t: 'Costo', n: 1 }, { t: 'Vida útil', n: 1 }, { t: 'Condición' }],
      PR.obras.slice().sort((a, b) => a.anio - b.anio).map(o => [String(o.anio), o.n, o.pago || 'Sin dato', o.costo ? usd(o.costo) : 'Ver nota', o.vida ? o.vida + ' años' : '', o.condicion || 'Sin condición']), { caption: `Obras e instalaciones, estrategia ${p}` })),
 p === 'C' ? pagosC(PR) : null,
    h('p', { class: 'chico' }, p === 'C' ? notaPagosC(PR)
      : 'Desde 2028, cada obra se paga en la estación seca anterior a su puesta en marcha; las de 2027 se pagan durante 2027. Las obras de la etapa pecuaria empiezan a pagarse en julio de 2036: la decisión de crecimiento se toma antes.'),
    h('p', { class: 'chico' }, 'Los locales de venta no tienen un costo de obra propio en el modelo: su alquiler, equipamiento y personal están en los costos comerciales. Las inversiones de cada actividad (plantas, animales, equipos menores) se cuentan en su ficha.')));

  // ---------------- hitos
  el.append(bloque('hitos', 'Hitos para seguir el plan',
    tabla([{ t: 'Hito' }, { t: `Estrategia ${p}` }, { t: 'Qué muestra' }], [
      ['Último aporte de la Orden', mesTxt(I.mes_ultimo_aporte), 'Desde entonces la explotación se financia con sus ventas.'],
      ['Primera transferencia', String(I.prim), 'El primer año en que el seminario recibe dinero.'],
      p === 'C' ? ['Decisión de C', `fines de ${D.regla.C.anio_decision}`, 'La regla define si se ejecutan la granja porcina, los pollos parrilleros, el chorizo y el local.'] : ['Decisión de crecimiento', String(D.regla.anio_decision), 'La regla define si se ejecuta la etapa pecuaria.'],
      ['Transferencias todos los años', String(I.prims), 'Desde este año hay transferencia todos los años.'],
      ['Maduración', String(I.madur), 'Las transferencias llegan al 90 % de su promedio de régimen.']], { caption: 'Hitos del caso central' }),
    prosa(p === 'C' ? 'Cada año conviene comparar lo observado con lo previsto: cañas cosechadas y vendidas, cerdos vendidos, precio cobrado, costos, carne del rodeo, inversión ejecutada y caja.'
      : 'Cada año conviene comparar lo observado con lo previsto: cañas cosechadas y vendidas, precio cobrado, costos, inversión ejecutada y caja. Si los desvíos se acumulan, la regla de 2036 los toma en cuenta.')));

  // ---------------- permisos
  const N = D.norma;
  el.append(bloque('permisos', 'Permisos y autorizaciones',
    nota('riesgo', 'Ninguno de estos permisos está otorgado. Figuran como pendientes hasta que la autoridad los emita por escrito.'),
    listaReglada(['Agrocalidad: registro y certificación de las granjas avícola y porcina, con la confirmación por escrito de las exenciones de distancia para granjas del mismo propietario.',
      'Autoridad ambiental: permiso para el sitio de granjas y para el camino. Los dos atraviesan bosque.', 'Orden de San Elías: autorización institucional para intervenir el bosque en el sitio de granjas. Un permiso ambiental no la reemplaza.',
      'Servicio de Rentas Internas: inscripción de la actividad comercial con el régimen tributario confirmado.', 'Camal: acuerdo de faena porcina con tarifa cotizada.',
      ...(p === 'C' ? ['Camal: tasa de faena bovina para los animales del rodeo de C.'] : []),
      ...(D.variante === 'a' || p !== 'B' ? ['Autoridad ambiental: consulta sobre la necesidad de autorización para rozar la vegetación secundaria del bloque norte, antes de abrirlo en 2028.'] : [])]),
    mas('Categorías y distancias de Agrocalidad', tabla([{ t: 'Categoría de granja porcina' }, { t: 'Tamaño' }], N.categorias_cerdos, { caption: 'Resolución 0287 de Agrocalidad' }),
      tabla([{ t: 'Caso' }, { t: 'Distancia' }, { t: 'Norma' }, { t: 'Estado' }], N.aplicacion, { caption: 'Aplicación de las distancias al predio' }),
      prosa('Con la escala de A, la granja porcina es traspatio comercial entre 2037 y 2040 y comercial desde 2041. Con B es comercial desde 2039. Con C tiene hasta 7 madres entre 2028 y 2039 y unas 18 desde 2040, con el segundo sitio. La categoría de C la confirma la consulta de factibilidad.')),
    siguiente(['Riesgos', 'Escenarios adversos y su manejo', 'riesgos'], ['El predio', 'Ubicaciones pendientes en el mapa', 'predio'], ['Guadua', 'Validaciones de la caña', 'guadua'])));
}

// vista resumida: seis etapas y los hitos de la estrategia en vista
function resumenEtapas(D, p) {
  const I = D.props[p].ind, c = COLP[p];
  const hitos = [[I.ultimo_aporte + .5, `último aporte, ${I.ultimo_aporte}`], [I.prim + .5, `primera transferencia, ${I.prim}`], [I.madur + .5, `maduración, ${I.madur}`]];
  return figura({ titulo: `Con la estrategia ${p}, la primera transferencia llega en ${I.prim} y las transferencias maduran en ${I.madur}`, bajada: 'Etapas del plan y hitos de la estrategia en vista.', alto: w => w < 640 ? 196 : 150,
    datos: { cols: ['Etapa', 'Desde', 'Hasta'], filas: etapasDe(p).map(e => [e.t, String(e.a), String(e.b - 1)]) }, fuente: 'Fuente: plan maestro y modelo del proyecto, caso central.' },
  ({ svg, w }) => {
    const angosto = w < 640, x = scaleLinear().domain([2027, 2052]).range([0, w]), y = angosto ? 62 : 48;
    const filasAb = [];
    etapasDe(p).forEach((e, i) => { const x0 = x(e.a), x1 = x(e.b);
      svg.append(s('rect', { x: x0 + 1, y, width: x1 - x0 - 2, height: 26, fill: e.dec ? T.tinta : e.cond ? T.blanco : i % 2 ? T.piedra2 : T.piedra, stroke: e.cond ? T.cond : 'none', 'stroke-dasharray': e.cond ? '5 3' : null, 'stroke-width': 1.5 }));
      const t = angosto ? e.tc : e.t, cabe = ancho(t, 13, 500) < x1 - x0 - 12;
      if (cabe) svg.append(s('text', { x: x0 + 7, y: y + 17, 'font-size': 13, 'font-weight': 500, fill: e.cond ? T.cond : T.tinta }, t));
      else { let f = filasAb.findIndex(fin => fin < x0); if (f < 0) { filasAb.push(-1e9); f = filasAb.length - 1; } svg.append(s('text', { x: x0 + 2, y: y + 62 + f * 16, 'font-size': 13, 'font-weight': 500, fill: T.tinta }, t)); filasAb[f] = x0 + ancho(t, 13, 500) + 10; }
      svg.append(s('text', { class: 'g-et', x: x0 + 2, y: y + (cabe ? 44 : 44), opacity: cabe ? 1 : 0 }, String(e.a))); });
    let ult = -1e9, fila = 0;
    hitos.forEach(([a, t]) => { const xx = x(a); fila = xx - ult < ancho(t, 13) + 16 ? fila + 1 : 0; ult = xx;
      const ty = 14 + fila * 15;
      svg.append(s('line', { x1: xx, x2: xx, y1: ty + 4, y2: y, stroke: c, 'stroke-width': 1.5 }));
      svg.append(s('circle', { cx: xx, cy: y, r: 5, fill: c, stroke: T.papel, 'stroke-width': 2 }));
      const der = xx > w * .7; svg.append(s('text', { class: 'g-anot', x: xx + (der ? -5 : 5), y: ty, 'text-anchor': der ? 'end' : 'start' }, t)); });
  });
}

// calendario detallado: actividades con su curva de crecimiento y obras con su ventana de pago
function gantt(D, p) {
  const PR = D.props[p], AD = D.actividades_def, I = PR.ind;
  const acts = Object.entries(PR.actividades).filter(([, x]) => x.nivel_reg > 1e-6).sort((a, b) => a[1].inicio - b[1].inicio || (CORTO[a[0]] || '').localeCompare(CORTO[b[0]] || ''));
  const obras = PR.obras.slice().sort((a, b) => a.anio - b.anio);
  const fase = (a, k) => { const cv = AD[a].curva, c = cv[Math.min(k, cv.length - 1)]; return c <= 0 ? 'est' : c < 1 ? 'crec' : 'plena'; };
  const COLF = { est: T.piedra2, crec: '#8C949B', plena: T.tinta };
  const datos = { cols: ['Elemento', 'Desde', 'Estado o pago'], filas: [...acts.map(([k, x]) => [AD[k].n, String(x.inicio), estadoAct(D, k, p).t]), ...obras.map(o => [o.n, String(o.anio), o.pago || ''])] };
  const FA = 22;
  return figura({ titulo: `${acts.length} actividades y ${obras.length} obras entre 2027 y 2041; la guadua tarda cinco años en llegar a plena producción`,
    bajada: `Actividades: establecimiento, crecimiento biológico y plena producción. Obras: ventana de pago y puesta en marcha. ${nombreP(D, p)}.`,
    leyenda: [{ t: 'Establecimiento, sin cosecha', color: COLF.est }, { t: 'Crecimiento biológico', color: COLF.crec }, { t: 'Plena producción', color: COLF.plena }, { t: 'Pago de la obra', color: T.sale }, { t: p === 'C' ? 'Condicionada a la regla de C' : 'Condicionada a 2036', color: T.cond, tipo: 'guion' }],
    datos, fuente: 'Fuente: modelo del proyecto, caso central.', alto: w => (w < 640 ? 34 : FA) * (acts.length + obras.length) + 156 },
  ({ svg, w, tip }) => {
    const angosto = w < 640, fh = angosto ? 34 : FA, lab = angosto ? 0 : 250;
    const x = scaleLinear().domain([2027, 2052]).range([lab + 4, w - 4]);
    const y0 = 76, yObras = y0 + acts.length * fh + 40, H = yObras + obras.length * fh + 8;
    // años y marcas
    [2027, 2032, 2036, 2042, 2047, 2051].forEach(a => { svg.append(s('line', { x1: x(a), x2: x(a), y1: 24, y2: H, stroke: T.piedra2 })); if (!(angosto && a === 2047)) svg.append(s('text', { class: 'g-et', x: a === 2051 ? x(2052) : x(a) + 2, y: 18, 'text-anchor': a === 2051 ? 'end' : 'start' }, String(a))); });
    const xDec = p === 'C' ? x(2027.9) : x(2036.5);
    svg.append(s('rect', { x: xDec, y: 24, width: 1.5, height: H - 24, fill: T.tinta }));
    svg.append(s('text', { class: 'g-anot', x: xDec + 5, y: 34 }, p === 'C' ? 'decisión, fines de 2027' : 'decisión, julio de 2036'));
    svg.append(s('text', { x: 0, y: y0 - 8, 'font-size': 13, 'font-weight': 600, fill: T.tinta }, 'Actividades'));
    acts.forEach(([k, xA], i) => { const y = y0 + i * fh + (angosto ? 14 : 0), cond = CONDICIONADAS.includes(k);
      svg.append(s('text', { x: 0, y: angosto ? y - 3 : y + 13, 'font-size': 13, fill: T.tinta }, (CORTO[k] || AD[k].n) + (cond && angosto ? ', condicionada' : '')));
      for (let a = xA.inicio; a <= 2051; a++) { const f = fase(k, a - xA.inicio);
        svg.append(s('rect', { x: x(a) + .5, y: y + 4, width: Math.max(1, x(a + 1) - x(a) - 1), height: 11, fill: COLF[f] })); }
      if (cond) svg.append(s('rect', { x: x(xA.inicio) - 1.5, y: y + 2, width: x(2052) - x(xA.inicio) + 1, height: 15, fill: 'none', stroke: T.cond, 'stroke-width': 1.5, 'stroke-dasharray': '4 3' }));
      const hit = s('rect', { class: 'g-hit', x: 0, y, width: w, height: fh });
      const cv = AD[k].curva, plena = xA.inicio + Math.max(0, cv.findIndex(c => c >= 1));
      hit.addEventListener('mousemove', () => tip.mostrar(`<b>${AD[k].n}</b>Desde ${xA.inicio}.${cv.length ? ` Plena producción desde ${plena}.` : ''}${cond ? ` Condicionada a ${reglaTxt(p)}.` : ''}`, x(xA.inicio), y)); hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
    svg.append(s('line', { x1: 0, x2: w, y1: yObras - 26, y2: yObras - 26, stroke: T.tinta3 }));
    svg.append(s('text', { x: 0, y: yObras - 8, 'font-size': 13, 'font-weight': 600, fill: T.tinta }, 'Obras e instalaciones'));
    obras.forEach((o, i) => { const y = yObras + i * fh + (angosto ? 14 : 0), cond = !!o.condicion, v = ventanaPago(o.pago, o.fases);
      svg.append(s('text', { x: 0, y: angosto ? y - 3 : y + 13, 'font-size': 13, fill: T.tinta2 }, (OBRA_CORTA[o.k] || o.n) + (cond && angosto ? ', condicionada' : '')));
      if (v) svg.append(s('rect', { x: x(v[0]), y: y + 5, width: Math.max(3, x(v[1]) - x(v[0])), height: 9, fill: T.sale }));
      const xm = x(o.puesta_mes != null ? 2027 + o.puesta_mes / 12 : o.anio), d = `M${xm},${y + 3} L${xm + 6},${y + 9.5} L${xm},${y + 16} L${xm - 6},${y + 9.5} Z`;
      svg.append(s('path', { d, fill: cond ? T.blanco : T.tinta, stroke: cond ? T.cond : T.tinta, 'stroke-width': 1.5, 'stroke-dasharray': cond ? '3 2' : null }));
      const hit = s('rect', { class: 'g-hit', x: 0, y, width: w, height: fh });
      hit.addEventListener('mousemove', () => tip.mostrar(`<b>${o.n}</b>Pago: ${o.pago || 'sin dato'}. En marcha desde ${o.puesta_en_marcha || o.anio}.${o.costo ? ' ' + usd(o.costo) + '.' : ''}${cond ? ' Condición: ' + o.condicion + '.' : ''}`, xm, y)); hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
    // hitos de la estrategia
    [[I.prim, 'primera transferencia'], [I.madur, 'maduración']].forEach(([a, t], j) => { const xx = x(a + .5);
      svg.append(s('line', { x1: xx, x2: xx, y1: 24, y2: H, stroke: COLP[p], 'stroke-width': 1.5, 'stroke-dasharray': '2 3' }));
      svg.append(s('text', { class: 'g-anot', x: xx + 5, y: 50 + j * 14, 'text-anchor': 'start' }, `${t}, ${a}`)); });
  });
}

// ---------------- cronogramas de las configuraciones elegidas: hitos, inversiones por año y entrada en producción
function cronogramas(D) {
  const ADEF = cfgADEF(D);
  const I = k => cfgP(D, k).ind;
  const HITOS = [
    { n: 'Presupuesto autorizado', t: 'usd', v: (D, k) => cfgP(D, k).tope },
    { n: 'Efectivo externo necesario', t: 'usd', v: (D, k) => I(k).ext, dir: 'min' },
    { n: 'Último aporte de la Orden', t: 'num', v: (D, k) => I(k).mes_ultimo_aporte, fmt: v => mesTxt(v), dir: 'min', tipo: 'anio' },
    { n: 'Decisión de crecimiento', t: 'num', v: (D, k) => k[0] === 'C' ? 2027 : 2036, fmt: v => v === 2027 ? 'fines de 2027' : 'antes de julio de 2036' },
    { n: 'Primera transferencia', t: 'anio', v: (D, k) => I(k).prim, dir: 'min' },
    { n: 'Transferencias todos los años desde', t: 'anio', v: (D, k) => I(k).prims, dir: 'min' },
    { n: 'Maduración de las transferencias', t: 'anio', v: (D, k) => I(k).madur, dir: 'min' },
    { n: 'Obras e instalaciones', t: 'num', v: (D, k) => cfgP(D, k).obras.length, fmt: v => String(v) },
    { n: 'Inversión acumulada 2027-2051', t: 'usd', v: (D, k) => I(k).inversion_total }];
  const MET = [
    { k: 'inv', t: 'Inversión anual', n: 'Inversión por año: obras, plantaciones, animales y equipos', v: k => cfgP(D, k).anual.inversion },
    { k: 'aporte', t: 'Aporte de la Orden', n: 'Aporte de la Orden por año', v: k => cfgP(D, k).anual.aporte_externo },
    { k: 'acum', t: 'Inversión acumulada', n: 'Inversión acumulada desde 2027', v: k => acumular(cfgP(D, k).anual.inversion) }];
  let met = 'inv';
  const figEl = h('div');
  const pintarF = () => figEl.replaceChildren(siguiendo(sel => { const M = MET.find(x => x.k === met), vals = sel.map(k => M.v(k)), max = Math.max(1, ...vals.flat());
    const pico = sel.map((k, i) => { const j = vals[i].indexOf(Math.max(...vals[i])); return [k, ANIOS[j], vals[i][j]]; });
    const tit = met === 'aporte' ? ((lo, hi) => lo === hi ? `Los aportes de la Orden terminan en ${lo} en las configuraciones elegidas` : `Los aportes de la Orden terminan entre ${lo} y ${hi}`)(Math.min(...sel.map(k => I(k).ultimo_aporte)), Math.max(...sel.map(k => I(k).ultimo_aporte)))
      : met === 'acum' ? `A 2051 la inversión acumulada va de ${usd(Math.min(...vals.map(v => v[24])))} a ${usd(Math.max(...vals.map(v => v[24])))}`
      : (() => { const o = pico.slice().sort((a, b) => b[2] - a[2]), top = o.filter(z => z[1] === o[0][1] && Math.abs(z[2] - o[0][2]) < Math.max(1000, .01 * o[0][2]));
        return `Las inversiones se concentran en los primeros años y en las etapas de granjas; el año de mayor inversión es ${o[0][1]}, con ${top.map(z => nomCfg(z[0])).join(' y ')}`; })();
    const RH = 54;
    return figura({ titulo: tit, bajada: `${M.n}, en dólares. Una fila por configuración, con la misma escala. Original: barras llenas; ampliada: barras claras con borde.`, fuente: 'Fuente: modelo del proyecto, caso central.',
      leyenda: leyendaVar(sel), alto: w => sel.length * RH + 34,
      datos: { cols: ['Año', ...sel.map(nomCfg)], filas: ANIOS.map((a, j) => [String(a), ...vals.map(v => v[j])]) } },
    ({ svg, w, tip }) => {
      const angosto = w < 640, lab = angosto ? 0 : 130, x = scaleLinear().domain([2027, 2052]).range([lab, w - 4]), bw = Math.max(2, (x(2028) - x(2027)) * .72);
      [2027, 2032, 2036, 2042, 2047, 2051].forEach(a => { svg.append(s('line', { x1: x(a), x2: x(a), y1: 0, y2: sel.length * RH, stroke: T.piedra2 })); if (!(angosto && (a === 2032 || a === 2047))) svg.append(s('text', { class: 'g-et', x: x(a) + 1, y: sel.length * RH + 18 }, String(a))); });
      sel.forEach((k, i) => { const y0 = i * RH, base = y0 + RH - 8, hmax = angosto ? RH - 26 : RH - 14, c = COLP[k[0]];
        svg.append(s('text', { x: 0, y: angosto ? y0 + 12 : base - 4, 'font-size': 13, 'font-weight': esAmp(k) ? 500 : 600, fill: T.tinta }, nomCfg(k)));
        svg.append(s('line', { x1: lab, x2: w - 4, y1: base, y2: base, stroke: T.tinta3 }));
        vals[i].forEach((v, j) => { if (v <= 0) return; const hh = Math.max(1, v / max * hmax);
          svg.append(s('rect', { x: x(ANIOS[j]) + 1, y: base - hh, width: bw, height: hh, fill: esAmp(k) ? COLA[k[0]] : c, stroke: esAmp(k) ? c : 'none', 'stroke-width': esAmp(k) ? 1 : 0 })); });
        const hit = s('rect', { class: 'g-hit', x: lab, y: y0, width: w - lab, height: RH });
        hit.addEventListener('mousemove', ev => { const r = svg.getBoundingClientRect(), j = Math.max(0, Math.min(24, Math.floor(x.invert(ev.clientX - r.left) - 2027)));
          tip.mostrar(`<b>${nomCfg(k)}, ${ANIOS[j]}</b>${M.t}: ${usd(vals[i][j])}`, x(ANIOS[j]), base - 20); });
        hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
    }); }));
  pintarF();
  // entrada en producción de cada actividad
  let solo = true;
  const tEl = h('div');
  const plena = (a, ini) => { const cv = (ADEF[a] || {}).curva || []; const j = cv.findIndex(c => c >= 1); return cv.length && j > 0 ? ini + j : null; };
  const pintarT = () => tEl.replaceChildren(siguiendo(sel => {
    const acts = [...new Set(sel.flatMap(k => Object.entries(cfgP(D, k).actividades).filter(([, x]) => x.nivel_reg > 1e-6).map(([a]) => a)))].filter(a => ADEF[a]);
    const val = (a, k) => { const x = cfgP(D, k).actividades[a]; return x && x.nivel_reg > 1e-6 ? x.inicio : null; };
    const vis = acts.filter(a => !solo || new Set(sel.map(k => val(a, k))).size > 1).sort((a, b) => Math.min(...sel.map(k => val(a, k) ?? 9999)) - Math.min(...sel.map(k => val(b, k) ?? 9999)) || ADEF[a].n.localeCompare(ADEF[b].n));
    return [tablaCmp(D, sel, vis.map(a => ({ n: h('a', { href: ruta('actividad/' + a) }, ADEF[a].n), t: 'anio', v: (D, k) => val(a, k), fmt: v => { const pl = plena(a, v); return pl && pl !== v ? `${v}; plena en ${pl}` : String(v); } })),
      { caption: `Año en que empieza cada actividad${solo ? ', solo las que cambian entre las configuraciones elegidas' : ''}`, primera: 'Actividad' }),
      h('p', { class: 'chico' }, `${vis.length} de ${acts.length} actividades. «Plena» es el primer año en que la actividad alcanza su producción de régimen, según su curva biológica. Una raya indica que la actividad no forma parte de esa configuración.`)]; }));
  pintarT();
  return bloque('cronogramas', 'Cronogramas de las configuraciones elegidas',
    prosa('Hitos, inversiones por año, aportes de la Orden y entrada en producción de cada actividad, para comparar el ritmo de las configuraciones. Más abajo, las etapas, las validaciones y el calendario detallado corresponden a la configuración en exploración.'),
    selectorCmp({ pegado: true }),
    siguiendo(sel => tablaCmp(D, sel, HITOS, { caption: 'Hitos y necesidades de capital, caso central', primera: 'Hito' })),
    h('div', { class: 'controles' }, h('label', {}, 'Serie'), seg(MET.map(x => ({ k: x.k, t: x.t })), met, k => { met = k; pintarF(); }, 'Serie del cronograma')),
    figEl,
    h('h3', { style: 'margin:var(--e5) 0 var(--e3)' }, 'Entrada en producción'),
    h('div', { class: 'controles' }, h('label', {}, 'Mostrar'), seg([{ k: 'cambia', t: 'Solo lo que cambia' }, { k: 'todo', t: 'Todas las actividades' }], 'cambia', k => { solo = k === 'cambia'; pintarT(); }, 'Filas de la tabla')),
    tEl);
}
