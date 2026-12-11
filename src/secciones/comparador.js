import { h, fmt, usd, usdS, pct, state, setState, mesTxt, mesCorto, tabla, seccion, nota, pestañas, sum, enlace, $ } from '../util.js';
import { grafico, cascada, ejeUSD, IMPLCOL, COL } from '../charts.js';
import { IMPLS, tag, implCard, selectorComparacion } from './comun.js';

const A0 = 2027;
const cum = (a, m) => sum(a.slice(0, m));
const listaAnios = obj => Object.entries(obj).filter(([, y]) => y).sort((a, b) => a[1] - b[1]);

export function render(main, ctx) {
  const { D } = ctx;
  main.append(h('div', { class: 'eyebrow' }, 'Comparador central'), h('h1', {}, '¿Qué hace que cambien el capital y los plazos?'));
  main.append(h('p', { class: 'lede' }, 'Las cuatro implementaciones llegan al mismo proyecto. Difieren en cuánto efectivo pone la Orden, en qué obras se adelantan o se postergan y en cómo se construyen los galpones. Esta sección muestra las diferencias y sus causas con las corridas del modelo.'));
  main.append(selectorComparacion(D, p => setState(p)));
  main.append(h('div', { class: 'implcards', style: 'margin-top:12px' }, ...IMPLS.map(i => { const c = implCard(D, i, () => setState({ impl: i })); if (!state.comp.includes(i)) c.style.opacity = .45; return c; })));
  main.append(nota('A y C son el mismo método de construcción con distinto ritmo de financiación. B cambia el método: galpones de caña guadua con mano de obra de la Orden, todavía condicionados a cotizaciones y cálculo estructural. D cambia el ritmo: invierte sin límite de efectivo.', 'cond'));
  matriz(main, D);
  caja(main, D);
  descomposicion(main, D);
  causal(main, D);
  plazos(main, D);
  metodo(main, D);
  incremental(main, D);
  conclusiones(main, D);
  variantes(main, D);
}

