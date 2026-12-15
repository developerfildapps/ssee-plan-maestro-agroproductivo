import { h, fmt, usd, state, ruta, ANIOS, COLP, cabecera, bloque, tabla, aviso, mas, p as P, lista, mesTxt } from '../util.js';
import { figura, COL } from '../charts.js';
import { enVista, siguiente, nombreP } from './comun.js';
import { estadoAct } from './produccion.js';

export function render(el, { D }) {
  const p = state.p, PR = D.props[p], I = PR.ind;
  el.append(cabecera('Implementación', 'Qué hacer, en qué orden y con qué condiciones',
    'Las etapas del plan, las validaciones que condicionan cada inversión, el calendario de obras y los hitos que permiten saber si el plan avanza como se previó.'));
  el.append(enVista(D));

  el.append(bloque('etapas', 'Etapas',
    h('ol', { class: 'pasos' },
      h('li', {}, h('b', {}, '2027. Antes de comenzar.'), 'Régimen tributario e inventario del guadual existente. Maíz, arroz, maní, plátano, huerta, café, apicultura y gallinero. Primeras obras del núcleo: bodega, molino, riego y vivero.'),
      h('li', {}, h('b', {}, '2028 a 2031. Plantación y agua.'), 'Validación comercial de la caña antes de ampliar la plantación. Plantación de 17,5 ha de guadua, cacao con riego, albarrada y nuevos pozos.'),
      h('li', {}, h('b', {}, '2032 a 2035. Primera cosecha y preservado.'), `Cosecha de prueba y acuerdo de compra antes de construir la planta. Planta de preservado por módulos entre 2032 y 2034. Reservorios y cisterna según la estrategia. ${p === 'A' ? 'A transfiere desde 2032.' : `${p} acumula caja para la etapa pecuaria.`}`),
      h('li', {}, h('b', {}, '2036. Decisión de crecimiento.'), 'Antes de julio, la Orden aplica la regla: sitio de granjas autorizado, permisos sanitarios, mercado, presupuesto y valor. Tilapia en el bajo.'),
      h('li', {}, h('b', {}, '2037 a 2041. Etapa pecuaria, si se aprueba.'), 'Galpones de pollos, granja porcina, sala de faena y chacinados, molino de balanceado y locales de venta. Segundo sitio porcino en 2041.'),
      h('li', {}, h('b', {}, '2042 a 2051. Régimen.'), 'Todas las actividades en marcha. Transferencias estables y reposición de equipos con el fondo propio.'))));

  // validaciones
  const etapas = [...new Set(D.validaciones.map(v => v.etapa))];
  el.append(bloque('validaciones', 'Validaciones antes de invertir',
    P('Cada validación dice qué hay que confirmar, por qué, cómo, quién, cuándo, qué inversión condiciona y qué pasa si el resultado es desfavorable. Las generales afectan a todo el plan. Las de etapa condicionan una inversión puntual.'),
    aviso('dato', 'El agua no figura entre las validaciones: está comprobada. Lo pendiente es la ubicación de reservorios y albarrada.'),
    ...etapas.map(et => h('div', { class: 'sub' }, h('h3', {}, et), ...D.validaciones.filter(v => v.etapa === et).map(v => h('article', { class: 'tarjeta', id: 'val-' + v.n, style: 'margin:12px 0' },
      h('div', { style: 'display:flex;gap:10px;align-items:center;flex-wrap:wrap' }, h('h4', { style: 'margin:0' }, `${v.n}. ${v.tema}`), h('span', { class: 'chip ' + (v.alcance === 'general' ? 'pend' : '') }, v.alcance === 'general' ? 'General' : 'De etapa'), h('span', { class: 'chip' }, String(v.anio))),
      tabla([{ t: '', w: '24%' }, { t: '' }], [['Qué', v.que], ['Por qué', v.porque], ['Cómo', v.como], ['Quién', v.quien], ['Cuándo', v.cuando], ['Inversión condicionada', v.inversion], ['Si el resultado es desfavorable', v.desfavorable]], { caption: v.tema, cls: 'compacta' })))))));

  // calendario de actividades
  const acts = Object.entries(PR.actividades).filter(([, x]) => x.nivel_reg > 1e-6).sort((a, b) => a[1].inicio - b[1].inicio);
  const nombres = acts.map(([k]) => D.actividades_def[k].n.split(':')[0]);
  el.append(bloque('calendario', 'Calendario',
    figura({ titulo: `Inicio de cada actividad, estrategia ${p}`, sub: '2027-2051 · años · ' + nombreP(D, p), fuente: 'Fuente: modelo del proyecto, caso central. Las actividades pecuarias dependen de la decisión de 2036.', alto: Math.max(360, acts.length * 24 + 60),
      datos: { cols: ['Actividad', 'Inicio', 'Estado'], filas: acts.map(([k, x]) => [D.actividades_def[k].n, String(x.inicio), estadoAct(D, k, p).t]) } },
    { grid: { left: 8, right: 24, top: 30, bottom: 8, containLabel: true }, legend: { top: 0 }, tooltip: { trigger: 'item', formatter: q => `${nombres[q.dataIndex]}<br>Desde ${acts[q.dataIndex][1].inicio}` },
      xAxis: { type: 'value', min: 2027, max: 2052, interval: 5, axisLabel: { formatter: v => String(v) } }, yAxis: { type: 'category', data: nombres, inverse: true, axisLabel: { width: 230, overflow: 'truncate' } },
      series: [{ type: 'bar', stack: 'g', silent: true, itemStyle: { color: 'transparent' }, data: acts.map(([, x]) => x.inicio) , tooltip: { show: false } },
        { name: 'Incluida', type: 'bar', stack: 'g', barWidth: 12, data: acts.map(([k, x]) => estadoAct(D, k, p).k === 'si' ? 2052 - x.inicio : 0), itemStyle: { color: COL.oliva } },
        { name: 'Condicionada a la decisión de 2036', type: 'bar', stack: 'g', barWidth: 12, data: acts.map(([k, x]) => estadoAct(D, k, p).k === 'cond' ? 2052 - x.inicio : 0), itemStyle: { color: COL.oro } }] }),
    tabla([{ t: 'Puesta en marcha', n: 1 }, { t: 'Obra' }, { t: 'Pago' }, { t: 'Costo', n: 1 }, { t: 'Vida útil', n: 1 }, { t: 'Condición' }],
      PR.obras.slice().sort((a, b) => a.anio - b.anio).map(o => [String(o.anio), o.n, o.pago || '', o.costo ? usd(o.costo) : 'Ver nota', o.vida ? o.vida + ' años' : '', o.condicion || 'Sin condición']), { caption: `Obras e instalaciones, estrategia ${p}` }),
    h('p', { class: 'peq mute' }, 'Desde 2028, cada obra se paga en la estación seca anterior a su puesta en marcha; las de 2027 se pagan durante 2027. Las obras de la etapa pecuaria empiezan a pagarse en julio de 2036: la decisión de crecimiento se toma antes.'),
    h('p', { class: 'peq mute' }, 'Los locales de venta no tienen un costo de obra propio en el modelo: su alquiler, equipamiento y personal están en los costos comerciales. Las inversiones de cada actividad (plantas, animales, equipos menores) se cuentan en su ficha.')));

  // hitos
  el.append(bloque('hitos', 'Hitos para seguir el plan',
    tabla([{ t: 'Hito' }, { t: `Estrategia ${p}` }, { t: 'Qué muestra' }], [
      ['Último aporte de la Orden', mesTxt(I.mes_ultimo_aporte), 'Desde entonces la explotación se financia con sus ventas.'],
      ['Primera transferencia', String(I.prim), 'El primer año en que el seminario recibe dinero.'],
      ['Decisión de crecimiento', String(D.regla.anio_decision), 'La regla define si se ejecuta la etapa pecuaria.'],
      ['Transferencias todos los años', String(I.prims), 'Desde este año hay transferencia todos los años.'],
      ['Maduración', String(I.madur), 'Las transferencias llegan al 90 % de su promedio de régimen.']], { caption: 'Hitos del caso central' }),
    P('Cada año conviene comparar lo observado con lo previsto: cañas cosechadas y vendidas, precio cobrado, costos, inversión ejecutada y caja. Si los desvíos se acumulan, la regla de 2036 los toma en cuenta.')));

  // permisos
  const N = D.norma;
  el.append(bloque('permisos', 'Permisos y autorizaciones',
    aviso('riesgo', 'Ninguno de estos permisos está otorgado. Figuran como pendientes hasta que la autoridad los emita por escrito.'),
    lista(['Agrocalidad: registro y certificación de las granjas avícola y porcina, con la confirmación por escrito de las exenciones de distancia para granjas del mismo propietario.',
      'Autoridad ambiental: permiso para el sitio de granjas y para el camino. Los dos atraviesan bosque.', 'Orden de San Elías: autorización institucional para intervenir el bosque en el sitio de granjas. Un permiso ambiental no la reemplaza.',
      'Servicio de Rentas Internas: inscripción de la actividad comercial con el régimen tributario confirmado.', 'Camal: acuerdo de faena porcina con tarifa cotizada.']),
    mas('Categorías y distancias de Agrocalidad', tabla([{ t: 'Categoría de granja porcina' }, { t: 'Tamaño' }], N.categorias_cerdos, { caption: 'Resolución 0287 de Agrocalidad' }),
      tabla([{ t: 'Caso' }, { t: 'Distancia' }, { t: 'Norma' }, { t: 'Estado' }], N.aplicacion, { caption: 'Aplicación de las distancias al predio' }),
      P(`Con la escala de A, la granja porcina es traspatio comercial entre 2037 y 2040 y comercial desde 2041. Con B y C es comercial desde 2039.`)),
    siguiente(['Riesgos', 'Escenarios adversos y su manejo', 'riesgos'], ['El predio', 'Ubicaciones pendientes en el mapa', 'predio'], ['Guadua', 'Validaciones de la caña', 'guadua'])));
}
