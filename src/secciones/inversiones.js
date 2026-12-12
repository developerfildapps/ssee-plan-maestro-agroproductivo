import { h, fmt, usd, state, seccion, nota, tabla, sum, enlace } from '../util.js';
import { grafico, ejeUSD, IMPLCOL, cascada } from '../charts.js';
import { IMPLS } from './comun.js';

const GN = { pollos: 'Pollos', cerdos: 'Cerdos', chacinados: 'Chacinados', lecheria: 'Lechería y queso', guadua: 'Guadua', tilapia: 'Tilapia', cultivos: 'Cultivos y otros', comercial: 'Sistema comercial', granjas: 'Sitio de granjas, camino, bodega y planta', agua: 'Obras de agua', otros: 'Otros' };
const MES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const mesTxt = m => `${MES[m % 12]} de ${2027 + Math.floor(m / 12)}`;
let anioSel = null, mesSel = null;

export function render(main, { D }) {
  const i = state.impl, d = D.impl[i], anios = D.meta.anios, r = d.resumen, F = d.fuentes, A = F.anual, M = F.mensual;
  anioSel = state.anio;
  main.append(h('div', { class: 'eyebrow' }, 'Inversiones y financiación'), h('h1', {}, `Cuánto dinero hay que aportar y cuándo · ${i} · ${d.nombre}`));
  const nAportes = M.aporte.map((v, m) => [v, m]).filter(([v]) => v > 0.5), ultimo = nAportes.length ? nAportes[nAportes.length - 1][1] : null;
  const primerRetiro = A.retiro.findIndex(v => v > 0.5), retiros10 = sum(A.retiro.slice(0, 10)), retiros20 = sum(A.retiro);
  main.append(h('p', { class: 'lede' }, `La Orden aporta ${usd(r.ext)} en total, en los meses en que la caja de la explotación se quedaría sin fondos. El último aporte es en ${ultimo === null ? 'sin aportes' : mesTxt(ultimo)}. ${primerRetiro >= 0 ? `El seminario puede empezar a retirar dinero al cierre de ${2027 + primerRetiro} sin que haga falta otro aporte después.` : 'En el horizonte del modelo no queda dinero para retirar sin nuevos aportes.'}`));
  main.append(h('div', { class: 'kpis' },
    kpi(usd(r.ext), 'Aporte externo total, igual al mayor déficit acumulado'),
    kpi(ultimo === null ? 'sin aportes' : mesTxt(ultimo), 'Mes del último aporte y de mayor déficit'),
    kpi(primerRetiro >= 0 ? String(2027 + primerRetiro) : 'sin retiros', 'Primer año con retiro posible para el seminario'),
    kpi(usd(retiros10), 'Retiros posibles de 2027 a 2036'), kpi(usd(retiros20), 'Retiros posibles de 2027 a 2046')));

  // ---------------- fuentes y usos por año
  const filaA = k => [String(2027 + k), usd(A.caja_inicial[k]), usd(A.cobros[k]), usd(A.aporte[k]), usd(A.gastos[k]), usd(A.inv_fija[k]), usd(A.capital_trabajo[k]), usd(A.reposicion[k]), usd(A.retiro[k]), usd(A.caja_final[k])];
  const t = tabla(['Año', 'Caja inicial', 'Cobros de ventas', 'Aportes externos nuevos', 'Gastos operativos', 'Inversión fija', 'Capital de trabajo', 'Reposiciones', 'Retiro al seminario', 'Caja final'],
    anios.map((_, k) => filaA(k)), { num: [1, 2, 3, 4, 5, 6, 7, 8, 9], caption: 'USD por año. Cada fila cumple: caja inicial + cobros + aportes − gastos − inversión fija − capital de trabajo − reposiciones − retiro = caja final.' });
  t.querySelectorAll('tbody tr').forEach((tr, k) => { tr.style.cursor = 'pointer'; tr.tabIndex = 0; tr.title = 'Ver el detalle de ' + (2027 + k);
    const ir = () => { anioSel = 2027 + k; pintaAnio(); detalle.scrollIntoView({ behavior: 'smooth', block: 'start' }); };
    tr.addEventListener('click', ir); tr.addEventListener('keydown', e => { if (e.key === 'Enter') ir(); }); });
  main.append(seccion('Fuentes y usos del dinero por año', 'Los aportes entran justo cuando la caja se quedaría sin fondos, así la caja financiada nunca es negativa. El retiro al seminario es lo que puede salir al cierre de cada año sin que después haga falta otro aporte. Tocá un año para ver sus meses.', t));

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
      tabla(['Mes', 'Caja inicial', 'Cobros', 'Aportes', 'Gastos operativos', 'Inversión fija', 'Capital de trabajo', 'Reposiciones', 'Retiro', 'Caja final', 'Déficit acumulado sin financiación'], filasM,
        { num: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], caption: `USD por mes de ${anioSel}` })));
    cascada(ec, [{ n: 'Caja inicial', v: A.caja_inicial[k], tipo: 'total' }, { n: 'Cobros de ventas', v: A.cobros[k] }, { n: 'Aportes nuevos', v: A.aporte[k] }, { n: 'Gastos operativos', v: -A.gastos[k] },
      { n: 'Inversión fija', v: -A.inv_fija[k] }, { n: 'Capital de trabajo', v: -A.capital_trabajo[k] }, { n: 'Reposiciones', v: -A.reposicion[k] }, { n: 'Retiro al seminario', v: -A.retiro[k] }, { n: 'Caja final', v: A.caja_final[k], tipo: 'total' }],
      `Fuentes y usos de ${anioSel}`);
  };
  pintaAnio();

  // ---------------- déficit acumulado hipotético y mes de mayor necesidad
  const p = d.pico, ed = h('div', { class: 'chart' });
  main.append(seccion('Déficit acumulado si nadie aportara', `Suma mes a mes de cobros menos gastos e inversiones, sin aportes ni retiros. Su punto más bajo, ${usd(p.deficit)} en ${p.txt}, es el aporte externo total. No es la inversión total: hasta ese mes la explotación ya pagó con sus ventas una parte de lo invertido.`, ed));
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
          ['Capacidad porcina', `${fmt(fis.cerdos)} cerdos terminados por año`], ['Vacas', fmt(fis.vacas)], ['Tilapia', `${fmt(fis.tilapia_ha, 2)} ha`], ['Red comercial', `${fmt(fis.locales)} locales propios, ${fmt(fis.camiones)} camión y ${fmt(fis.clientes)} clientes`]], { num: [1] }))));
  };
  msel.addEventListener('change', pintaMes);
  main.append(seccion('Qué pasa en un mes', `Por defecto, el mes de mayor necesidad: ${p.txt}. El modelo carga la inversión de cada año entre enero y marzo desde 2028, porque el cronograma de esos años tiene precisión anual; por eso el pico cae en un primer trimestre. 2027 sigue el plan de ejecución por trimestre.`, h('div', { class: 'fila' }, h('label', {}, 'Mes ', msel)), panel));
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
    w.append(tabla(['Partida', 'Línea', 'Total 20 años', 'Capital de trabajo', ...anios.slice(0, 10)], ps.map(q => [q.tipo === 'actividad' ? `<a href="${enlace('actividades', q.k)}">${q.n}</a>` : q.n, GN[q.grupo] || q.grupo, usd(sum(q.v)), usd(sum(q.ct)), ...q.v.slice(0, 10).map(x => x ? fmt(x) : '')]),
      { num: [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], ordenable: true, caption: 'USD por año de 2027 a 2036. Celda vacía: sin inversión ese año' }));
  };
  fg.addEventListener('change', pinta);
  main.append(seccion('Cada obra, equipo, animal y plantación', null, fg, w)); pinta();
  main.append(seccion('Aporte externo acumulado de las tres implementaciones', null, (() => { const e = h('div', { class: 'chart' }); setTimeout(() => grafico(e, { aria: 'Aportes acumulados por implementación', xAxis: { type: 'category', data: anios }, yAxis: ejeUSD(),
    series: IMPLS.map(x => { const a = D.impl[x].fuentes.anual.aporte; let s = 0; return { name: `${x} · ${D.impl[x].corto}`, type: 'line', step: 'end', color: IMPLCOL[x], symbol: 'none', data: a.map(v => (s += v)) }; }) }), 0); return e; })(),
    h('p', {}, h('a', { href: enlace('comparador') }, 'Ver en el comparador qué decisiones explican las diferencias →'))));
  main.append(nota('Cobros: comercios a 7 días, instituciones a 30 y mayoristas a 15; los locales propios y la venta en origen cobran al contado. El aumento de las cuentas por cobrar y del stock comercial entra cada año como capital de trabajo. El capital de trabajo de cada actividad productiva representa sus existencias. Los retiros son de dinero; el ahorro alimentario no se puede retirar porque es comida que la casa deja de comprar.'));
}
const kpi = (v, l) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, v), h('div', { class: 'kpi-l' }, l));
export function actualiza(st, p, ctx) { if (p.anio !== undefined) anioSel = p.anio; ctx.main.innerHTML = ''; render(ctx.main, ctx); }
