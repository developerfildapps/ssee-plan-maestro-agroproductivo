import { h, fmt, usd, pct, seccion, nota, tabla, cert } from '../util.js';

// Anexo técnico: suero de quesería en la ración porcina. Oportunidad futura no incluida en las proyecciones.
export function render(main, { D }) {
  const SU = D.suero;
  main.append(h('div', { class: 'eyebrow' }, 'Anexo técnico'), h('h1', {}, 'Suero de quesería en la ración porcina'));
  main.append(nota('Oportunidad futura no incluida en las proyecciones. Ninguna de las tres propuestas incluye lechería ni quesería, por lo tanto no hay suero en sus raciones. Este anexo conserva el estudio técnico para el caso de que la Orden incorpore una quesería.', 'cond'));
  main.append(h('p', { class: 'lede' }, 'Una quesería genera unos 7 litros de suero por kilo de queso. El suero dulce líquido puede entrar en el día a la ración de las categorías de cerdos que lo admiten y reemplazar parte del maíz, la soya y los demás insumos por formulación de mínimo costo, sin superar la materia seca de la ración. Lo que no se usa en el día va a la compostera.'));
  main.append(seccion('Cómo se calcula', null, h('ul', {},
    h('li', {}, 'Suero generado: leche procesada menos queso elaborado. Se pierde el 2 % en el traslado y la limpieza.'),
    h('li', {}, `El suero se cuenta por su materia seca (${fmt(SU.comp_valores.ms * 100, 1)} %): un litro reemplaza unos ${fmt(SU.comp_valores.ms * 1000)} g de materia seca de alimento seco, no un kilo.`),
    h('li', {}, 'Cada mes el suero de ese mes va a las categorías con mayor ahorro por litro. No se guarda de un mes para otro.'),
    h('li', {}, 'El ahorro neto descuenta el colorante, el transporte, la limpieza, los jornales de manejo y el equipo.'))));
  // ---- categorías y composición
  main.append(seccion('Qué categorías reciben suero', null, tabla(['Categoría', 'Recibe suero', 'Motivo', 'Máximo por día', 'Tope en la materia seca', 'Alimento seco por día', 'Días por cerdo'],
    SU.cat.map(c => [c.n, c.apto ? 'sí' : 'no', c.motivo, c.apto ? `${fmt(c.lmax)} L` : 'no recibe', c.apto ? pct(c.smax, 0) : 'no recibe', `${fmt(c.dia, 2)} kg`, fmt(c.dias, 1)]), { num: [3, 4, 5, 6] }),
    nota(`${cert('referencia').outerHTML} Categorías y máximos por día: Iowa State. ${cert('hipotesis').outerHTML} Tope del 25 % de la materia seca: prudente frente al 25 a 30 % de los ensayos de Bauza y otros (2011), a confirmar con una prueba de consumo.`)));
  main.append(seccion('Composición del suero', 'Suero dulce líquido de quesería. Los datos del suero en polvo no se usan para el líquido.',
    tabla(['Componente', 'Valor', 'Fuente'], SU.comp.map(c => [c.n, c.v, c.f])),
    nota(`${cert('hipotesis').outerHTML} La composición del suero propio no está medida. Antes de usarlo habría que analizar dos muestras. Si la quesería sala la cuajada en la tina, el sodio limita el suero y hay que volver a formular.`)));

  // ---- logística y bioseguridad
  main.append(seccion('Logística y bioseguridad', `Equipo: ${Object.entries(SU.log.inv).map(([a, b]) => `${a.replace(/_/g, ' ')} ${usd(b)}`).join(', ')}; total ${usd(SU.log.inv_total)}. Transporte en el viaje diario al sitio de granjas: ${fmt(SU.log.km_dia, 1)} km adicionales y ${usd(SU.log.usd_dia, 2)} por día de colorante y limpieza. Trabajo: ${fmt(SU.log.jor_dia, 2)} jornales por día de uso.`,
    h('ul', {}, ...SU.manejo.map(t => h('li', {}, t))), nota(SU.no_aptas)));

  main.append(seccion('Fuentes', null, h('ul', {}, ...SU.fuentes.map(f => h('li', { html: `<a href="${f.u}" target="_blank" rel="noopener">${f.n}</a>` })))));
}

export function actualiza(st, p, ctx) { ctx.main.innerHTML = ''; render(ctx.main, ctx); }
