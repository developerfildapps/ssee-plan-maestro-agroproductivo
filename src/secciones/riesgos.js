import { h, fmt, usd, usdS, pct, state, seccion, nota, tabla, enlace } from '../util.js';
import { grafico, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS } from './comun.js';

// Restricciones vigentes: fundamento, actividad, condición, consecuencia, acción y estado
const RESTR = [
  ['Presupuesto máximo de cada propuesta', 'Los aportes de la Orden no pueden superar USD 100.000, 200.000 o 300.000', 'Todas', 'Aportes solo contra déficit comprobado y un mes de reserva', 'Se posterga la ampliación siguiente', 'Seguimiento mensual de la caja', 'Vigente'],
  ['Producción propia', 'Solo se vende lo que produce la finca', 'Todas', 'Se compran insumos, pollitos BB, alevines y reproductores, no producto terminado', 'No corresponde: es una regla del proyecto', 'Registro de origen de cada venta', 'Vigente'],
  ['Bosque y riberas protegidos', 'Conservación del bosque del bloque sur y de las riberas', 'Todas', 'Ninguna actividad dentro del bosque, salvo el desmonte autorizado del sitio avícola', 'No corresponde: es una regla del proyecto', 'Plano de usos y control en campo', 'Vigente'],
  ['Siete trabajadores de la Orden', 'Dotación permanente de la Orden para la explotación', 'Todas', 'El trabajo que excede su capacidad de cada mes se contrata a USD 20 por jornal', 'Sin personal contratado suficiente se atrasan ampliaciones', 'Registro de personas disponibles por oficio', 'Vigente'],
  ['Comprador de caña curada', 'Sin esa venta ninguna propuesta es rentable y todas pasan su presupuesto', 'Guadua y planta de preservado', 'Carta de intención antes de enero de 2028 y contrato antes de la planta', 'Se detiene la expansión de la guadua y la planta no se construye', 'Gestión con el comprador potencial de hasta 17.000 cañas', 'Pendiente'],
  ['Prendimiento de la guadua', 'La cosecha y la planta dependen de las matas vivas', 'Guadua', 'Matas vivas por hectárea a los 6 y 12 meses', 'Replante; sin carta de intención la expansión se detiene', 'Parcelas de control', 'Pendiente'],
  ['Distancia de las granjas a centros poblados', 'Resolución 0286 de Agrocalidad', 'Pollos y cerdos', 'Respuesta escrita de Agrocalidad sobre el sitio sur-sudeste', 'Otro sitio con los mismos módulos; las carnes se corren', 'Consulta formal entre enero y junio de 2027', 'Condicionada'],
  ['Tope de 10 madres en traspatio', 'Resolución 0287 de Agrocalidad', 'Cerdos', 'Segundo sitio con evaluación de barreras para la granja comercial', 'El plantel queda en 10 madres', 'Ubicación con GPS del segundo sitio', 'Condicionada'],
  ['Desmonte del sitio avícola', 'Hasta 0,7 ha de bosque y 0,3 ha de camino', 'Pollos', 'Autorización del Ministerio de Ambiente', 'Otro sitio para la unidad avícola', 'Trámite en 2027', 'Condicionada'],
  ['Infiltración del bajo', 'Estanques sin revestir con 2,5 mm por día o menos', 'Tilapia (2 ha)', 'Prueba de infiltración en junio de 2027', 'Revestimiento o menos superficie de estanques', 'Prueba de campo', 'Pendiente'],
  ['Licencia de agua', 'Uso del agua de los pozos nuevos', 'Cacao con riego, frutales y huerta', 'Licencia de uso del agua. El agua está comprobada', 'Más reservorio o menos superficie regada', 'Trámite en 2027', 'Pendiente'],
  ['Galpón de caña guadua', 'Cálculo estructural NEC-SE-GUADÚA, cotización y prueba de preservado', 'Pollos', 'Las tres condiciones antes de cada sección', 'La sección se hace convencional solo si la caja la paga con un mes de reserva', 'Cotizaciones y cálculo estructural', 'Condicionada'],
  ['Demanda comercial', 'Ninguna venta tiene comprador confirmado', 'Todas', 'Pruebas con lotes propios en comercios e instituciones', 'Menos ventas o más venta a mayoristas', 'Registro comercial semanal desde 2027', 'Pendiente']];

