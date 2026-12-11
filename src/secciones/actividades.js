import { h, fmt, usd, state, seccion, nota, tabla, enlace, sinAcento, sum } from '../util.js';
import { grafico, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS } from './comun.js';

// condiciones de cada actividad: técnicas, comerciales, regulatorias o de permisos
export const CONDICION = {
  POC: 'Condicionada a la consulta a Agrocalidad, al desmonte del sitio y a la verificación térmica de los galpones.',
  CEK: 'Condicionada a ubicar el segundo sitio en el bloque sur y a la evaluación de barreras de Agrocalidad. Sin autorización concedida.',
  CEC: 'Traspatio comercial dentro del tope de 10 madres de la Resolución 0287 de Agrocalidad.',
  TIL: 'Condicionada a la prueba de infiltración del bajo.',
  CAC: 'Condicionada a la prueba de bombeo de los pozos.',
  PRE: 'Usa caña de la plantación propia desde 2031.',
  GUL: 'Sin comprador de caña curada confirmado.', GUR: 'Sin comprador de caña curada confirmado.', GUB: 'Sin comprador de caña curada confirmado.',
  CHP: 'Pendiente de habilitación sanitaria de la sala de chacinados.', CHL: 'Pendiente de habilitación sanitaria de la sala de chacinados.', CHC: 'Pendiente de habilitación sanitaria de la sala de chacinados.',
  QUE: 'Pendiente de habilitación sanitaria de la planta láctea.', PD: 'Demanda proyectada, a validar con los primeros pedidos.', PD2: 'Demanda proyectada, a validar con los primeros pedidos.',
  ARR: 'La cosecha depende del invierno: el modelo usa el rinde esperado de años normales, secos y Niño.'
};
const unidadProd = (D, p) => (D.productos[p] || {}).u_txt || '';
const nombreProd = (D, p) => (D.productos[p] || {}).n || p;
let vista = 'anio';

export function estadoEn(p, y) {
  // estado de una actividad de la implementación en el año y
  const ly = (p.anual && p.anual.escala) || p.Ly || [];
  const k = y - 2027, v = ly[k] || 0, ini = p.inicio;
  if (v > 1e-6) return (k > 0 && (ly[k - 1] || 0) < v - 1e-6) ? { c: 'crece', t: 'En marcha y ampliándose' } : { c: 'vigente', t: 'En marcha' };
  if (ini && ini > y) return { c: 'futura', t: `Inicio previsto en ${ini}` };
  return { c: 'cerrada', t: 'Sin actividad ese año' };
}

