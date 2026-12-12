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
    ['Presupuesto de galpones de caña', 'USD 45 por m² supuesto, sin cotización', 'Presupuesto desagregado y cotizaciones', 'Propuesta B', 'Presupuesto desagregado del galpón', 'Condicionada'],
    ['Densidad avícola por mes', 'No estaba modelada', 'Regla con bandas de Ross y clima ERA5', 'Superficie de 3.240 m²', 'Manual Ross 2025', 'A validar con registradores']])));
  // estrés
  const est = D.estres, el = h('div', { class: 'chart alto' });
  main.append(seccion('Estrés sobre la recomendada', `Corridas del modelo con el plan de la propuesta ${D.meta.recomendada} fijo y un cambio por vez.` + ' La línea marca el 60 % del gasto de régimen. El año del 60 % usa el gasto de cada año.', el,
    tabla(['Cambio', 'Aporte', 'Cobertura', 'Efectivo externo', 'Año del 60 %'], [['Sin cambios', usd(D.impl[D.meta.recomendada].resumen.aporte), pct(D.impl[D.meta.recomendada].resumen.cobertura), usd(D.impl[D.meta.recomendada].resumen.ext), D.impl[D.meta.recomendada].resumen.anio60 || 'no llega'], ...est.map(e => [e.cambio, usd(e.aporte), pct(e.aporte / D.meta.gasto), usd(e.ext), e.anio60 || 'no llega'])], { num: [1, 2, 3] }),
    nota(`La capacidad de cada canal es una hipótesis de participación alcanzable. Con la mitad el aporte cae a ${usd(est.find(e => e.id === 'part50').aporte)} y con 50 % más sube a ${usd(est.find(e => e.id === 'part150').aporte)}. Con el consumo por persona 25 % más bajo y sin mayoristas queda en ${usd(est.find(e => e.id === 'dem75sm').aporte)}.`, 'alerta')));
  grafico(el, { aria: 'Aporte bajo estrés', legend: { show: false }, grid: { left: 320 }, xAxis: ejeUSD(), yAxis: { type: 'category', data: ['Sin cambios', ...est.map(e => e.cambio)].reverse() },
    series: [{ type: 'bar', data: [D.impl[D.meta.recomendada].resumen.aporte, ...est.map(e => e.aporte)].reverse().map(v => ({ value: v, itemStyle: { color: v >= .6 * D.meta.gasto ? '#3f7a5a' : '#9b3b2f' } })), markLine: { symbol: 'none', data: [{ xAxis: .6 * D.meta.gasto }], lineStyle: { color: '#9b3b2f', type: 'dashed' } } }] });
  const el2 = h('div', { class: 'chart' });
  const fx = ['p85', 'p90', 'p95', 'p100', 'p105'];
  main.append(seccion('Precio de las carnes en las tres propuestas', 'Efectivo externo con precios de carnes, queso, tilapia y huevo entre −15 % y +5 %, con cada plan fijo.', el2,
    nota(`Cada punto de precio mueve unos ${usd(Math.abs(D.sens[D.meta.recomendada].control_p95.modelo) / 5)} por año de aporte. ${D.impl[D.meta.recomendada].resumen.aporte >= .6 * D.meta.gasto ? `El 60 % se pierde con precios alrededor de ${fmt((D.impl[D.meta.recomendada].resumen.aporte - .6 * D.meta.gasto) / (Math.abs(D.sens[D.meta.recomendada].control_p95.modelo) / 5), 1)} % más bajos en la recomendada.` : `La recomendada no llega al 60 % con los precios base: necesitaría precios alrededor de ${fmt((.6 * D.meta.gasto - D.impl[D.meta.recomendada].resumen.aporte) / (Math.abs(D.sens[D.meta.recomendada].control_p95.modelo) / 5), 1)} % más altos.`} Una caída de precios sube el efectivo externo en todas: más en las que invierten antes.`, 'alerta')));
  grafico(el2, { aria: 'Efectivo externo según precio', xAxis: { type: 'category', data: ['−15 %', '−10 %', '−5 %', 'base', '+5 %'] }, yAxis: ejeUSD(), series: IMPLS.map(i => ({ name: `${i} · ${D.impl[i].corto}`, type: 'line', color: IMPLCOL[i], data: fx.map(k => D.grid[i][k].ext) })) });
  main.append(seccion('Riesgos por tipo', null, tabla(['Tipo', 'Riesgo', 'Medida'], [
    ['Comercial', 'Menos participación alcanzable en comercios e instituciones, precio menor al relevado o locales que no llegan al equilibrio', 'Pruebas con lotes propios en establecimientos reales antes del segundo bloque de galpones y del primer local'], ['Cobranza', 'Atrasos o incobrables en comercios e instituciones', 'Plazos de 7, 15 y 30 días, límite de crédito por cliente y corte de entrega con deuda vencida'],
    ['Productivo', 'Peso, conversión o mortalidad peores que los del modelo', 'Registro por lote y revisión del veterinario'], ['Sanitario', 'Varias edades en el mismo sitio', 'Secciones cerradas, 20 m entre galpones, vacío de 15 días y plan de vacunación'],
    ['Regulatorio', 'Agrocalidad no admite el sitio o la granja porcina', 'Consulta formal en el primer trimestre de 2027; el diseño se traslada sin cambiar módulos'],
    ['Hídrico', 'Infiltración alta o pozos con poco caudal', 'Pruebas de junio y septiembre de 2027; revestimiento o más reservorio'],
    ['Constructivo', 'Presupuesto de caña sin cotizar, caña insuficiente antes de 2031', 'Cotizaciones, cálculo estructural e inventario del guadual'],
    ['Financiero', 'Déficit mensual mayor que el previsto', 'Efectivo de reserva y obras escalonadas detrás de las ventas'], ['Laboral', 'Menos jornales disponibles de la Orden', `Con todo el trabajo pagado la recomendada da ${usd(est.find(e => e.id === 'pago').aporte)}`]])));
}
