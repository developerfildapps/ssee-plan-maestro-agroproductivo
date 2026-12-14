import { h, fmt, usd, pct, state, setState, mesTxt, tabla, seccion, nota, enlace } from '../util.js';
import { grafico, cascada, ejeUSD, IMPLCOL } from '../charts.js';
import { info, implCard, IMPLS, tag } from './comun.js';

export function render(main, ctx) { return ctx.seccion === 'proposito' ? proposito(main, ctx) : inicio(main, ctx); }

function inicio(main, { D, ir }) {
  const i = state.impl, im = D.impl[i], r = im.resumen;
  main.append(h('div', { class: 'hero' },
    h('div', {}, h('div', { class: 'eyebrow' }, 'Manabí, Ecuador'),
      h('h1', {}, 'Plan Maestro Agroproductivo'),
      h('p', { class: 'sub' }, 'Seminario de Pedro Pablo Gómez · Orden de San Elías'),
      h('p', { class: 'lede' }, 'Una explotación propia de 107 ha produce alimentos para el seminario, vende lo que produce y transforma, genera trabajo y sostiene una parte del gasto de la casa. El bosque del bloque sur y las riberas quedan protegidos.'),
      h('div', { class: 'fila' }, h('a', { class: 'btn', href: enlace('definitivo') }, 'Ver las tres propuestas'), h('a', { class: 'btn sec', href: enlace('mapa') }, 'Recorrer el mapa'), h('a', { class: 'btn sec', href: enlace('presentacion') }, 'Ver la presentación'))),
    h('figure', { style: 'margin:0' }, h('img', { src: 'fotos/f3-05.jpg', alt: 'Laderas verdes y agua en superficie junto al camino nuevo de Lepanto, 9 de diciembre de 2026' }),
      h('figcaption', { class: 'nota' }, 'Junto al camino nuevo de Lepanto, 9 de diciembre de 2026. Foto de la Orden.'))));
  main.append(h('div', { class: 'eyebrow' }, 'Propuesta seleccionada: ', i, ' · ', im.nombre));
  main.append(h('div', { class: 'kpis' },
    kp(usd(r.ext), `Efectivo externo, presupuesto de ${usd(im.tope)}`, info(D, 'ext')),
    kp(usd(r.e20), 'VAN económico', info(D, 'e20')),
    kp(usd(r.treg), 'Transferencia anual al seminario', info(D, 'treg')),
    kp(usd(r.evit), 'Autoconsumo anual', info(D, 'evit')),
    kp(pct(r.cobT), 'Cobertura institucional del gasto', info(D, 'cob_inst')),
    kp(fmt(r.emp, 1), 'Puestos de trabajo remunerados', info(D, 'emp')),
    kp(String(r.prims || 'no llega'), 'Transferencias todos los años desde'),
    kp(usd(r.ventas), 'Facturación anual en régimen', info(D, 'ventas'))));
  main.append(nota(`Gasto anual del seminario en régimen: ${usd(D.meta.gasto)}, con ${fmt(D.demografia.central.anual.residentes[20])} residentes. En ${state.anio} el gasto es ${usd(D.meta.gasto_serie[state.anio - 2027])}; la evolución año por año está en <a href="#/seminario">Gasto del seminario</a>. Régimen: ${D.meta.regimen}. ${D.meta.nota} La cobertura institucional suma la transferencia y el autoconsumo. El autoconsumo es comida que la casa deja de comprar: no es dinero disponible.`));
  main.append(seccion('Resumen ejecutivo', null, h('ul', {}, ...D.definitivo.comparacion.hechos.map(t => h('li', {}, t))),
    h('p', {}, h('a', { class: 'btn', href: enlace('definitivo') }, 'Ver la comparación de las tres propuestas'), ' ', h('a', { class: 'btn sec', href: enlace('propuestas') }, 'Ver el plan de la propuesta ' + i))));
  // de la facturación al aporte
  const c = im.cascada;
  const el = h('div', { class: 'chart' });
  main.append(seccion('De la facturación al aporte', 'La facturación no es ganancia. Del total vendido se descuentan costos, mano de obra contratada, estructura, inversión y reposiciones. Queda el flujo monetario. El ahorro alimentario se suma aparte.', el));
  cascada(el, [{ n: 'Facturación', v: c.ventas, tipo: 'total' }, { n: 'Costos operativos', v: -c.costos }, { n: 'Mano de obra contratada', v: -c.mano_obra }, { n: 'Estructura y coordinación', v: -c.estructura },
    { n: 'Inversión y reposición', v: -(c.inversion + c.reposicion) }, { n: 'Flujo monetario', v: c.caja, tipo: 'total' }, { n: 'Autoconsumo', v: c.evitado }, { n: 'Aporte con autoconsumo', v: c.aporte, tipo: 'total' }], 'Cascada de la facturación al aporte');
  // propuestas
  const cards = h('div', { class: 'implcards' }, ...IMPLS.map(x => implCard(D, x, () => setState({ impl: x }))));
  main.append(seccion('Tres propuestas definitivas según el capital disponible', 'A, eficiencia económica, con hasta USD 100.000, tiene el mayor VAN económico. B, mayor cobertura institucional, con hasta USD 200.000, y C, máxima cobertura y empleo, con hasta USD 300.000, cubren más gasto y emplean más personas a cambio de menor eficiencia económica.', cards,
    h('p', {}, h('a', { href: enlace('definitivo') }, 'Ver qué decisiones explican las diferencias →'))));
  // qué produce
  const f = D.impl[i].fisico[D.impl[i].fisico.length - 1], fil = [];
  if (f.pollitos) fil.push(['Pollos de engorde', `${fmt(f.pollitos)} pollitos por año en ${fmt(f.secciones)} secciones de galpón`, 'Sitio sur-sudeste']);
  if (f.cerdos) fil.push(['Cerdos y chacinados', `${fmt(f.cerdos)} cerdos y ${fmt(f.chacinados_t, 1)} t de chacinados`, 'Traspatio y segundo sitio a ubicar']);
  if (f.tilapia_ha) fil.push(['Tilapia', ha2(f.tilapia_ha) + ' de estanques', 'Bajo']);
  if (f.guadua_ha) fil.push(['Guadua', `${ha2(f.guadua_ha)} y ${fmt(f.canas_preservadas)} cañas preservadas`, 'Riberas, laderas fuertes y bajo']);
  fil.push(['Café, cacao, miel y huevos', `${ha2(f.cafe_ha)} de café, ${ha2(f.cacao_ha)} de cacao, ${fmt(f.colmenas)} colmenas, ${fmt(f.gallinas)} gallinas`, 'Bloque norte']);
  fil.push(['Red comercial', `${fmt(f.locales)} ${f.locales === 1 ? 'local propio' : 'locales propios'}, ${fmt(f.clientes)} clientes y flete contratado`, 'Comercios, instituciones, mayoristas, locales propios y venta en origen']);
  main.append(seccion('Qué produce la finca en régimen', null, tabla(['Actividad', 'Escala', 'Dónde'], fil, { caption: `Propuesta ${i}, régimen` })));
  // cómo leer
  main.append(seccion('Cómo recorrer la plataforma', null, h('div', { class: 'grid g3' },
    card('En cinco minutos', 'Esta portada, el propósito y la presentación ejecutiva cuentan qué es el proyecto, dónde está, qué produce y cuánto necesita.', 'presentacion', 'Presentación'),
    card('En detalle', `El mapa, las ${D.actividades.filter(a => (a.por_impl[i] || {}).escala > 1e-6).length} actividades de la propuesta ${i}, el diseño avícola, el agua, la comercialización y el cronograma.`, 'actividades', 'Actividades'),
    card('Para el análisis técnico', 'Los planes por propuesta, la economía, los riesgos y la metodología muestran parámetros, fuentes, hipótesis y escenarios.', 'documentacion', 'Fuentes y método'))));
  main.append(nota('Arriba a la derecha se elige la propuesta y el año. Toda la plataforma usa esa selección. Cada enlace conserva la selección y se puede compartir.'));
}
const kp = (v, l, i) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, v), h('div', { class: 'kpi-l' }, l, i || null));
const ha2 = v => fmt(v, 2) + ' ha';
const card = (t, p, s, b) => h('div', { class: 'card' }, h('h3', {}, t), h('p', {}, p), h('a', { href: enlace(s) }, b + ' →'));

