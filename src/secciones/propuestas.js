// plan ejecutable de cada propuesta definitiva. Etapas, inversiones, personal, infraestructura, actividades,
// decisiones condicionadas, crecimiento físico y economía por actividad. Las cifras salen de D.definitivo y de D.impl.
import { h, fmt, usd, usdS, pct, state, setState, seccion, nota, tabla, enlace } from '../util.js';
import { grafico, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS, tag } from './comun.js';

const lista = xs => xs && xs.length ? xs.join(', ') : 'ninguna';
export function render(main, { D }) {
  const F = D.definitivo, i = state.impl, P = F.props[i], m = P.m, im = D.impl[i], anios = D.meta.anios, PL = F.planes[i];
  main.append(h('div', { class: 'eyebrow' }, 'Plan de cada propuesta'), h('h1', {}, h('span', {}, tag(i), ' ', P.nombre)));
  main.append(h('div', { class: 'fila', role: 'group', 'aria-label': 'Propuesta' }, ...IMPLS.map(x => h('button', { class: 'btn' + (x === i ? '' : ' sec'), onclick: () => setState({ impl: x }) }, `${x} · ${F.props[x].nombre}`))));
  main.append(h('p', { class: 'lede' }, `Presupuesto máximo de ${usd(P.presupuesto)}. Necesita ${usd(m.ext)} de efectivo externo con un mes de reserva y deja ${usd(m.holgura)} sin comprometer. Transfiere ${usd(m.treg)} por año en régimen y la casa ahorra ${usd(m.evit)} en comida propia: ${pct(m.cobT)} del gasto. Emplea ${fmt(m.emp, 1)} puestos remunerados.`));

  // ---------------------------------------------------------------- etapas
  const fr = (t, xs) => xs && xs.length ? h('p', { style: 'margin:4px 0' }, h('b', {}, t + ': '), xs.join(', ') + '.') : null;
  main.append(seccion('Etapas', 'Qué empieza, qué se amplía y qué se construye en cada etapa, con la inversión, los aportes de la Orden y las transferencias de cada tramo.',
    h('div', { class: 'grid g2' }, ...PL.etapas.map(e => h('div', { class: 'card' }, h('div', { class: 'eyebrow' }, e.desde === e.hasta ? String(e.desde) : `${e.desde} a ${e.hasta}`), h('h3', {}, e.n),
      fr('Empiezan', e.inicia), fr('Se amplían', e.amplia), fr('Obras', e.obras), fr('Locales propios', e.locales.map(l => F.diferencias.locales_n[l] || l)),
      (!e.inicia.length && !e.amplia.length && !e.obras.length) ? h('p', { style: 'margin:4px 0' }, 'Operación con la escala alcanzada y reposiciones.') : null))),
    tabla(['Etapa', 'Años', 'Inversión y reposición', 'Aporte externo', 'Aporte acumulado al cierre', 'Transferencias', 'Puestos contratados (máximo)'],
      PL.etapas.map(e => [e.n, e.desde === e.hasta ? e.desde : `${e.desde} a ${e.hasta}`, usd(e.inversion), usd(e.aporte_ext), usd(e.aporte_acum), usd(e.transf), fmt(e.contratados_max, 1)]), { num: [2, 3, 4, 5, 6] }),
    nota(`El aporte acumulado nunca pasa ${usd(P.presupuesto)}. Si una ampliación lo llevaría por encima, la ampliación se posterga.`)));

  // ---------------------------------------------------------------- personal y responsables
  main.append(seccion('Personal y responsables', null,
    tabla(['Rol', 'Quién', 'Cantidad en régimen'], [
      ['Dirección y decisiones', 'Superior de la Orden con dos padres', 'Revisión anual y en cada punto de decisión'],
      ['Administración, trámites y compras', 'Padre administrador', '1, de la Orden'],
      ['Producción', 'Siete trabajadores permanentes de la Orden', '7 personas a tiempo completo'],
      ['Producción contratada', 'Jornaleros permanentes y estacionales', `${fmt(m.perm_reg, 1)} permanentes y ${fmt(m.estac_reg, 1)} estacionales; ${fmt(m.emp_prod, 1)} puestos equivalentes`],
      ['Transformación', 'Personal contratado especializado: chacinados, preservado y maní', `${fmt(m.ind, 1)} puestos equivalentes, dentro de los productivos`],
      ['Comercialización', 'Responsable comercial, vendedores, administración comercial, encargados y vendedores de locales; el reparto va con flete contratado', `${fmt(m.emp_com, 1)} puestos con cargas de ley`],
      ['Sanidad', 'Veterinario autorizado, por servicio', 'Según calendario sanitario'],
      ['Obras', 'Contratistas, dentro del costo de cada obra', 'Por obra']]),
    nota(`Pico de contratación: ${fmt(m.hpico)} jornales por mes, unas ${fmt(m.pers_pico, 1)} personas, en ${m.anio_pico}. ${m.hpico > 400 ? `Pasa los 400 jornales por mes durante ${m.meses_400} meses: la contratación se programa por etapas con el registro de personas por oficio.` : 'Entra en 400 jornales por mes.'}`)));

  // ---------------------------------------------------------------- decisiones condicionadas
  main.append(seccion('Decisiones condicionadas', 'Cada inversión espera su condición. Si la condición no se cumple, la tabla dice qué se hace en su lugar.',
    tabla(['Cuándo', 'Decisión', 'Responsable', 'Depende de', 'Inversión que habilita, 2027 a 2051', 'Condición', 'Si se cumple', 'Si no se cumple'], PL.decisiones.map(d => [d.cuando, d.decision, d.resp || '', (d.depende || []).join('; ') || 'ninguna validación previa', d.capital == null ? 'no corresponde' : usd(d.capital), d.condicion, d.si, d.no]), { cls: 'densa' }),
    h('p', {}, h('a', { href: enlace('riesgos') }, 'Ver las validaciones pendientes →'))));

  // ---------------------------------------------------------------- inversiones
  const el0 = h('div', { class: 'chart' });
  main.append(seccion('Inversión, aportes y caja por año', 'Inversión y reposición, aporte externo de la Orden, flujo de caja de la explotación y transferencia al seminario.', el0));
  grafico(el0, { aria: 'Inversión, aportes, caja y transferencias', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(), series: [
    { name: 'Inversión y reposición', type: 'bar', data: P.serie.inversion, color: '#8b5e3c' }, { name: 'Aporte externo', type: 'bar', data: P.serie.aporte_ext, color: '#9b3b2f' },
    { name: 'Flujo de caja de la explotación', type: 'line', data: P.serie.caja, color: '#1f3d2b' }, { name: 'Transferencia', type: 'line', data: P.serie.transf, color: '#b8913a' }] });

  // ---------------------------------------------------------------- crecimiento físico
  const f = im.fisico, g1 = h('div', { class: 'chart' }), g2 = h('div', { class: 'chart' }), g3 = h('div', { class: 'chart' });
  main.append(seccion('Evolución productiva anual', 'Escala física año por año. Los planteles crecen con reproducción propia.', h('div', { class: 'grid g2' }, g1, g2), g3,
    tabla(['Año', 'Pollitos', 'Galpón m²', 'Madres', 'Cerdos', 'Tilapia ha', 'Guadua ha', 'Cañas preservadas', 'Café ha', 'Cacao ha', 'Colmenas', 'Chacinados t', 'Locales', 'Clientes', 'Personal comercial'],
      f.map(x => [x.anio, fmt(x.pollitos), fmt(x.galpon_m2), fmt(x.madres_traspatio, 1), fmt(x.cerdos), fmt(x.tilapia_ha, 2), fmt(x.guadua_ha, 2), fmt(x.canas_preservadas), fmt(x.cafe_ha, 2), fmt(x.cacao_ha, 2), fmt(x.colmenas), fmt(x.chacinados_t, 1), fmt(x.locales), fmt(x.clientes), fmt(x.personal_comercial, 1)]), { cls: 'densa' })));
  grafico(g1, { aria: 'Galpón y pollitos', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: [{ type: 'value', name: 'm²' }, { type: 'value', name: 'pollitos' }], series: [
    { name: 'Galpón (m²)', type: 'bar', data: f.map(x => x.galpon_m2), color: '#1f3d2b' }, { name: 'Pollitos por año', type: 'line', yAxisIndex: 1, data: f.map(x => x.pollitos), color: '#b8913a' }] });
  grafico(g2, { aria: 'Cerdos y chacinados', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: [{ type: 'value', name: 'cerdos' }, { type: 'value', name: 't' }], series: [
    { name: 'Cerdos', type: 'bar', data: f.map(x => x.cerdos), color: '#8b5e3c' }, { name: 'Chacinados (t)', type: 'line', yAxisIndex: 1, data: f.map(x => x.chacinados_t), color: '#9b3b2f' }] });
  grafico(g3, { aria: 'Plantaciones', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', name: 'ha' }, series: [
    { name: 'Guadua', type: 'line', data: f.map(x => x.guadua_ha), color: '#3f7a5a' }, { name: 'Cacao', type: 'line', data: f.map(x => x.cacao_ha), color: '#9b3b2f' },
    { name: 'Café', type: 'line', data: f.map(x => x.cafe_ha), color: '#8b5e3c' }, { name: 'Tilapia', type: 'line', data: f.map(x => x.tilapia_ha), color: '#2f6f9f' }] });

  // ---------------------------------------------------------------- economía por actividad
  const EA = Object.entries(im.econ_act).sort((a, b) => (b[1].reg.aporte || 0) - (a[1].reg.aporte || 0));
  const nombre = a => (D.actividades.find(x => x.a === a) || {}).n || a;
  main.append(seccion('Aporte de cada actividad', 'Régimen 2042 a 2051. El aporte suma la facturación y el ahorro alimentario y descuenta el costo directo. La estructura, la red comercial y la mano de obra general se cargan aparte.',
    tabla(['Actividad', 'Facturación', 'Ahorro', 'Costo directo', 'Margen', 'Aporte', 'Jornales', 'Inversión 2027 a 2051', 'Inicio', 'Plena'],
      EA.map(([a, e]) => [nombre(a), usd(e.reg.facturacion), usd(e.reg.ahorro), usd(e.reg.costo_directo), usd(e.reg.margen), usd(e.reg.aporte), fmt(e.reg.jornales), usd(e.anual.inversion ? e.anual.inversion.reduce((s, v) => s + v, 0) : 0), e.inicio || 'no aplica', e.pleno || 'no aplica']),
      { num: [1, 2, 3, 4, 5, 6, 7], cls: 'densa' })));

  // ---------------------------------------------------------------- galpón y precios
  const V = F.variantes[i], G = F.grid[i];
  main.append(seccion('Método constructivo del galpón', 'Mismo plan con cada método. La propuesta usa caña guadua condicionada a cálculo estructural, cotización y prueba de preservado.',
    tabla(['Método', 'Efectivo externo', 'Dentro del presupuesto', 'VAN económico', 'Cobertura'], [['Guadua condicionada (propuesta)', usd(V.mixto.ext), 'sí', usd(V.mixto.e20), pct(V.mixto.cobT)],
      ['Todo convencional', usd(V.convencional.ext), V.convencional.dentro ? 'sí' : 'no', usd(V.convencional.e20), pct(V.convencional.cobT)], ['Todo de guadua, con caña comprada hasta la cosecha propia', usd(V.guadua.ext), V.guadua.dentro ? 'sí' : 'no', usd(V.guadua.e20), pct(V.guadua.cobT)]], { num: [1, 3, 4] }),
    V.convencional.dentro ? null : nota(`Con todo el galpón convencional el plan fijo pasa el presupuesto en ${usd(V.convencional.ext - P.presupuesto)}. Si la guadua no se aprueba, las secciones se construyen convencionales solo cuando la caja las paga con un mes de reserva.`, 'alerta')));
  main.append(seccion('Precios de venta', 'Plan fijo con precios de venta de carnes, queso, tilapia y huevo entre −15 % y +5 %.',
    tabla(['Precios', 'Efectivo externo', 'Dentro del presupuesto', 'VAN económico', 'Transferencia anual', 'Cobertura'], [['−15 %', 'p85'], ['−10 %', 'p90'], ['−5 %', 'p95'], ['Base', 'p100'], ['+5 %', 'p105']].map(([n, k]) => [n, usd(G[k].ext), G[k].dentro ? 'sí' : 'no', usd(G[k].e20), usd(G[k].treg), pct(G[k].cobT)]), { num: [1, 3, 4, 5] })));

  main.append(seccion('Restricciones del caso definitivo', null, h('ul', {}, ...['Siete trabajadores permanentes de la Orden; su trabajo se valora en USD 20 por jornal en el VAN económico y no se paga en la caja de la explotación.', 'Jornal contratado de USD 20.',
    'Transformación hecha por personal contratado especializado.', 'Producción y transformación propias; no se compra producto terminado para revender.', 'Dos hectáreas de tilapia.', 'Un mes de reserva operativa, fondo de reposición financiado y política de transferencias aprobada.',
    'El bosque, las riberas y las laderas muy fuertes quedan protegidos.', 'Galpones lejos de Lepanto y del seminario.', 'La caña no se cuenta a la vez como material de obra y como venta.', 'Ninguna automatización tiene como fin principal sustituir trabajadores.'].map(t => h('li', {}, t)))));
}
export function actualiza(st, p, ctx) { const y = window.scrollY; ctx.main.innerHTML = ''; render(ctx.main, ctx); window.scrollTo(0, y); }