// ------------------------------------------------------------------ 13.2 matriz
function matriz(main, D) {
  const C = state.comp, R = state.ref;
  const fis = (i, y) => D.impl[i].fisico[y - A0];
  const primero = (i, f) => { const k = D.impl[i].fisico.findIndex(f); return k < 0 ? null : A0 + k; };
  const finalPollos = i => D.impl[i].fisico[19].galpon_m2;
  const filas = [
    ['Método constructivo de galpones', i => D.impl[i].metodo_det.n, null, 'Solo B usa caña guadua. El método cambia el costo por m² y los jornales de obra de la Orden.'],
    ['Costo de galpón y equipo por m²', i => usd(D.impl[i].metodo_det.obra_m2 + D.impl[i].metodo_det.equipo_m2, 2), i => D.impl[i].metodo_det.obra_m2 + D.impl[i].metodo_det.equipo_m2, 'USD 100 por m² es el presupuesto de referencia: USD 70 de obra relevados por la Orden y USD 30 de equipo, sin cotización. La caña guadua baja la obra y el equipo según un presupuesto todavía sin cotizar.'],
    ['Galpón construido en 2027', i => `${fmt(fis(i, 2027).galpon_construido_m2)} m² (${fis(i, 2027).secciones} sección${fis(i, 2027).secciones === 1 ? '' : 'es'})`, i => fis(i, 2027).galpon_construido_m2, 'La primera sección de 12 × 30 m entra en el segundo semestre de 2027 con 10.000 pollitos.'],
    ['Galpón construido en 2029', i => `${fmt(fis(i, 2029).galpon_construido_m2)} m² (${fis(i, 2029).secciones} secciones)`, i => fis(i, 2029).galpon_construido_m2, 'Con más efectivo se construyen más secciones en los primeros años.'],
    ['Año de la escala avícola completa', i => primero(i, f => f.galpon_m2 >= 0.99 * finalPollos(i)), i => primero(i, f => f.galpon_m2 >= 0.99 * finalPollos(i)), 'Las ampliaciones esperan los excedentes cuando el efectivo externo es menor.'],
    ['Inversión de 2027', i => usd(D.impl[i].anual.inversion[0]), i => D.impl[i].anual.inversion[0], 'Es el primer desembolso de cada implementación, con capital de trabajo.'],
    ['Obras de agua', i => listaAnios(D.impl[i].wat).map(([k, y]) => `${k} ${y}`).join(' · '), i => sum(listaAnios(D.impl[i].wat).map(([, y]) => y)), 'El orden de las obras de agua acompaña el crecimiento de los animales y los estanques.'],
    ['Lechería: vacas en 2029', i => fmt(fis(i, 2029).vacas), i => fis(i, 2029).vacas, 'Con menos efectivo se posterga la compra de los vientres. Después el rodeo crece por retención de vaquillonas.'],
    ['Granja porcina comercial', i => D.impl[i].fix.SIT2 ? 'segundo sitio en ' + D.impl[i].fix.SIT2 : 'sin segundo sitio', i => D.impl[i].fix.SIT2 || 9999, 'Condicionada a ubicar el sitio y a la respuesta de Agrocalidad.'],
    ['Cerdos terminados en 2030', i => fmt(fis(i, 2030).cerdos), i => fis(i, 2030).cerdos, 'Los cerdos comerciales llegan con el segundo sitio. Todos salen de madres propias.'],
    ['Estanques de tilapia en 2029', i => fmt(fis(i, 2029).tilapia_ha, 2) + ' ha', i => fis(i, 2029).tilapia_ha, 'Condicionados a la prueba de infiltración del bajo.'],
    ['Agroindustria', i => ['SALA', 'LAC', 'PRES'].map(k => `${({ SALA: 'Sala', LAC: 'Láctea', PRES: 'Preservado' })[k]} ${D.impl[i].fix[k] || 'no se construye'}`).join(' · '), i => sum(['SALA', 'LAC', 'PRES'].map(k => D.impl[i].fix[k] || 0)), 'Las plantas entran cuando existe materia prima propia para procesar.'],
    ['Consumidores en 2029', i => fmt(fis(i, 2029).consumidores), i => fis(i, 2029).consumidores, 'La venta por pedidos crece con la producción.'],
    ['Puestos remunerados en régimen', i => fmt(D.impl[i].resumen.emp, 1), i => D.impl[i].resumen.emp, 'El empleo final es casi igual. Cambia cuándo se contrata.'],
    ['Jornales pagados en 2029', i => fmt(D.impl[i].anual.jor_contratados[2]), i => D.impl[i].anual.jor_contratados[2], 'Más obras tempranas significan más contratación temprana.'],
    ['Capital de trabajo invertido', i => usd(sum(D.impl[i].partidas.map(p => sum(p.ct)))), i => sum(D.impl[i].partidas.map(p => sum(p.ct))), 'El capital de trabajo depende de la escala final, no del ritmo.'],
    ['Inversión acumulada a 10 años', i => usd(D.impl[i].resumen.inv10), i => D.impl[i].resumen.inv10, 'Incluye reposiciones y capital de trabajo.'],
    ['Financiado con excedentes propios', i => usd(D.impl[i].resumen.inv10 - D.impl[i].resumen.ext), i => D.impl[i].resumen.inv10 - D.impl[i].resumen.ext, 'Inversión a 10 años menos el efectivo externo: la explotación paga el resto con lo que vende.'],
    ['Efectivo externo máximo', i => `${usd(D.impl[i].resumen.ext)} (${mesCorto(D.impl[i].resumen.mes_ext)})`, i => D.impl[i].resumen.ext, 'Máximo déficit de la caja mensual acumulada con capital de trabajo.'],
    ['Pollitos ingresados en 2046', i => fmt(fis(i, 2046).pollitos), i => fis(i, 2046).pollitos, 'Las nueve secciones de la unidad avícola completa.'],
    ['Flujo monetario en régimen', i => usd(D.impl[i].resumen.caja), i => D.impl[i].resumen.caja, 'Las reposiciones de régimen dependen del costo y del año de cada obra. B tiene las más bajas porque sus galpones cuestan menos.'],
    ['Aporte en régimen', i => usd(D.impl[i].resumen.aporte), i => D.impl[i].resumen.aporte, 'Las diferencias finales son chicas; las grandes están en los primeros años.'],
    ['Primer flujo anual positivo', i => D.impl[i].resumen.primer_flujo, i => D.impl[i].resumen.primer_flujo, ''],
    ['Primer excedente transferible', i => D.impl[i].resumen.primer_transferible, i => D.impl[i].resumen.primer_transferible, ''],
    ['Año del 60 % del gasto', i => D.impl[i].resumen.anio60 || 'no llega', i => D.impl[i].resumen.anio60 || 9999, 'Con menos efectivo los excedentes tardan más en financiar las ampliaciones.'],
    ['Plena producción', i => D.impl[i].resumen.madura, i => D.impl[i].resumen.madura, '']];
  let soloDif = false, verFact = true;
  const w = h('div');
  const pintar = () => {
    w.innerHTML = '';
    const cols = ['Factor', ...C.map(i => `${i} · ${D.impl[i].corto}`), ...(verFact ? ['Por qué cambia'] : [])];
    const fs = [];
    filas.forEach(([n, f, num, exp]) => {
      const vals = C.map(f), nums = num ? C.map(num) : null;
      const iguales = vals.every(v => String(v) === String(vals[0]));
      if (soloDif && iguales) return;
      const celdas = C.map((i, k) => {
        let t = `${vals[k] ?? 'no corresponde'}`;
        if (nums && i !== R && typeof nums[k] === 'number' && nums[C.indexOf(R)] !== undefined && Math.abs(nums[k]) < 9000 === Math.abs(nums[C.indexOf(R)]) < 9000) {
          const d = nums[k] - nums[C.indexOf(R)];
          if (Math.abs(d) > 1e-6 && Math.abs(nums[k]) > 100) t += `<br><small class="flecha">${d > 0 ? '+' : '−'}${fmt(Math.abs(d))}${nums[C.indexOf(R)] ? ' (' + (d > 0 ? '+' : '−') + fmt(Math.abs(d / nums[C.indexOf(R)]) * 100, 0) + ' %)' : ''}</small>`;
          else if (Math.abs(d) > 1e-6) t += `<br><small class="flecha">${d > 0 ? '+' : '−'}${fmt(Math.abs(d), Math.abs(d) < 10 ? 1 : 0)}</small>`;
        }
        return t;
      });
      const fila = [n, ...celdas, ...(verFact ? [iguales ? '<span class="nota">Igual en las implementaciones elegidas.</span>' : exp] : [])];
      if (iguales) fila._cls = 'mute';
      fs.push(fila);
    });
    w.append(tabla(cols, fs, { caption: `Referencia: ${R} · ${D.impl[R].corto}. Las diferencias se miden contra la referencia.` }));
  };
  const c1 = h('label', { class: 'chip' }, h('input', { type: 'checkbox', onchange: e => { soloDif = e.target.checked; pintar(); } }), 'Mostrar solamente las diferencias');
  const c2 = h('label', { class: 'chip on' }, h('input', { type: 'checkbox', checked: true, onchange: e => { verFact = e.target.checked; pintar(); } }), 'Mostrar factores que explican la diferencia');
  main.append(seccion('Qué cambia y qué permanece igual', 'Cada fila sale de los planes del modelo. Las filas grises son iguales en las implementaciones elegidas.', h('div', { class: 'fila' }, c1, c2), w));
  pintar();
}