// riesgos cuantificados con el plan fijo de la propuesta
const RQ = [
  ['Sin comprador de caña curada', 'nobuyer', 'Requiere una decisión previa', 'Carta de intención antes de enero de 2028; sin carta se detiene la expansión de la guadua.'],
  ['Caña curada a USD 5', 'p5', 'Reduce la rentabilidad', 'Precio por escrito antes de la planta de preservado.'],
  ['20 % menos de caña por hectárea', 'y80', 'Reduce la rentabilidad', 'Parcelas de control de prendimiento y rendimiento.'],
  ['Guadua que crece más lento', 'k3', 'Exige modificar el calendario', 'La planta se construye cuando hay cañas maduras suficientes.'],
  ['Plantación de guadua escalonada', 'esc', 'Exige modificar el calendario', 'Banco de propagación propio desde 2027.'],
  ['Sin guadua en el bajo', 'sinbajo', 'Impide implementar una parte de una actividad', 'Inventario del bajo y prueba de infiltración.'],
  ['Pozos nuevos con 20 % menos caudal', 'agua80', 'Impide implementar una parte de una actividad', 'Más reservorio o menos superficie regada; el cacao con riego se reduce primero.'],
  ['Inversión 20 % más cara', 'inv120', 'Consume holgura presupuestaria', 'Cotización antes de cada obra; las ampliaciones esperan caja.'],
  ['Precios de venta 5 % más bajos', 'p95', 'Reduce la rentabilidad', 'Pruebas comerciales con lotes propios antes de ampliar.'],
  ['Costos 10 % más altos', 'c110', 'Reduce la rentabilidad', 'Compras por volumen y costo por lote registrado.'],
  ['Hasta 300 jornales contratados por mes', 'h300', 'Exige modificar el calendario', 'Registro de personas disponibles por oficio en 2027.'],
  ['Jornal contratado de USD 32', 'w32', 'Reduce la rentabilidad', 'Revisión del costo del jornal en el presupuesto anual; las secciones avícolas y la escala de cerdos se ajustan si el costo sube.']];
const RN = [
  ['Agrocalidad no admite el sitio de las granjas', 'Requiere una decisión previa', 'Consulta formal en el primer semestre de 2027; el diseño se traslada sin cambiar módulos.'],
  ['Atrasos o incobrables en comercios e instituciones', 'Consume holgura presupuestaria', 'Plazos de 7, 15 y 30 días, límite de crédito por cliente y corte de entrega con deuda vencida.'],
  ['Peso, conversión o mortalidad peores que los del modelo', 'Reduce la rentabilidad', 'Registro por lote y revisión del veterinario antes de ampliar.'],
  ['Brote sanitario con varias edades en el mismo sitio', 'Reduce la rentabilidad', 'Secciones cerradas, 20 m entre galpones, vacío de 15 días y plan de vacunación.']];
const ALTR = [['C29tem', 'C con transferencias tempranas'], ['C29cob', 'C con contratación limitada']];

