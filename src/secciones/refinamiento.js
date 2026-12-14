import { h, fmt, usd, usdS, pct, state, seccion, nota, tabla } from '../util.js';
import { grafico, IMPLCOL, ejeUSD, SERIE } from '../charts.js';
import { IMPLS, tag } from './comun.js';

// Versión 19: refinamiento económico. Todas las cifras salen de D.refin (refin19.py).
const sg = v => v === null || v === undefined ? 'no aplica' : usdS(v);
const anio = v => v === null || v === undefined ? 'no llega' : String(v);
const vfmt = (t, v) => v === null || v === undefined ? (t === 'anio' ? 'no llega' : 'no aplica') : t === 'usd' ? usd(v) : t === 'pct' ? pct(v) : t === 'anio' ? String(v) : t === 'n1' ? fmt(v, 1) : fmt(v);
const dfmt = (t, v) => v === null || v === undefined ? '' : t === 'usd' ? usdS(v) : t === 'pct' ? (v >= 0 ? '+' : '−') + fmt(Math.abs(v) * 100, 1) + ' pp' : (v >= 0 ? '+' : '−') + fmt(Math.abs(v), t === 'n1' ? 1 : 0);

export function render(main, { D }) {
  const F = D.refin, i = state.impl, rec = F.recomendada, anios = D.meta.anios;
  main.append(h('div', { class: 'eyebrow' }, 'Versión 19 · 12/12/2026'), h('h1', {}, 'Refinamiento económico y política adaptativa'));
  main.append(nota('Historial. Esta sección conserva sin cambios el refinamiento publicado el 12/12/2026, con topes de USD 200.000, 300.000 y 400.000. Las letras A, B y C de esta página se refieren a las propuestas de esa versión. Las cifras vigentes están en Proyecto definitivo.', 'alerta'));
  main.append(h('p', { class: 'lede' }, 'Las tres propuestas parten de la versión 18. Se auditó el VAN monetario y el económico, se armó la frontera entre cobertura y valor económico, se revisó el trabajo de la Orden, el maíz, el rodeo, la construcción del galpón y la venta de caña, y se probó cada propuesta con escenarios adversos con y sin política adaptativa.'));

  // selección
  const S = F.seleccion;
  main.append(seccion(`Selección: propuesta ${rec}`, 'Comparación de las tres propuestas finales. Ninguna ponderación: cada criterio se muestra con su cifra.', h('ul', {}, ...S.puntos.map(t => h('li', {}, t)))));
  main.append(tabla(['Criterio', ...IMPLS.map(x => `${x}`)], [
    ['Efectivo externo máximo', ...S.criterios.map(c => usd(c.ext))],
    ['Reserva bajo el tope', ...S.criterios.map(c => usd(c.reserva))],
    ['VAN monetario de la explotación', ...S.criterios.map(c => usd(c.van_expl))],
    ['VAN económico, jornal de la Orden a USD 25', ...S.criterios.map(c => usd(c.van_econ_25))],
    ['VAN económico, jornal de la Orden a USD 20', ...S.criterios.map(c => usd(c.van_econ_20))],
    ['VAN económico a USD 25 con valor residual', ...S.criterios.map(c => usd(c.van_econ_25_res))],
    ['Jornal de la Orden que deja el VAN económico en cero', ...S.criterios.map(c => usd(c.jeq, 1))],
    ['Aporte de régimen y cobertura', ...S.criterios.map(c => `${usd(c.aporte)} (${pct(c.cobertura)})`)],
    ['Año desde el que se sostiene el 60 % con fondo de reposición', ...S.criterios.map(c => anio(c.sost60_f))],
    ['Precios 10 % más bajos con el plan fijo', ...S.criterios.map(c => c.p90_fijo_ext === null || c.p90_fijo_ext === undefined ? 'no aplica' : `${usd(c.p90_fijo_ext)}${c.p90_fijo_cumple ? '' : ' (supera el tope)'}`)],
    ['Precios 10 % más bajos con política adaptativa', ...S.criterios.map(c => c.p90_adapt_ext === null ? 'no aplica' : `${usd(c.p90_adapt_ext)}, cobertura ${pct(c.p90_adapt_cob)}`)],
    ['Precios −10 %, insumos +15 % y obra +20 %, adaptativa', ...S.criterios.map(c => c.comb_adapt_cob === null || c.comb_adapt_cob === undefined ? 'no aplica' : `${c.comb_adapt_cumple ? 'dentro del tope' : 'supera el tope'}, cobertura ${pct(c.comb_adapt_cob)}`)],
    ['Empleo pagado (puestos)', ...S.criterios.map(c => fmt(c.emp, 1))],
    ['Jornales de la Orden por año', ...S.criterios.map(c => fmt(c.jor_orden))],
    ['Maíz propio sobre el usado', ...S.criterios.map(c => pct(c.maiz_propio))],
    ['Venta en locales propios sobre la venta profesional', ...S.criterios.map(c => pct(c.canal_local))],
    ['Venta de caña sobre el aporte', ...S.criterios.map(c => c.cana_parte === null ? 'no aplica' : pct(c.cana_parte))],
    ['Año de maduración', ...S.criterios.map(c => anio(c.madura))],
  ], { cls: 'densa' }));

  // comparación con v18
  main.append(seccion(`Versión 18 frente a versión 19, propuesta ${i}`, 'Mismo tope. La causa separa la corrección de las reglas (vaquillonas y pisos aprobados), el galpón de guadua condicionado y el calendario de la búsqueda local.',
    tabla(['Indicador', 'Versión 18', 'Versión 19', 'Diferencia', 'Causa'], F.comparacion[i].map(f => [f.n, vfmt(f.t, f.v18), vfmt(f.t, f.v19), dfmt(f.t, f.dif), f.causa]), { cls: 'densa' })));

  // auditoría del VAN
  const A = F.auditoria_van;
  main.append(seccion('Auditoría del VAN monetario y del VAN económico', 'Horizonte de 25 años (2027 a 2051) al 10 %. El VAN monetario usa la caja de la explotación. El económico suma el ahorro alimentario y resta los jornales de la Orden.',
    h('ul', {}, ...F.chequeos.map(t => h('li', {}, t))),
    tabla(['Medida', ...IMPLS.flatMap(x => [`${x} v18`, `${x} v19`])], [
      ['VAN monetario de la explotación', ...IMPLS.flatMap(x => [usd(A[x].v18.van_explotacion), usd(A[x].v19.van_explotacion)])],
      ['Valor actual del ahorro alimentario', ...IMPLS.flatMap(x => [usd(A[x].v18.va_evitado), usd(A[x].v19.va_evitado)])],
      ['Jornales de la Orden descontados', ...IMPLS.flatMap(x => [fmt(A[x].v18.va_jor_orden), fmt(A[x].v19.va_jor_orden)])],
      ['VAN económico a USD 25', ...IMPLS.flatMap(x => [usd(A[x].v18.van_econ_25), usd(A[x].v19.van_econ_25)])],
      ['VAN económico a USD 20', ...IMPLS.flatMap(x => [usd(A[x].v18.van_econ_20), usd(A[x].v19.van_econ_20)])],
      ['Valor residual a USD 25 (perpetuidad del régimen)', ...IMPLS.flatMap(x => [usd(A[x].v18.residual_25), usd(A[x].v19.residual_25)])],
      ['VAN económico a USD 25 con valor residual', ...IMPLS.flatMap(x => [usd(A[x].v18.van_econ_25_res), usd(A[x].v19.van_econ_25_res)])],
      ['VAN económico a USD 20 con valor residual', ...IMPLS.flatMap(x => [usd(A[x].v18.van_econ_20_res), usd(A[x].v19.van_econ_20_res)])],
      ['Jornal de equilibrio', ...IMPLS.flatMap(x => [usd(A[x].v18.jornal_equilibrio, 1), usd(A[x].v19.jornal_equilibrio, 1)])],
      ['Valor económico de 2027 a 2034 (inversión)', ...IMPLS.flatMap(x => [usd(A[x].v18.va_econ_inversion), usd(A[x].v19.va_econ_inversion)])],
      ['Valor económico de 2035 a 2051', ...IMPLS.flatMap(x => [usd(A[x].v18.va_econ_regimen), usd(A[x].v19.va_econ_regimen)])],
      ['Primer año con resultado de operación positivo de ahí en más', ...IMPLS.flatMap(x => [anio(A[x].v18.primer_oper_pos), anio(A[x].v19.primer_oper_pos)])],
    ], { cls: 'densa' })));
  const C = F.condiciones;
  main.append(nota(`Condiciones para un VAN económico positivo con el jornal de la Orden a USD 25. ${IMPLS.map(x => `${x}: jornal de USD ${fmt(C[x].jornal, 1)} o menos; ${C[x].precio ? `precios de venta ${fmt((C[x].precio - 1) * 100, 1)} % más altos` : 'la suba de precios necesaria queda fuera del rango probado'}; con valor residual el VAN queda en ${usd(C[x].residual)}`).join('. ')}. El VAN económico negativo no es una pérdida anual de operación: la operación es positiva desde el año indicado en la tabla.`));
  const ge = h('div', { class: 'chart' });
  main.append(seccion(`Flujo económico por año, propuesta ${i}`, 'Aporte menos los jornales de la Orden a USD 25 y a USD 20. La inversión de los primeros años explica el valor negativo.', ge));
  grafico(ge, { aria: 'Flujo económico por año', legend: {}, xAxis: { type: 'category', data: Array.from({ length: 25 }, (_, k) => 2027 + k) }, yAxis: ejeUSD(), series: [
    { name: 'Flujo económico a USD 25', type: 'bar', data: A[i].v19.serie.econ25, color: '#9b3b2f' }, { name: 'Flujo económico a USD 20', type: 'line', data: A[i].v19.serie.econ20, color: '#1f3d2b' },
    { name: 'Inversión y reposición', type: 'line', data: A[i].v19.serie.inversion.map(v => -v), color: '#b8913a', lineStyle: { type: 'dashed' } }] });

  // frontera
  const FR = F.frontera, gf = h('div', { class: 'chart alto' });
  main.append(seccion('Frontera entre cobertura y valor económico', FR.nota, gf));
  const pts = (arr, k) => arr.map(p => ({ value: [p.cob, p[k]], name: p.n || (p.quitados.length ? 'Sin ' + p.quitados.join(', ') : 'Estructura completa') }));
  grafico(gf, { aria: 'Frontera de soluciones', legend: {}, tooltip: { trigger: 'item', formatter: p => `${p.data.name}<br>Cobertura ${pct(p.data.value[0])}<br>VAN económico ${usd(p.data.value[1])}` },
    xAxis: { type: 'value', name: 'cobertura del gasto', axisLabel: { formatter: v => fmt(v * 100) + ' %' } }, yAxis: ejeUSD('VAN económico a USD 25'),
    series: [...IMPLS.map(x => ({ name: `Estructuras de ${x}`, type: 'scatter', symbolSize: 7, color: IMPLCOL[x], data: pts(FR.estructura.filter(p => p.cap === x), 'van_econ_25') })),
      { name: 'Optimizador con precio sombra', type: 'scatter', symbol: 'diamond', symbolSize: 12, color: '#2f6f9f', data: pts(FR.optimizador, 'van_econ_25') },
      { name: 'Propuestas versión 18', type: 'scatter', symbol: 'triangle', symbolSize: 12, color: '#8a8a80', data: pts(FR.propuestas.filter(p => p.id.startsWith('v18')), 'van_econ_25') },
      { name: 'Propuestas versión 19', type: 'scatter', symbol: 'pin', symbolSize: 22, color: '#b8913a', data: pts(FR.propuestas.filter(p => p.id.startsWith('v19')), 'van_econ_25') }] });
  main.append(tabla(['Punto', 'Tope', 'Cobertura', 'VAN econ. USD 25', 'VAN econ. USD 20', 'VAN monetario', 'Efectivo externo', 'Jornales Orden', 'Eficiente a 25', 'Eficiente a 20'],
    [...FR.propuestas, ...FR.optimizador, ...FR.estructura.filter(p => p.ef25 || p.ef20)].map(p => [p.n || (p.quitados.length ? 'Sin ' + p.quitados.join(', ') : 'Estructura completa'), p.cap, pct(p.cob), usd(p.van_econ_25), usd(p.van_econ_20), usd(p.van_expl), usd(p.ext), fmt(p.jor_orden), p.ef25 ? 'sí' : 'no', p.ef20 ? 'sí' : 'no']), { cls: 'densa' }));

  // trabajo
  const T = F.trabajo[i], gt = h('div', { class: 'chart' });
  main.append(seccion(`Trabajo en la propuesta ${i}`, F.trabajo_nota, gt));
  grafico(gt, { aria: 'Jornales por mes', legend: {}, xAxis: { type: 'category', data: ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'] }, yAxis: { type: 'value', name: 'jornales' }, series: [
    { name: 'Jornales del mes (2047)', type: 'bar', data: T.mes_total, color: '#6b7a3a' }, { name: 'Capacidad de la Orden', type: 'line', showSymbol: false, data: T.mes_total.map(() => T.cap_orden_mes), color: '#9b3b2f', lineStyle: { type: 'dashed' } },
    { name: 'Jornales contratados', type: 'line', data: T.mes_contratado, color: '#b8913a' }] });
  main.append(nota(`Régimen: ${fmt(T.jornales)} jornales por año, ${fmt(T.jor_orden)} de la Orden sobre una capacidad de ${fmt(T.cap_orden_anual)}. Empleo pagado: ${fmt(T.emp, 1)} puestos, ${fmt(T.emp_com, 1)} comerciales y ${fmt(T.emp_campo, 1)} de campo. Con el 60 % del gasto como piso, el aporte deja ${usd(T.holgura_60)} por año para pagar trabajo que hoy hace la Orden: unos ${fmt(T.puestos_extra_60, 1)} puestos a USD 25 el jornal. El costo formal de un puesto permanente con el salario básico de 2027 ronda USD ${fmt(T.costo_formal['2027'], 1)} por jornada; pagarlo en los puestos de campo resta ${usd(T.efecto_formal)} por año.`));
  main.append(tabla(['Actividad', 'Jornales de régimen', 'Jornales de obra (total)', 'Aporte de régimen', 'Aporte por jornal', 'Margen económico a USD 25', 'Margen económico a USD 20'],
    T.actividades.map(a => [a.n, fmt(a.jor), fmt(a.jor_obra), usd(a.aporte), a.por_jornal === null ? 'no aplica' : usd(a.por_jornal, 1), usd(a.econ25), usd(a.econ20)]), { cls: 'densa' }));
  main.append(tabla(['Disponibilidad de la Orden', 'Jornales de la Orden', 'Empleo pagado', 'Aporte', 'Cobertura', 'VAN monetario', 'Efectivo externo', 'Con política adaptativa'],
    T.escenarios.map(e => [e.n, fmt(e.jor_orden), fmt(e.emp, 1), usd(e.aporte), pct(e.cobertura), usd(e.van_expl), usd(e.ext) + (e.cumple ? '' : ' (supera el tope)'), e.adapt ? `${usd(e.adapt.ext)}, cobertura ${pct(e.adapt.cobertura)}` : 'no aplica']), { cls: 'densa' }));

  // institucional
  const I = F.institucional;
  const gi = h('div', { class: 'chart' });
  main.append(seccion('Aporte al seminario: promedio, peor año y cobertura sostenida', 'La cobertura anual baja el año de cada reposición grande. Con una provisión anual constante para reposiciones, la transferencia no cae ese año.', gi));
  grafico(gi, { aria: 'Cobertura anual y con fondo de reposición', legend: {}, xAxis: { type: 'category', data: Array.from({ length: 25 }, (_, k) => 2027 + k) }, yAxis: { type: 'value', axisLabel: { formatter: v => fmt(v * 100) + ' %' }, min: -0.5 }, series: [
    { name: 'Cobertura anual', type: 'line', data: I[i].v19.cob_serie, color: '#8a8a80' }, { name: 'Con fondo de reposición', type: 'line', data: I[i].v19.cobf_serie, color: IMPLCOL[i] },
    { name: 'Ganancia monetaria sobre el gasto', type: 'line', data: I[i].v19.cobm_serie, color: '#2f6f9f', lineStyle: { type: 'dotted' } },
    { name: '60 %', type: 'line', showSymbol: false, data: Array(25).fill(0.6), color: '#9b3b2f', lineStyle: { type: 'dashed' } }] });
  main.append(tabla(['Indicador', ...IMPLS.flatMap(x => [`${x} v18`, `${x} v19`])], [
    ['Gasto de régimen', ...IMPLS.flatMap(x => [usd(I[x].v18.gasto), usd(I[x].v19.gasto)])],
    ['Ganancia monetaria', ...IMPLS.flatMap(x => [usd(I[x].v18.caja), usd(I[x].v19.caja)])],
    ['Ahorro alimentario', ...IMPLS.flatMap(x => [usd(I[x].v18.evitado), usd(I[x].v19.evitado)])],
    ['Aporte económico total', ...IMPLS.flatMap(x => [usd(I[x].v18.aporte), usd(I[x].v19.aporte)])],
    ['Efectivo transferible', ...IMPLS.flatMap(x => [usd(I[x].v18.transferible), usd(I[x].v19.transferible)])],
    ['Cobertura total promedio', ...IMPLS.flatMap(x => [pct(I[x].v18.cobertura), pct(I[x].v19.cobertura)])],
    ['Cobertura monetaria', ...IMPLS.flatMap(x => [pct(I[x].v18.cobertura_monetaria), pct(I[x].v19.cobertura_monetaria)])],
    ['Cobertura con transferencias', ...IMPLS.flatMap(x => [pct(I[x].v18.cobertura_transf), pct(I[x].v19.cobertura_transf)])],
    ['Primer año con 60 %', ...IMPLS.flatMap(x => [anio(I[x].v18.primer60), anio(I[x].v19.primer60)])],
    ['Sostenido desde (anual)', ...IMPLS.flatMap(x => [anio(I[x].v18.sost60), anio(I[x].v19.sost60)])],
    ['Sostenido desde (con fondo)', ...IMPLS.flatMap(x => [anio(I[x].v18.sost60_f), anio(I[x].v19.sost60_f)])],
    ['Peor año del régimen sin fondo', ...IMPLS.flatMap(x => [`${pct(I[x].v18.cob_min_reg)} en ${I[x].v18.peor_anio}`, `${pct(I[x].v19.cob_min_reg)} en ${I[x].v19.peor_anio}`])],
    ['Peor año del régimen con fondo', ...IMPLS.flatMap(x => [pct(I[x].v18.cobf_min_reg), pct(I[x].v19.cobf_min_reg)])],
    ['Provisión anual del fondo', ...IMPLS.flatMap(x => [usd(I[x].v18.fondo_prov), usd(I[x].v19.fondo_prov)])],
    ['Primer año con transferencia', ...IMPLS.flatMap(x => [anio(I[x].v18.primer_aporte), anio(I[x].v19.primer_aporte)])],
  ], { cls: 'densa' }));

  // adaptación
  const AD = F.adaptacion[i];
  main.append(seccion(`Escenarios adversos con plan fijo y con política adaptativa, propuesta ${i}`, 'Política adaptativa: si el efectivo externo proyectado con los valores observados supera el tope, todo lo previsto desde un año se congela un año. Se prueban los tres años anteriores al mínimo de la caja y se elige el que menos valor pierde por dólar ahorrado.',
    tabla(['Escenario', 'Plan fijo: efectivo', 'Plan fijo: cobertura', 'Adaptativa: efectivo', 'Adaptativa: cobertura', 'Años congelados', 'Efecto en VAN monetario', 'Efecto en VAN económico'],
      AD.escenarios.map(e => [e.n, usd(e.fijo.ext) + (e.fijo.cumple ? '' : ' (supera)'), pct(e.fijo.cobertura), e.adapt ? usd(e.adapt.ext) + (e.adapt.cumple ? '' : ' (supera)') : 'sin cambio',
        e.adapt ? pct(e.adapt.cobertura) : pct(e.fijo.cobertura), e.adapt && e.adapt.congelados.length ? e.adapt.congelados.join(', ') : 'ninguno', e.efecto ? usdS(e.efecto.van_expl) : 'no aplica', e.efecto ? usdS(e.efecto.van_econ_25) : 'no aplica']), { cls: 'densa' })));
  if (AD.no_cumple.length) main.append(nota(`Escenarios en que ni la política adaptativa mantiene el tope: ${AD.no_cumple.join('; ')}. En esos casos hay que revisar la viabilidad antes de comprometer la ampliación.`));
  if (AD.revisar.length) main.append(nota(`Escenarios que respetan el tope con cobertura menor al 50 %: ${AD.revisar.join('; ')}.`));
  main.append(tabla(['Inversión', 'Condición para avanzar'], F.disparadores.map(g => [g.inversion, g.condicion])));

  // construcción
  const G = F.guadua;
  main.append(seccion('Construcción del galpón en condiciones equivalentes', G.equipo.nota, tabla(['Opción', 'Obra por m²', 'Jornales por m²', 'Mano de obra', 'Efectivo por m²', 'Valor económico por m² (USD 25)', 'Efectivo por galpón de 1.080 m²', 'Valor económico por galpón', 'Disponible'],
    G.opciones.map(o => [o.opcion, usd(o.obra_m2, 2), fmt(o.jor_m2, 3), o.mano_obra, usd(o.efectivo_obra_m2, 2), usd(o.economico_obra_m2, 2), usd(o.efectivo_galpon), usd(o.economico_galpon), o.disponible]), { cls: 'densa' })));
  main.append(tabla(['Plan de cada propuesta', ...IMPLS], [0, 1, 2].map(k => [F.construccion.A[k] ? F.construccion.A[k].n : '', ...IMPLS.map(x => F.construccion[x][k] ? `${usd(F.construccion[x][k].ext)} de efectivo; VAN ${usd(F.construccion[x][k].van)}` : 'no aplica')])));
  main.append(nota(`Pendientes antes de la primera sección de guadua: ${G.pendientes.join('; ')}.`));

  // maíz, rodeo, vegetal, caña
  const M = F.maiz;
  main.append(seccion('Maíz propio', M.nota, tabla(['Tierra', 'Hectáreas', 'qq por ha', 'Ahorro en efectivo por ha', 'Valor económico por ha', 'Ahorro por jornal'],
    M.unidades.map(u => [u.n, fmt(u.ha_max, 1), fmt(u.qq_ha, 1), usd(u.ahorro_efectivo_ha), usd(u.valor_economico_ha), usd(u.valor_por_jornal, 1)])),
    tabla(['Hasta', 'Hectáreas', 'Maíz propio (kg)', 'Parte del maíz usado', 'Jornales', 'Ahorro en efectivo', 'Valor económico'], M.frontera.map(f => [f.hasta, fmt(f.ha, 1), fmt(f.kg), pct(f.parte), fmt(f.jornales), usd(f.ahorro_efectivo), usd(f.valor_economico)])),
    nota(IMPLS.map(x => `${x}: ${fmt(M.propuestas[x].propio)} kg propios y ${fmt(M.propuestas[x].comprado)} kg comprados (${pct(M.propuestas[x].parte)})`).join('. ') + '.')));
  const R = F.rodeo[rec] || F.rodeo[i];
  if (R) main.append(seccion('Rodeo fundador', 'Mismo plan con menos vacas compradas en 2027. La retención y la quesería bajan en la misma proporción. Sin compra quedan las dos vaquillonas preñadas de la Orden y no hay quesería.',
    tabla(['Caso', 'Vacas compradas', 'Efectivo externo', 'Aporte', 'VAN monetario', 'VAN económico USD 25', 'VAN económico USD 20'], R.casos.map(c => [c.caso === 'vacas' ? 'Vacas' : c.caso.replace('cerdas_', 'Cerdas: '), c.vacas === null || c.vacas === undefined ? 'no aplica' : fmt(c.vacas), usd(c.ext), usd(c.aporte), usd(c.van_expl), usd(c.van_econ_25), usd(c.van_econ_20)]))));
  const V = F.vegetal;
  main.append(seccion('Material vegetal', `Frutales: ${fmt(V.plantas_ha)} plantas por hectárea y ${usd(V.costo_plantas_ha)} en plantas; papaya y maracuyá renuevan ${fmt(V.renovacion_ha_3anios)} plantas por hectárea cada tres años. Las curvas de producción por edad de cada especie separan superficie plantada, superficie en producción y venta.`,
    tabla(['Material', 'Origen'], V.origen.map(([a, b]) => [a, b])), tabla(['Propuesta', 'Frutales ha', 'Plantas compradas', 'Costo de plantas', 'Guadua ha', 'Café ha', 'Cacao ha', 'Plátano ha'],
      IMPLS.map(x => { const p = V.propuestas[x]; return [x, fmt(p.frutales_ha, 2), fmt(p.plantas), usd(p.costo), fmt(p.guadua_ha, 2), fmt(p.cafe_ha, 2), fmt(p.cacao_ha, 2), fmt(p.platano_ha, 2)]; }))));
  const K = F.cana;
  main.append(seccion('Dependencia del comprador de caña', F.cana_nota, tabla(['Propuesta', 'Venta de caña por año', 'Parte del aporte', 'Planta de preservado', 'Sin comprador: aporte', 'Sin comprador: cobertura', 'Sin comprador: efectivo externo'],
    IMPLS.map(x => [x, usd(K[x].venta_caña), K[x].parte_aporte === null ? 'no aplica' : pct(K[x].parte_aporte), K[x].planta || 'no se construye', K[x].sin_comprador ? usd(K[x].sin_comprador.aporte) : 'no aplica', K[x].sin_comprador ? pct(K[x].sin_comprador.cobertura) : 'no aplica', K[x].sin_comprador ? usd(K[x].sin_comprador.ext) : 'no aplica']))));

  // inconsistencias y búsqueda
  main.append(seccion('Inconsistencias heredadas', 'Cada una se revisó contra las corridas originales.', tabla(['Inconsistencia', 'Dónde', 'Hallazgo', 'Resolución', 'Estado'], F.inconsistencias.map(x => [x.n, x.donde, x.hallazgo, x.resolucion, x.estado]), { cls: 'densa' })));
  const B = F.busqueda;
  main.append(seccion('Calidad de la búsqueda', null, tabla(['Restricción', 'Versión 18', 'Versión 19', 'Efecto'], B.restricciones.map(r => [r.n, r.antes, r.ahora, r.efecto])),
    tabla(['Corrida del optimizador', 'Brecha', 'Cobertura', 'VAN económico USD 25', 'Efectivo externo'], B.optimizador.map(o => [o.n, o.brecha === null ? 'no informada' : pct(o.brecha), pct(o.cob), usd(o.van_econ_25), usd(o.ext)])),
    h('ul', {}, ...B.limites.map(t => h('li', {}, t)))));
  const NFIX = { SALm: 'Faena avícola básica', TOS: 'Tostadora de maní', SALA: 'Sala de chacinados', LAC: 'Planta láctea', PRES: 'Planta de preservado de caña' };
  const nact = c => NFIX[c] || (D.actividades.find(x => x.a === c) || D.catalogo.find(x => x.a === c) || {}).n || c;   // versión 30: las actividades que ya no usa ninguna propuesta salen del catálogo
  const L = B.local[i];
  if (L && L.movimientos.length) main.append(tabla(['Fase', 'Movimiento', 'Efectivo externo', 'Valor actual del aporte', 'VAN económico'], L.movimientos.map(m => [m.fase, m.mov[0] === 'bloque' ? `${nact(m.mov[1])} completa, ${m.mov[3] > 0 ? 'un año después' : 'un año antes'}` : `${nact(m.mov[1])} de ${2027 + m.mov[2]}: ${Math.abs(m.mov[3])} ${Math.abs(m.mov[3]) === 1 ? 'año' : 'años'} ${m.mov[3] > 0 ? 'después' : 'antes'}`, usd(m.ext), usd(m.van), usd(m.van_econ)]), { cls: 'densa' }));
}