// ------------------------------------------------------------------ 13.6 caja mensual y mes seleccionado
function caja(main, D) {
  const el = h('div', { class: 'chart alto' }), panel = h('div');
  let mes = D.impl[state.ref].resumen.mes_ext;
  const sl = h('input', { type: 'range', min: 1, max: 240, value: mes, 'aria-label': 'Mes' }), out = h('output');
  main.append(seccion('La caja mes a mes', 'Caja acumulada de cada implementación. El punto más bajo es el efectivo externo que la Orden tiene que poner. Elegí un mes en el gráfico o con la barra para ver qué está pasando en la finca.', el,
    h('div', { class: 'fila' }, h('label', { class: 'ctrl', style: 'flex:1' }, 'Mes seleccionado ', out, sl)), panel));
  const meses = Array.from({ length: 240 }, (_, k) => mesCorto(k + 1));
  const ch = grafico(el, { aria: 'Caja acumulada mensual por implementación', xAxis: { type: 'category', data: meses }, yAxis: ejeUSD(), dataZoom: [{ type: 'inside', start: 0, end: 50 }, { type: 'slider', start: 0, end: 50, height: 18 }],
    series: state.comp.map(i => ({ name: `${i} · ${D.impl[i].corto}`, type: 'line', symbol: 'none', color: IMPLCOL[i], data: D.impl[i].mensual.acumulado,
      markPoint: { symbolSize: 40, data: [{ coord: [D.impl[i].resumen.mes_ext - 1, -D.impl[i].resumen.ext], value: 'máx.' }] } })) });
  const pinta = m => {
    mes = m; sl.value = m; out.textContent = mesTxt(m);
    ch.setOption({ series: state.comp.map(() => ({ markLine: { symbol: 'none', data: [{ xAxis: m - 1 }], lineStyle: { color: '#9b3b2f' } } })) });
    const y = Math.min(2046, A0 + Math.floor((m - 1) / 12));
    const filas = state.comp.map(i => {
      const d = D.impl[i], f = d.fisico[y - A0], M = d.mensual;
      const obras = [...Object.entries(d.fix), ...Object.entries(d.wat)].filter(([, a]) => a && a <= y).length;
      return [`${i} · ${d.corto}`, `${fmt(f.galpon_m2)} m² · ${fmt(f.pollitos)} pollitos/año`, `${fmt(f.cerdos)} cerdos · ${fmt(f.vacas)} vacas · ${fmt(f.tilapia_ha, 1)} ha tilapia`, fmt(obras),
        usd(-cum(M.inversion_fija, m) - cum(M.reposicion, m)), usd(-cum(M.capital_trabajo, m)), usd(cum(M.ventas, m)), usd(-cum(M.costos, m) - cum(M.mano_obra_estructura, m)), usd(cum(M.total, m))];
    });
    panel.innerHTML = '';
    panel.append(tabla(['Implementación', 'Pollos', 'Otros animales', 'Obras hechas', 'Inversión acumulada', 'Capital de trabajo', 'Ventas cobradas', 'Costos pagados', 'Caja acumulada'], filas, { num: [3, 4, 5, 6, 7, 8], caption: `Estado en ${mesTxt(m)} (las escalas son las del año ${y})` }));
  };
  sl.addEventListener('input', () => pinta(+sl.value));
  ch.on('click', p => pinta(p.dataIndex + 1));
  pinta(mes);
}