function proposito(main, { D }) {
  const r = D.impl[state.impl].resumen;
  main.append(h('div', { class: 'eyebrow' }, 'Propósito del proyecto'), h('h1', {}, 'Para qué se hace'));
  main.append(h('p', { class: 'lede' }, `Hoy el seminario gasta ${usd(D.meta.gasto_actual)} por año con 20 personas. Con 8 ingresos por año y nueve años de formación llega a ${fmt(D.demografia.central.anual.residentes[20])} residentes y a un gasto de ${usd(D.meta.gasto)} por año. Los 100 residentes son la capacidad máxima de la casa. La Orden fijó como meta que la explotación cubra al menos el 60 % del gasto de cada año a largo plazo, con producción propia y trabajo humano. Con la tierra apta y el agua de seca del predio las tres propuestas quedan entre ${pct(Math.min(...IMPLS.map(x => D.definitivo.props[x].m.cobT)), 1)} y ${pct(Math.max(...IMPLS.map(x => D.definitivo.props[x].m.cobT)), 1)} del gasto de régimen.`));
  main.append(h('div', { class: 'grid g3' },
    card2('Sostener el seminario', `En la propuesta ${state.impl} el seminario recibe en régimen ${usd(r.treg)} por año de transferencia y ${usd(r.evit)} de comida propia: el ${pct(r.cobT)} del gasto. Para el 60 % faltan ${usd(r.falta60)} por año.`),
    card2('Producir alimentos', `La casa deja de comprar ${usd(r.evit)} por año de comida propia: pollo, cerdo, embutidos, huevos, hortalizas, frutas, maíz, arroz, café, miel y tilapia.`),
    card2('Desarrollar una explotación propia', 'Todo lo que se vende sale de la producción del predio. Se compran insumos, pollitos BB, reproductores, alevines, semillas, material de implantación y materiales. Los cerdos se crían en ciclo completo con madres propias: no se compran lechones para engorde. No se compra producto terminado para revender.'),
    card2('Generar empleo', `Además de los jornales de la Orden, el proyecto paga ${fmt(r.emp, 1)} puestos equivalentes en régimen. La tecnología se usa para ayudar al trabajo y no para reemplazarlo.`),
    card2('Aprovechar el territorio con cuidado', `La producción usa ${fmt(D.territorio.usada_produccion[state.impl], 1)} de las ${fmt(D.territorio.disponible_produccion, 1)} ha aptas fuera de las áreas excluidas. El bosque del bloque sur, las riberas y las laderas muy fuertes quedan protegidos.`),
    card2('Preservar el patrimonio natural', `El sitio de granjas del bloque sur ocupa ${fmt(D.avicola.terr.sitio.ha25, 2)} ha dentro del bosque y necesita autorización de desmonte. Es una de las condiciones del proyecto.`)));
  const el = h('div', { class: 'chart' });
  main.append(seccion('Cobertura del gasto en el tiempo', 'Transferencia más autoconsumo de cada propuesta frente al 60 % del gasto de cada año. El gasto crece con la población del seminario hasta 2034. Las líneas muestran proyecciones del modelo.', el));
  const anios = D.meta.anios;
  grafico(el, { aria: 'Aporte anual por propuesta y meta del 60 %', xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(),
    series: [...IMPLS.map(i => ({ name: `${i} · ${D.impl[i].corto}`, type: 'line', symbol: 'none', lineStyle: { width: i === state.impl ? 4 : 2 }, color: IMPLCOL[i], data: anios.map((_, k) => D.definitivo.props[i].serie.transf[k] + D.definitivo.props[i].serie.autoconsumo[k]) })),
      { name: '60 % del gasto', type: 'line', symbol: 'none', lineStyle: { type: 'dashed', color: '#9b3b2f' }, color: '#9b3b2f', data: D.meta.gasto_serie.map(g => 0.6 * g) }] });
  main.append(seccion('Principios que no se negocian', null, h('ul', {},
    ...['Producción agropecuaria propia, transformación propia y venta de lo propio.', 'Máxima ganancia sostenible con trabajo humano digno y sin automatizaciones cuyo fin principal sea sustituir trabajadores.', 'Uso de todo el territorio apto y protección del bosque, las riberas y las pendientes.',
      'Alimentos para el seminario.', 'El menor efectivo externo razonable sin achicar el proyecto.', 'Crecimiento por etapas, con cada inversión condicionada a su prueba.'].map(t => h('li', {}, t)))));
}
const card2 = (t, p) => h('div', { class: 'card' }, h('h3', {}, t), h('p', {}, p));
