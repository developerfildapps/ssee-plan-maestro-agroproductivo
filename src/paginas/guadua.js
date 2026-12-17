import { h, s, fmt, usd, pct, state, ruta, ANIOS, PROPS, COLP, apertura, bloque, tabla, mas, prosa, margen, nota, listaReglada, tabs, miles } from '../util.js';
import { avisoAmpliadas } from './ampliadas.js';
import { figura, columnas, scaleLinear, scaleBand, line, T, ancho } from '../graf.js';
import { siguiente } from './comun.js';

const CURVA_N = { modelo: 'central', prudente: 'prudente', tardia: 'tardía' };
const mezcla = (a, b, t) => { const p = x => [1, 3, 5].map(i => parseInt(x.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join(''); };
const tinte = (v, max) => v >= 0 ? mezcla('#ECEEEA', '#0B8DA0', Math.min(1, v / max) * .5) : mezcla('#ECEEEA', '#A3324F', Math.min(1, -v / max) * .5);

export function render(el, { D }) {
  const G = D.guadua, m = G.modelo, A = D.props.A;
  el.append(h('p', { class: 'migas' }, h('a', { href: ruta('produccion') }, 'Producción'), ' / Guadua'));
  el.append(apertura('Producción', 'Guadua y crecimiento condicionado',
    'La guadua es la actividad que más tierra ocupa y la base de las transferencias tempranas. Esta página separa lo que el modelo supone de lo que todavía hay que probar.'));
  { const av = avisoAmpliadas(D, 'guadua'); if (av) el.append(av); }

  el.append(bloque('plantacion', 'La plantación',
    prosa(`Las estrategias A, B y C plantan 17,5 ha en 2028 y 2029: ${fmt(A.actividades.GUR.nivel_reg, 1)} ha en riberas y fondos de valle, ${fmt(A.actividades.GUL.nivel_reg, 1)} ha en laderas fuertes y ${fmt(A.actividades.GUB.nivel_reg, 1)} ha en el bajo. Es tierra donde no entran cultivos anuales.`,
      'La cosecha empieza en el quinto año de la plantación y llega a pleno en el sexto. La planta de preservado empieza a operar en 2032. Una parte de la caña se usa en obras propias y no se cuenta como vendida.')));

  // ---------------- de culmo a unidad
  el.append(bloque('unidad', 'Qué se cuenta como una caña',
    prosa('Las referencias de campo cuentan culmos por hectárea. El comprador paga por unidad de un largo determinado. La equivalencia entre culmo y unidad vendida depende de ese largo. El largo todavía no está acordado.'),
    margen(h('p', {}, 'Fuente: INBAR (800 a 1.200 culmos en clase D), referencias de Manabí y de Pereira; validación productiva y comercial informada por la Orden.')),
    cadenaUnidad(m),
    lecturas(G),
    mas('Ver los supuestos como tabla', tabla([{ t: 'Concepto' }, { t: 'Supuesto central del modelo' }], [
      ['Culmos maduros cosechables por ha y año', fmt(m.culmos_ha)], ['Piezas comerciales por culmo', fmt(m.piezas_por_culmo)], ['Largo de la pieza', m.largo],
      ['Proporción comercializable', pct(m.comercializable, 0)], ['Mermas', pct(m.mermas, 0)], ['Unidades vendibles por ha y año en riberas y bajo', fmt(m.unidades_ha)],
      ['Unidades vendibles por ha y año en laderas', fmt(m.unidades_ha * m.laderas)], ['Precio por caña preservada', `${usd(m.precio)} central; ${usd(m.precio_conservador)} conservador`]], { caption: 'Unidad comercial de la guadua' }))));

  el.append(bloque('precio', 'Precio y comprador',
    nota('riesgo', `El precio de ${usd(m.precio)} por caña preservada y el rendimiento no están probados en el predio. El comprador es potencial: ${G.precio.comprador.toLowerCase()}.`),
    prosa(`El plan usa ${usd(m.precio)} por caña como caso central. Más abajo están los resultados con USD 6 y con ${usd(m.precio_conservador)}, calculados cambiando solo el precio.`)));

  // ---------------- calendario de cosecha
  el.append(bloque('calendario', 'Calendario de cosecha',
    prosa('El calendario central es una proyección condicionada. Supone que la plantación arraiga en 2028 y 2029 y que la caña llega a cosecha plena en el sexto año. También supone que la planta de preservado se construye a tiempo.'),
    h('div', { class: 'cols2 par-fig' },
      columnas({ titulo: `Desde 2034 se cosechan ${fmt(A.anual.cana_cosecha[7])} cañas por año; las tres estrategias cosechan lo mismo`, bajada: 'Cañas cosechadas por año, con la parte usada en obras propias del seminario.',
        series: [{ nombre: 'Para preservar o sin destino', valores: A.anual.cana_cosecha.map((v, k) => v - A.anual.cana_obra[k]), color: T.vegetal }, { nombre: 'Usadas en obras propias, estrategia A', valores: A.anual.cana_obra, color: T.sale }],
        leyenda: [{ t: 'Para preservar o sin destino', color: T.vegetal }, { t: 'Usadas en obras propias, estrategia A', color: T.sale }], fmtV: v => fmt(v) + ' cañas', fuente: 'Fuente: modelo del proyecto, caso central.', alto: 300 }),
      curvas(G))));

  // ---------------- sensibilidad: rendimiento por maduración
  el.append(bloque('sensibilidad', 'Qué pasa si la guadua rinde menos o madura más tarde',
    prosa('Cada celda mantiene el plan fijo y cambia el rendimiento y la curva de maduración. Sin regla de crecimiento: muestra el efecto directo. El fondo es el VAN económico; el borde marca el efectivo externo que supera el presupuesto de la estrategia.'),
    margen(h('p', {}, avisoGrilla(G.grilla))),
    mapaCalor(G.grilla, D),
    mas('Ver la sensibilidad como tabla', tabla([{ t: 'Estrategia, rendimiento y maduración' }, { t: 'Efectivo externo', n: 1 }, { t: 'VAN económico', n: 1 }, { t: 'Transferencia de régimen', n: 1 }, { t: 'Cobertura de régimen', n: 1 }, { t: 'Primera transferencia', n: 1 }],
      G.grilla.map(x => [`${x.propuesta}, ${pct(x.rendimiento, 0)}, ${CURVA_N[x.curva]}`, usd(x.ext), usd(x.e20), usd(x.treg), pct(x.cobT), String(x.prim)]), { caption: 'Sensibilidad de la guadua con el plan fijo' }))));

  // ---------------- precio de la caña
  const PC = G.precios, VAR = [['A', 'A'], ['B', 'B'], ['C', 'C'], ['A200', 'A con USD 200.000']];
  const ok = c => h('span', { class: c ? 'si' : 'no' }, c ? 'sí' : 'no');
  const t = tabs(VAR.map(([k, n]) => ({ k, t: n, render: c => {
    const filas = PC.escenarios.map(e => { const x = PC.filas.find(r => r.variante === k && r.escenario === e.k), a = x.adaptativa, f = x.fijo;
      return [e.nombre, x.decision, usd(a.ext), ok(x.criterios.presupuesto), usd(a.vancj), usd(a.e20), usd(a.bind), usd(a.treg), pct(a.cobT), fmt(a.emp, 1), a.madur ? String(a.madur) : 'sin maduración', usd(f.ext), ok(x.criterios_fijo.presupuesto), usd(f.e20)]; });
    c.append(tabla([{ t: 'Escenario' }, { t: 'Etapa pecuaria' }, { t: 'Efectivo externo', n: 1 }, { t: 'En presupuesto', n: 1 }, { t: 'VAN monetario', n: 1 }, { t: 'VAN económico', n: 1 }, { t: 'Beneficio institucional', n: 1 },
      { t: 'Transferencia de régimen', n: 1 }, { t: 'Cobertura de régimen', n: 1 }, { t: 'Puestos', n: 1 }, { t: 'Maduración', n: 1 }, { t: 'Plan fijo: efectivo externo', n: 1 }, { t: 'Plan fijo: en presupuesto', n: 1 }, { t: 'Plan fijo: VAN económico', n: 1 }],
      filas, { caption: `Precio de la caña, ${n}. Política adaptativa y plan fijo` })); } })));
  el.append(bloque('precios', 'Qué pasa si la caña se vende a USD 6 o a USD 5',
    prosa('Cada fila cambia solo el precio de la caña preservada. Las dos últimas combinan USD 5 con la maduración prudente o con 80 % del rendimiento. La política adaptativa aplica la regla de crecimiento; el plan fijo mantiene el calendario central. En C la regla de fines de 2027 no conoce el precio de la caña: su política adaptativa coincide con el plan fijo.'),
    margen(h('p', {}, 'Estos cinco casos forman un conjunto aparte de los 23 escenarios adversos de la página de riesgos.')),
    pendientePrecio(D),
    nota('', 'Un precio menor y un rendimiento menor no son lo mismo. Con un precio menor se cosecha y se preserva la misma cantidad de caña: los costos y el trabajo siguen iguales y baja solo el ingreso. Con un rendimiento menor hay menos cañas: baja el ingreso, la planta de preservado se arma con menos módulos y cuesta menos, y el trabajo de mantenimiento por hectárea sigue igual. ' + `En A, la caña a USD 5 deja un VAN económico de ${usd(PC.filas.find(r => r.variante === 'A' && r.escenario === 'precio_cana_5').adaptativa.e20)} con la regla de crecimiento. Con la caña a USD 7 y 80 % del rendimiento queda en ${usd(D.escenarios.resultados.A['rend_0,8'].adaptativa.e20)}.`),
    mas('Ver cada precio en detalle, por estrategia', t.el)));
  t.ir(state.p);

  // ---------------- regla
  const R = D.regla, RC = R.C;
  el.append(bloque('regla', 'La regla de crecimiento condicionado',
    prosa(`En A y B, en ${R.anio_decision}, antes de julio y de los primeros pagos de sus obras, la Orden decide si ejecuta la etapa pecuaria: granjas de pollos y cerdos, faena, chacinados y locales de venta. La etapa se ejecuta solo si se cumplen las cuatro condiciones.`),
    diagramaRegla(R),
    h('div', { class: 'nota' }, h('p', {}, h('b', {}, `En C la regla decide en ${RC.anio_decision}. `), `${RC.momento}. ${RC.que}`), listaReglada(RC.condiciones),
      RC.observables ? h('div', { class: 'cols2' }, h('div', {}, h('h3', { class: 'h-lista' }, 'Lo que C conoce a fines de 2027'), listaReglada(RC.observables)),
        h('div', {}, h('h3', { class: 'h-lista' }, 'Lo que C todavía no conoce'), listaReglada(RC.no_observables))) : null,
      RC.resultado ? h('p', {}, RC.resultado) : null, h('p', {}, RC.rodeo)),
    h('div', { class: 'cols2' }, h('div', {}, h('h3', { class: 'h-lista' }, 'Lo que A y B conocen en 2036'), listaReglada(R.observables)),
      h('div', {}, h('h3', { class: 'h-lista' }, 'Lo que todavía no se conoce'), listaReglada(R.no_observables))),
    prosa('Si alguna condición falla, la etapa se posterga o no se ejecuta. Postergarla corre también sus obras, rutas de reparto y personal. No ejecutarla elimina las obras y costos futuros que solo servían a la etapa; lo ya pagado se conserva. Las rutas de reparto previstas se mantienen solo si las actividades que siguen las aprovechan. La guadua, los cultivos y la tilapia siguen igual.')));

  el.append(bloque('validar', 'Qué validar y cuándo',
    prosa('La validación comercial no se deja para la primera cosecha. Hay condiciones antes de ampliar la plantación y otras antes de construir la planta de preservado.'),
    h('div', { class: 'cols2' },
      h('div', {}, h('h3', { class: 'h-lista' }, `Antes de ampliar la plantación, ${G.validacion.antes_plantacion.anio}`), listaReglada(G.validacion.antes_plantacion.items)),
      h('div', {}, h('h3', { class: 'h-lista' }, `Antes de construir la planta de preservado, ${G.validacion.antes_planta.anio}`), listaReglada(G.validacion.antes_planta.items))),
    prosa('Esta secuencia ordena las validaciones. No cambia las cifras del plan.'),
    siguiente(['Validaciones', 'Matriz completa por etapa', 'implementacion'], ['Riesgos', 'Los 23 escenarios adversos', 'riesgos'], ['Producción', 'El sistema completo', 'produccion'])));
}

// de culmos por hectárea a unidades vendibles, paso por paso
function cadenaUnidad(m) {
  const pasos = [[`${fmt(m.culmos_ha)} culmos maduros por ha y año`, m.culmos_ha], [`× ${fmt(m.piezas_por_culmo)} pieza por culmo`, m.culmos_ha * m.piezas_por_culmo],
    [`× ${pct(m.comercializable, 0)} comercializable`, m.culmos_ha * m.piezas_por_culmo * m.comercializable], [`${fmt(m.unidades_ha)} unidades vendibles por ha en riberas y bajo`, m.unidades_ha], [`× ${pct(m.laderas, 0)} en laderas: ${fmt(m.unidades_ha * m.laderas)} unidades por ha`, m.unidades_ha * m.laderas]];
  return figura({ titulo: `Del culmo a la unidad: ${fmt(m.culmos_ha)} culmos por hectárea dan ${fmt(m.unidades_ha)} unidades vendibles`, bajada: 'Supuestos centrales del modelo por hectárea y año. El largo de la pieza todavía no está acordado con el comprador.', alto: w => pasos.length * (w < 640 ? 50 : 34) + 8, fuente: 'Fuente: modelo del proyecto.',
    datos: { cols: ['Paso', 'Unidades por ha'], filas: pasos.map(([t, v]) => [t, v]) } },
  ({ svg, w }) => {
    const angosto = w < 640, x = scaleLinear().domain([0, m.culmos_ha]).range([0, angosto ? w - 4 : Math.min(w * .5, 520)]);
    pasos.forEach(([t, v], i) => { const y = angosto ? 22 + i * 50 : 4 + i * 34; if (angosto) svg.append(s('text', { x: 0, y: y - 6, 'font-size': 13, 'font-weight': i === 3 ? 600 : 400, fill: T.tinta }, t)); svg.append(s('rect', { x: 0, y, width: x(v), height: angosto ? 14 : 22, fill: i === 3 ? T.vegetal : i === 4 ? T.piedra2 : T.tinta, opacity: i === 3 || i === 4 ? 1 : .18 + i * .08 }));
      if (!angosto) svg.append(s('text', { x: x(v) + 10, y: y + 16, 'font-size': 15, 'font-weight': i === 3 ? 600 : 400, fill: T.tinta }, t)); });
  });
}

// cómo cambian las unidades por ha según lo que pague el comprador
function lecturas(G) {
  const L = G.lecturas, ref = G.modelo.unidades_ha;
  return figura({ titulo: `Si el comprador paga el culmo entero, las unidades por hectárea caen a ${fmt(Math.min(...L.map(l => l.unidades)))}, ${pct(Math.min(...L.map(l => l.fy)), 0)} del modelo`, bajada: 'Unidades vendibles por hectárea y año según la referencia de culmos y el largo de la pieza. La línea marca el supuesto central.',
    alto: w => L.length * (w < 640 ? 52 : 36) + 30, fuente: 'Fuente: INBAR, referencias de Manabí y de Pereira, modelo del proyecto.',
    datos: { cols: ['Lectura', 'Culmos por ha', 'Piezas por culmo', 'Largo', 'Unidades por ha', 'Rendimiento frente al modelo (%)'], filas: L.map(l => [l.lectura, l.culmos, l.piezas, l.largo, l.unidades, l.fy * 100]) } },
  ({ svg, w, tip }) => {
    const angosto = w < 640, lab = angosto ? 0 : Math.min(360, w * .4), fh = angosto ? 52 : 36, x = scaleLinear().domain([0, 1000]).range([lab + 6, w - 70]);
    svg.append(s('line', { class: 'g-ref', x1: x(ref), x2: x(ref), y1: 2, y2: L.length * fh + 6 }));
    svg.append(s('text', { class: 'g-et', x: x(ref) + 5, y: L.length * fh + 22 }, `modelo, ${fmt(ref)}`));
    [0, 500, 1000].forEach(v => svg.append(s('text', { class: 'g-et', x: x(v), y: L.length * fh + 22, 'text-anchor': v ? 'middle' : 'start' }, v === ref ? '' : fmt(v))));
    L.forEach((l, i) => { const y = i * fh + (angosto ? 30 : 18);
      svg.append(s('text', { x: 0, y: angosto ? y - 12 : y + 5, 'font-size': 13, fill: T.tinta }, l.lectura));
      svg.append(s('line', { x1: x(0), x2: x(l.unidades), y1: y, y2: y, stroke: T.linea, 'stroke-width': 2 }));
      const c = s('circle', { cx: x(l.unidades), cy: y, r: 6, fill: l.fy >= 1 ? T.vegetal : T.papel, stroke: T.vegetal, 'stroke-width': 2 });
      c.addEventListener('mousemove', () => tip.mostrar(`<b>${l.lectura}</b>${fmt(l.culmos)} culmos, ${fmt(l.piezas)} por culmo, largo ${l.largo}. ${fmt(l.unidades)} unidades por ha.`, x(l.unidades), y)); c.addEventListener('mouseleave', () => tip.ocultar()); svg.append(c);
      svg.append(s('text', { x: x(l.unidades) + 12, y: y + 5, 'font-size': 13, 'font-weight': 600, fill: T.tinta }, `${fmt(l.unidades)}, ${pct(l.fy, 0)}`)); });
  });
}

// curvas de maduración
function curvas(G) {
  const C = G.curvas, edades = [1, 2, 3, 4, 5, 6, 7, 8], val = (c, i) => C[c][i] !== undefined ? C[c][i] : 1;
  const est = { modelo: { c: T.tinta, w: 3 }, prudente: { c: '#7A7F78', w: 2, d: '6 4' }, tardia: { c: '#7A7F78', w: 2, d: '2 3' } };
  return figura({ titulo: 'La curva central llega a cosecha plena en el sexto año; la tardía, en el octavo', bajada: 'Proporción de la cosecha plena según la edad de la plantación, en años.', alto: 300, fuente: 'Fuente: modelo del proyecto.',
    datos: { cols: ['Curva', ...edades.map(e => 'Año ' + e)], filas: Object.keys(C).map(k => [CURVA_N[k], ...edades.map((e, i) => Math.round(val(k, i) * 100))]) } },
  ({ svg, w, h: H }) => {
    const m = { t: 20, r: 112, b: 30 }, x = scaleLinear().domain([1, 8]).range([4, w - m.r]), y = scaleLinear().domain([0, 1]).range([H - m.b, m.t]);
    [0, .5, 1].forEach(v => { svg.append(s('line', { x1: 0, x2: w - m.r, y1: y(v), y2: y(v), stroke: v ? T.piedra2 : T.tinta })); svg.append(s('text', { class: 'g-et', x: 0, y: y(v) - 5 }, fmt(v * 100, 0) + ' %')); });
    edades.forEach(e => svg.append(s('text', { class: 'g-et', x: x(e), y: H - 10, 'text-anchor': e === 1 ? 'start' : e === 8 ? 'end' : 'middle' }, w < 560 ? String(e) : 'año ' + e)));
    const fin = [];
    Object.keys(C).forEach(k => { const pts = edades.map((e, i) => [x(e), y(val(k, i))]);
      svg.append(s('path', { d: line()(pts), fill: 'none', stroke: est[k].c, 'stroke-width': est[k].w, 'stroke-dasharray': est[k].d || null }));
      const plena = edades[edades.findIndex((e, i) => val(k, i) >= 1)]; fin.push({ k, plena }); });
    const ys = [y(1) - 6, y(1) + 12, y(1) + 30];
    fin.forEach((f, i) => svg.append(s('text', { x: w - m.r + 8, y: ys[i], 'font-size': 13, 'font-weight': f.k === 'modelo' ? 600 : 400, fill: T.tinta }, `${CURVA_N[f.k]}, año ${f.plena}`)));
  });
}

// mapa de calor: VAN económico por rendimiento y maduración, plan fijo
function mapaCalor(g, D) {
  const rends = [...new Set(g.map(x => x.rendimiento))].sort((a, b) => b - a), cvs = ['modelo', 'prudente', 'tardia'], props = PROPS.filter(p => g.some(x => x.propuesta === p));
  const max = Math.max(...g.map(x => Math.abs(x.e20)));
  const tope = p => D.props[p].tope;
  const celda = (p, r) => g.find(z => z.propuesta === p && z.rendimiento === r && z.curva === 'modelo');
  const neg73 = props.filter(p => celda(p, .73).e20 < 0), neg80 = props.filter(p => celda(p, .8).e20 < 0);
  const yy = xs => xs.length > 1 ? xs.slice(0, -1).join(', ') + ' y ' + xs[xs.length - 1] : xs.join('');
  const titulo = (neg73.length === props.length ? 'Con 73 % del rendimiento el VAN económico es negativo en las tres estrategias' : `Con 73 % del rendimiento el VAN económico es negativo en ${yy(neg73)}`) + (neg80.length ? `. Con 80 % ya lo es en ${yy(neg80)}` : '');
  const filasPanel = rends.length * 44 + 54, cols = w => w < 1000 ? 1 : props.length;
  return figura({ titulo, bajada: 'VAN económico con el plan fijo, en dólares, por rendimiento de la guadua (filas) y curva de maduración (columnas). Debajo de cada valor, el aporte de la Orden. Borde negro: el aporte supera el presupuesto de la estrategia.',
    alto: w => Math.ceil(props.length / cols(w)) * filasPanel + 6, fuente: 'Fuente: modelo del proyecto, plan fijo.',
    datos: { cols: ['Estrategia', 'Rendimiento', 'Maduración', 'VAN económico', 'Efectivo externo'], filas: g.map(x => [x.propuesta, x.rendimiento * 100, CURVA_N[x.curva], x.e20, x.ext]) } },
  ({ svg, w, tip }) => {
    const nc = cols(w), gap = 28, pw = (w - gap * (nc - 1)) / nc, lab = 54, cw = (pw - lab) / 3;
    props.forEach((p, i) => { const cx = (i % nc) * (pw + gap), cy = Math.floor(i / nc) * filasPanel;
      svg.append(s('text', { x: cx, y: cy + 14, 'font-size': 15, 'font-weight': 600, fill: T.tinta }, `Estrategia ${p}`));
      cvs.forEach((c, j) => svg.append(s('text', { class: 'g-et', x: cx + lab + j * cw + 6, y: cy + 36 }, (cw < 120 ? '' : 'maduración ') + CURVA_N[c])));
      rends.forEach((r, k) => { const y = cy + 44 + k * 44;
        svg.append(s('text', { x: cx, y: y + 25, 'font-size': 13, fill: T.tinta }, pct(r, 0)));
        cvs.forEach((c, j) => { const x = g.find(z => z.propuesta === p && z.rendimiento === r && z.curva === c), xx = cx + lab + j * cw, fuera = x.ext > tope(p);
          const rect = s('rect', { x: xx + 1, y: y + 1, width: cw - 2, height: 40, fill: tinte(x.e20, max), stroke: fuera ? T.tinta : 'none', 'stroke-width': fuera ? 2 : 0 });
          rect.addEventListener('mousemove', () => tip.mostrar(`<b>${p}, ${pct(r, 0)}, maduración ${CURVA_N[c]}</b><div class="f"><span>VAN económico</span><span>${usd(x.e20)}</span></div><div class="f"><span>Efectivo externo</span><span>${usd(x.ext)}</span></div><div class="f"><span>Primera transferencia</span><span>${x.prim}</span></div>`, xx + cw / 2, y)); rect.addEventListener('mouseleave', () => tip.ocultar());
          svg.append(rect);
          svg.append(s('text', { x: xx + 8, y: y + 18, 'font-size': 13, 'font-weight': 600, fill: T.tinta, 'pointer-events': 'none' }, miles(x.e20)));
          svg.append(s('text', { x: xx + 8, y: y + 34, 'font-size': 13, fill: T.tinta2, 'pointer-events': 'none' }, (cw < 110 ? '' : 'aporte ') + miles(x.ext))); }); });
    });
  });
}

// VAN económico según el precio de la caña, con la regla de crecimiento
function pendientePrecio(D) {
  const PC = D.guadua.precios, VAR = [['A', 'A'], ['B', 'B'], ['C', 'C'], ['A200', 'A con USD 200.000']], COLV = { A: COLP.A, B: COLP.B, C: COLP.C, A200: COLP.A };
  const val = (k, e) => PC.filas.find(r => r.variante === k && r.escenario === e).adaptativa.e20;
  const esc = PC.escenarios;
  const todos = VAR.flatMap(([k]) => esc.map(e => val(k, e.k)));
  const y = xs => xs.length > 1 ? xs.slice(0, -1).join(', ') + ' y ' + xs[xs.length - 1] : xs.join('');
  const pos = e => VAR.filter(([k]) => val(k, e) > 0).map(v => v[1]);
  const p6 = pos('precio_cana_6'), p5 = pos('precio_cana_5');
  return figura({ titulo: p5.length ? `A USD 5 mantienen VAN económico positivo ${y(p5)}` : `A USD 5 ninguna estrategia tiene VAN económico positivo; a USD 6 lo mantienen ${y(p6)}`,
    bajada: 'VAN económico por precio de la caña preservada, con la regla de crecimiento, en dólares. Cada fila es un caso de precio.',
    alto: w => esc.length * (w < 640 ? 56 : 40) + 40, fuente: 'Fuente: modelo del proyecto, política adaptativa.',
    leyenda: VAR.map(([k, n]) => ({ t: n, color: COLV[k], tipo: k === 'A200' ? 'hueco' : 'punto' })),
    datos: { cols: ['Precio', ...VAR.map(v => v[1])], filas: esc.map(e => [e.nombre, ...VAR.map(([k]) => val(k, e.k))]) } },
  ({ svg, w, tip }) => {
    const angosto = w < 640, lab = angosto ? 0 : 260, fh = angosto ? 56 : 40;
    const x = scaleLinear().domain([Math.min(0, ...todos), Math.max(...todos)]).nice(4).range([lab + 8, w - 12]);
    x.ticks(5).forEach(v => { svg.append(s('line', { x1: x(v), x2: x(v), y1: 4, y2: esc.length * fh + 8, stroke: v === 0 ? T.tinta : T.piedra2 })); svg.append(s('text', { class: 'g-et', x: x(v), y: esc.length * fh + 26, 'text-anchor': x(v) < lab + 30 ? 'start' : x(v) > w - 40 ? 'end' : 'middle' }, miles(v))); });
    esc.forEach((e, i) => { const y = i * fh + (angosto ? 34 : 22);
      svg.append(s('text', { x: 0, y: angosto ? y - 14 : y + 5, 'font-size': 13, fill: T.tinta, 'font-weight': e.k === 'central' ? 600 : 400 }, e.nombre));
      const xs = VAR.map(([k]) => x(val(k, e.k)));
      svg.append(s('line', { x1: Math.min(...xs), x2: Math.max(...xs), y1: y, y2: y, stroke: T.linea, 'stroke-width': 2 }));
      VAR.forEach(([k, n], j) => { const v = val(k, e.k), hueco = k === 'A200';
        const c = s('circle', { cx: x(v), cy: y + (j % 2 ? 3 : -3), r: 5.5, fill: hueco ? T.papel : COLV[k], stroke: COLV[k], 'stroke-width': 2 });
        c.addEventListener('mousemove', () => tip.mostrar(`<b>${e.nombre}</b>${n}: VAN económico ${usd(v)}`, x(v), y)); c.addEventListener('mouseleave', () => tip.ocultar()); svg.append(c); }); });
  });
}

// la regla: cuatro condiciones y dos salidas
function diagramaRegla(R) {
  return h('figure', { class: 'fig regla' }, h('figcaption', {}, h('p', { class: 'fig-t' }, `${R.momento}: la etapa pecuaria se ejecuta solo si se cumplen las cuatro condiciones`)),
    h('div', { class: 'regla-d' },
      h('ol', { class: 'regla-c' }, R.condiciones.map(c => h('li', {}, c))),
      h('div', { class: 'regla-s' },
        h('div', { class: 'regla-si' }, h('b', {}, 'Las cuatro se cumplen'), h('span', {}, 'Se ejecuta la etapa pecuaria: granjas, faena, chacinados y locales desde 2037.')),
        h('div', { class: 'regla-no' }, h('b', {}, 'Alguna falla'), h('span', {}, 'Se posterga uno o dos años, o no se ejecuta. Lo ya pagado se conserva.')))));
}

function avisoGrilla(g) {
  const gx = (p, r, c) => g.find(x => x.propuesta === p && Math.abs(x.rendimiento - r) < 1e-9 && x.curva === c);
  const a1 = gx('A', 1, 'prudente'), a8 = gx('A', 0.8, 'prudente'), r45 = g.filter(x => Math.abs(x.rendimiento - 0.45) < 1e-9);
  const t = [`Con rendimiento central y maduración prudente, A necesita ${usd(a1.ext)}${a1.ext > 100000 ? ' y supera los USD 100.000' : ' dentro de USD 100.000'}.`,
    `Con 80 % del rendimiento y maduración prudente necesita ${usd(a8.ext)}${a8.ext <= 200000 ? ' dentro de USD 200.000' : ' y supera los USD 200.000'}, con un VAN económico de ${usd(a8.e20)}.`];
  const c8 = gx('C', 0.8, 'modelo'); if (c8) t.push(`Con 80 % del rendimiento y maduración central, C necesita ${usd(c8.ext)} y su VAN económico es ${usd(c8.e20)}.`);
  if (r45.length && r45.every(x => x.e20 < 0)) t.push('Con 45 % del rendimiento ninguna estrategia tiene VAN económico positivo.');
  return t.join(' ');
}
