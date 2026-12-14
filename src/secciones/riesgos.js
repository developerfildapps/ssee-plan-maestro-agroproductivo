import { h, fmt, usd, pct, state, seccion, nota, tabla } from '../util.js';
import { grafico, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS } from './comun.js';

export function render(main, { D, q }) {
  main.append(h('div', { class: 'eyebrow' }, 'Riesgos y validaciones'), h('h1', {}, 'Qué puede salir mal y cómo se verifica'));
  main.append(h('p', { class: 'lede' }, 'Una restricción no está resuelta porque exista una solución conceptual. Esta sección separa lo resuelto dentro del plan de lo condicionado a una prueba o un permiso, y muestra el efecto de los cambios más probables.'));
  // validaciones
  const vsel = q.get('v');
  main.append(seccion('Validaciones críticas', null, ...D.validaciones.map(v => h('div', { class: 'card', style: `margin-bottom:12px;${v.id === vsel ? 'outline:3px solid var(--oro)' : ''}`, id: 'v-' + v.id }, h('div', { class: 'eyebrow' }, v.id, ' · ', v.cuando), h('h3', {}, v.n),
    h('dl', { class: 'kv' }, ...[['Qué se verifica', v.que], ['Por qué importa', v.porque], ['Cómo', v.como], ['Quién', v.quien], ['Cuándo', v.cuando], ['Qué decisión condiciona', v.condiciona], ['Si sale mal', v.desfavorable]].flatMap(([a, b]) => [h('dt', {}, a), h('dd', {}, b)]))))));
  if (vsel) setTimeout(() => { const e = document.getElementById('v-' + vsel); if (e) e.scrollIntoView({ block: 'center' }); }, 50);
  // restricciones
  main.append(seccion('Restricciones', 'Estado de cada restricción en la versión vigente.', tabla(['Restricción', 'Antes', 'Cómo se trata', 'Efecto', 'Referencia', 'Estado'], [...D.textos.restr,
    ['Distancia de los galpones a centros poblados', 'No estaba identificada', 'Consulta formal a Agrocalidad antes de la obra', 'Decide el sitio avícola', 'Resolución 0286, 13.1.1', 'Condicionada'],
    ['Desmonte del sitio avícola', 'Identificada en la versión 8', 'Trámite de autorización', 'Hasta 0,7 ha de bosque y 0,3 ha de camino', 'Ministerio de Ambiente', 'Condicionada'],
    ['Presupuesto de galpones de caña', 'USD 45 por m² supuesto, sin cotización', 'Presupuesto desagregado y cotizaciones', 'Las tres propuestas usan galpón de guadua condicionado', 'Presupuesto desagregado del galpón', 'Condicionada'],
    ['Densidad avícola por mes', 'No estaba modelada', 'Regla con bandas de Ross y clima ERA5', 'Superficie de 3.240 m²', 'Manual Ross 2025', 'A validar con registradores']])));
  // escenarios adversos (versión 30: 27 escenarios del laboratorio con plan fijo)
  const RB = D.definitivo.robustez, i = state.impl, F = RB.filas, tope = D.impl[i].tope, el = h('div', { class: 'chart alto' });
  const fila = (x, e) => { const r = F[x][e.id]; return r ? `${usd(r.ext)} / ${usd(r.e20)}${r.dentro && r.e20 > 0 ? ' ✓' : ''}` : 'no medido'; };
  const tipos = [['simple', 'Escenarios simples'], ['combinado', 'Combinaciones'], ['laboral', 'Escenarios laborales']];
  main.append(seccion(`Escenarios adversos de la propuesta ${i}`, `Plan fijo de la propuesta, un escenario por fila. Dentro del presupuesto significa que el efectivo externo con un mes de reserva no pasa ${usd(tope)} y que el plan cumple todas las restricciones físicas.`, el,
    tabla(['Escenario', 'Tipo', 'Efectivo externo', 'Dentro del presupuesto', 'VAN económico', 'Transferencia anual', 'Cobertura', 'Puestos', 'Restricción incumplida'],
      RB.escenarios.filter(e => F[i][e.id]).map(e => { const r = F[i][e.id]; return [e.n, e.tipo, usd(r.ext), r.dentro ? 'sí' : 'no', usd(r.e20), usd(r.treg), pct(r.cobT), fmt(r.emp, 1), r.fallas.length ? r.fallas.map(f => f.startsWith('agua_seca') ? 'agua de seca en ' + f.slice(-4) : f).join(', ') : 'ninguna']; }),
      { num: [2, 4, 5, 6, 7], cls: 'densa' }),
    nota(RB.nota)));
  const esc_ = RB.escenarios.filter(e => F[i][e.id]);
  grafico(el, { aria: 'VAN económico por escenario', legend: { show: false }, grid: { left: 330 }, xAxis: ejeUSD(), yAxis: { type: 'category', data: esc_.map(e => e.n).reverse() },
    series: [{ type: 'bar', data: esc_.map(e => F[i][e.id]).reverse().map(r => ({ value: r.e20, itemStyle: { color: r.dentro && r.e20 > 0 ? '#3f7a5a' : '#9b3b2f' } })) }] });
  main.append(seccion('Las tres propuestas y sus alternativas', 'Cada celda da efectivo externo y VAN económico con el plan fijo. La marca ✓ indica que el escenario queda dentro del presupuesto propio, sin restricciones incumplidas y con VAN económico positivo.',
    ...tipos.map(([t, n]) => h('div', {}, h('h3', {}, n), tabla(['Escenario', 'A', 'B', 'C', 'C29 cobertura', 'C29 temprana', 'B29 cobertura alta'],
      RB.escenarios.filter(e => e.tipo === t).map(e => [e.n, ...['A', 'B', 'C', 'C29cob', 'C29tem', 'B29alta'].map(x => F[x] ? fila(x, e) : 'no medido')]), { cls: 'densa' }))),
    tabla(['Resistidos dentro del presupuesto propio', 'A', 'B', 'C', 'C29 cobertura', 'C29 temprana', 'B29 cobertura alta'], [
      ['Simples, de 11', ...['A', 'B', 'C', 'C29cob', 'C29tem', 'B29alta'].map(x => RB.resumen[x].simples)], ['Combinaciones, de 8', ...['A', 'B', 'C', 'C29cob', 'C29tem', 'B29alta'].map(x => RB.resumen[x].combinados)]]),
    nota(`A30 con respaldo financiero: con USD 200.000 autorizados resiste ${RB.resumen.A.simples_200} de 11 simples y ${RB.resumen.A.combinados_200} de 8 combinaciones; con USD 300.000, ${RB.resumen.A.simples_300} y ${RB.resumen.A.combinados_300}. El peor escenario simple de todas las propuestas definitivas es la falta de comprador de caña.`, 'alerta')));
  const el2 = h('div', { class: 'chart' });
  const fx = ['p85', 'p90', 'p95', 'p100', 'p105'];
  main.append(seccion('Precio de las carnes en las tres propuestas', 'Efectivo externo con precios de carnes, queso, tilapia y huevo entre −15 % y +5 %, con cada plan fijo. Las líneas punteadas marcan cada presupuesto.', el2,
    tabla(['Precios', ...IMPLS.map(x => `${x}: efectivo externo / VAN económico / cobertura`)], [['−15 %', 'p85'], ['−10 %', 'p90'], ['−5 %', 'p95'], ['Base', 'p100'], ['+5 %', 'p105']].map(([n, k]) => [n, ...IMPLS.map(x => `${usd(D.grid[x][k].ext)} / ${usd(D.grid[x][k].e20)} / ${pct(D.grid[x][k].cobT)}`)]), { cls: 'densa' }),
    nota(`Con precios 5 % más bajos A sigue dentro de su presupuesto con VAN económico positivo. B y C pasan su presupuesto. Con precios 5 % más altos B y C superan el 60 % de cobertura. Cada punto de precio mueve unos ${usd(Math.abs(D.sens[state.impl].control_p95.modelo) / 5)} por año de aporte en la propuesta ${state.impl}.`, 'alerta')));
  grafico(el2, { aria: 'Efectivo externo según precio', xAxis: { type: 'category', data: ['−15 %', '−10 %', '−5 %', 'base', '+5 %'] }, yAxis: ejeUSD(), series: IMPLS.flatMap(i => [{ name: `${i} · ${D.impl[i].corto}`, type: 'line', color: IMPLCOL[i], data: fx.map(k => D.grid[i][k].ext) }, { name: `Presupuesto ${i}`, type: 'line', showSymbol: false, color: IMPLCOL[i], lineStyle: { type: 'dashed', width: 1 }, data: fx.map(() => D.impl[i].tope) }]) });
  main.append(seccion('Riesgos por tipo', null, tabla(['Tipo', 'Riesgo', 'Medida'], [
    ['Comercial', 'Menos participación alcanzable en comercios e instituciones, precio menor al relevado o locales que no llegan al equilibrio', 'Pruebas con lotes propios en establecimientos reales antes del segundo bloque de galpones y del primer local'], ['Cobranza', 'Atrasos o incobrables en comercios e instituciones', 'Plazos de 7, 15 y 30 días, límite de crédito por cliente y corte de entrega con deuda vencida'],
    ['Productivo', 'Peso, conversión o mortalidad peores que los del modelo', 'Registro por lote y revisión del veterinario'], ['Sanitario', 'Varias edades en el mismo sitio', 'Secciones cerradas, 20 m entre galpones, vacío de 15 días y plan de vacunación'],
    ['Regulatorio', 'Agrocalidad no admite el sitio o la granja porcina', 'Consulta formal en el primer trimestre de 2027; el diseño se traslada sin cambiar módulos'],
    ['Hídrico', 'Infiltración alta o pozos con poco caudal', 'Pruebas de junio y septiembre de 2027; revestimiento o más reservorio'],
    ['Constructivo', 'Presupuesto de caña sin cotizar, caña insuficiente antes de 2031', 'Cotizaciones, cálculo estructural e inventario del guadual'],
    ['Comercial de la caña', 'Sin comprador profesional de caña ninguna propuesta es rentable', 'Carta de intención antes de enero de 2028 y contrato antes de la planta de preservado; sin carta se detiene la expansión de la guadua'],
    ['Financiero', 'Déficit mensual mayor que el previsto', 'Un mes de reserva, aportes solo contra déficit comprobado y obras escalonadas detrás de las ventas'],
    ['Laboral', 'Contratación formal más cara o falta de personal', `Con jornal de USD 32 el VAN económico de la propuesta ${state.impl} queda en ${usd(D.definitivo.jornal[state.impl].w32)}. B y C piden más de 400 jornales contratados por mes`]])));
}