// ------------------------------------------------------------------ 13.4 de dónde sale cada dólar
function descomposicion(main, D) {
  const i = state.impl, d = D.impl[i], M = d.mensual, r = d.resumen;
  const el = h('div', { class: 'chart alto' });
  const meses = Array.from({ length: 120 }, (_, k) => mesCorto(k + 1));
  const acc = k => { let s = 0; return M[k].slice(0, 120).map(v => (s += v)); };
  const inv10 = r.inv10, ext = r.ext;
  main.append(seccion(`De dónde sale cada dólar · implementación ${i}`,
    `La implementación ${i} invierte ${usd(inv10)} en diez años, con reposiciones y capital de trabajo. La Orden pone como máximo ${usd(ext)} en ${mesTxt(r.mes_ext)}. El resto, ${usd(inv10 - ext)}, lo pagan las ventas de la propia explotación a medida que entran.`,
    el, nota('Cada área muestra un componente acumulado. Las ventas suben; la inversión, el capital de trabajo, los costos y la mano de obra bajan. La línea negra es la caja acumulada: su punto más bajo es el efectivo externo. El modelo carga la inversión de cada año en el primer trimestre.')));
  const comp = [['ventas', 'Ventas cobradas', '#3f7a5a'], ['inversion_fija', 'Inversión fija', '#8b5e3c'], ['capital_trabajo', 'Capital de trabajo', '#b8913a'], ['reposicion', 'Reposiciones', '#c48a4a'], ['costos', 'Costos operativos', '#9b3b2f'], ['mano_obra_estructura', 'Mano de obra contratada y estructura', '#5c6f82']];
  grafico(el, { aria: 'Componentes acumulados de la caja', xAxis: { type: 'category', data: meses }, yAxis: ejeUSD(),
    series: [...comp.map(([k, n, c]) => ({ name: n, type: 'line', stack: k === 'ventas' ? 'pos' : 'neg', areaStyle: { opacity: .55 }, symbol: 'none', lineStyle: { width: 0 }, color: c, data: acc(k) })),
      { name: 'Caja acumulada', type: 'line', symbol: 'none', color: '#111', lineStyle: { width: 3 }, data: M.acumulado.slice(0, 120) }] });
}