export function render(main, ctx) {
  const { D, sub } = ctx;
  if (sub) return ficha(main, D, sub);
  const i = state.impl, y = state.anio, im = D.impl[i], k = y - 2027;
  const propias = D.actividades.filter(a => a.por_impl[i]);
  main.append(h('div', { class: 'eyebrow' }, 'Actividades'), h('h1', {}, `${propias.length} actividades de la implementación ${i} · ${im.nombre}`));
  main.append(h('p', { class: 'lede' }, 'La lista muestra solo lo que integra la implementación elegida. Las que todavía no empezaron en el año elegido figuran con su fecha de inicio. Las alternativas que el proyecto no eligió y las que la Orden descartó están aparte, al final.'));
  const tabsV = h('div', { class: 'fila', role: 'radiogroup', 'aria-label': 'Período' },
    ...[['anio', `Año ${y}`], ['reg', 'Régimen: promedio de 2042 a 2051']].map(([id, txt]) => h('button', { class: 'btn ' + (vista === id ? '' : 'sec'), role: 'radio', 'aria-checked': vista === id ? 'true' : 'false', onclick: () => { vista = id; main.innerHTML = ''; render(main, ctx); } }, txt)));
  const grupos = [...new Set(propias.map(a => a.grupo))];
  const fg = h('select', { 'aria-label': 'Grupo' }, h('option', { value: '' }, 'Todos los grupos'), ...grupos.map(g => h('option', { value: g }, g)));
  const fe = h('select', { 'aria-label': 'Estado' }, h('option', { value: '' }, 'Todos los estados'), h('option', { value: 'activa' }, `En marcha en ${y}`), h('option', { value: 'futura' }, `Con inicio posterior a ${y}`), h('option', { value: 'cond' }, 'Condicionadas'));
  const fb = h('input', { type: 'search', placeholder: 'Filtrar por nombre', 'aria-label': 'Filtrar por nombre' });
  const w = h('div'), conc = h('div');
  const pinta = () => {
    const reg = vista === 'reg';
    const val = (p, key) => reg ? p.reg[key] : (p.anual[key] || [])[k] || 0;
    const sel = propias.filter(a => (!fg.value || a.grupo === fg.value) && (!fb.value || sinAcento(a.n).includes(sinAcento(fb.value))) && (() => {
      const e = estadoEn(a.por_impl[i], y);
      return !fe.value || (fe.value === 'activa' ? (e.c === 'vigente' || e.c === 'crece') : fe.value === 'futura' ? e.c === 'futura' : !!CONDICION[a.a]);
    })());
    const filas = sel.map(a => {
      const p = a.por_impl[i], e = estadoEn(p, y), activa = reg || e.c === 'vigente' || e.c === 'crece';
      const fis = reg ? p.reg.fisico : (p.anual.fisico || [])[k] || 0;
      const prods = Object.entries(reg ? p.produccion_reg : Object.fromEntries(Object.entries(p.produccion).map(([q, v]) => [q, v[k] || 0]))).filter(([, v]) => v > 0.5)
        .map(([q, v]) => `${fmt(v)} ${unidadProd(D, q)} de ${nombreProd(D, q).toLowerCase()}`).join('<br>');
      const estado = reg ? `Desde ${p.inicio}` : e.t;
      return [`<a href="${enlace('actividades', a.a)}">${a.n}</a><br><small class="nota">${a.grupo}${CONDICION[a.a] ? ' · condicionada' : ''}</small>`, estado,
        activa ? `${fmt(fis, fis < 10 ? 2 : 0)}<br><small class="nota">${p.unidad_fisica}</small>` : '<span class="nota">aún no</span>',
        activa ? (prods || '<span class="nota">no produce para vender ni consumir: transforma o vende un servicio</span>') : '<span class="nota">aún no</span>',
        usd(val(p, 'facturacion')), usd(val(p, 'costo_directo')), usd(val(p, 'margen')), usd(val(p, 'ahorro')), fmt(val(p, 'jornales')), usd(reg ? 0 : val(p, 'inversion'))];
    });
    const tot = key => sum(sel.map(a => val(a.por_impl[i], key)));
    filas.push(Object.assign(['<b>Total de las actividades listadas</b>', '', '', '', usd(tot('facturacion')), usd(tot('costo_directo')), usd(tot('margen')), usd(tot('ahorro')), fmt(tot('jornales')), usd(reg ? 0 : tot('inversion'))], { _cls: 'total' }));
    w.innerHTML = '';
    w.append(tabla(['Actividad', 'Estado', 'Escala instalada', 'Producción', 'Facturación', 'Costo directo', 'Margen monetario', 'Consumo propio valuado', 'Jornales', reg ? 'Inversión' : `Inversión en ${y}`], filas,
      { num: [4, 5, 6, 7, 8, 9], ordenable: true, caption: reg ? 'Promedio anual de 2042 a 2051, en USD' : `Año ${y}, en USD` }));
    // conciliación con el resultado consolidado
    const A = im.anual, C = im.conciliacion, kk = reg ? null : k;
    const ser = (arr) => reg ? (arr.slice(15, 25).reduce((s, x) => s + x, 0) / 10) : arr[kk];
    const R25 = im.cascada; const anual = k_ => reg ? null : A[k_][kk];
    const margenTot = sum(propias.map(a => val(a.por_impl[i], 'margen'))), ahoTot = sum(propias.map(a => val(a.por_impl[i], 'ahorro')));
    const comunes = reg ? { mo: R25.mano_obra, est: R25.estructura, inv: R25.inversion, rep: R25.reposicion } : { mo: anual('mo_contratada'), est: anual('estructura') + anual('coord'), inv: anual('inversion'), rep: anual('reposicion') };
    const teca = ser(C.teca), otrosV = ser(C.otros_ventas), otrosC = ser(C.otros_costos);
    const aporte = margenTot + ahoTot + teca + otrosV - otrosC - comunes.mo - comunes.est - comunes.inv - comunes.rep;
    const aporteModelo = reg ? R25.aporte : A.aporte[kk];
    conc.innerHTML = '';
    conc.append(tabla(['Concepto', 'USD'], [['Margen monetario de todas las actividades', usd(margenTot)], ['Consumo propio valuado (ahorro alimentario, no es dinero)', usd(ahoTot)], ['Teca de lindero y otros ingresos', usd(teca + otrosV)],
      ['Crédito de nitrógeno y otros ajustes de costo', usd(-otrosC)], ['Mano de obra contratada', usd(-comunes.mo)], ['Estructura y coordinación', usd(-comunes.est)], ['Inversiones', usd(-comunes.inv)], ['Reposiciones', usd(-comunes.rep)],
      Object.assign(['<b>Aporte económico consolidado</b>', `<b>${usd(aporte)}</b>`], { _cls: 'total' }), ['Aporte del modelo, para control', usd(aporteModelo)]], { num: [1] }));
  };
  [fg, fe].forEach(x => x.addEventListener('change', pinta)); fb.addEventListener('input', pinta);
  main.append(tabsV, h('div', { class: 'fila' }, fg, fe, fb), w);
  main.append(seccion('De las actividades al resultado de la explotación', 'El margen monetario de cada actividad es su facturación menos sus costos directos: insumos con imprevistos y el maíz comprado que le corresponde. La mano de obra contratada, la estructura, las inversiones y las reposiciones son comunes y se restan una sola vez. Una actividad que produce solo para la casa tiene facturación cero y aporta comida.', conc));
  pinta();
  main.append(nota('Transferencias internas: la leche que va a queso, el cerdo que va a chacinados, el maíz propio que va al alimento y la caña que va a la obra no se facturan. La actividad que vende el producto final cobra; la que entrega la materia prima figura con menos facturación.'));
  // antecedentes
  const cat = D.catalogo || [], noUsadas = D.actividades.filter(a => !a.por_impl[i]);
  const antes = h('details', { class: 'mas' }, h('summary', {}, `Antecedentes: ${noUsadas.length + cat.filter(c => c.clase === 'alternativa').length} alternativas no elegidas y ${cat.filter(c => c.clase === 'descartada').length} descartadas por la Orden`),
    h('h3', {}, 'En otras implementaciones, no en esta'), noUsadas.length ? tabla(['Actividad', 'Implementaciones que la usan'], noUsadas.map(a => [a.n, Object.keys(a.por_impl).join(', ')])) : h('p', {}, 'Ninguna.'),
    h('h3', {}, 'Alternativas estudiadas y no elegidas'), tabla(['Actividad', 'Motivo'], cat.filter(c => c.clase === 'alternativa').map(c => [c.n, c.motivo])),
    h('h3', {}, 'Descartadas por decisión de la Orden'), tabla(['Actividad', 'Motivo'], cat.filter(c => c.clase === 'descartada').map(c => [c.n, c.motivo])),
    h('p', { class: 'nota' }, 'Las descartadas tienen tope cero en el optimizador: ninguna corrida las puede elegir.'));
  main.append(seccion('Antecedentes metodológicos', null, antes));
}

