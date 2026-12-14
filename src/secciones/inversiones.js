import { h, fmt, usd, state, seccion, nota, tabla, sum, enlace } from '../util.js';
import { grafico, ejeUSD, IMPLCOL, cascada } from '../charts.js';
import { IMPLS } from './comun.js';

const GN = { pollos: 'Pollos', cerdos: 'Cerdos', chacinados: 'Chacinados', guadua: 'Guadua', tilapia: 'Tilapia', cultivos: 'Cultivos y otros', comercial: 'Sistema comercial', granjas: 'Sitio de granjas, camino, bodega y planta', agua: 'Obras de agua', otros: 'Otros' };
const MES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const mesTxt = m => `${MES[m % 12]} de ${2027 + Math.floor(m / 12)}`;
let anioSel = null, mesSel = null;

export function render(main, { D }) {
  const i = state.impl, d = D.impl[i], anios = D.meta.anios, r = d.resumen, F = d.fuentes, A = F.anual, M = F.mensual;
  anioSel = state.anio;
  main.append(h('div', { class: 'eyebrow' }, `Inversión y financiación · propuesta ${i} · ${d.nombre}`), h('h1', {}, 'Cuánto dinero hay que aportar y cuándo'));
  const nAportes = M.aporte.map((v, m) => [v, m]).filter(([v]) => v > 0.5), ultimo = nAportes.length ? nAportes[nAportes.length - 1][1] : null;
  const primerRetiro = A.retiro.findIndex(v => v > 0.5), retiros10 = sum(A.retiro.slice(0, 10)), retiros20 = sum(A.retiro);
  const m = D.definitivo.props[i].m, tot = k => sum(A[k]);
  main.append(h('p', { class: 'lede' }, `La Orden aporta ${usd(r.ext)} en total: cubre el déficit de la caja mensual y mantiene un mes de egresos operativos como reserva. El último aporte es en ${ultimo === null ? 'ningún mes' : mesTxt(ultimo)}. ${primerRetiro >= 0 ? `La primera transferencia al seminario es al cierre de ${2027 + primerRetiro}.` : 'En el horizonte del modelo no hay transferencias.'} El flujo monetario de la explotación no es todo dinero disponible: primero paga inversiones, reposiciones, la reserva y el fondo de reposición.`));
  main.append(h('div', { class: 'kpis' },
    kpi(usd(r.ext), 'Efectivo externo total, con un mes de reserva'), kpi(usd(m.ext_sin_reserva), 'Déficit acumulado máximo, sin reserva'),
    kpi(ultimo === null ? 'ningún mes' : mesTxt(ultimo), 'Mes del último aporte'),
    kpi(primerRetiro >= 0 ? String(2027 + primerRetiro) : 'ninguno', 'Primera transferencia al seminario'),
    kpi(usd(retiros10), 'Transferencias de 2027 a 2036'), kpi(usd(retiros20), 'Transferencias de 2027 a 2051')));
  main.append(seccion('Conceptos de la financiación', `Propuesta ${i}. Cada concepto tiene una sola definición; están en <a href="${enlace('documentacion')}">Metodología, indicadores y fuentes</a>.`,
    tabla(['Concepto', 'Valor', 'Qué es'], [
      ['Presupuesto máximo autorizado', usd(d.tope), 'Lo máximo que la Orden acepta aportar.'],
      ['Efectivo externo requerido', usd(r.ext), 'Suma de los aportes de la Orden: déficit de la caja mensual más un mes de reserva.'],
      ['Presupuesto sin comprometer', usd(m.holgura), 'Diferencia entre el presupuesto y el efectivo externo. No se aporta por defecto.'],
      ['Déficit acumulado máximo sin financiación', usd(m.ext_sin_reserva), 'Punto más bajo de la caja acumulada sin aportes.'],
      ['Reserva operativa inicial', usd(m.reserva2027), 'Un mes de egresos operativos de 2027, incluido en el efectivo externo.'],
      ['Reserva operativa en régimen', usd(m.reserva_reg), 'Un mes de egresos operativos de régimen, armada con fondos propios.'],
      ['Inversión fija acumulada, 2027 a 2051', usd(tot('inv_fija')), 'Obras, equipos, plantaciones y animales.'],
      ['Capital de trabajo acumulado, 2027 a 2051', usd(tot('capital_trabajo')), 'Insumos, crédito a clientes y existencias que la operación necesita.'],
      ['Reposiciones, 2027 a 2051', usd(tot('reposicion')), 'Reemplazo de equipos y obras al fin de su vida útil. El fondo de reposición las provisiona antes de transferir.'],
      ['Transferencias efectivas, 2027 a 2051', usd(retiros20), 'Dinero que recibe el seminario según la política de transferencias.']], { num: [1] })));

  // ---------------- fuentes y usos por año
  const filaA = k => [String(2027 + k), usd(A.caja_inicial[k]), usd(A.cobros[k]), usd(A.aporte[k]), usd(A.gastos[k]), usd(A.inv_fija[k]), usd(A.capital_trabajo[k]), usd(A.reposicion[k]), usd(A.retiro[k]), usd(A.caja_final[k])];
  const t = tabla(['Año', 'Caja inicial', 'Cobros de ventas', 'Aportes externos nuevos', 'Gastos operativos', 'Inversión fija', 'Capital de trabajo', 'Reposiciones', 'Transferencia al seminario', 'Caja final'],
    anios.map((_, k) => filaA(k)), { num: [1, 2, 3, 4, 5, 6, 7, 8, 9], caption: 'USD por año. Cada fila cumple: caja inicial + cobros + aportes − gastos − inversión fija − capital de trabajo − reposiciones − transferencia = caja final.' });
  t.querySelectorAll('tbody tr').forEach((tr, k) => { tr.style.cursor = 'pointer'; tr.tabIndex = 0; tr.title = 'Ver el detalle de ' + (2027 + k);
    const ir = () => { anioSel = 2027 + k; pintaAnio(); detalle.scrollIntoView({ behavior: 'smooth', block: 'start' }); };
    tr.addEventListener('click', ir); tr.addEventListener('keydown', e => { if (e.key === 'Enter') ir(); }); });
  main.append(seccion('Fuentes y usos del dinero por año', 'Los aportes cubren el déficit de cada mes y mantienen un mes de egresos como reserva. Cada diciembre se transfiere al seminario lo que excede la reserva, el fondo de reposición y los déficits de los meses que vienen. Tocá un año para ver sus meses.', t));

  // ---------------- detalle del año: cascada y meses
  const detalle = h('div'); main.append(detalle);
  const pintaAnio = () => {
    const k = anioSel - 2027; detalle.innerHTML = '';
    const sel = h('select', { 'aria-label': 'Año del detalle' }, ...anios.map(y => h('option', { value: y, selected: y === anioSel ? true : null }, y)));
    sel.addEventListener('change', () => { anioSel = +sel.value; pintaAnio(); });
    const ec = h('div', { class: 'chart' });
    const mesesA = Array.from({ length: 12 }, (_, j) => k * 12 + j);
    const filasM = mesesA.map(m => [MES[m % 12], usd(m ? M.caja[m - 1] : 0), usd(M.cobros[m]), usd(M.aporte[m]), usd(M.gastos[m]), usd(M.inv_fija[m]), usd(M.capital_trabajo[m]), usd(M.reposicion[m]), usd(M.retiro[m]), usd(M.caja[m]), usd(M.deficit_acum[m])]);
    const minM = mesesA.reduce((a, m) => M.deficit_acum[m] < M.deficit_acum[a] ? m : a, mesesA[0]);
    const prevMax = k ? Math.max(0, -Math.min(...M.deficit_acum.slice(0, k * 12))) : 0, maxAnio = Math.max(0, -Math.min(...M.deficit_acum.slice(0, k * 12 + 12)));
    const despues = M.deficit_acum[k * 12 + 11] - M.deficit_acum[minM];
    detalle.append(seccion(`Detalle de ${anioSel}`, null, h('div', { class: 'fila' }, h('label', {}, 'Año ', sel)), ec,
      h('p', {}, `Aportes nuevos de ${anioSel}: ${usd(A.aporte[k])}. Es lo que creció el mayor déficit acumulado en el año: de ${usd(prevMax)} al cierre de ${anioSel - 1} a ${usd(maxAnio)} en ${mesTxt(minM)}. ` +
        `Después de ese mes la explotación generó ${usd(despues)} netos hasta diciembre, por eso el déficit acumulado de cierre es ${usd(-M.deficit_acum[k * 12 + 11])} y la caja financiada termina en ${usd(A.caja_final[k])}.`),
      tabla(['Mes', 'Caja inicial', 'Cobros', 'Aportes', 'Gastos operativos', 'Inversión fija', 'Capital de trabajo', 'Reposiciones', 'Transferencia', 'Caja final', 'Déficit acumulado sin financiación'], filasM,
        { num: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], caption: `USD por mes de ${anioSel}` })));
    cascada(ec, [{ n: 'Caja inicial', v: A.caja_inicial[k], tipo: 'total' }, { n: 'Cobros de ventas', v: A.cobros[k] }, { n: 'Aportes nuevos', v: A.aporte[k] }, { n: 'Gastos operativos', v: -A.gastos[k] },
      { n: 'Inversión fija', v: -A.inv_fija[k] }, { n: 'Capital de trabajo', v: -A.capital_trabajo[k] }, { n: 'Reposiciones', v: -A.reposicion[k] }, { n: 'Transferencia al seminario', v: -A.retiro[k] }, { n: 'Caja final', v: A.caja_final[k], tipo: 'total' }],
      `Fuentes y usos de ${anioSel}`);
  };
  pintaAnio();

  // ---------------- déficit acumulado hipotético y mes de mayor necesidad
  const p = d.pico, ed = h('div', { class: 'chart' });
  main.append(seccion('Déficit acumulado si nadie aportara', `Suma mes a mes de cobros menos gastos e inversiones, sin aportes ni transferencias. Su punto más bajo, ${usd(p.deficit)} en ${p.txt}, es el déficit acumulado máximo. El efectivo externo es mayor porque suma un mes de reserva. No es la inversión total: hasta ese mes la explotación ya pagó con sus ventas una parte de lo invertido.`, ed));
  const meses = M.deficit_acum.map((_, m) => m);
  grafico(ed, { aria: 'Déficit acumulado sin financiación', xAxis: { type: 'category', data: meses.map(m => `${MES[m % 12].slice(0, 3)} ${String(2027 + Math.floor(m / 12)).slice(2)}`) }, yAxis: ejeUSD(), dataZoom: [{ type: 'inside', start: 0, end: 60 }, { type: 'slider', start: 0, end: 60, height: 18 }],
    series: [{ name: 'Déficit acumulado', type: 'line', symbol: 'none', areaStyle: { opacity: .12 }, color: '#9b3b2f', data: M.deficit_acum, markPoint: { data: [{ coord: [p.mes - 1, -p.deficit], value: 'máximo', symbol: 'pin', symbolSize: 44 }] } },
      { name: 'Caja financiada', type: 'line', symbol: 'none', color: '#1f3d2b', data: M.caja }] });
  const msel = h('select', { 'aria-label': 'Mes' }, ...meses.map(m => h('option', { value: m, selected: m === (mesSel ?? p.mes - 1) ? true : null }, mesTxt(m))));
  const panel = h('div');
  const pintaMes = () => {
    const m = +msel.value; mesSel = m; const y = Math.floor(m / 12);
    const acum = k => sum(M[k].slice(0, m + 1)), delA = k => sum(M[k].slice(y * 12, m + 1));
    const fis = d.fisico[y] || {};
    const parts = d.partidas.filter(q => q.v[y] > 0).sort((a, b) => b.v[y] - a.v[y]).slice(0, 10);
    panel.innerHTML = '';
    panel.append(tabla(['Componente', `En ${mesTxt(m)}`, `De enero a ${MES[m % 12]} de ${2027 + y}`, 'Acumulado desde enero de 2027'], [
      ['Cobros de ventas', usd(M.cobros[m]), usd(delA('cobros')), usd(acum('cobros'))], ['Gastos operativos', usd(-M.gastos[m]), usd(-delA('gastos')), usd(-acum('gastos'))],
      ['Inversión fija', usd(-M.inv_fija[m]), usd(-delA('inv_fija')), usd(-acum('inv_fija'))], ['Capital de trabajo', usd(-M.capital_trabajo[m]), usd(-delA('capital_trabajo')), usd(-acum('capital_trabajo'))],
      ['Reposiciones', usd(-M.reposicion[m]), usd(-delA('reposicion')), usd(-acum('reposicion'))], ['Flujo neto', usd(M.flujo[m]), usd(delA('flujo')), usd(acum('flujo'))]], { num: [1, 2, 3] }),
      h('div', { class: 'grid g2' },
        h('div', {}, h('h3', {}, `Qué se invierte en ${2027 + y}`), parts.length ? tabla(['Partida', 'USD'], parts.map(q => [q.n, usd(q.v[y])]), { num: [1] }) : h('p', { class: 'nota' }, 'Ese año no hay inversiones nuevas.')),
        h('div', {}, h('h3', {}, `Capacidad instalada en ${2027 + y}`), tabla(['Concepto', 'Cantidad'], [['Pollitos ingresados por año', fmt(fis.pollitos)], ['Galpones en servicio', `${fmt(fis.galpon_m2)} m², ${fmt(fis.secciones)} secciones`],
          ['Capacidad porcina', `${fmt(fis.cerdos)} cerdos terminados por año`], ['Tilapia', `${fmt(fis.tilapia_ha, 2)} ha`], ['Red comercial', `${fmt(fis.locales)} locales propios, ${fmt(fis.clientes)} clientes y flete contratado`]], { num: [1] }))));
  };
  msel.addEventListener('change', pintaMes);
  main.append(seccion('Qué pasa en un mes', `Por defecto, el mes de mayor necesidad: ${p.txt}. Desde 2028 cada obra se paga en los meses de su calendario constructivo, en general la estación seca anterior al año en que entra en servicio; animales, plantaciones y cultivos se pagan de enero a marzo. 2027 sigue el plan de ejecución por trimestre.`, h('div', { class: 'fila' }, h('label', {}, 'Mes ', msel)), panel));
  pintaMes();

  // ---------------- inversión por año y por partida
  const inv = anios.map((_, k) => sum(d.partidas.map(q => q.v[k]))), ct = anios.map((_, k) => sum(d.partidas.map(q => q.ct[k])));
  const el = h('div', { class: 'chart alto' });
  main.append(seccion('Inversión por año y por línea', `Inversión de 2027 a 2036: ${usd(sum(inv.slice(0, 10)))}, de la cual ${usd(sum(ct.slice(0, 10)))} es capital de trabajo de las actividades. El capital de trabajo está dentro de la inversión de cada actividad y en la tabla de fuentes y usos figura en su propia columna, sin contarse dos veces.`, el));
  const grupos = [...new Set(d.partidas.map(q => q.grupo))];
  grafico(el, { aria: 'Inversión por año y línea', xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(),
    series: grupos.map(g => ({ name: GN[g] || g, type: 'bar', stack: 'i', data: anios.map((_, k) => sum(d.partidas.filter(q => q.grupo === g).map(q => q.v[k]))) })) });
  const w = h('div'), fg = h('select', { 'aria-label': 'Línea' }, h('option', { value: '' }, 'Todas las líneas'), ...grupos.map(g => h('option', { value: g }, GN[g] || g)));
  const pinta = () => {
    const ps = d.partidas.filter(q => !fg.value || q.grupo === fg.value).sort((a, b) => sum(b.v) - sum(a.v));
    w.innerHTML = '';
    w.append(tabla(['Partida', 'Línea', 'Total de 2027 a 2051', 'Capital de trabajo', ...anios.slice(0, 10)], ps.map(q => [q.tipo === 'actividad' ? `<a href="${enlace('actividades', q.k)}">${q.n}</a>` : q.n, GN[q.grupo] || q.grupo, usd(sum(q.v)), usd(sum(q.ct)), ...q.v.slice(0, 10).map(x => x ? fmt(x) : '')]),
      { num: [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], ordenable: true, caption: 'USD por año de 2027 a 2036. Celda vacía: sin inversión ese año' }));
  };
  fg.addEventListener('change', pinta);
  main.append(seccion('Cada obra, equipo, animal y plantación', null, fg, w)); pinta();
  main.append(seccion('Aporte externo acumulado de las tres propuestas', null, (() => { const e = h('div', { class: 'chart' }); setTimeout(() => grafico(e, { aria: 'Aportes acumulados por propuesta', xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(),
    series: IMPLS.map(x => { const a = D.impl[x].fuentes.anual.aporte; let s = 0; return { name: `${x} · ${D.impl[x].corto}`, type: 'line', step: 'end', color: IMPLCOL[x], symbol: 'none', data: a.map(v => (s += v)) }; }) }), 0); return e; })(),
    h('p', {}, h('a', { href: enlace('comparador') }, 'Ver en el comparador qué decisiones explican las diferencias →'))));
  main.append(nota('Cobros: comercios a 7 días, instituciones a 30 y mayoristas a 15; los locales propios y la venta en origen cobran al contado. El aumento de las cuentas por cobrar y del stock comercial entra cada año como capital de trabajo. El capital de trabajo de cada actividad productiva representa sus existencias. Los retiros son de dinero; el ahorro alimentario no se puede retirar porque es comida que la casa deja de comprar.'));
}
const kpi = (v, l) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, v), h('div', { class: 'kpi-l' }, l));
export function actualiza(st, p, ctx) { if (p.anio !== undefined) anioSel = p.anio; ctx.main.innerHTML = ''; render(ctx.main, ctx); }