// ------------------------------------------------------------------ 13.3 y 13.5 explorador causal
function causal(main, D) {
  const w = h('div'); let par = state.comp.includes('D') && !state.comp.includes('A') ? 'CD' : 'CA';
  main.append(seccion('Explorador causal', 'Dos maneras de explicar la diferencia de efectivo externo entre la recomendada y otra implementación. La primera es contable y exacta. La segunda aísla grupos de decisiones con corridas controladas del modelo.',
    pestañas([['CA', 'Recomendada frente a mínimo efectivo'], ['CD', 'Recomendada frente a sin tope'], ['CB', 'Recomendada frente a guadua']], id => { par = id; pinta(); }, par), w));
  const pinta = () => {
    w.innerHTML = '';
    const ct = D.causal.contable[par], Y = ct.Y;
    w.append(h('h3', {}, `Descomposición contable: C ${usd(ct.ext_X)} → ${Y} ${usd(ct.ext_Y)}`));
    w.append(nota(`El máximo de C ocurre en ${ct.mes_X_txt} y el de ${Y} en ${ct.mes_Y_txt}. Primero se compara la caja acumulada de las dos en ${ct.mes_Y_txt}. Después se suma el efecto de que C tenga su máximo en otro mes. Las dos partes suman exactamente la diferencia.`));
    const gr = ct.grupos.filter(g => Math.abs(g.dif) > 500).sort((a, b) => a.dif - b.dif);
    const pasos = [{ n: 'Efectivo externo de C', v: ct.ext_X, tipo: 'total' }, ...gr.map(g => ({ n: g.n, v: g.dif })), { n: 'Momento del máximo', v: -ct.efecto_momento }, { n: `Efectivo externo de ${Y}`, v: ct.ext_Y, tipo: 'total' }];
    const el = h('div', { class: 'chart alto' }); w.append(el);
    cascada(el, pasos, 'Cascada de diferencias de efectivo externo');
    w.append(nota(`Una barra positiva aumenta el efectivo externo de ${Y} frente al de C. En ${ct.mes_Y_txt}, ${Y} tiene ${usd(Math.abs(ct.diferencia_mes_Y))} ${ct.diferencia_mes_Y > 0 ? 'menos' : 'más'} de caja acumulada que C. Las ventas y los costos de cada grupo se asignan a los meses con el perfil de su categoría; la inversión y el capital de trabajo son exactos por partida.`));
    w.append(tabla(['Componente', `C hasta ${ct.mes_Y_txt}`, `${Y} hasta ${ct.mes_Y_txt}`, 'Diferencia'], ct.categorias.map(c => [c.n, usd(c.X), usd(c.Y), usdS(c.X - c.Y)]), { num: [1, 2, 3], caption: 'Caja acumulada por componente' }));
    if (par === 'CB') return;
    const sw = D.causal.swaps[par];
    w.append(h('h3', { style: 'margin-top:24px' }, 'Grupos de decisiones aislados'));
    w.append(nota(D.causal.nota_swaps));
    const el2 = h('div', { class: 'chart' }); w.append(el2);
    const ef = [...sw.efectos].sort((a, b) => a.ext - b.ext);
    grafico(el2, { aria: 'Efecto aislado de cada grupo', legend: { show: false }, grid: { left: 200 }, xAxis: ejeUSD(), yAxis: { type: 'category', data: [...ef.map(e => e.nombre), 'Interacción'] }, tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      series: [{ type: 'bar', data: [...ef.map(e => ({ value: e.ext, itemStyle: { color: e.ext > 0 ? '#9b3b2f' : '#3f7a5a' } })), { value: sw.interaccion, itemStyle: { color: '#8a8a80' } }] }] });
    w.append(tabla(['Grupo', 'Efectivo externo', 'Aporte en régimen', 'Valor actual', 'Año del 60 %', 'Plena producción', 'Observación'],
      [...sw.efectos.map(e => [e.nombre, usdS(e.ext), usdS(e.aporte), usdS(e.van), e.a60 || 'no llega', e.madura, e.pruebas && e.pruebas.length ? 'El plan mezclado excede la tierra: ' + e.pruebas.join('; ') : '']),
        { 0: 'Suma de los efectos aislados', 1: usdS(sw.suma_individual), length: 7, _cls: 'hl' }, ['Interacción entre grupos', usdS(sw.interaccion), '', '', '', '', 'Aparece solo cuando los grupos cambian juntos'],
        ['Diferencia total', usdS(sw.total), '', '', '', '', `De ${usd(sw.ext_base)} en C a ${usd(sw.ext_destino)} en ${sw.destino}`]].map(f => Array.isArray(f) ? f : Array.from({ length: 7 }, (_, k) => f[k] ?? '')),
      { num: [1, 2, 3], caption: `Cada fila: plan C con las decisiones del grupo tomadas de ${sw.destino}` }));
    const orden = [...sw.efectos].sort((a, b) => Math.abs(b.ext) - Math.abs(a.ext)), g1 = orden[0], g2 = orden[1];
    const parte = x => pct(Math.abs(x) / Math.max(1, Math.abs(sw.total)), 0);
    const txt = `De ${usd(sw.ext_base)} en C a ${usd(sw.ext_destino)} en ${sw.destino}. El grupo que más pesa por sí solo es ${g1.nombre.toLowerCase()}, con ${usdS(g1.ext)} (${parte(g1.ext)} de la diferencia); le sigue ${g2.nombre.toLowerCase()}, con ${usdS(g2.ext)}. `
      + (Math.abs(sw.interaccion) > 0.25 * Math.abs(sw.total) ? `Una parte grande, ${usdS(sw.interaccion)}, aparece solo cuando todos los grupos cambian juntos: el máximo déficit se corre de ${D.causal.contable[par].mes_X_txt} a ${D.causal.contable[par].mes_Y_txt}.` : `La interacción entre grupos es de ${usdS(sw.interaccion)}.`);
    w.append(h('p', {}, txt));
    // factor por factor
    w.append(h('h3', { style: 'margin-top:24px' }, 'Factor por factor'));
    const det = h('div');
    w.append(pestañas(sw.efectos.map(e => [e.grupo, e.nombre]), g => factor(det, D, par, g), sw.efectos[0].grupo), det);
    factor(det, D, par, sw.efectos[0].grupo);
  };
  pinta();
}
const GACT = { pollos_y_ventas: ['POC', 'POB', 'PD', 'PD2', 'PV'], cerdos_y_chacinados: ['CEC', 'CEK', 'CEE', 'CEB', 'LEC', 'CHP', 'CHL', 'CHC'], lecheria: ['VAB', 'VAK', 'VAS', 'VAKr', 'VASr', 'QUE'], guadua: ['GUR', 'GUL', 'GUB', 'PRE'], tilapia: ['TIL'], agua: [], cultivos: ['ARR', 'FRU', 'LEG', 'MAN', 'MIE', 'MNI', 'MZB', 'MZP', 'PLA', 'HUE', 'CAF', 'CAC', 'GAP'] };
const GOBRAS = { pollos_y_ventas: [], cerdos_y_chacinados: ['SIT2', 'SALA'], lecheria: ['LAC'], guadua: ['PRES'], tilapia: [], agua: ['POZO2', 'POZO3', 'ALB', 'RES1', 'RES2', 'TEC'], cultivos: ['TOS', 'BEN', 'EXT', 'VIV', 'RIE'] };
const POR_QUE = { pollos_y_ventas: 'Los pollos son el 60 % de la facturación y cada sección de galpón se paga con ventas. La venta por pedidos crece con la producción.', cerdos_y_chacinados: 'La granja porcina comercial necesita un segundo sitio y su plataforma. Los chacinados usan cerdo propio.', lecheria: 'Los vientres se compran al inicio y el rodeo crece por retención.', guadua: 'La plantación tarda cuatro años en dar caña y el preservado espera esa caña.', tilapia: 'Los estanques se excavan en el bajo y se llenan con lluvia y escorrentía.', agua: 'Las obras de agua acompañan el crecimiento de la demanda de seca.', cultivos: 'Los cultivos abastecen la casa y dan maíz para el alimento.' };
function factor(el, D, par, g) {
  const X = 'C', Y = par === 'CA' ? 'A' : 'D', sw = D.causal.swaps[par].efectos.find(e => e.grupo === g);
  const acts = GACT[g], obras = GOBRAS[g];
  const invG = i => D.impl[i].partidas.filter(p => acts.includes(p.k) || obras.includes(p.k));
  const tot = (i, f) => sum(invG(i).map(p => sum(f(p))));
  const porAnio = i => D.meta.anios.slice(0, 10).map((_, y) => sum(invG(i).map(p => p.v[y])));
  const ly = (i, a, y) => (D.impl[i].Ly[a] || [])[y - A0] || 0;
  const nomA = a => ((D.actividades.find(x => x.a === a) || {}).n || '').toLowerCase();
  const prod = i => acts.filter(a => D.impl[i].econ_act[a]).slice(0, 3).map(a => { const e = D.impl[i].econ_act[a]; return `${nomA(a)}: ${[2028, 2030, 2032].map(y => fmt(e.anual.fisico[y - A0] || 0)).join(' / ')} ${e.unidad_fisica}`; }).join('; ') || 'sin producción en esos años';
  const vg = { pollos_y_ventas: 'pollos', cerdos_y_chacinados: 'cerdos', lecheria: 'lecheria', guadua: 'guadua', tilapia: 'tilapia', cultivos: 'cultivos' }[g];
  const ventas5 = i => vg ? sum((D.impl[i].ventas_grupo[vg] || []).slice(0, 5)) + (g === 'cerdos_y_chacinados' ? sum((D.impl[i].ventas_grupo.chacinados || []).slice(0, 5)) : 0) : 0;
  const jor = i => sum(acts.filter(a => D.impl[i].econ_act[a]).map(a => D.impl[i].econ_act[a].reg.jornales));
  const deps = D.instalaciones.filter(x => x.req && x.req.some(a => acts.includes(a))).map(x => x.n);
  el.innerHTML = '';
  el.append(h('dl', { class: 'kv' },
    h('dt', {}, '1. Qué decisión cambia'), h('dd', {}, `Inversión del grupo por año (2027 a 2036). C: ${porAnio(X).map(v => fmt(v / 1000)).join(' · ')} mil. ${Y}: ${porAnio(Y).map(v => fmt(v / 1000)).join(' · ')} mil.`),
    h('dt', {}, '2. Por qué cambia'), h('dd', {}, POR_QUE[g] + (Y === 'A' ? ' Con menos efectivo, A espera los excedentes para cada paso.' : ' Sin límite de efectivo, D adelanta lo que el modelo considera rentable.')),
    h('dt', {}, '3. Infraestructura afectada'), h('dd', {}, [...new Set(invG(X).concat(invG(Y)).map(p => p.n))].join('; ') || 'ninguna'),
    h('dt', {}, '4. Cuánto cuesta'), h('dd', {}, `C ${usd(tot(X, p => p.v))}; ${Y} ${usd(tot(Y, p => p.v))} en 20 años`),
    h('dt', {}, '5. Cuándo se ejecuta'), h('dd', {}, `C concentra el ${pct(sum(porAnio(X).slice(0, 3)) / Math.max(1, sum(porAnio(X))), 0)} en 2027-2029; ${Y} el ${pct(sum(porAnio(Y).slice(0, 3)) / Math.max(1, sum(porAnio(Y))), 0)}`),
    h('dt', {}, '6. Qué producción permite'), h('dd', {}, `Niveles en 2028 / 2030 / 2032. C: ${prod(X)}. ${Y}: ${prod(Y)}`),
    h('dt', {}, '7. Qué ingresos genera'), h('dd', {}, vg ? `Ventas del grupo 2027-2031: C ${usd(ventas5(X))}; ${Y} ${usd(ventas5(Y))}` : 'Sin ventas propias: abastece a otras actividades'),
    h('dt', {}, '8. Efectivo inmovilizado'), h('dd', {}, `Capital de trabajo del grupo: C ${usd(tot(X, p => p.ct))}; ${Y} ${usd(tot(Y, p => p.ct))}`),
    h('dt', {}, '9. Empleo'), h('dd', {}, `${fmt(jor(X))} jornales por año en régimen en C; ${fmt(jor(Y))} en ${Y}`),
    h('dt', {}, '10. Qué depende de este grupo'), h('dd', {}, deps.join('; ') || 'Ninguna instalación fija'),
    h('dt', {}, '11. Adelanto o retraso'), h('dd', {}, `Con solo este cambio, C llega al 60 % en ${sw.a60 || 'ningún año'} (en lugar de ${D.impl.C.resumen.anio60}) y a plena producción en ${sw.madura}`),
    h('dt', {}, '12. Resultado final'), h('dd', {}, `Efectivo externo ${usdS(sw.ext)}; aporte en régimen ${usdS(sw.aporte)}; valor actual ${usdS(sw.van)}`)));
}

