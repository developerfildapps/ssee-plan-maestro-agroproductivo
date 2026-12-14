// Versión 30: proyecto definitivo. Comparación de las tres propuestas, diferencias físicas, capital, empleo, robustez,
// alternativas estratégicas, transiciones, oportunidades futuras y limitaciones. Todas las cifras salen de D.definitivo.
import { h, fmt, usd, usdS, pct, state, setState, seccion, nota, tabla, enlace } from '../util.js';
import { grafico, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS, tag } from './comun.js';

const vf = (f, v) => v === null || v === undefined ? 'no aplica' : f === 'usd' ? usd(v) : f === 'pct' ? pct(v) : f === 'anio' ? String(v) : f === 'num1' ? fmt(v, 1) : fmt(v);
const sg = v => v === null || v === undefined ? 'no aplica' : (v > 0 ? '+' : v < 0 ? '−' : '') + fmt(Math.abs(v));

export function render(main, { D }) {
  const F = D.definitivo, P = F.props, i = state.impl, anios = D.meta.anios;
  main.append(h('div', { class: 'eyebrow' }, `Proyecto definitivo · versión ${D.meta.version} · ${D.meta.fecha.split('-').reverse().join('/')}`), h('h1', {}, 'Tres propuestas definitivas'));
  main.append(h('p', { class: 'lede' }, `Cada propuesta es una configuración cerrada para un presupuesto máximo de efectivo externo: USD 100.000, USD 200.000 y USD 300.000. Las tres usan siete trabajadores permanentes de la Orden, jornal contratado de USD 20, el trabajo de la Orden valuado en USD 20 por jornal, transformación hecha por personal contratado especializado, producción y transformación propias, 2 ha de tilapia, un mes de reserva operativa, fondo de reposición y la política de transferencias aprobada. La caña curada se valora a USD 7.`));
  main.append(h('div', { class: 'cards3' }, ...IMPLS.map(x => {
    const m = P[x].m;
    return h('button', { class: 'card' + (x === i ? ' rec' : ''), style: `text-align:left;border-top:4px solid ${IMPLCOL[x]}`, onclick: () => setState({ impl: x }) },
      h('div', { class: 'card-t' }, tag(x), P[x].nombre),
      h('div', { class: 'kv' }, h('b', {}, usd(m.ext)), h('span', {}, `efectivo externo de un presupuesto de ${usd(P[x].presupuesto)}`)),
      h('div', { class: 'kv' }, h('b', {}, usd(m.e20)), h('span', {}, 'VAN económico')),
      h('div', { class: 'kv' }, h('b', {}, pct(m.cobT)), h('span', {}, `cobertura institucional: ${usd(m.treg)} de transferencia y ${usd(m.evit)} de autoconsumo por año`)),
      h('div', { class: 'kv' }, h('b', {}, fmt(m.emp, 1)), h('span', {}, 'puestos remunerados en régimen')));
  })));
  main.append(nota('Régimen: promedio de 2042 a 2051. VAN a 10 % en 25 años. La Orden no eligió una propuesta: la selección de arriba a la derecha solo cambia la propuesta que se muestra en el resto de la plataforma.'));

  // ---------------------------------------------------------------- tabla aprobada
  const T1 = [['Presupuesto máximo', 'presupuesto', 'usd'], ['Efectivo externo', 'ext', 'usd'], ['VAN económico', 'e20', 'usd'], ['Transferencia anual', 'treg', 'usd'], ['Autoconsumo anual', 'evit', 'usd'], ['Cobertura institucional', 'cobT', 'pct'], ['Empleo remunerado (puestos)', 'emp', 'num1']];
  main.append(seccion('Configuraciones definitivas', 'Indicadores aprobados por la Orden el 14/12/2026. La plataforma los recalcula con el motor corregido y la auditoría verifica que coincidan.',
    tabla(['Indicador', ...IMPLS.map(x => `${x} · ${P[x].nombre}`)], T1.map(([n, k, f]) => [n, ...IMPLS.map(x => vf(f, k === 'presupuesto' ? P[x].presupuesto : P[x].m[k]))]), { num: [1, 2, 3] }),
    nota(`Control: ${F.control.every(c => c.ok) ? 'las tres propuestas reproducen la tabla aprobada' : 'hay diferencias con la tabla aprobada'}.`)));

  main.append(seccion('Lo que la comparación muestra', null, h('ul', {}, ...F.comparacion.hechos.map(t => h('li', {}, t)))));
  main.append(seccion('Qué justifica elegir cada una', null, h('div', { class: 'grid g3' }, ...IMPLS.map(x => h('div', { class: 'card', style: `border-top:4px solid ${IMPLCOL[x]}` }, h('h3', {}, tag(x), ' ', P[x].nombre), h('p', {}, F.comparacion.justifica[x]))))));

  // ---------------------------------------------------------------- comparación completa
  main.append(seccion('Comparación completa', 'Todos los indicadores con las mismas reglas de medición.',
    tabla(['Indicador', ...IMPLS.map(x => `${x} · ${D.impl[x].corto}`), 'B − A', 'C − A'], F.comparacion.filas.map(f => {
      const d = (y) => typeof f[y] === 'number' && typeof f.A === 'number' && f.f !== 'anio' ? (f.f === 'pct' ? (f[y] - f.A >= 0 ? '+' : '−') + fmt(Math.abs(f[y] - f.A) * 100, 1) + ' puntos' : f.f === 'usd' ? usdS(f[y] - f.A) : f.f === 'num1' ? (f[y] - f.A >= 0 ? '+' : '−') + fmt(Math.abs(f[y] - f.A), 1) : sg(f[y] - f.A)) : (f.f === 'anio' ? `${f[y] ?? 'no llega'} frente a ${f.A ?? 'no llega'}` : '');
      return [f.n, ...IMPLS.map(x => vf(f.f, f[x])), d('B'), d('C')];
    }), { num: [1, 2, 3, 4, 5], cls: 'densa' })));

  // ---------------------------------------------------------------- capital
  const el1 = h('div', { class: 'chart' });
  main.append(seccion('Cuándo se necesita el capital', 'Aportes externos acumulados año por año con la política aprobada: cubren el déficit de la caja mensual y un mes de reserva. Las líneas punteadas marcan cada presupuesto.', el1,
    tabla(['Momento', ...IMPLS.map(x => `${x} · ${D.impl[x].corto}`)], [
      ['Aporte comprometido en 2027', ...IMPLS.map(x => usd(P[x].m.inj2027))], ['Aporte acumulado hasta 2029', ...IMPLS.map(x => usd(P[x].m.inj2029))], ['Aporte acumulado hasta 2031', ...IMPLS.map(x => usd(P[x].m.inj2031))],
      ['Efectivo externo total', ...IMPLS.map(x => usd(P[x].m.ext))], ['Último año con aporte', ...IMPLS.map(x => P[x].m.inj_ultimo || 'no aplica')],
      ['Presupuesto sin comprometer', ...IMPLS.map(x => usd(P[x].m.holgura))], ['Reserva operativa en 2027', ...IMPLS.map(x => usd(P[x].m.reserva2027))],
      ['Reserva operativa en régimen, con fondos propios', ...IMPLS.map(x => usd(P[x].m.reserva_reg))], ['Déficit simple sin reserva', ...IMPLS.map(x => usd(P[x].m.ext_sin_reserva))]], { num: [1, 2, 3] }),
    nota('Ninguna propuesta supera su presupuesto en el caso central. El presupuesto sin comprometer no se aporta por defecto: es margen para contingencias.')));
  grafico(el1, { aria: 'Aportes externos acumulados por propuesta', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(),
    series: IMPLS.flatMap(x => [{ name: `${x} · ${D.impl[x].corto}`, type: 'line', step: 'end', data: P[x].serie.aporte_ext_acum.slice(0, 20), color: IMPLCOL[x] },
      { name: `Presupuesto ${x}`, type: 'line', showSymbol: false, data: anios.map(() => P[x].presupuesto), color: IMPLCOL[x], lineStyle: { type: 'dashed', width: 1 } }]) });

  // ---------------------------------------------------------------- transferencias y cobertura
  const el2 = h('div', { class: 'chart' });
  main.append(seccion('Transferencias, autoconsumo y cobertura', 'Transferencia al seminario más autoconsumo de cada año frente al 60 % del gasto. El gasto crece con la población del seminario hasta 2034.', el2,
    tabla(['Hito', ...IMPLS.map(x => `${x} · ${D.impl[x].corto}`)], [['Primera transferencia', ...IMPLS.map(x => P[x].m.prim || 'no llega')], ['Transferencias todos los años desde', ...IMPLS.map(x => P[x].m.prims || 'no llega')],
      ['Maduración: 90 % de la transferencia de régimen', ...IMPLS.map(x => P[x].m.madur || 'no llega')], ['Falta para el 60 % del gasto', ...IMPLS.map(x => usd(P[x].m.falta60))]]),
    h('p', {}, h('a', { href: enlace('transferencias') }, 'Ver transferencias, autoconsumo y cobertura año por año →'))));
  grafico(el2, { aria: 'Aporte institucional por propuesta y 60 % del gasto', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(),
    series: [...IMPLS.map(x => ({ name: `${x} · transferencia más autoconsumo`, type: 'line', symbol: 'none', color: IMPLCOL[x], lineStyle: { width: x === i ? 4 : 2 }, data: anios.map((_, k) => P[x].serie.transf[k] + P[x].serie.autoconsumo[k]) })),
      { name: '60 % del gasto', type: 'line', symbol: 'none', color: '#9b3b2f', lineStyle: { type: 'dashed' }, data: D.meta.gasto_serie.map(g => 0.6 * g) }] });

  // ---------------------------------------------------------------- diferencias físicas
  const X = F.diferencias, est = s => s === null || s === undefined ? 'no aplica' : s;
  const celda = (a, x) => a[x] ? `${fmt(a[x].final, 2)} (${a.u}) desde ${a[x].inicio}` : 'no';
  main.append(seccion('Diferencias físicas', 'Escala máxima y año de inicio de cada actividad. El estado compara cada propuesta con A.',
    tabla(['Actividad', 'A', 'B', 'Estado de B', 'C', 'Estado de C'], X.actividades.map(a => [a.n, celda(a, 'A'), celda(a, 'B'), est(a.B_vs_A), celda(a, 'C'), est(a.C_vs_A)]), { cls: 'densa' }),
    tabla(['Obra', 'Costo', 'A', 'B', 'C'], X.obras.map(o => [o.n, usd(o.c), o.A || 'no', o.B || 'no', o.C || 'no']), { num: [1], cls: 'densa' }),
    nota('Locales propios: ' + IMPLS.map(x => `${x}: ${Object.entries(X.locales[x]).map(([l, y]) => `${X.locales_n[l] || l} en ${y}`).join(', ') || 'ninguno'}`).join('; ') + '.')));

  // aislamiento de grupos
  const sw = X.swaps, filaSw = (r) => [r.n, usdS(r.ext), usdS(r.e20), usdS(r.treg), (r.cobT >= 0 ? '+' : '−') + fmt(Math.abs(r.cobT) * 100, 2) + ' puntos'];
  main.append(seccion('Qué decisiones explican la diferencia', 'Cada fila toma el plan de C y reemplaza solo las decisiones de un grupo por las de A o de B. La última fila es la diferencia completa. Lo que no suman las filas aparece cuando los grupos cambian juntos.',
    ...['CA', 'CB'].map(p => h('div', {}, h('h3', {}, `De C a ${sw[p].destino}`), tabla(['Grupo reemplazado', 'Efectivo externo', 'VAN económico', 'Transferencia anual', 'Cobertura'],
      [...sw[p].filas.filter(r => r.ext || r.e20 || r.treg).map(filaSw), filaSw({ ...sw[p].total, n: `Diferencia completa de C a ${sw[p].destino}` })], { num: [1, 2, 3, 4] })))));

  // ---------------------------------------------------------------- empleo
  main.append(seccion('Empleo', 'Puestos equivalentes de 250 jornales por año en régimen. Las siete personas de la Orden trabajan además a tiempo completo en producción.',
    tabla(['Indicador', ...IMPLS.map(x => `${x} · ${D.impl[x].corto}`)], [['Empleo remunerado total', ...IMPLS.map(x => fmt(P[x].m.emp, 1))], ['Productivos contratados', ...IMPLS.map(x => fmt(P[x].m.emp_prod, 1))],
      ['De ellos, especializados de transformación', ...IMPLS.map(x => fmt(P[x].m.ind, 1))], ['Comerciales', ...IMPLS.map(x => fmt(P[x].m.emp_com, 1))],
      ['Personas permanentes en régimen', ...IMPLS.map(x => fmt(P[x].m.perm_reg, 1))], ['Personas estacionales en régimen', ...IMPLS.map(x => fmt(P[x].m.estac_reg, 1))],
      ['Pico de jornales contratados por mes', ...IMPLS.map(x => fmt(P[x].m.hpico))], ['Personas en el pico', ...IMPLS.map(x => fmt(P[x].m.pers_pico, 1))],
      ['Meses con más de 400 jornales contratados', ...IMPLS.map(x => fmt(P[x].m.meses_400))]], { num: [1, 2, 3] }),
    h('p', {}, h('a', { href: enlace('trabajo') }, 'Ver el trabajo humano en detalle →'))));

  // ---------------------------------------------------------------- robustez
  const RB = F.robustez, rs = RB.resumen;
  main.append(seccion('Robustez', 'Escenarios con el plan fijo, sin adaptaciones. Cuenta los escenarios en los que la propuesta queda dentro de su presupuesto, cumple todas las restricciones físicas y conserva VAN económico positivo.',
    tabla(['Propuesta', 'Simples resistidos, de 11', 'Combinaciones resistidas, de 8', 'Con USD 200.000', 'Con USD 300.000', 'Peor escenario simple'], [
      ...IMPLS.map(x => [`${x} · ${P[x].nombre}`, rs[x].simples, rs[x].combinados, `${rs[x].simples_200} y ${rs[x].combinados_200}`, `${rs[x].simples_300} y ${rs[x].combinados_300}`, (RB.escenarios.find(e => e.id === rs[x].peor) || {}).n])]),
    nota('A30 con respaldo financiero es el mismo plan de A con más capital autorizado. Con USD 200.000 o USD 300.000 autorizados resiste muchos más escenarios. La tabla completa de los 27 escenarios está en Riesgos y validaciones.'),
    h('p', {}, h('a', { href: enlace('riesgos') }, 'Ver los escenarios adversos →'))));

  // ---------------------------------------------------------------- alternativas
  const ALT = F.alternativas;
  main.append(seccion('Alternativas fuera de la selección', 'Configuraciones medidas con las mismas reglas que no forman parte de la selección. Se documentan para que la Orden conozca qué gana y qué resigna con cada una.',
    h('div', { class: 'grid g3' }, ...ALT.filter(a => ['A30_respaldo', 'C29tem', 'C29cob'].includes(a.id)).map(a => h('div', { class: 'card' }, h('h3', {}, a.n),
      h('p', { class: 'nota', style: 'margin:0' }, `Presupuesto: ${a.presupuestos.map(p => usd(p)).join(' o ')}. Efectivo externo ${usd(a.ext)}, VAN económico ${usd(a.e20)}, cobertura ${pct(a.cobT)}, ${fmt(a.emp, 1)} puestos.`),
      h('b', {}, 'A favor'), h('ul', {}, ...a.pros.map(t => h('li', {}, t))), h('b', {}, 'En contra'), h('ul', {}, ...a.contras.map(t => h('li', {}, t))), h('p', { class: 'nota' }, a.uso)))),
    h('h3', {}, 'Frontera de configuraciones medidas'),
    tabla(['Configuración', 'Presupuesto', 'Efectivo externo', 'VAN económico', 'Transferencia', 'Autoconsumo', 'Cobertura', 'Empleo', 'Pico de jornales', 'Transferencias desde', 'Beneficio institucional neto'],
      [...IMPLS.map(x => ({ n: `${x} · ${P[x].nombre} (seleccionada)`, p: P[x].presupuesto, m: P[x].m })), ...ALT.map(a => ({ n: a.n, p: a.presupuestos[0], m: a }))].sort((a, b) => a.m.cobT - b.m.cobT)
        .map(r => [r.n, usd(r.p), usd(r.m.ext), usd(r.m.e20), usd(r.m.treg), usd(r.m.evit), pct(r.m.cobT), fmt(r.m.emp, 1), fmt(r.m.hpico), r.m.prims || 'no aplica', usd(r.m.bind)]), { num: [1, 2, 3, 4, 5, 6, 7, 8, 10], cls: 'densa' })));

  main.append(seccion('Transiciones desde lo ya invertido', 'Qué pasa si después de elegir se conoce un escenario desfavorable. Lo invertido se toma como costo hundido.',
    tabla(['Elección inicial', 'Lo que se aprende', 'Estado alcanzado', 'Mejor decisión medida', 'Efectivo externo', 'VAN económico', 'Cobertura'],
      F.transiciones.map(t => [t.eleccion, t.aprende, t.estado, t.decision, usd(t.ext), usd(t.e20), pct(t.cobT)]), { num: [4, 5, 6] }),
    h('h3', {}, 'Cuándo usar el respaldo de A30'),
    tabla(['Escenario conocido en 2028', 'Seguir con el plan: efectivo externo', 'VAN económico', 'Entra en USD 200.000', 'Decisión'], F.respaldo.map(r => [r.esc, usd(r.seguir_ext), usd(r.seguir_e20), r.dentro_b ? 'sí' : 'no', r.decision]), { num: [1, 2] })));

  // ---------------------------------------------------------------- oportunidades y limitaciones
  main.append(seccion('Oportunidades futuras', 'Mejoras posibles que no se suman a las proyecciones ni se optimizaron. Cada una necesita una verificación antes de entrar al plan.',
    h('ul', {}, ...F.oportunidades.map(o => h('li', {}, h('b', {}, o.n + '. '), o.d))),
    h('h3', {}, 'Palancas medidas sobre la cobertura máxima'),
    tabla(['Palanca', 'Aporte anual', 'Del cual autoconsumo', 'VAN económico', 'Efectivo externo', 'Qué la limita hoy'], F.palancas.map(p => [p.n, usdS(p.apT), usdS(p.evit), usdS(p.e20), usdS(p.ext), p.limita.join(', ')]), { num: [1, 2, 3, 4], cls: 'densa' }),
    h('h3', {}, 'Diagnóstico del 60 %: con más tierra y agua de seca'),
    tabla(['Combinación', 'Efectivo externo', 'VAN económico', 'Cobertura', 'Pico de jornales', 'Ladera necesaria', 'Ladera disponible'],
      F.diag60.map(d => [d.n, usd(d.ext), usd(d.e20), pct(d.cobT), fmt(d.hpico), d.ladera ? fmt(d.ladera, 1) + ' ha' : 'cabe', d.ladera_disp ? fmt(d.ladera_disp, 1) + ' ha' : 'no aplica']), { num: [1, 2, 3, 4] }),
    nota('Estas combinaciones no son factibles con el terreno verificado. Muestran qué haría falta para llegar al 60 %: unas 8 ha más de ladera apta, agua de seca y más capital que el presupuesto de C.', 'alerta')));
  main.append(seccion('Limitaciones', null, h('ul', {}, ...F.limitaciones.map(t => h('li', {}, t)))));
}
export function actualiza(st, p, ctx) { const y = window.scrollY; ctx.main.innerHTML = ''; render(ctx.main, ctx); window.scrollTo(0, y); }
