import { h, fmt, usd, usdS, pct, state, setState, mesTxt, mesCorto, tabla, seccion, nota, pestañas, sum, enlace, $ } from '../util.js';
import { grafico, cascada, ejeUSD, IMPLCOL, COL } from '../charts.js';
import { IMPLS, tag, implCard, selectorComparacion } from './comun.js';

const A0 = 2027;
const cum = (a, m) => sum(a.slice(0, m));
const listaAnios = obj => Object.entries(obj).filter(([, y]) => y).sort((a, b) => a[1] - b[1]);

export function render(main, ctx) {
  const { D } = ctx;
  main.append(h('div', { class: 'eyebrow' }, 'Comparador central'), h('h1', {}, 'Diferencias de capital, plazos y resultados'));
  main.append(h('p', { class: 'lede' }, 'Cada propuesta se armó con su propio presupuesto de efectivo externo. Difieren en el ritmo de las obras, en la escala de algunas actividades y en la red comercial. Esta sección muestra las diferencias y sus causas con las corridas del modelo.'));
  main.append(selectorComparacion(D, p => setState(p)));
  main.append(h('div', { class: 'implcards', style: 'margin-top:12px' }, ...IMPLS.map(i => { const c = implCard(D, i, () => setState({ impl: i })); if (!state.comp.includes(i)) c.style.opacity = .45; return c; })));
  main.append(nota('A y C son el mismo método de construcción con distinto ritmo de financiación. B cambia el método: galpones de caña guadua con mano de obra de la Orden, todavía condicionados a cotizaciones y cálculo estructural.', 'cond'));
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
  const F = D.definitivo, M = i => F.props[i].m, dif = a => F.diferencias.actividades.find(x => x.a === a) || {};
  const act = (a, i, u) => { const x = dif(a)[i]; return x ? `${fmt(x.final, 2)} ${u} desde ${x.inicio}` : 'no'; };
  const filas = [
    ['Presupuesto máximo', i => usd(D.impl[i].tope), i => D.impl[i].tope, 'Cada propuesta es la configuración seleccionada para su presupuesto.'],
    ['Método constructivo de galpones', i => D.impl[i].metodo_det.n, null, 'Las tres usan galpón de caña guadua condicionado. Si falta una condición, la sección se hace convencional solo cuando la caja la paga.'],
    ['Primer año con pollos', i => primero(i, f => f.pollitos > 0) || 'no', i => primero(i, f => f.pollitos > 0) || 9999, 'Las carnes esperan la caja de la caña y la contratación probada.'],
    ['Galpón en régimen', i => `${fmt(finalPollos(i))} m² en ${fis(i, 2046).secciones} secciones`, i => finalPollos(i), 'Es la única diferencia física entre B y C.'],
    ['Pollitos por año en régimen', i => fmt(fis(i, 2046).pollitos), i => fis(i, 2046).pollitos, ''],
    ['Cerdas madres', i => act('CEC', i, 'unidades de 10 madres'), i => (dif('CEC')[i] || {}).final || 0, 'B y C tienen más cerdas madres que A. Todos los cerdos salen de madres propias.'],
    ['Granja porcina comercial', i => D.impl[i].fix.SIT2 ? 'segundo sitio en ' + D.impl[i].fix.SIT2 : 'sin segundo sitio', i => D.impl[i].fix.SIT2 || 9999, 'Condicionada a ubicar el sitio y a la respuesta de Agrocalidad.'],
    ['Cerdos terminados en 2046', i => fmt(fis(i, 2046).cerdos), i => fis(i, 2046).cerdos, ''],
    ['Guadua en régimen', i => fmt(fis(i, 2046).guadua_ha, 2) + ' ha', i => fis(i, 2046).guadua_ha, 'Igual en las tres: riberas, laderas fuertes y bajo.'],
    ['Planta de preservado', i => D.impl[i].fix.PRES || 'no se construye', i => D.impl[i].fix.PRES || 9999, 'Condicionada a un contrato de compra de caña.'],
    ['Frutales', i => act('FRU', i, 'ha'), i => (dif('FRU')[i] || {}).final || 0, 'B y C plantan más frutales y empiezan en 2029.'],
    ['Cacao con riego', i => act('CAC', i, 'ha'), i => (dif('CAC')[i] || {}).final || 0, 'El cacao necesita agua de seca.'],
    ['Maní', i => act('MNI', i, 'ha'), i => (dif('MNI')[i] || {}).final || 0, 'Solo A produce maní para tostar.'],
    ['Tilapia', i => fmt(fis(i, 2046).tilapia_ha, 2) + ' ha', i => fis(i, 2046).tilapia_ha, 'Dos hectáreas fijas, condicionadas a la prueba de infiltración del bajo.'],
    ['Obras de agua', i => listaAnios(D.impl[i].wat).map(([k, y]) => `${k} ${y}`).join(' · '), i => sum(listaAnios(D.impl[i].wat).map(([, y]) => y)), 'B y C adelantan los reservorios y la cosecha de lluvia por el riego de frutales y cacao.'],
    ['Locales propios', i => Object.entries(F.diferencias.locales[i]).map(([l, y]) => `${F.diferencias.locales_n[l] || l} ${y}`).join(' · ') || 'ninguno', i => Object.keys(F.diferencias.locales[i]).length, ''],
    ['Inversión de 2027', i => usd(D.impl[i].anual.inversion[0]), i => D.impl[i].anual.inversion[0], 'Es el primer desembolso de cada propuesta, con capital de trabajo.'],
    ['Aporte acumulado hasta 2031', i => usd(M(i).inj2031), i => M(i).inj2031, 'Capital comprometido antes de la planta de preservado.'],
    ['Efectivo externo con un mes de reserva', i => usd(M(i).ext), i => M(i).ext, 'Aportes de la Orden que cubren el déficit de la caja mensual acumulada y un mes de egresos.'],
    ['Presupuesto sin comprometer', i => usd(M(i).holgura), i => M(i).holgura, 'No se aporta por defecto.'],
    ['VAN económico', i => usd(M(i).e20), i => M(i).e20, 'A tiene el mayor VAN económico.'],
    ['VAN monetario de la explotación', i => usd(M(i).vancj), i => M(i).vancj, ''],
    ['Transferencia anual en régimen', i => usd(M(i).treg), i => M(i).treg, ''],
    ['Autoconsumo anual', i => usd(M(i).evit), i => M(i).evit, ''],
    ['Cobertura institucional', i => pct(M(i).cobT), i => M(i).cobT, 'B y C cubren más gasto a cambio de menor eficiencia económica.'],
    ['Transferencias todos los años desde', i => M(i).prims || 'no llega', i => M(i).prims || 9999, ''],
    ['Maduración', i => M(i).madur || 'no llega', i => M(i).madur || 9999, ''],
    ['Puestos remunerados en régimen', i => fmt(M(i).emp, 1), i => M(i).emp, 'B y C emplean más personas.'],
    ['Pico de jornales contratados por mes', i => fmt(M(i).hpico), i => M(i).hpico, 'Más de 400 jornales por mes exige verificar la oferta de personal.'],
    ['Facturación en régimen', i => usd(D.impl[i].resumen.ventas), i => D.impl[i].resumen.ventas, '']];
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
      const fila = [n, ...celdas, ...(verFact ? [iguales ? '<span class="nota">Igual en las propuestas elegidas.</span>' : exp] : [])];
      if (iguales) fila._cls = 'mute';
      fs.push(fila);
    });
    w.append(tabla(cols, fs, { caption: `Referencia: ${R} · ${D.impl[R].corto}. Las diferencias se miden contra la referencia.` }));
  };
  const c1 = h('label', { class: 'chip' }, h('input', { type: 'checkbox', onchange: e => { soloDif = e.target.checked; pintar(); } }), 'Mostrar solamente las diferencias');
  const c2 = h('label', { class: 'chip on' }, h('input', { type: 'checkbox', checked: true, onchange: e => { verFact = e.target.checked; pintar(); } }), 'Mostrar factores que explican la diferencia');
  main.append(seccion('Qué cambia y qué permanece igual', 'Cada fila sale de los planes del modelo. Las filas grises son iguales en las propuestas elegidas.', h('div', { class: 'fila' }, c1, c2), w));
  pintar();
}

