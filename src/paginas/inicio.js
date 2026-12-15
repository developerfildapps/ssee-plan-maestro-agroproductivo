import { h, fmt, usd, pct, state, ruta, PROPS, COLP, kpi, p as P } from '../util.js';
import { enVista, nombreP } from './comun.js';

export function render(el, { D }) {
  const M = D.meta, pr = D.props, I = pr[state.p].ind;
  const hero = h('section', { class: 'hero', style: `background-image:url(fotos/f3-10.jpg)`, 'aria-label': 'Presentación' },
    h('div', { class: 'hero-in' }, h('div', { class: 'eyebrow' }, 'Orden de San Elías · Jipijapa, Manabí'),
      h('h1', {}, 'Un plan para que el seminario produzca, dé trabajo y se sostenga'),
      h('p', {}, `El Seminario de Pedro Pablo Gómez tiene ${fmt(D.territorio.total_ha, 2)} ha. Este plan ordena qué producir en esa tierra, con qué capital, en qué orden y con qué condiciones, para cubrir una parte creciente del gasto de la comunidad con producción propia.`),
      h('p', {}, h('a', { class: 'btn', href: ruta('estrategias') }, 'Ver las tres estrategias'), ' ', h('a', { class: 'btn sec', style: 'background:transparent;color:#fff;border-color:#fff', href: ruta('presentacion') }, 'Presentación ejecutiva'))),
    h('span', { class: 'credito' }, 'Bajo junto a Lepanto, recorrida del 9 de diciembre de 2026'));
  el.parentElement.classList.add('con-hero'); el.before(hero);

  el.append(h('section', { class: 'bloque', 'aria-labelledby': 'que-t' }, h('h2', { id: 'que-t' }, 'Qué es y por qué'),
    h('div', { class: 'grid2' },
      h('div', {}, P(`La comunidad del seminario gasta hoy ${usd(M.gasto_actual)} por año. Con el ingreso previsto de ocho seminaristas por año y una formación de nueve años, el gasto crece hasta un promedio de ${usd(M.gasto_regimen)} por año entre 2042 y 2051.`),
        P('El plan propone una explotación agropecuaria propia: guadua, cultivos, frutales, café y cacao, huerta, tilapia y apicultura desde los primeros años. Las granjas de pollos y cerdos y los chacinados llegan después, solo si se cumplen condiciones de presupuesto, valor, permisos y mercado.'),
        P('Todo lo que se vende sale del predio. No hay compra y reventa. El bosque del bloque sur se conserva.')),
      h('div', {}, h('div', { class: 'kpis', style: 'grid-template-columns:1fr 1fr' },
        kpi(usd(M.gasto_actual), 'gasto anual actual', '20 personas, USD 450 por persona y mes durante 11 meses'),
        kpi(usd(M.gasto_regimen), 'gasto anual promedio 2042-2051', 'Proyección demográfica con datos de la Orden'),
        kpi(fmt(D.territorio.total_ha, 2) + ' ha', 'superficie del predio', 'Levantamiento topográfico 2025'),
        kpi(M.orden_personas + ' personas', 'de la Orden trabajan en la explotación', `${fmt(M.jornales_orden)} jornales por año, valorados a ${usd(M.jornal)}`))))));

  el.append(h('section', { class: 'bloque', 'aria-labelledby': 'prop-t' }, h('h2', { id: 'prop-t' }, 'Tres estrategias según el capital que la Orden autorice'),
    P('Las tres usan la misma tierra y el mismo método. Difieren en la escala de las granjas, en el capital que piden y en lo que devuelven. Elegí una para ver toda la plataforma con sus cifras.'),
    h('div', { class: 'tres' }, PROPS.map(p => { const x = pr[p].ind; return h('article', { class: 'prop-card', style: `border-top-color:${COLP[p]}` },
      h('div', { class: 'eyebrow', style: `color:${COLP[p]}` }, `Estrategia ${p}`), h('h3', {}, pr[p].nombre), h('p', { class: 'lema' }, lemas[p]),
      h('dl', {}, h('dt', {}, 'Presupuesto autorizado'), h('dd', {}, usd(x.tope)), h('dt', {}, 'Efectivo externo necesario'), h('dd', {}, usd(x.ext)),
        h('dt', {}, 'Transferencia anual en régimen'), h('dd', {}, usd(x.treg)), h('dt', {}, 'Cobertura del gasto en régimen'), h('dd', {}, pct(x.cobT)),
        h('dt', {}, 'Primera transferencia'), h('dd', {}, String(x.prim)), h('dt', {}, 'Empleo contratado'), h('dd', {}, fmt(x.emp, 1) + ' puestos')),
      h('button', { class: 'btn' + (p === state.p ? '' : ' sec'), onclick: () => { location.hash = `#/estrategias?p=${p}`; } }, p === state.p ? 'Estrategia en vista · ver detalle' : `Ver la estrategia ${p}`)); })),
    h('p', { class: 'peq mute' }, 'Régimen: promedio de 2042 a 2051, con todas las actividades en marcha. Las cifras son proyecciones del modelo, no resultados obtenidos.')));

  el.append(h('section', { class: 'bloque', 'aria-labelledby': 'res-t' }, h('h2', { id: 'res-t' }, `Qué obtiene la Orden con la estrategia ${state.p}`), enVista(D),
    h('div', { class: 'kpis' },
      kpi(usd(I.treg), 'transferencia anual en régimen', 'Dinero que la explotación entrega a la Orden cada año, promedio 2042-2051'),
      kpi(usd(I.evit), 'alimentos propios por año', 'Valor de lo que el seminario deja de comprar'),
      kpi(pct(I.cobT), 'del gasto cubierto en régimen', 'Transferencia más alimentos propios sobre el gasto'),
      kpi(pct(I.cob41), 'del gasto cubierto hasta 2041', 'Los primeros quince años cubren poco: la producción está madurando'),
      kpi(usd(I.ext), 'aporte de la Orden', `Último aporte en ${I.ultimo_aporte}`),
      kpi(fmt(I.emp, 1), 'puestos contratados', 'Además de las siete personas de la Orden')),
    h('p', {}, h('a', { href: ruta('economia') }, 'Cómo se llega a estas cifras'), ' · ', h('a', { href: ruta('riesgos') }, 'Qué pasa si algo sale peor'))));

  el.append(h('section', { class: 'bloque', 'aria-labelledby': 'dec-t' }, h('h2', { id: 'dec-t' }, 'Qué tiene que decidir la Orden'),
    h('ol', { class: 'pasos' },
      h('li', {}, h('b', {}, 'El presupuesto que autoriza.'), `USD 100.000 para A, USD 200.000 para B o USD 300.000 para C. Con USD 200.000, la estrategia A cumple todos los criterios evaluados en ${D.escenarios.resumen.A200.cumplen_todos} de los ${D.escenarios.lista.length} escenarios adversos.`),
      h('li', {}, h('b', {}, 'La prioridad entre eficiencia y cobertura.'), `A rinde más por dólar invertido. B cubre más gasto en régimen y emplea más personas, con un efectivo externo mayor y transferencias desde ${pr.B.ind.prim}.`),
      h('li', {}, h('b', {}, 'El sitio de las granjas.'), 'El sitio sur-sudeste tiene bosque. Antes de la etapa pecuaria la Orden decide si lo autoriza o si se busca otro sitio.'),
      h('li', {}, h('b', {}, 'Las validaciones de los primeros años.'), 'Régimen tributario, comprador y unidad de la caña, inventario del guadual y ubicación de reservorios y albarrada.')),
    h('p', {}, h('a', { href: ruta('implementacion') }, 'Ver todas las validaciones y el calendario'))));

  el.append(h('section', { class: 'bloque', 'aria-labelledby': 'ruta-t' }, h('h2', { id: 'ruta-t' }, 'Por dónde empezar'),
    h('div', { class: 'rutas' },
      ruta4('Autoridades de la Orden', 'Las tres estrategias, el efecto de más capital y las decisiones pendientes.', 'estrategias'),
      ruta4('Lectura económica', 'Facturación, excedente, inversión, aportes, transferencias, VAN y TIR.', 'economia'),
      ruta4('Lectura técnica', 'El predio, el sistema productivo, el agua y la guadua.', 'produccion'),
      ruta4('Puesta en marcha', 'Validaciones por etapa, calendario de obras y riesgos.', 'implementacion'))));

  el.append(h('section', { class: 'bloque', 'aria-labelledby': 'terr-t' }, h('h2', { id: 'terr-t' }, 'El predio'),
    h('div', { class: 'grid2' },
      h('div', {}, P(`El bloque norte reúne el seminario, la obra de Lepanto, el núcleo con la bomba y los tanques, la tierra abierta y un bajo que se anega con lluvias fuertes. El bloque sur está cubierto de bosque en ${fmt(48.83, 2)} ha.`),
        P('La parte cultivable es chica: la mayor parte del predio es bosque, vegetación secundaria, laderas fuertes y riberas. Por eso la guadua ocupa las laderas, riberas y el bajo, y los cultivos anuales quedan en el plano y la ladera abierta.'),
        h('p', {}, h('a', { class: 'btn sec', href: ruta('predio') }, 'Abrir el mapa del predio'))),
      h('figure', { class: 'fig', style: 'padding:0;overflow:hidden' }, h('img', { src: 'data/img/color_real_20261107.png', alt: 'Imagen satelital en color real del predio, 7 de noviembre de 2026', style: 'width:100%;max-height:520px;object-fit:contain;background:#d8d2c2' }),
        h('figcaption', { class: 'st', style: 'padding:8px 12px' }, 'Imagen satelital en color real del 7 de noviembre de 2026. Sentinel-2.')))));
}
const lemas = {
  A: 'Pide el menor aporte, entrega transferencias desde 2032 y obtiene el mayor beneficio por dólar invertido.',
  B: 'Pide más capital para granjas más grandes. Cubre más gasto en régimen y emplea más personas.',
  C: 'La misma explotación que B con un presupuesto de USD 300.000. El margen sirve de respaldo y no agranda la explotación.' };
const ruta4 = (t, d, r) => h('a', { class: 'ruta', href: ruta(r) }, h('b', {}, t), h('span', {}, d));