export function render(main, { D, q }) {
  main.append(h('div', { class: 'eyebrow' }, 'La ejecución'), h('h1', {}, 'Riesgos y validaciones'));
  main.append(h('p', { class: 'lede' }, 'Esta sección reúne las restricciones que el proyecto debe cumplir, los riesgos que deben gestionarse con su efecto medido y las validaciones que deciden cada ampliación. Ninguna venta ni ningún rendimiento están garantizados antes de esas validaciones.'));
  const RB = D.definitivo.robustez, i = state.impl, F = RB.filas, base = F[i].base, tope = D.impl[i].tope;

  // restricciones vigentes
  main.append(seccion('Restricciones vigentes', 'Qué se debe cumplir, por qué, a qué actividad afecta y qué pasa si no se cumple. Las mismas en las tres propuestas.',
    tabla(['Restricción', 'Fundamento', 'Actividad afectada', 'Condición de cumplimiento', 'Consecuencia si no se cumple', 'Acción prevista', 'Estado'], RESTR, { cls: 'compacta' })));

  // matriz de gestión de riesgos
  const d = (r, k) => r ? r[k] - base[k] : null;
  const filas = RQ.filter(([, id]) => F[i][id]).map(([n, id, t, m]) => { const r = F[i][id];
    return [n, t, usdS(d(r, 'ext')), r.dentro ? 'sí' : `no: ${usd(r.ext)}`, usdS(d(r, 'e20')), usd(r.e20), m]; });
  main.append(seccion(`Matriz de gestión de riesgos de la propuesta ${i}`, `Efecto medido con el plan fijo frente al caso central (efectivo externo ${usd(base.ext)}, VAN económico ${usd(base.e20)}). Presupuesto de la propuesta: ${usd(tope)}.`,
    tabla(['Riesgo', 'Tipo de efecto', 'Cambio del efectivo externo', 'Dentro del presupuesto', 'Cambio del VAN económico', 'VAN económico resultante', 'Gestión'], filas, { num: [2, 4, 5], cls: 'compacta' }),
    tabla(['Riesgo sin cuantificar', 'Tipo de efecto', 'Gestión'], RN),
    nota('Tipos de efecto: consume holgura presupuestaria (sube el efectivo externo), reduce la rentabilidad (baja el VAN económico), impide implementar una actividad o parte de ella, exige modificar el calendario o requiere una decisión previa de la Orden.')));

  // validaciones
  const vsel = q.get('v');
  main.append(seccion('Validaciones', 'Cada validación indica qué se verifica, cómo, quién, cuándo y qué decisión condiciona.', ...D.validaciones.map(v => h('div', { class: 'card', style: `margin-bottom:12px;${v.id === vsel ? 'outline:3px solid var(--oro)' : ''}`, id: 'v-' + v.id }, h('div', { class: 'eyebrow' }, v.cuando), h('h3', {}, v.n),
    h('dl', { class: 'kv' }, ...[['Qué se verifica', v.que], ['Por qué importa', v.porque], ['Cómo', v.como], ['Quién', v.quien], ['Cuándo', v.cuando], ['Qué decisión condiciona', v.condiciona], ['Si sale mal', v.desfavorable]].flatMap(([a, b]) => [h('dt', {}, a), h('dd', {}, b)]))))));
  if (vsel) setTimeout(() => { const e = document.getElementById('v-' + vsel); if (e) e.scrollIntoView({ block: 'center' }); }, 50);

  // escenarios adversos de la propuesta
  const el = h('div', { class: 'chart alto' });
  const esc_ = RB.escenarios.filter(e => F[i][e.id]);
  main.append(seccion(`Todos los escenarios medidos de la propuesta ${i}`, `Plan fijo, un escenario por fila. Dentro del presupuesto significa que el efectivo externo con un mes de reserva no pasa ${usd(tope)} y que el plan cumple todas las restricciones físicas.`, el,
    tabla(['Escenario', 'Tipo', 'Efectivo externo', 'Dentro del presupuesto', 'VAN económico', 'Transferencia anual', 'Cobertura', 'Puestos', 'Restricción incumplida'],
      esc_.map(e => { const r = F[i][e.id]; return [e.n, e.tipo, usd(r.ext), r.dentro ? 'sí' : 'no', usd(r.e20), usd(r.treg), pct(r.cobT), fmt(r.emp, 1), r.fallas.length ? r.fallas.map(f => f.startsWith('agua_seca') ? 'agua de seca en ' + f.slice(-4) : f).join(', ') : 'ninguna']; }),
      { num: [2, 4, 5, 6, 7], cls: 'densa' }),
    nota(RB.nota)));
  grafico(el, { aria: 'VAN económico por escenario', legend: { show: false }, grid: { left: 330 }, xAxis: ejeUSD(), yAxis: { type: 'category', data: esc_.map(e => e.n).reverse() },
    series: [{ type: 'bar', data: esc_.map(e => F[i][e.id]).reverse().map(r => ({ value: r.e20, itemStyle: { color: r.dentro && r.e20 > 0 ? '#3f7a5a' : '#9b3b2f' } })) }] });

  // las tres propuestas y las alternativas
  const cols = [...IMPLS.map(x => [x, x]), ...ALTR.filter(([id]) => F[id])];
  const celda = (x, e) => { const r = F[x][e.id]; return r ? `${usd(r.ext)} / ${usd(r.e20)}${r.dentro && r.e20 > 0 ? ' ✓' : ''}` : 'no medido'; };
  main.append(seccion('Escenarios en las tres propuestas y en las alternativas', 'Cada celda da efectivo externo y VAN económico con el plan fijo. La marca ✓ indica que el escenario queda dentro del presupuesto propio, sin restricciones incumplidas y con VAN económico positivo.',
    ...[['simple', 'Escenarios simples'], ['combinado', 'Combinaciones'], ['laboral', 'Escenarios laborales']].map(([t, n]) => h('div', {}, h('h3', {}, n), tabla(['Escenario', ...cols.map(c => c[1])],
      RB.escenarios.filter(e => e.tipo === t).map(e => [e.n, ...cols.map(([x]) => celda(x, e))]), { cls: 'densa' }))),
    tabla(['Escenarios resistidos dentro del presupuesto propio', ...cols.map(c => c[1])], [
      ['Simples, de 11', ...cols.map(([x]) => RB.resumen[x].simples)], ['Combinaciones, de 8', ...cols.map(([x]) => RB.resumen[x].combinados)]]),
    nota(`A con respaldo financiero: con USD 200.000 autorizados resiste ${RB.resumen.A.simples_200} de 11 escenarios simples y ${RB.resumen.A.combinados_200} de 8 combinaciones; con USD 300.000, ${RB.resumen.A.simples_300} y ${RB.resumen.A.combinados_300}. El respaldo no se aporta por defecto.`, 'alerta')));

  // precios de venta
  const el2 = h('div', { class: 'chart' }), fx = ['p85', 'p90', 'p95', 'p100', 'p105'], G = D.grid;
  const concl = IMPLS.map(x => { const r = G[x].p95; return `${x} ${r.dentro ? 'queda dentro de su presupuesto' : 'pasa su presupuesto'} con ${usd(r.ext)} y su VAN económico ${r.e20 >= 0 ? 'sigue positivo' : 'queda negativo'} (${usd(r.e20)})`; }).join('; ');
  const sube = IMPLS.filter(x => G[x].p105.cobT >= 0.6);
  main.append(seccion('Precio de venta de las carnes, la tilapia y el huevo', 'Efectivo externo, VAN económico y cobertura con precios entre −15 % y +5 %, con cada plan fijo. Las líneas punteadas marcan cada presupuesto.', el2,
    tabla(['Precios', ...IMPLS.map(x => `${x}: efectivo externo / VAN económico / cobertura`)], [['−15 %', 'p85'], ['−10 %', 'p90'], ['−5 %', 'p95'], ['Base', 'p100'], ['+5 %', 'p105']].map(([n, k]) => [n, ...IMPLS.map(x => `${usd(G[x][k].ext)} / ${usd(G[x][k].e20)} / ${pct(G[x][k].cobT)}`)]), { cls: 'densa' }),
    nota(`Con precios 5 % más bajos: ${concl}. Cumplir el presupuesto no asegura rentabilidad. ${sube.length ? `Con precios 5 % más altos ${sube.join(' y ')} ${sube.length > 1 ? 'superan' : 'supera'} el 60 % de cobertura.` : ''} Cada punto de precio mueve unos ${usd(Math.abs(D.sens[i].control_p95.modelo) / 5)} por año de aporte en la propuesta ${i}.`, 'alerta')));
  grafico(el2, { aria: 'Efectivo externo según precio', xAxis: { type: 'category', data: ['−15 %', '−10 %', '−5 %', 'base', '+5 %'] }, yAxis: ejeUSD(), series: IMPLS.flatMap(x => [{ name: `${x} · ${D.impl[x].corto}`, type: 'line', color: IMPLCOL[x], data: fx.map(k => G[x][k].ext) }, { name: `Presupuesto ${x}`, type: 'line', showSymbol: false, color: IMPLCOL[x], lineStyle: { type: 'dashed', width: 1 }, data: fx.map(() => D.impl[x].tope) }]) });
  main.append(nota(`Las decisiones condicionadas de cada propuesta, con su alternativa si la condición no se cumple, están en <a href="${enlace('propuestas')}">Plan de cada propuesta</a>.`));
}