// ------------------------------------------------------------------ 13.6 caja mensual y mes seleccionado
function caja(main, D) {
  const el = h('div', { class: 'chart alto' }), panel = h('div');
  let mes = D.impl[state.ref].resumen.mes_ext;
  const sl = h('input', { type: 'range', min: 1, max: 240, value: mes, 'aria-label': 'Mes' }), out = h('output');
  main.append(seccion('La caja mes a mes', 'Caja acumulada de cada propuesta. El punto más bajo es el efectivo externo que la Orden tiene que poner. Elegí un mes en el gráfico o con la barra para ver qué está pasando en la finca.', el,
    h('div', { class: 'fila' }, h('label', { class: 'ctrl', style: 'flex:1' }, 'Mes seleccionado ', out, sl)), panel));
  const meses = Array.from({ length: 240 }, (_, k) => mesCorto(k + 1));
  const ch = grafico(el, { aria: 'Caja acumulada mensual por propuesta', xAxis: { type: 'category', data: meses }, yAxis: ejeUSD(), dataZoom: [{ type: 'inside', start: 0, end: 50 }, { type: 'slider', start: 0, end: 50, height: 18 }],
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
    panel.append(tabla(['Propuesta', 'Pollos', 'Otros animales', 'Obras hechas', 'Inversión acumulada', 'Capital de trabajo', 'Ventas cobradas', 'Costos pagados', 'Caja acumulada'], filas, { num: [3, 4, 5, 6, 7, 8], caption: `Estado en ${mesTxt(m)} (las escalas son las del año ${y})` }));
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
  main.append(seccion(`De dónde sale cada dólar · propuesta ${i}`,
    `La propuesta ${i} invierte ${usd(inv10)} en diez años, con reposiciones y capital de trabajo. La Orden pone como máximo ${usd(ext)} en ${mesTxt(r.mes_ext)}. El resto, ${usd(inv10 - ext)}, lo pagan las ventas de la propia explotación a medida que entran.`,
    el, nota('Cada área muestra un componente acumulado. Las ventas suben; la inversión, el capital de trabajo, los costos y la mano de obra bajan. La línea negra es la caja acumulada: su punto más bajo es el efectivo externo. El modelo carga la inversión de cada año en el primer trimestre.')));
  const comp = [['ventas', 'Ventas cobradas', '#3f7a5a'], ['inversion_fija', 'Inversión fija', '#8b5e3c'], ['capital_trabajo', 'Capital de trabajo', '#b8913a'], ['reposicion', 'Reposiciones', '#c48a4a'], ['costos', 'Costos operativos', '#9b3b2f'], ['mano_obra_estructura', 'Mano de obra contratada y estructura', '#5c6f82']];
  grafico(el, { aria: 'Componentes acumulados de la caja', xAxis: { type: 'category', data: meses }, yAxis: ejeUSD(),
    series: [...comp.map(([k, n, c]) => ({ name: n, type: 'line', stack: k === 'ventas' ? 'pos' : 'neg', areaStyle: { opacity: .55 }, symbol: 'none', lineStyle: { width: 0 }, color: c, data: acc(k) })),
      { name: 'Caja acumulada', type: 'line', symbol: 'none', color: '#111', lineStyle: { width: 3 }, data: M.acumulado.slice(0, 120) }] });
}

// ------------------------------------------------------------------ 13.3 y 13.5 explorador causal
function causal(main, D) {
  const w = h('div'); let par = 'CA';
  main.append(seccion('Explorador causal', 'Dos maneras de explicar la diferencia de efectivo externo entre C y otra propuesta. La primera es contable y exacta. La segunda aísla grupos de decisiones con corridas controladas del modelo.',
    pestañas([['CA', 'Recomendada frente a mínimo efectivo'], ['CB', 'Recomendada frente a guadua']], id => { par = id; pinta(); }, par), w));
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
const POR_QUE = { pollos_y_ventas: 'Los pollos son la mayor parte de la facturación y cada sección de galpón se paga con ventas. La red comercial coloca el pollo según la capacidad de cada canal.', cerdos_y_chacinados: 'La granja porcina comercial necesita un segundo sitio y su plataforma. Los chacinados usan cerdo propio.', lecheria: 'Los vientres se compran al inicio y el rodeo crece por retención.', guadua: 'La plantación tarda cuatro años en dar caña y el preservado espera esa caña.', tilapia: 'Los estanques se excavan en el bajo y se llenan con lluvia y escorrentía.', agua: 'Las obras de agua acompañan el crecimiento de la demanda de seca.', cultivos: 'Los cultivos abastecen la casa y dan maíz para el alimento.' };
function factor(el, D, par, g) {
  const X = 'C', Y = 'A', sw = D.causal.swaps[par].efectos.find(e => e.grupo === g);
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
    h('dt', {}, '2. Por qué cambia'), h('dd', {}, POR_QUE[g] + ' A crece más despacio y espera los excedentes para cada paso.'),
    h('dt', {}, '3. Infraestructura afectada'), h('dd', {}, [...new Set(invG(X).concat(invG(Y)).map(p => p.n))].join('; ') || 'ninguna'),
    h('dt', {}, '4. Cuánto cuesta'), h('dd', {}, `C ${usd(tot(X, p => p.v))}; ${Y} ${usd(tot(Y, p => p.v))} en 20 años`),
    h('dt', {}, '5. Cuándo se ejecuta'), h('dd', {}, `C concentra el ${pct(sum(porAnio(X).slice(0, 3)) / Math.max(1, sum(porAnio(X))), 0)} en 2027-2029; ${Y} el ${pct(sum(porAnio(Y).slice(0, 3)) / Math.max(1, sum(porAnio(Y))), 0)}`),
    h('dt', {}, '6. Qué producción permite'), h('dd', {}, `Niveles en 2028 / 2030 / 2032. C: ${prod(X)}. ${Y}: ${prod(Y)}`),
    h('dt', {}, '7. Qué ingresos genera'), h('dd', {}, vg ? `Ventas del grupo 2027-2031: C ${usd(ventas5(X))}; ${Y} ${usd(ventas5(Y))}` : 'Sin ventas propias: abastece a otras actividades'),
    h('dt', {}, '8. Efectivo inmovilizado'), h('dd', {}, `Capital de trabajo del grupo: C ${usd(tot(X, p => p.ct))}; ${Y} ${usd(tot(Y, p => p.ct))}`),
    h('dt', {}, '9. Empleo'), h('dd', {}, `${fmt(jor(X))} jornales por año en régimen en C; ${fmt(jor(Y))} en ${Y}`),
    h('dt', {}, '10. Qué depende de este grupo'), h('dd', {}, deps.join('; ') || 'Ninguna instalación fija'),
    h('dt', {}, '11. Adelanto o retraso'), h('dd', {}, (sw.a60 ? `Con solo este cambio C llega al 60 % en ${sw.a60}` + (D.impl.C.resumen.anio60 ? ` en lugar de ${D.impl.C.resumen.anio60}` : '. Sin el cambio C no llega al 60 % en el horizonte') : (D.impl.C.resumen.anio60 ? `Con solo este cambio C deja de llegar al 60 %. Sin el cambio lo alcanzaba en ${D.impl.C.resumen.anio60}` : 'Con solo este cambio C sigue sin llegar al 60 % en el horizonte')) + `. La plena producción llega en ${sw.madura}.`),
    h('dt', {}, '12. Resultado final'), h('dd', {}, `Efectivo externo ${usdS(sw.ext)}; aporte en régimen ${usdS(sw.aporte)}; valor actual ${usdS(sw.van)}`)));
}

// ------------------------------------------------------------------ 13.7 plazos
function plazos(main, D) {
  const filas = [];
  const acts = D.actividades.filter(a => ['POC', 'CEK', 'CEC', 'TIL', 'VAK', 'VAS', 'QUE', 'CHP', 'PRE', 'GUL', 'PD', 'PD2', 'CAC', 'CAF'].includes(a.a));
  acts.forEach(a => {
    const v = IMPLS.map(i => a.por_impl[i] ? `${a.por_impl[i].inicio} a ${a.por_impl[i].pleno}` : 'no la incluye');
    const pC = a.por_impl.C && a.por_impl.C.pleno, pA = a.por_impl.A && a.por_impl.A.pleno;
    let causa = 'Igual en las tres.';
    if (pA && pC && pA > pC) causa = `A espera ${pA - pC} año${pA - pC > 1 ? 's' : ''} más por falta de efectivo.`;
    if (pA && pC && pA === pC) causa = ['GUL', 'PRE'].includes(a.a) ? 'No depende del dinero: la guadua tarda cuatro años en dar caña.' : ['VAK', 'VAS', 'QUE'].includes(a.a) ? 'No depende del dinero: el rodeo crece por retención.' : 'No depende del dinero en estas propuestas.';
    if (a.a === 'CEK') causa += ' Además depende del segundo sitio y de Agrocalidad.';
    if (a.a === 'TIL') causa += ' Además depende de la prueba de infiltración.';
    filas.push([a.n, ...v, causa]);
  });
  main.append(seccion('Por qué una propuesta llega antes que otra', 'Inicio y plena producción de cada actividad. La última columna separa las demoras por falta de efectivo de las que no se resuelven con más dinero.',
    tabla(['Actividad', ...IMPLS, 'Causa de la diferencia'], filas),
    nota('Ruta crítica derivada de las dependencias del modelo: respuesta de Agrocalidad → sitio de granjas y camino → primera sección de galpón → primeros lotes y ventas → ampliaciones con excedentes. La guadua (cuatro años), la retención de vaquillonas y la prueba de infiltración corren en paralelo y no se aceleran con dinero.')));
}

// ------------------------------------------------------------------ 13.8 método constructivo aislado
function metodo(main, D) {
  const w = h('div');
  D.metiso.forEach(m => {
    w.append(tabla(['Método', 'Efectivo externo', 'Valor actual del aporte', 'Año del 60 %', 'Plena producción', 'Inversión a 10 años'], m.pasos.map(p => [p.paso, usd(p.ext), usd(p.van), p.a60 || 'no llega', p.madura, usd(p.inv10)]),
      { num: [1, 2, 5], caption: `Propuesta ${m.impl}, tope de ${usd(m.tope)}` }));
    w.append(nota(m.efectos.guad_total === undefined ? `Mismo plan con galpón de caña guadua: efectivo externo ${usdS(m.efectos.obra)}, valor actual del aporte ${usdS(m.efectos.obra_van)}.`
      : `Frente a todo convencional, la guadua condicionada cambia el efectivo externo en ${usdS(m.efectos.obra)} y el valor actual del aporte en ${usdS(m.efectos.obra_van)}. Todo de guadua lo cambiaría en ${usdS(m.efectos.guad_total)} y ${usdS(m.efectos.guad_van)}.`));
  });
  main.append(seccion('El efecto de la construcción con guadua, aislado', 'Cada propuesta se valúa con su plan sin cambios con tres métodos: todo convencional, guadua condicionada desde 2028 (la propuesta) y todo de guadua. La caña de obra se compra hasta 2030 y desde 2031 sale de la plantación propia sin contarse como venta.', w,
    nota('El presupuesto de caña es una hipótesis: solo el cemento tiene precio publicado. La guadua queda condicionada a cotizaciones, cálculo estructural e inventario de caña.')));
}

// ------------------------------------------------------------------ 13.10 incremental
function incremental(main, D) {
  const filas = D.incremental.map(x => [`${x.de} → ${x.a}`, usdS(x.capital), usdS(x.aporte), usdS(x.ac10), usdS(x.van), x.adelanto60 > 0 ? `${x.adelanto60} año${x.adelanto60 > 1 ? 's' : ''} antes` : x.adelanto60 < 0 ? `${-x.adelanto60} años después` : 'igual',
    x.adelanto_madura > 0 ? `${x.adelanto_madura} antes` : x.adelanto_madura < 0 ? `${-x.adelanto_madura} después` : 'igual', fmt(x.empleo, 1), fmt(x.pollitos_27_30), x.recupero_txt, usdS(x.ext_p90)]);
  main.append(seccion('Qué obtiene la Orden al poner más capital', 'Cada fila compara una propuesta con la siguiente. La recuperación es el mes en que la caja acumulada de la que invierte más vuelve a superar a la otra.',
    tabla(['Paso', 'Capital adicional', 'Aporte anual adicional', 'Aporte acumulado a 10 años', 'Valor actual adicional', '60 % del gasto', 'Plena producción', 'Puestos', 'Pollitos 2027-2030', 'Recupera el capital adicional', 'Capital adicional con precios −10 %'], filas, { num: [1, 2, 3, 4, 7, 8, 10] }),
    (() => { const ab = D.incremental.find(x => x.de === 'A' && x.a === 'B'), bc = D.incremental.find(x => x.de === 'B' && x.a === 'C');
      const t = x => `De ${x.de} a ${x.a} el efectivo externo cambia ${usdS(x.capital)}, el aporte de régimen ${usdS(x.aporte)} por año y el valor actual del aporte ${usdS(x.van)}`;
      return nota(`${t(ab)}. ${t(bc)}. El detalle de qué compra cada tramo está en Proyecto definitivo.`); })()));
}

// ------------------------------------------------------------------ 13.11 conclusiones
function conclusiones(main, D) {
  const T0 = ['Presupuesto máximo de {tope}. Con un mes de reserva necesita {ext}.', 'Transfiere {treg} por año en régimen y cubre {cob} del gasto con transferencia y autoconsumo.', 'Con precios de venta 10 % más bajos y el mismo plan, su efectivo externo es {p90}.'];
  const T = Object.fromEntries(IMPLS.map(i => [i, [...T0, D.definitivo.comparacion.justifica[i]]]));
  const w = h('div', { class: 'grid g2' });
  IMPLS.forEach(i => {
    const r = D.impl[i].resumen, rep = s => s.replace('{a60}', r.anio60 || 'ningún año').replace('{mes}', mesTxt(r.mes_ext)).replace('{p90}', usd(D.grid[i].p90.ext))
      .replace('{sec30}', fmt(D.impl[i].fisico[3].secciones)).replace('{ext}', usd(r.ext)).replace('{aporte}', usd(r.aporte) + ' por año').replace('{sala}', D.impl[i].fix.SALA || 'ningún año').replace('{sit2}', D.impl[i].fix.SIT2 || 'ningún año').replace('{tope}', usd(D.impl[i].tope)).replace('{treg}', usd(r.treg)).replace('{cob}', pct(r.cobT));
    w.append(h('div', { class: 'card', style: `border-left:6px solid ${IMPLCOL[i]}` }, h('h3', {}, tag(i), D.impl[i].nombre),
      h('dl', { class: 'kv' }, h('dt', {}, 'Dinero necesario'), h('dd', {}, `${usd(r.ext)} con un mes de reserva; el déficit simple llega a ${usd(r.ext_sin_reserva)} en ${mesTxt(r.mes_ext)}`),
        h('dt', {}, 'Inicio de las transferencias'), h('dd', {}, `Primera transferencia en ${r.prim || 'ningún año'}; todos los años desde ${r.prims || 'ningún año'}`),
        h('dt', {}, 'Cobertura del 60 %'), h('dd', {}, `No. Le faltan ${usd(r.falta60)} por año`),
        h('dt', {}, 'Producción inicial'), h('dd', {}, `Cultivos, café, miel y huevos desde 2027; guadua desde 2028; tilapia desde ${(F_ => (F_.find(x => x.a === 'TIL') || {})[i] ? F_.find(x => x.a === 'TIL')[i].inicio : 'ningún año')(D.definitivo.diferencias.actividades)}; pollos desde ${D.impl[i].fisico.findIndex(f => f.pollitos > 0) >= 0 ? 2027 + D.impl[i].fisico.findIndex(f => f.pollitos > 0) : 'ningún año'}`)),
      ...T[i].map(t => h('p', {}, rep(t)))));
  });
  main.append(seccion('Conclusión de cada alternativa', null, w));
}

// ------------------------------------------------------------------ variantes
function variantes(main, D) {
  const filas = D.variantes.filter(v => v.metodo !== 'guad_eq30').sort((a, b) => a.metodo.localeCompare(b.metodo) || a.ext - b.ext).map(v => [v.id, ({ conv: 'Convencional', guad: 'Caña guadua', mixto: 'Guadua condicionada' })[v.metodo] || v.metodo, v.plan_desc, usd(v.ext), mesCorto(v.mes_ext), usd(v.aporte), usd(v.van), v.anio60 || 'no llega', v.madura]);
  main.append(seccion('Variantes de método constructivo', 'Las tres propuestas con su método y con los alternativos, plan sin cambios. El efectivo externo es el medido en la caja mensual.',
    tabla(['Corrida', 'Construcción', 'Plan', 'Efectivo externo', 'Mes', 'Aporte', 'Valor actual', '60 %', 'Plena'], filas, { num: [3, 5, 6], ordenable: true })));
}
