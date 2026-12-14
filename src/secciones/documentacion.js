import { h, fmt, usd, pct, seccion, nota, tabla, cert, enlace } from '../util.js';
import { IMPLS } from './comun.js';

const valor = (x, v) => v === null || v === undefined ? 'no corresponde' : x.u === '%' ? pct(v) : x.u === 'puestos' ? fmt(v, 1) : usd(v);

export async function render(main, { D }) {
  main.append(h('div', { class: 'eyebrow' }, 'Consulta'), h('h1', {}, 'Metodología, indicadores y fuentes'));
  main.append(h('p', { class: 'lede' }, 'Todas las cifras de la plataforma salen de un solo archivo de datos generado por el modelo del proyecto. Esta sección explica cómo se calculan, qué significa cada indicador, qué supuestos usa el modelo y de dónde salen los datos.'));
  let lib = []; try { lib = await fetch('./descargas/indice.json').then(r => r.json()); } catch (e) { }
  main.append(seccion('Biblioteca', 'Entregables vigentes del proyecto.', lib.length ? tabla(['Archivo', 'Contenido', 'Formato'], lib.map(f => [`<a href="descargas/${encodeURIComponent(f.archivo)}" download>${f.titulo}</a>`, f.desc, f.formato])) : h('p', {}, 'No disponible.')));
  main.append(seccion('Metodología', null, h('ul', {}, ...[
    'El modelo representa la explotación año por año entre 2027 y 2051 y la caja mes por mes. Considera la tierra por clase de aptitud, el trabajo de cada mes, el agua de cada mes de un año seco, la producción, la transformación, la venta por canal y localidad, las inversiones y las reposiciones.',
    'Cada propuesta es una configuración fija: escala y año de inicio de cada actividad, obra e instalación entre 2027 y 2045. Desde 2045 la escala se mantiene y el modelo sigue la producción, la caja y las reposiciones hasta 2051.',
    'Siete personas de la Orden trabajan a tiempo completo en la explotación. El trabajo que excede su capacidad de cada mes se contrata a USD 20 por jornal. El preservado de caña, la faena y los chacinados los hace personal especializado contratado.',
    'Toda la producción vendida sale de la finca. Se compran insumos, pollitos BB, alevines, reproductores, maíz y soya para el alimento, materiales y servicios.',
    'El efectivo externo es la suma de los aportes de la Orden. Cubren el déficit de la caja mensual acumulada y mantienen un mes de egresos operativos como reserva. Cada diciembre se transfiere al seminario lo que excede la reserva, el fondo de reposición y los déficits de los meses que vienen.',
    'Los indicadores de régimen son el promedio de 2042 a 2051. Los valores actuales netos descuentan a 10 % por año los flujos de 2027 a 2051.',
    'El simulador hídrico reproduce las ecuaciones del balance del modelo. El simulador económico usa relaciones lineales sobre un plan fijo y muestra su diferencia con el modelo. El simulador avícola es aritmético y advierte los límites técnicos.',
    'Las pruebas automáticas verifican que la caja mensual reproduzca la del modelo, que cierren las identidades de fuentes y usos, la economía por actividad y los flujos físicos, y que las tablas publicadas coincidan con los indicadores de las tres propuestas.'].map(t => h('li', {}, t)))));
  // diccionario de indicadores
  const DI = D.indicadores_def || [];
  main.append(seccion('Diccionario de indicadores', 'Cada concepto tiene una sola definición. Los valores son los de las tres propuestas.',
    tabla(['Indicador', 'Definición', 'Cálculo', 'Unidad y período', ...IMPLS.map(i => i), 'Uso'], DI.map(x => [`<b>${x.n}</b>`, x.d, x.f, `${x.u}<br><small class="nota">${x.per}</small>`, ...IMPLS.map(i => valor(x, x.valores[i])), x.uso]), { num: [4, 5, 6], cls: 'compacta' }),
    h('details', { class: 'mas' }, h('summary', {}, 'Campo de origen de cada indicador'), tabla(['Indicador', 'Campo en el archivo de datos'], DI.map(x => [x.n, `<code>${x.campo}</code>`])))));
  // supuestos
  const P = D.demografia && D.demografia.param;
  main.append(seccion('Supuestos principales', null, tabla(['Supuesto', 'Valor', 'Origen'], [
    ['Horizonte de evaluación', '2027 a 2051, 25 años', 'Proyecto'], ['Período de régimen', '2042 a 2051', 'Proyecto'], ['Tasa de descuento', pct(D.meta.descuento), 'Proyecto'],
    ['Trabajadores de la Orden', '7 personas a tiempo completo', 'Orden'], ['Jornal contratado y valuación del trabajo de la Orden', 'USD 20 por día', 'Orden'],
    ['Gasto anual del seminario en régimen', `${usd(D.meta.gasto)}${P ? `: ${fmt(P.gasto_reg / (P.gasto_mes * P.meses))} residentes × ${usd(P.gasto_mes)} por mes × ${P.meses} meses` : ''}`, 'Orden'],
    ['Reserva operativa', 'un mes de egresos operativos', 'Política aprobada'], ['Caña curada', 'USD 7 por caña; USD 5 como caso conservador', 'Relevamiento de la Orden'],
    ['Tilapia', '2 ha de estanques', 'Orden'], ['Precios de venta', 'relevados en la zona por la Orden y en fuentes publicadas', 'Ver Fuentes']], {})));
  main.append(seccion('Alcance del modelo', null, h('ul', {},
    h('li', {}, 'Incluye la producción, la transformación, la comercialización, las inversiones, las reposiciones, el trabajo y el agua de la explotación, y el gasto de alimentos que la casa evita.'),
    h('li', {}, 'No incluye préstamos ni aportes distintos del efectivo externo, compra de tierras, lechería ni quesería.'),
    h('li', {}, 'Las oportunidades futuras se describen sin sumarse a las proyecciones. Están en ', h('a', { href: enlace('definitivo') }, 'Tres propuestas según el presupuesto'), '.'))));
  main.append(seccion('Validaciones pendientes', `Se detallan con su protocolo y su consecuencia en ${'<a href="' + enlace('riesgos') + '">Riesgos y validaciones</a>'}.`,
    tabla(['Validación', 'Qué se verifica', 'Cuándo', 'Qué condiciona'], D.validaciones.map(v => [v.n, v.que, v.cuando, v.condiciona]))));
  main.append(seccion('Fuentes', null, tabla(['Fuente', 'Tipo', 'Fecha', 'Enlace o archivo'], D.fuentes.map(f => [f.t, f.tipo, f.fecha, f.url ? `<a href="${f.url}" target="_blank" rel="noopener">abrir</a>` : (f.archivo || 'sin enlace público')]))));
  main.append(seccion('Certidumbre de los datos', 'Cada cifra de la plataforma indica su grado de certidumbre con esta escala.', h('div', { class: 'fila' }, ...Object.entries(D.certidumbre).map(([k, v]) => h('span', {}, cert(k), ' ', v)))));
  main.append(seccion('Privacidad', null, h('p', {}, 'La plataforma no publica credenciales, datos personales, comunicaciones internas ni documentos privados. Las fotos se publican sin metadatos. La hoja topográfica del IGM no se publica por ser material de terceros. Las coordenadas del predio y de sus instalaciones proyectadas se publican porque son la base del proyecto.')));
}