function ficha(main, D, id) {
  const a = D.actividades.find(x => x.a === id);
  if (!a) { const c = (D.catalogo || []).find(x => x.a === id); main.append(h('p', {}, h('a', { href: enlace('actividades') }, '← Actividades')), h('h1', {}, c ? c.n : 'Actividad no encontrada'), h('p', {}, c ? `No integra el proyecto. ${c.motivo}.` : 'No existe esa actividad.')); return; }
  const i = state.impl, y = state.anio, k = y - 2027, p = a.por_impl[i], u = a.unidad || {};
  main.append(h('p', {}, h('a', { href: enlace('actividades') }, '← Actividades de la implementación ' + i)));
  main.append(h('div', { class: 'eyebrow' }, a.grupo), h('h1', {}, a.n));
  if (CONDICION[a.a]) main.append(nota(CONDICION[a.a], 'cond'));
  if (!p) {
    main.append(h('p', { class: 'lede' }, `No integra la implementación ${i}. La usan: ${Object.keys(a.por_impl).map(x => `${x} · ${D.impl[x].nombre}`).join('; ')}.`));
  } else {
    const e = estadoEn(p, y);
    const prod = (src) => Object.entries(src).filter(([, v]) => v > 0.5).map(([q, v]) => `${fmt(v)} ${unidadProd(D, q)} de ${nombreProd(D, q).toLowerCase()}`).join('; ') || 'no produce bienes: transforma o presta un servicio';
    const an = key => (p.anual[key] || [])[k] || 0;
    main.append(h('p', { class: 'lede' }, `Implementación ${i}. ${e.t} en ${y}. Inicio ${p.inicio}, plena escala ${p.pleno}.`));
    main.append(h('div', { class: 'ficha-sec' },
      bloque(`Año ${y}`, [['Escala', `${fmt(an('fisico'))} ${p.unidad_fisica}`], ['Producción', e.c === 'futura' ? `inicio previsto en ${p.inicio}` : prod(Object.fromEntries(Object.entries(p.produccion).map(([q, v]) => [q, v[k] || 0])))],
        ['Facturación', usd(an('facturacion'))], ['Costo directo', usd(an('costo_directo'))], ['Margen monetario', usd(an('margen'))], ['Consumo propio valuado', usd(an('ahorro'))], ['Jornales', fmt(an('jornales'))], ['Inversión', usd(an('inversion'))]]),
      bloque('Régimen: promedio de 2042 a 2051', [['Escala', `${fmt(p.reg.fisico)} ${p.unidad_fisica}`], ['Producción', prod(p.produccion_reg)], ['Facturación', usd(p.reg.facturacion)], ['Costo directo', usd(p.reg.costo_directo)],
        ['Margen monetario', usd(p.reg.margen)], ['Consumo propio valuado', usd(p.reg.ahorro)], ['Materia prima propia que entrega a otras actividades', usd(p.reg.transf_salida)], ['Materia prima propia que recibe', usd(p.reg.transf_entrada)], ['Jornales', fmt(p.reg.jornales)]]),
      bloque('Recursos y ubicación', [['Ubicación', `${a.clase_n}${a.ubicacion ? '. ' + a.ubicacion : ''}`], ['Superficie en régimen', a.clase ? fmt(p.reg.superficie, 2) + ' ha' : 'no usa tierra propia'], ['Maíz para alimento en régimen', fmt(p.reg.maiz_kg / 1000, 1) + ' t por año'],
        ['Agua en mes seco', fmt(p.reg.agua_mes_seco) + ' m³'], ['Inversión total de 2027 a 2046', usd(p.inversion)], ['Vida útil de la instalación', u.vida && u.vida < 99 ? u.vida + ' años' : 'no corresponde'],
        ['Instalaciones que usa', D.instalaciones.filter(x => x.req && x.req.includes(a.a)).map(x => x.n).join('; ') || 'ninguna instalación fija']])));
  }
  const el = h('div', { class: 'chart' });
  main.append(seccion('Escala por año en cada implementación', `En ${(p || Object.values(a.por_impl)[0]).unidad_fisica}. Una línea en cero indica que la actividad no empezó o no integra esa implementación.`, el));
  grafico(el, { aria: 'Escala por año', legend: {}, xAxis: { type: 'category', data: D.meta.anios }, yAxis: { type: 'value' },
    series: IMPLS.filter(x => a.por_impl[x]).map(x => ({ name: `${x} · ${D.impl[x].corto}`, type: 'line', step: 'end', symbol: 'none', color: IMPLCOL[x], lineStyle: { width: x === i ? 4 : 2 }, data: a.por_impl[x].anual.fisico })) });
  main.append(h('div', { class: 'fila' }, h('a', { class: 'btn sec', href: enlace('mapa') }, 'Ver en el mapa'), h('a', { class: 'btn sec', href: enlace('inversiones') }, 'Inversiones'), h('a', { class: 'btn sec', href: enlace('cronograma') }, 'Cronograma'), h('a', { class: 'btn sec', href: enlace('sistema') }, 'Sistema productivo')));
  main.append(nota('Fuente: corridas del modelo de la versión ' + D.meta.version + '. Las cifras son proyecciones.'));
}
const bloque = (t, kv) => h('div', { class: 'bloque-f' }, h('h3', {}, t), h('dl', { class: 'kv' }, ...kv.flatMap(([k, v]) => [h('dt', {}, k), h('dd', { html: v === undefined || v === null ? 'no corresponde' : String(v) })])));
export function actualiza(st, p, ctx) { ctx.main.innerHTML = ''; render(ctx.main, ctx); }