// ------------------------------------------------------------------ 13.7 plazos
function plazos(main, D) {
  const filas = [];
  const acts = D.actividades.filter(a => ['POC', 'CEK', 'CEC', 'TIL', 'VAK', 'VAS', 'QUE', 'CHP', 'PRE', 'GUL', 'PD', 'PD2', 'CAC', 'CAF'].includes(a.a));
  acts.forEach(a => {
    const v = IMPLS.map(i => a.por_impl[i] ? `${a.por_impl[i].inicio} a ${a.por_impl[i].pleno}` : 'no la incluye');
    const pC = a.por_impl.C && a.por_impl.C.pleno, pD = a.por_impl.D && a.por_impl.D.pleno, pA = a.por_impl.A && a.por_impl.A.pleno;
    let causa = 'Igual en las cuatro.';
    if (pA && pC && pA > pC) causa = `A espera ${pA - pC} año${pA - pC > 1 ? 's' : ''} más por falta de efectivo.`;
    if (pD && pC && pD < pC) causa += ` D lo adelanta ${pC - pD} año${pC - pD > 1 ? 's' : ''} con más efectivo.`;
    if (pD && pC && pD === pC && pA && pA === pC) causa = ['GUL', 'PRE'].includes(a.a) ? 'No depende del dinero: la guadua tarda cuatro años en dar caña.' : ['VAK', 'VAS', 'QUE'].includes(a.a) ? 'No depende del dinero: el rodeo crece por retención.' : 'No depende del dinero en estas implementaciones.';
    if (a.a === 'CEK') causa += ' Además depende del segundo sitio y de Agrocalidad.';
    if (a.a === 'TIL') causa += ' Además depende de la prueba de infiltración.';
    filas.push([a.n, ...v, causa]);
  });
  main.append(seccion('Por qué una implementación llega antes que otra', 'Inicio y plena producción de cada actividad. La última columna separa las demoras por falta de efectivo de las que no se resuelven con más dinero.',
    tabla(['Actividad', 'A', 'B', 'C', 'D', 'Causa de la diferencia'], filas),
    nota('Ruta crítica derivada de las dependencias del modelo: respuesta de Agrocalidad → sitio de granjas y camino → primera sección de galpón → primeros lotes y ventas → ampliaciones con excedentes. La guadua (cuatro años), la retención de vaquillonas y la prueba de infiltración corren en paralelo y no se aceleran con dinero.')));
}

