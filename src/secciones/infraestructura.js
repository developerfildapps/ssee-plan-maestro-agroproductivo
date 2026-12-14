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
  FRIO: ['Núcleo', 'Cámara de frío de la finca; el reparto va con flete refrigerado contratado', ''], SIT2: ['Segundo sitio, a ubicar en el bloque sur', 'Plataforma, camino, agua, cerco y energía para la granja porcina', 'Sin coordenadas: zona de búsqueda'],
  PIL: ['Seminario', 'Pruebas comerciales con establecimientos y pruebas productivas', ''], BEN: ['Núcleo', 'Beneficio de café', ''], VIV: ['Núcleo', 'Vivero bajo sombra', ''], RIE: ['Huerta y cacao', 'Conducción y cabezal de riego', ''], EXT: ['Apiario', 'Extractor y equipo apícola', ''], TOS: ['Núcleo', 'Tostadora y molino de maní y café', '']};
export function render(main, { D, sub }) {
  const i = state.impl;
  main.append(h('div', { class: 'eyebrow' }, 'La producción'), h('h1', {}, 'Infraestructura'));
  main.append(h('p', { class: 'lede' }, 'El predio ya tiene el seminario, un pozo con bomba, tanques, un gallinero, un generador y caminos. Las instalaciones nuevas se construyen por etapas: cada una con su función, capacidad, inversión, actividades que abastece, fechas de construcción y de puesta en servicio, vida útil y condiciones previas.'));
  main.append(seccion('Infraestructura existente', 'Activos del predio que el proyecto aprovecha.', tabla(['Instalación', 'Capacidad o dimensión', 'Uso en el proyecto'], [
    ['Pozo con bomba de 2 HP', 'Llena 10.000 litros en unas 3 horas: 3,3 m³ por hora', 'Agua de la casa y de la producción'], ['Dos tanques', '10.000 litros en total', 'Almacenamiento diario'],
    ['Gallinero', 'Ponedoras para la casa', 'Huevos para el seminario desde 2027'], ['Generador', '8.000 W', 'Respaldo de bombeo y ventiladores'],
    ['Camino nuevo de Lepanto y cisterna', 'Cisterna de hasta 5 m de profundidad formada al extraer tierra', 'Acceso al bajo y al núcleo'], ['Seminario y obra de Lepanto', 'Edificios de la Orden', 'Casa, cocina y depósitos']])));
  const items = D.instalaciones.filter(x => x.usada);
  const card = x => { const det = DET[x.k] || ['', '', ''], acts = (x.req || []).map(a => D.actividades.find(y => y.a === a)).filter(Boolean);
    return h('div', { class: 'card', id: 'i-' + x.k, style: sub === x.k ? 'outline:3px solid var(--oro)' : '' }, h('div', { class: 'eyebrow' }, x.tipo === 'agua' ? 'Obra de agua' : 'Instalación'), h('h3', {}, x.n),
      h('dl', { class: 'kv' }, h('dt', {}, 'Ubicación'), h('dd', {}, det[0] || 'sin ubicación definida'), h('dt', {}, 'Capacidad'), h('dd', {}, det[1] || (x.m3mes ? fmt(x.m3mes) + ' m³ por mes de seca' : 'no corresponde')), h('dt', {}, 'Equipamiento'), h('dd', {}, det[2] || 'sin equipamiento'),
        h('dt', {}, 'Inversión'), h('dd', {}, usd(x.c) + (x.vida ? ` · vida útil ${x.vida} años` : '')), h('dt', {}, 'Abastece'), h('dd', {}, acts.length ? acts.map(a => a.n).join('; ') : 'toda la explotación'),
        h('dt', {}, 'Puesta en servicio'), h('dd', {}, IMPLS.map(k => `${k}: ${x.anios[k] || 'no se construye'}`).join(' · ')),
        h('dt', {}, 'Construcción y pago'), h('dd', {}, obraTxt(x)), h('dt', {}, 'Reposición'), h('dd', {}, x.vida && x.vida < 30 ? `cada ${x.vida} años, pagada en la estación seca de su año` : 'no se repone en el horizonte'),
        h('dt', {}, 'Condiciones previas'), h('dd', {}, x.estado))); };
  const MS = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
  function obraTxt(x) { const g = (D.gantt[i] || []).find(t => t.id === x.k); if (!g || !g.inicio_t) return `propuesta ${i}: no se construye`;
    const a = Math.floor(g.inicio_t + 1e-6), m0 = Math.round((g.inicio_t - a) * 12), b = Math.floor(g.fin_t - 1e-6), m1 = Math.round((g.fin_t - b) * 12) - 1;
    return `propuesta ${i}: ${MS[m0]} de ${a} a ${MS[(m1 + 12) % 12]} de ${b}`; }
  main.append(h('div', { class: 'grid g2' }, ...items.map(card)));
  const A = D.avicola;
  main.append(seccion('Galpones avícolas', null, h('p', {}, `La unidad avícola se construye por secciones de 12 × 30 m: ${IMPLS.map(k => `${k} ${fmt(D.impl[k].fisico[D.impl[k].fisico.length - 1].secciones)}`).join(', ')} secciones. El sitio admite hasta nueve, en tres galpones de 12 × 90 m. Galpón de caña guadua condicionado: USD ${fmt(A.pres.efectivo_m2, 1)} por m² en efectivo y ${fmt(A.pres.jor_m2, 2)} jornales por m². Convencional de referencia: USD 100 por m² con equipo, sin cotización. `, h('a', { href: enlace('avicola') }, 'Ver el diseño completo →'))));
  main.append(nota('Pendientes de cotización: planta de alimento, faena, sala de chacinados, cámara de frío, cubierta, malla, cortinas y equipo de galpones. Las habilitaciones sanitarias de faena y de la sala de chacinados no tienen costo ni plazo relevado.', 'cond'));
  if (sub) setTimeout(() => { const e = document.getElementById('i-' + sub); if (e) e.scrollIntoView({ block: 'center' }); }, 50);
}
