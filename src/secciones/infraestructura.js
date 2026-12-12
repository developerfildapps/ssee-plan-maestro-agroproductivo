import { h, fmt, usd, state, seccion, nota, tabla, enlace } from '../util.js';
import { IMPLS } from './comun.js';

const DET = {
  SIT: ['Sitio de granjas sur-sudeste', 'Plataformas, agua, luz, cerco y filtro sanitario', 'Acometida de 600 m, conducción y dos tanques, 420 m de cerco, vestuario y arco de desinfección'],
  CAM: ['Del seminario al sitio sur-sudeste', 'Camino de unos 600 m a media ladera', 'Pendiente máxima de 9 %, dos alcantarillas'],
  BOD: ['Sitio de granjas', 'Reserva de 30 t de alimento y maíz', 'Bodega de 80 m² y dos silos de 10 t'],
  MOL2: ['Sitio de granjas', '1 a 2 t por hora', 'Molino de martillos y mezcladora; un turno alcanza para todas las especies'],
  SALm: ['Sitio de granjas', 'Hasta 1.133 pollos por día de faena', 'Línea manual con enfriado y cámara chica'],
  SALA: ['Núcleo', 'Despiece, chacinados y faena de aves con permisos', 'Requiere habilitación sanitaria'],
  LAC: ['Núcleo', 'Queso con leche propia', 'Requiere habilitación sanitaria'], PRES: ['Núcleo', 'Preservado y secado de caña', 'Pileta de inmersión y secadero'],
  FRIO: ['Núcleo', 'Camioneta con furgón térmico y cámara, reemplazada por el camión del sistema comercial', ''], SIT2: ['Segundo sitio, a ubicar en el bloque sur', 'Plataforma, camino, agua, cerco y energía para la granja porcina', 'Sin coordenadas: zona de búsqueda'],
  PIL: ['Seminario', 'Pruebas comerciales con establecimientos y pruebas productivas', ''], BEN: ['Núcleo', 'Beneficio de café', ''], VIV: ['Núcleo', 'Vivero bajo sombra', ''], RIE: ['Huerta y cacao', 'Conducción y cabezal de riego', ''], EXT: ['Apiario', 'Extractor y equipo apícola', ''], TOS: ['Núcleo', 'Tostadora y molino de maní y café', '']};
export function render(main, { D, sub }) {
  const i = state.impl;
  main.append(h('div', { class: 'eyebrow' }, 'Agroindustria e infraestructura'), h('h1', {}, 'Instalaciones y obras'));
  main.append(h('p', { class: 'lede' }, 'Cada instalación con su función, capacidad, inversión, actividades que abastece y año de puesta en marcha en cada implementación. Ninguna existe todavía salvo las del seminario.'));
  const items = D.instalaciones.filter(x => x.usada);
  const card = x => { const det = DET[x.k] || ['', '', ''], acts = (x.req || []).map(a => D.actividades.find(y => y.a === a)).filter(Boolean);
    return h('div', { class: 'card', id: 'i-' + x.k, style: sub === x.k ? 'outline:3px solid var(--oro)' : '' }, h('div', { class: 'eyebrow' }, x.tipo === 'agua' ? 'Obra de agua' : 'Instalación'), h('h3', {}, x.n),
      h('dl', { class: 'kv' }, h('dt', {}, 'Ubicación'), h('dd', {}, det[0] || 'sin ubicación definida'), h('dt', {}, 'Capacidad'), h('dd', {}, det[1] || (x.m3mes ? fmt(x.m3mes) + ' m³ por mes de seca' : 'no corresponde')), h('dt', {}, 'Equipamiento'), h('dd', {}, det[2] || 'sin equipamiento'),
        h('dt', {}, 'Inversión'), h('dd', {}, usd(x.c) + (x.vida ? ` · vida útil ${x.vida} años` : '')), h('dt', {}, 'Abastece'), h('dd', {}, acts.length ? acts.map(a => a.n).join('; ') : 'toda la explotación'),
        h('dt', {}, 'Puesta en marcha'), h('dd', {}, IMPLS.map(k => `${k}: ${x.anios[k] || 'no se construye'}`).join(' · ')), h('dt', {}, 'Estado'), h('dd', {}, x.estado))); };
  main.append(h('div', { class: 'grid g2' }, ...items.map(card)));
  const A = D.avicola;
  main.append(seccion('Galpones avícolas', null, h('p', {}, `Tres galpones de 12 × 90 m en nueve secciones. Presupuesto de referencia: USD 100 por m² con equipo, sin cotización. Caña guadua (implementación B): USD ${fmt(A.pres.efectivo_m2, 1)} por m² en efectivo y ${fmt(A.pres.jor_m2, 2)} jornales de la Orden por m². `, h('a', { href: enlace('avicola') }, 'Ver el diseño completo →'))));
  main.append(nota('Pendientes de cotización: planta de alimento, faena, sala de chacinados, planta láctea, cámara de frío, cubierta, malla, cortinas y equipo de galpones. Las habilitaciones sanitarias de faena, sala y quesería no tienen costo ni plazo relevado.', 'cond'));
  if (sub) setTimeout(() => { const e = document.getElementById('i-' + sub); if (e) e.scrollIntoView({ block: 'center' }); }, 50);
}