// ------------------------------------------------------------------ 13.8 método constructivo aislado
function metodo(main, D) {
  const w = h('div');
  D.metiso.forEach(m => {
    w.append(tabla(['Paso', 'Efectivo externo', 'Valor actual', 'Año del 60 %', 'Plena producción', 'Inversión a 10 años'], m.pasos.map(p => [p.paso, usd(p.ext), usd(p.van), p.a60 || 'no llega', p.madura, usd(p.inv10)]),
      { num: [1, 2, 5], caption: `Mismo tope nominal de USD ${fmt(m.tope)}` }));
    w.append(tabla(['Efecto', 'Efectivo externo', 'Valor actual'], [['Costo de la obra por m² (caña guadua y jornales de la Orden)', usdS(m.efectos.obra), usdS(m.efectos.obra_van)], ['Equipo según el presupuesto desagregado', usdS(m.efectos.equipo), usdS(m.efectos.equipo_van)],
      ['Calendario reoptimizado para galpón barato', usdS(m.efectos.calendario), usdS(m.efectos.calendario_van)], { 0: 'Total', 1: usdS(m.efectos.total), 2: usdS(m.efectos.obra_van + m.efectos.equipo_van + m.efectos.calendario_van), length: 3, _cls: 'hl' }].map(f => Array.isArray(f) ? f : Array.from({ length: 3 }, (_, k) => f[k] ?? '')), { num: [1, 2] }));
  });
  main.append(seccion('El efecto de la construcción con guadua, aislado', 'Para no atribuir todo al método, se comparan planes con el mismo tope nominal y se cambia una cosa por vez.', w,
    nota(`La obra de caña baja el efectivo externo entre ${usd(Math.min(...D.metiso.map(m => -m.efectos.obra)))} y ${usd(Math.max(...D.metiso.map(m => -m.efectos.obra)))}. El equipo baja porque el presupuesto desagregado da USD 7,23 por m² frente a USD 30 del presupuesto de referencia: es una corrección de presupuesto y no un efecto del método. Reoptimizar el calendario para el galpón barato sube el efectivo externo entre ${usd(Math.min(...D.metiso.map(m => m.efectos.calendario)))} y ${usd(Math.max(...D.metiso.map(m => m.efectos.calendario)))} porque adelanta secciones, a cambio de más valor actual. Todo depende de cotizaciones y del cálculo estructural.`, 'cond')));
}

// ------------------------------------------------------------------ 13.10 incremental
function incremental(main, D) {
  const filas = D.incremental.map(x => [`${x.de} → ${x.a}`, usdS(x.capital), usdS(x.aporte), usdS(x.ac10), usdS(x.van), x.adelanto60 > 0 ? `${x.adelanto60} año${x.adelanto60 > 1 ? 's' : ''} antes` : x.adelanto60 < 0 ? `${-x.adelanto60} años después` : 'igual',
    x.adelanto_madura > 0 ? `${x.adelanto_madura} antes` : x.adelanto_madura < 0 ? `${-x.adelanto_madura} después` : 'igual', fmt(x.empleo, 1), fmt(x.pollitos_27_30), x.recupero_txt, usdS(x.ext_p90)]);
  main.append(seccion('Qué obtiene la Orden al poner más capital', 'Cada fila compara una implementación con la siguiente. La recuperación es el mes en que la caja acumulada de la que invierte más vuelve a superar a la otra.',
    tabla(['Paso', 'Capital adicional', 'Aporte anual adicional', 'Aporte acumulado a 10 años', 'Valor actual adicional', '60 % del gasto', 'Plena producción', 'Puestos', 'Pollitos 2027-2030', 'Recupera el capital adicional', 'Capital adicional con precios −10 %'], filas, { num: [1, 2, 3, 4, 7, 8, 10] }),
    (() => { const ac = D.incremental.find(x => x.de === 'A' && x.a === 'C'), cd = D.incremental.find(x => x.de === 'C' && x.a === 'D');
      const ab = D.incremental.find(x => x.de === 'A' && x.a === 'B'), bc = D.incremental.find(x => x.de === 'B' && x.a === 'C');
      const adel = x => x.adelanto60 > 0 ? `adelantan el 60 % ${x.adelanto60} año${x.adelanto60 === 1 ? '' : 's'}` : 'no adelantan el 60 %';
      return nota(`De A a C, ${usd(ac.capital)} más ${adel(ac)}, suman ${usd(ac.van)} de valor actual y se recuperan en ${ac.recupero_txt}. De C a D, ${usd(cd.capital)} más ${adel(cd)} y suman ${usd(cd.van)} de valor actual: por encima de la recomendada, aportar más efectivo rinde poco. B necesita ${usd(bc.capital)} menos que C y suma más valor actual, siempre que se confirmen las cotizaciones y el cálculo estructural de la caña. Con precios 10 % más bajos todas necesitan más efectivo y D es la más expuesta.`); })()));
}

