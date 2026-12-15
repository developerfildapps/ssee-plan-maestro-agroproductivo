import { h, fmt, usd, pct, state, ruta, ANIOS, cabecera, bloque, tabla, aviso, mas, p as P, lista, COLP } from '../util.js';
import { figura, ejeAnios, COL } from '../charts.js';
import { siguiente, enVista } from './comun.js';

export function render(el, { D }) {
  const G = D.guadua, m = G.modelo, A = D.props.A, B = D.props.B;
  el.append(h('p', { class: 'peq' }, h('a', { href: ruta('produccion') }, 'Producción'), ' / Guadua'));
  el.append(cabecera('Producción', 'Guadua y crecimiento condicionado',
    'La guadua es la actividad que más tierra ocupa y la base de las transferencias tempranas. Esta página separa lo que el modelo supone de lo que todavía hay que probar.'));

  el.append(bloque('plantacion', 'La plantación',
    P(`Las estrategias A, B y C plantan 17,5 ha en 2028 y 2029: ${fmt(A.actividades.GUR.nivel_reg, 1)} ha en riberas y fondos de valle, ${fmt(A.actividades.GUL.nivel_reg, 1)} ha en laderas fuertes y ${fmt(A.actividades.GUB.nivel_reg, 1)} ha en el bajo. Es tierra donde no entran cultivos anuales.`),
    P('La cosecha empieza en el quinto año de la plantación y llega a pleno en el sexto. La planta de preservado se construye por módulos entre 2032 y 2034. Una parte de la caña se usa en obras propias y no se cuenta como vendida.')));

  el.append(bloque('unidad', 'Qué se cuenta como una caña',
    P('Las referencias de campo cuentan culmos por hectárea. El comprador paga por unidad de un largo determinado. La equivalencia entre culmo y unidad vendida depende de ese largo. El largo todavía no está acordado.'),
    tabla([{ t: 'Concepto' }, { t: 'Supuesto central del modelo' }], [
      ['Culmos maduros cosechables por ha y año', fmt(m.culmos_ha)], ['Piezas comerciales por culmo', fmt(m.piezas_por_culmo)], ['Largo de la pieza', m.largo],
      ['Proporción comercializable', pct(m.comercializable, 0)], ['Mermas', pct(m.mermas, 0)], ['Unidades vendibles por ha y año en riberas y bajo', fmt(m.unidades_ha)],
      ['Unidades vendibles por ha y año en laderas', fmt(m.unidades_ha * m.laderas)], ['Precio por caña preservada', `${usd(m.precio)} central; ${usd(m.precio_conservador)} conservador`]], { caption: 'Unidad comercial de la guadua' }),
    tabla([{ t: 'Lectura' }, { t: 'Culmos por ha', n: 1 }, { t: 'Piezas por culmo', n: 1 }, { t: 'Largo' }, { t: 'Unidades por ha', n: 1 }, { t: 'Rendimiento frente al modelo', n: 1 }],
      G.lecturas.map(l => [l.lectura, fmt(l.culmos), fmt(l.piezas), l.largo, fmt(l.unidades), pct(l.fy, 0)]), { caption: 'Cómo cambia el rendimiento según la unidad que pague el comprador' }),
    h('p', { class: 'peq mute' }, 'Fuente: INBAR (800 a 1.200 culmos en clase D), referencias de Manabí y de Pereira; validación productiva y comercial informada por la Orden.')));

  el.append(bloque('precio', 'Precio y comprador',
    aviso('riesgo', `El precio de ${usd(m.precio)} por caña preservada y el rendimiento no están probados en el predio. El comprador es potencial: ${G.precio.comprador.toLowerCase()}.`),
    P(`Con ${usd(m.precio_conservador)} por caña el ingreso de la caña preservada sería un 29 % menor. El modelo no tiene un cálculo con ese precio. La referencia más cercana son los escenarios con 73 % del rendimiento: venden un 27 % menos de cañas.`)));

  const cos = (p) => p.anual.cana_cosecha;
  el.append(bloque('calendario', 'Calendario de cosecha',
    P('El calendario central es una proyección condicionada. Supone que la plantación arraiga en 2028 y 2029 y que la caña llega a cosecha plena en el sexto año. También supone que la planta de preservado se construye a tiempo.'),
    figura({ titulo: 'Cañas cosechadas por año', sub: '2027-2051 · cañas por año · A, B y C (iguales)', fuente: 'Fuente: modelo del proyecto, caso central.', concl: 'Las tres estrategias cosechan lo mismo: la guadua no cambia entre ellas.',
      datos: { cols: ['Año', 'Cosechadas', 'Usadas en obras propias'], filas: ANIOS.map((a, k) => [String(a), cos(A)[k], A.anual.cana_obra[k]]) } },
    { xAxis: ejeAnios(ANIOS), yAxis: { type: 'value', axisLabel: { formatter: v => fmt(v) } }, series: [
      { name: 'Cañas cosechadas', type: 'bar', data: cos(A), itemStyle: { color: COL.oliva }, barMaxWidth: 20 },
      { name: 'Cañas usadas en obras propias (estrategia A)', type: 'bar', data: A.anual.cana_obra, itemStyle: { color: COL.oro }, barMaxWidth: 20 }] }),
    tabla([{ t: 'Curva de maduración' }, ...[1, 2, 3, 4, 5, 6, 7, 8].map(k => ({ t: 'Año ' + k, n: 1 }))],
      Object.entries(G.curvas).map(([k, c]) => [{ modelo: 'Central', prudente: 'Prudente', tardia: 'Tardía' }[k], ...[0, 1, 2, 3, 4, 5, 6, 7].map(i => pct(c[i] !== undefined ? c[i] : 1, 0))]), { caption: 'Proporción de la cosecha plena según la edad de la plantación' })));

  const g = G.grilla, fila = (x) => [`${x.propuesta === 'A' ? 'A' : 'B y C'} · ${pct(x.rendimiento, 0)} · ${{ modelo: 'central', prudente: 'prudente', tardia: 'tardía' }[x.curva]}`,
    h('span', { class: x.ext > (x.propuesta === 'A' ? 100000 : 200000) ? 'no' : null }, usd(x.ext)), h('span', { class: x.e20 < 0 ? 'no' : null }, usd(x.e20)), usd(x.treg), pct(x.cobT), String(x.prim)];
  el.append(bloque('sensibilidad', 'Qué pasa si la guadua rinde menos o madura más tarde',
    P('Cada fila mantiene el plan fijo y cambia el rendimiento y la curva de maduración. Sin regla de crecimiento: muestra el efecto directo. En rojo, los valores que superan el presupuesto de la estrategia o dan VAN económico negativo.'),
    tabla([{ t: 'Estrategia · rendimiento · maduración' }, { t: 'Efectivo externo', n: 1 }, { t: 'VAN económico', n: 1 }, { t: 'Transferencia de régimen', n: 1 }, { t: 'Cobertura de régimen', n: 1 }, { t: 'Primera transferencia', n: 1 }],
      g.map(fila), { caption: 'Sensibilidad de la guadua con el plan fijo' }),
    aviso('', 'Con rendimiento central y maduración prudente, A necesita USD 124.636: supera los USD 100.000. Con 80 % del rendimiento y maduración prudente necesita USD 182.497, dentro de USD 200.000. Con 45 % del rendimiento ninguna estrategia tiene VAN económico positivo.')));

  el.append(bloque('regla', 'La regla de crecimiento condicionado',
    P(`En ${D.regla.anio_decision} la Orden decide si ejecuta la etapa pecuaria: granjas de pollos y cerdos, faena, chacinados y locales de venta. La etapa se ejecuta solo si se cumplen las cuatro condiciones.`),
    lista(D.regla.condiciones, true),
    h('div', { class: 'grid2' }, h('div', { class: 'tarjeta' }, h('h3', {}, 'Lo que se conoce en 2036'), lista(D.regla.observables)),
      h('div', { class: 'tarjeta' }, h('h3', {}, 'Lo que todavía no se conoce'), lista(D.regla.no_observables))),
    P('Si alguna condición falla, la etapa se posterga un año o no se ejecuta. La guadua, los cultivos y la tilapia siguen igual.')));

  el.append(bloque('validar', 'Qué validar y cuándo',
    P('La validación comercial no se deja para la primera cosecha. Hay condiciones antes de ampliar la plantación y otras antes de construir la planta de preservado.'),
    h('div', { class: 'grid2' },
      h('div', { class: 'tarjeta acento' }, h('h3', {}, `Antes de ampliar la plantación, ${G.validacion.antes_plantacion.anio}`), lista(G.validacion.antes_plantacion.items)),
      h('div', { class: 'tarjeta acento' }, h('h3', {}, `Antes de construir la planta de preservado, ${G.validacion.antes_planta.anio}`), lista(G.validacion.antes_planta.items))),
    P('Esta secuencia ordena las validaciones. No cambia las cifras del plan.'),
    siguiente(['Validaciones', 'Matriz completa por etapa', 'implementacion'], ['Riesgos', 'Los 23 escenarios adversos', 'riesgos'], ['Producción', 'El sistema completo', 'produccion'])));
}