// ------------------------------------------------------------------ 13.11 conclusiones
function conclusiones(main, D) {
  const T = {
    A: ['Es la opción cuando la Orden quiere poner el menor efectivo con plazos razonables y acepta llegar al 60 % en {a60}. Con un tope todavía menor el ahorro es chico y el 60 % se atrasa tres años más.', 'Construye {sec30} secciones hasta 2030 y espera los excedentes para cada ampliación.', 'La explotación tarda más en vender a escala y su máximo déficit llega tarde, en {mes}. Para entonces las ventas ya compensan una parte de la inversión.', 'Riesgo: con precios 10 % más bajos su efectivo externo sube a {p90}.'],
    B: ['Es la opción si las cotizaciones y el cálculo estructural confirman el galpón de caña.', 'Construye con caña guadua y la cuadrilla de la Orden. El mismo programa de obras cuesta menos efectivo.', 'Hasta 2031 la caña sale del guadual existente o de compra: la plantación propia todavía no produce.', 'Riesgo: el presupuesto de caña es una hipótesis. Con precios 10 % más bajos su efectivo externo sube a {p90}.'],
    C: ['Es la opción recomendada con el presupuesto de referencia de galpones: llega al 60 % en {a60}.', 'Construye {sec30} secciones de galpón hasta 2030, la sala de chacinados en {sala} y el segundo sitio porcino en {sit2}, condicionado a Agrocalidad.', 'Su máximo déficit llega en {mes}. Después las ventas financian el resto del crecimiento.', 'Riesgo: con precios 10 % más bajos su efectivo externo sube a {p90}.'],
    D: ['Es la opción si la Orden dispone del efectivo y quiere adelantar el crecimiento.', 'Construye {sec30} secciones de galpón hasta 2030 y el segundo sitio porcino en {sit2}.', 'Necesita {vecesC} veces el efectivo de C y llega al 60 % en {a60}.', 'Riesgo: es la más expuesta a una caída de precios. Con precios 10 % más bajos su efectivo externo sube a {p90}.']};
  const w = h('div', { class: 'grid g2' });
  IMPLS.forEach(i => {
    const r = D.impl[i].resumen, rep = s => s.replace('{a60}', r.anio60 || 'ningún año').replace('{mes}', mesTxt(r.mes_ext)).replace('{p90}', usd(D.grid[i].p90.ext))
      .replace('{sec30}', fmt(D.impl[i].fisico[3].secciones)).replace('{sala}', D.impl[i].fix.SALA || 'ningún año').replace('{sit2}', D.impl[i].fix.SIT2 || 'ningún año').replace('{vecesC}', fmt(r.ext / D.impl.C.resumen.ext, 1));
    w.append(h('div', { class: 'card', style: `border-left:6px solid ${IMPLCOL[i]}` }, h('h3', {}, tag(i), D.impl[i].nombre),
      h('dl', { class: 'kv' }, h('dt', {}, '¿Cuánto dinero necesita?'), h('dd', {}, usd(r.ext) + ' como máximo, en ' + mesTxt(r.mes_ext)),
        h('dt', {}, '¿Cuándo empieza a aportar?'), h('dd', {}, `Primer flujo anual positivo en ${r.primer_flujo}; primer excedente transferible en ${r.primer_transferible}`),
        h('dt', {}, '¿Cuándo llega al 60 %?'), h('dd', {}, r.anio60 || 'no llega en el horizonte'),
        h('dt', {}, '¿Qué produce al principio?'), h('dd', {}, `${fmt(D.impl[i].fisico[1].pollitos)} pollitos en 2028 y ${fmt(D.impl[i].fisico[3].pollitos)} en 2030`)),
      ...T[i].map(t => h('p', {}, rep(t)))));
  });
  main.append(seccion('Conclusión de cada alternativa', null, w));
}

// ------------------------------------------------------------------ variantes
function variantes(main, D) {
  const filas = D.variantes.filter(v => v.metodo !== 'guad_eq30').sort((a, b) => a.metodo.localeCompare(b.metodo) || a.ext - b.ext).map(v => [v.id, v.metodo === 'conv' ? 'Convencional' : 'Caña guadua', v.plan_desc, usd(v.ext), mesCorto(v.mes_ext), usd(v.aporte), usd(v.van), v.anio60 || 'no llega', v.madura]);
  const hist = D.historico.map(v => [v.id, usd(v.ext), usd(v.aporte), v.anio60 || 'no llega']);
  main.append(seccion('Variantes intermedias y controles históricos', 'Todas las corridas de la versión 13.2 con la unidad avícola de 3.240 m². Los topes nominales son los de la optimización original: el efectivo medido puede superarlos.',
    tabla(['Corrida', 'Construcción', 'Plan', 'Efectivo externo', 'Mes', 'Aporte', 'Valor actual', '60 %', 'Plena'], filas, { num: [3, 5, 6], ordenable: true }),
    h('details', { class: 'mas' }, h('summary', {}, 'Controles históricos de la versión 13 (antes de la optimización avícola)'), tabla(['Plan v13', 'Efectivo externo', 'Aporte', '60 %'], hist, { num: [1, 2] }))));
}
