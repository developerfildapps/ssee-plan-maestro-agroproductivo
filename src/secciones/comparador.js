import { h, fmt, usd, usdS, pct, state, setState, mesTxt, mesCorto, tabla, seccion, nota, sum, enlace } from '../util.js';
import { grafico, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS, tag, implCard, selectorComparacion } from './comun.js';

const A0 = 2027;
const cum = (a, m) => sum(a.slice(0, m));
const listaAnios = obj => Object.entries(obj).filter(([, y]) => y).sort((a, b) => a[1] - b[1]);
const pts = (a, b, d = 1) => `${b - a >= 0 ? '+' : '−'}${fmt(Math.abs(b - a) * 100, d)} puntos`;

export function render(main, ctx) {
  const { D } = ctx, P = D.definitivo.props, m = x => P[x].m;
  main.append(h('div', { class: 'eyebrow' }, 'Las propuestas'), h('h1', {}, 'Qué cambia entre A, B y C'));
  main.append(h('p', { class: 'lede' }, 'Las tres propuestas comparten el arranque de 2027, el método constructivo y la mayoría de las actividades. Más capital compra más escala en carnes y frutales, más empleo y más cobertura, con menor eficiencia económica. Esta sección muestra qué cambia físicamente y qué obtiene la Orden con cada tramo de capital.'));
  main.append(seccion('Compensaciones principales', null, h('ul', {},
    h('li', {}, `A tiene el mayor VAN económico: ${usd(m('A').e20)}, frente a ${usd(m('B').e20)} de B y ${usd(m('C').e20)} de C.`),
    h('li', {}, `De A a B el efectivo externo sube ${usd(m('B').ext - m('A').ext)}. La cobertura sube ${pts(m('A').cobT, m('B').cobT)}, el empleo ${fmt(m('B').emp - m('A').emp, 1)} puestos y la transferencia anual ${usd(m('B').treg - m('A').treg)}. El VAN económico baja ${usd(m('A').e20 - m('B').e20)}.`),
    h('li', {}, `De B a C el efectivo externo sube ${usd(m('C').ext - m('B').ext)} para una escala avícola mayor. La transferencia anual sube ${usd(m('C').treg - m('B').treg)}, el empleo ${fmt(m('C').emp - m('B').emp, 1)} puestos y la cobertura ${pts(m('B').cobT, m('C').cobT, 2)}. El VAN económico baja ${usd(m('B').e20 - m('C').e20)}.`),
    h('li', {}, 'Tener el mayor presupuesto no hace a C superior en todo: C compra empleo y escala, no rentabilidad. La elección depende de las prioridades de la Orden.'))));
  main.append(selectorComparacion(D, p => setState(p)));
  main.append(h('div', { class: 'implcards', style: 'margin-top:12px' }, ...IMPLS.map(i => { const c = implCard(D, i, () => setState({ impl: i })); if (!state.comp.includes(i)) c.style.opacity = .45; return c; })));
  main.append(nota('Las tres propuestas usan el mismo método constructivo: galpón de caña guadua condicionado al cálculo estructural, a la cotización y a la prueba de preservado. Si falta una condición, la sección se hace convencional solo cuando la caja la paga.', 'cond'));
  matriz(main, D);
  avicolaBC(main, D);
  detalle(main, D);
  incremental(main, D);
  caja(main, D);
  descomposicion(main, D);
  plazos(main, D);
  variantes(main, D);
  conclusiones(main, D);
}

function matriz(main, D) {
  const C = state.comp, R = state.ref;
  const fis = (i, y) => D.impl[i].fisico[y - A0];
  const primero = (i, f) => { const k = D.impl[i].fisico.findIndex(f); return k < 0 ? null : A0 + k; };
  const ult = i => D.impl[i].fisico[D.impl[i].fisico.length - 1], finalPollos = i => ult(i).galpon_m2;
  const NOBRA = Object.fromEntries(D.instalaciones.map(x => [x.k, x.n]));
  const F = D.definitivo, M = i => F.props[i].m, dif = a => F.diferencias.actividades.find(x => x.a === a) || {};
  const act = (a, i, u) => { const x = dif(a)[i]; return x ? `${fmt(x.final, 2)} ${u} desde ${x.inicio}` : 'no'; };
  const filas = [
    ['Presupuesto máximo', i => usd(D.impl[i].tope), i => D.impl[i].tope, 'Cada propuesta es la configuración seleccionada para su presupuesto.'],
    ['Método constructivo de galpones', i => D.impl[i].metodo_det.n, null, 'Las tres usan galpón de caña guadua condicionado. Si falta una condición, la sección se hace convencional solo cuando la caja la paga.'],
    ['Primer año con pollos', i => primero(i, f => f.pollitos > 0) || 'no', i => primero(i, f => f.pollitos > 0) || 9999, 'Las carnes esperan la caja de la caña y la contratación probada.'],
    ['Galpón en régimen', i => `${fmt(finalPollos(i))} m² en ${ult(i).secciones} secciones`, i => finalPollos(i), 'Es la única diferencia física entre B y C.'],
    ['Pollitos por año en régimen', i => fmt(ult(i).pollitos), i => ult(i).pollitos, ''],
    ['Cerdas madres', i => act('CEC', i, 'unidades de 10 madres'), i => (dif('CEC')[i] || {}).final || 0, 'B y C tienen más cerdas madres que A. Todos los cerdos salen de madres propias.'],
    ['Granja porcina comercial', i => D.impl[i].fix.SIT2 ? 'segundo sitio en ' + D.impl[i].fix.SIT2 : 'sin segundo sitio', i => D.impl[i].fix.SIT2 || 9999, 'Condicionada a ubicar el sitio y a la respuesta de Agrocalidad.'],
    ['Cerdos terminados por año en régimen', i => fmt(ult(i).cerdos), i => ult(i).cerdos, ''],
    ['Guadua en régimen', i => fmt(ult(i).guadua_ha, 2) + ' ha', i => ult(i).guadua_ha, 'Igual en las tres: riberas, laderas fuertes y bajo.'],
    ['Planta de preservado', i => D.impl[i].fix.PRES || 'no se construye', i => D.impl[i].fix.PRES || 9999, 'Condicionada a un contrato de compra de caña.'],
    ['Frutales', i => act('FRU', i, 'ha'), i => (dif('FRU')[i] || {}).final || 0, 'B y C plantan más frutales y empiezan en 2029.'],
    ['Cacao con riego', i => act('CAC', i, 'ha'), i => (dif('CAC')[i] || {}).final || 0, 'El cacao necesita agua de seca.'],
    ['Maní', i => act('MNI', i, 'ha'), i => (dif('MNI')[i] || {}).final || 0, 'Solo A produce maní para tostar.'],
    ['Tilapia', i => fmt(ult(i).tilapia_ha, 2) + ' ha', i => ult(i).tilapia_ha, 'Dos hectáreas fijas, condicionadas a la prueba de infiltración del bajo.'],
    ['Obras de agua', i => listaAnios(D.impl[i].wat).map(([k, y]) => `${(NOBRA[k] || k).split(',')[0].split(' (')[0]} en ${y}`).join('<br>'), i => sum(listaAnios(D.impl[i].wat).map(([, y]) => y)), 'B y C adelantan los reservorios y la cosecha de lluvia por el riego de frutales y cacao.'],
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
  main.append(seccion('Qué cambia y qué permanece igual', 'Cada fila sale del plan de cada propuesta. Las filas grises son iguales en las propuestas elegidas. Las escalas son las de régimen.', h('div', { class: 'fila' }, c1, c2), w));
  pintar();
}

// ------------------------------------------------------------------ B frente a C: la escala avícola
function avicolaBC(main, D) {
  const a = D.actividades.find(x => x.a === 'POC'), P = D.definitivo.props, ult = x => D.impl[x].fisico[D.impl[x].fisico.length - 1];
  const r = x => a.por_impl[x].reg, pr = x => (a.por_impl[x].produccion_reg || {}).pollo || 0;
  const filas = [
    ['Secciones de galpón de 360 m²', x => ult(x).secciones, 0], ['Superficie de galpón instalada (m²)', x => ult(x).galpon_construido_m2, 0], ['Pollitos ingresados por año', x => r(x).fisico, 0],
    ['Pollo en canal producido (kg por año)', pr, 0], ['Maíz para el alimento (t por año)', x => r(x).maiz_kg / 1000, 1], ['Jornales de la unidad avícola por año', x => r(x).jornales, 0],
    ['Personal equivalente de la unidad avícola (puestos)', x => r(x).jornales / 250, 1], ['Inversión en la unidad avícola (USD)', x => a.por_impl[x].inversion, 0],
    ['Facturación de pollo (USD por año)', x => r(x).facturacion, 0], ['Margen directo del pollo (USD por año)', x => r(x).margen, 0]];
  const ind = [['Efectivo externo', 'ext', 'usd'], ['Transferencia anual', 'treg', 'usd'], ['Empleo remunerado (puestos)', 'emp', 'n1'], ['VAN económico', 'e20', 'usd'], ['Cobertura institucional', 'cobT', 'pct'], ['Pico de jornales contratados por mes', 'hpico', 'n0']];
  const v = (f, x) => f === 'usd' ? usd(x) : f === 'pct' ? pct(x, 2) : fmt(x, f === 'n1' ? 1 : 0);
  const d = (f, x) => f === 'usd' ? usdS(x) : f === 'pct' ? `${x >= 0 ? '+' : '−'}${fmt(Math.abs(x) * 100, 2)} puntos` : `${x >= 0 ? '+' : '−'}${fmt(Math.abs(x), f === 'n1' ? 1 : 0)}`;
  main.append(seccion('B frente a C: la escala avícola', 'Fuera de los pollos y su red comercial, B y C son iguales: mismas actividades, superficies, obras y calendario. C agrega galpones y pollos desde 2040. Régimen, promedio de 2042 a 2051.',
    tabla(['Unidad avícola', 'A', 'B', 'C', 'C − B'], filas.map(([n, f, dd]) => [n, ...['A', 'B', 'C'].map(x => fmt(f(x), dd)), `${f('C') - f('B') >= 0 ? '+' : '−'}${fmt(Math.abs(f('C') - f('B')), dd)}`]), { num: [1, 2, 3, 4] }),
    tabla(['Resultado', 'B', 'C', 'C − B'], ind.map(([n, k, f]) => [n, v(f, P.B.m[k]), v(f, P.C.m[k]), d(f, P.C.m[k] - P.B.m[k])]), { num: [1, 2, 3] }),
    nota(`El tramo de B a C compra ${fmt(ult('C').secciones - ult('B').secciones)} secciones más y ${fmt(r('C').fisico - r('B').fisico)} pollitos más por año. La transferencia anual sube ${usd(P.C.m.treg - P.B.m.treg)} y el VAN económico baja ${usd(P.B.m.e20 - P.C.m.e20)}: el margen del pollo adicional casi no paga su inversión, su capital de trabajo y su personal. Riesgo adicional: C debe colocar ${fmt(pr('C') - pr('B'))} kg más de pollo por año sin compradores confirmados y necesita hasta ${fmt(P.C.m.hpico)} jornales contratados por mes, frente a ${fmt(P.B.m.hpico)} de B.`, 'alerta')));
}

// ------------------------------------------------------------------ detalle por actividad, obra y grupo de decisiones
function detalle(main, D) {
  const X = D.definitivo.diferencias, est = s => s === null || s === undefined ? 'no aplica' : s;
  const celda = (a, x) => a[x] ? `${fmt(a[x].final, 2)} desde ${a[x].inicio}` : 'no';
  const sw = X.swaps, filaSw = r => [r.n, usdS(r.ext), usdS(r.e20), usdS(r.treg), `${r.cobT >= 0 ? '+' : '−'}${fmt(Math.abs(r.cobT) * 100, 2)} puntos`];
  main.append(seccion('Detalle por actividad, obra y grupo de decisiones', 'Escala de régimen y año de inicio de cada actividad, año de cada obra, y el efecto de cada grupo de decisiones medido por separado.',
    h('details', { class: 'mas' }, h('summary', {}, 'Actividades y obras de cada propuesta'),
      tabla(['Actividad', 'Unidad', 'A', 'B', 'Estado de B frente a A', 'C', 'Estado de C frente a A'], X.actividades.map(a => [a.n, a.u, celda(a, 'A'), celda(a, 'B'), est(a.B_vs_A), celda(a, 'C'), est(a.C_vs_A)]), { cls: 'densa' }),
      tabla(['Obra', 'Costo', 'A', 'B', 'C'], X.obras.map(o => [o.n, usd(o.c), o.A || 'no', o.B || 'no', o.C || 'no']), { num: [1], cls: 'densa' }),
      nota('Locales propios: ' + IMPLS.map(x => `${x}: ${Object.entries(X.locales[x]).map(([l, y]) => `${X.locales_n[l] || l} en ${y}`).join(', ') || 'ninguno'}`).join('; ') + '.')),
    h('details', { class: 'mas' }, h('summary', {}, 'Qué grupo de decisiones explica cada diferencia'),
      h('p', {}, 'Cada fila toma el plan de C y reemplaza solo las decisiones de un grupo por las de A o de B. La última fila es la diferencia completa. Lo que no suman las filas aparece cuando los grupos cambian juntos.'),
      ...['CA', 'CB'].map(p => h('div', {}, h('h3', {}, `De C a ${sw[p].destino}`), tabla(['Grupo reemplazado', 'Efectivo externo', 'VAN económico', 'Transferencia anual', 'Cobertura'],
        [...sw[p].filas.filter(r => r.ext || r.e20 || r.treg).map(filaSw), filaSw({ ...sw[p].total, n: `Diferencia completa de C a ${sw[p].destino}` })], { num: [1, 2, 3, 4] }))))));
}

// ------------------------------------------------------------------ qué obtiene la Orden con cada tramo de capital
function incremental(main, D) {
  const P = D.definitivo.props, m = x => P[x].m;
  const pasos = [['A', 'B'], ['B', 'C'], ['A', 'C']];
  const filas = pasos.map(([a, b]) => { const x = D.incremental.find(z => z.de === a && z.a === b) || {};
    return [`${a} → ${b}`, usdS(m(b).ext - m(a).ext), usdS(m(b).treg - m(a).treg), usdS(m(b).apT - m(a).apT), `${m(b).cobT - m(a).cobT >= 0 ? '+' : '−'}${fmt(Math.abs(m(b).cobT - m(a).cobT) * 100, 2)} puntos`,
      `${m(b).emp - m(a).emp >= 0 ? '+' : '−'}${fmt(Math.abs(m(b).emp - m(a).emp), 1)}`, usdS(m(b).e20 - m(a).e20), usdS(m(b).bind - m(a).bind), x.recupero_txt || 'no medido']; });
  main.append(seccion('Qué obtiene la Orden con cada tramo de capital', 'Cada fila compara una propuesta con otra. La recuperación es el mes en que la caja acumulada de la que invierte más vuelve a superar a la otra.',
    tabla(['Tramo', 'Efectivo externo adicional', 'Transferencia anual adicional', 'Contribución institucional adicional', 'Cobertura', 'Empleo', 'VAN económico', 'Beneficio institucional neto descontado', 'Recupera el capital adicional'], filas, { num: [1, 2, 3, 4, 5, 6, 7] })));
}

// ------------------------------------------------------------------ método constructivo
function variantes(main, D) {
  const V = D.definitivo.variantes, NM = [['mixto', 'Guadua condicionada (la propuesta)'], ['convencional', 'Todo convencional'], ['guadua', 'Todo de caña guadua']];
  main.append(seccion('Método constructivo del galpón', 'Las tres propuestas con el plan sin cambios y tres métodos de construcción. La caña de obra se compra hasta 2030 y desde 2031 sale de la plantación propia sin contarse como venta.',
    tabla(['Método', ...IMPLS.map(x => `${x}: efectivo externo / VAN económico`)], NM.map(([k, n]) => [n, ...IMPLS.map(x => V[x][k] ? `${usd(V[x][k].ext)} / ${usd(V[x][k].e20)}${V[x][k].ext > D.impl[x].tope ? ' · pasa el presupuesto' : ''}` : 'no medido')]), {}),
    nota('Con todo el galpón convencional las tres propuestas pasan su presupuesto con el plan fijo: cada sección se construye solo cuando la caja la paga. El presupuesto de caña no tiene cotización y queda condicionado.', 'alerta')));
}

// ------------------------------------------------------------------ caja mensual y mes seleccionado
function caja(main, D) {
  const el = h('div', { class: 'chart alto' }), panel = h('div');
  const minMes = i => { const a = D.impl[i].mensual.acumulado; let m = 0; a.forEach((v, k) => { if (v < a[m]) m = k; }); return m + 1; };
  let mes = minMes(state.ref);
  const sl = h('input', { type: 'range', min: 1, max: 300, value: mes, 'aria-label': 'Mes' }), out = h('output');
  main.append(seccion('La caja mes a mes', 'Caja acumulada de cada propuesta de 2027 a 2051, sin los aportes de la Orden. El punto más bajo es el déficit acumulado máximo. El efectivo externo suma un mes de egresos como reserva, por eso es mayor. Elegí un mes en el gráfico o con la barra para ver qué está pasando en la finca.', el,
    h('div', { class: 'fila' }, h('label', { class: 'ctrl', style: 'flex:1' }, 'Mes seleccionado ', out, sl)), panel));
  const meses = Array.from({ length: 300 }, (_, k) => mesCorto(k + 1));
  const ch = grafico(el, { aria: 'Caja acumulada mensual por propuesta', xAxis: { type: 'category', data: meses }, yAxis: ejeUSD(), dataZoom: [{ type: 'inside', start: 0, end: 50 }, { type: 'slider', start: 0, end: 50, height: 18 }],
    series: state.comp.map(i => ({ name: `${i} · ${D.impl[i].corto}`, type: 'line', symbol: 'none', color: IMPLCOL[i], data: D.impl[i].mensual.acumulado,
      markPoint: { symbolSize: 40, data: [{ coord: [minMes(i) - 1, Math.min(...D.impl[i].mensual.acumulado)], value: 'mín.' }] } })) });
  const pinta = m => {
    mes = m; sl.value = m; out.textContent = mesTxt(m);
    ch.setOption({ series: state.comp.map(() => ({ markLine: { symbol: 'none', data: [{ xAxis: m - 1 }], lineStyle: { color: '#9b3b2f' } } })) });
    const y = Math.min(2051, A0 + Math.floor((m - 1) / 12));
    const filas = state.comp.map(i => {
      const d = D.impl[i], f = d.fisico[y - A0], M = d.mensual;
      const obras = [...Object.entries(d.fix), ...Object.entries(d.wat)].filter(([, a]) => a && a <= y).length;
      return [`${i} · ${d.corto}`, `${fmt(f.galpon_m2)} m² · ${fmt(f.pollitos)} pollitos/año`, `${fmt(f.cerdos)} cerdos · ${fmt(f.tilapia_ha, 1)} ha de tilapia · ${fmt(f.guadua_ha, 1)} ha de guadua`, fmt(obras),
        usd(-cum(M.inversion_fija, m) - cum(M.reposicion, m)), usd(-cum(M.capital_trabajo, m)), usd(cum(M.ventas, m)), usd(-cum(M.costos, m) - cum(M.mano_obra_estructura, m)), usd(cum(M.total, m))];
    });
    panel.innerHTML = '';
    panel.append(tabla(['Propuesta', 'Pollos', 'Cerdos, tilapia y guadua', 'Obras hechas', 'Inversión acumulada', 'Capital de trabajo', 'Ventas cobradas', 'Costos pagados', 'Caja acumulada'], filas, { num: [3, 4, 5, 6, 7, 8], caption: `Estado en ${mesTxt(m)} (las escalas son las del año ${y})` }));
  };
  sl.addEventListener('input', () => pinta(+sl.value));
  ch.on('click', p => pinta(p.dataIndex + 1));
  pinta(mes);
}

// ------------------------------------------------------------------ financiación de la inversión
function descomposicion(main, D) {
  const i = state.impl, d = D.impl[i], M = d.mensual, r = d.resumen;
  const el = h('div', { class: 'chart alto' });
  const meses = Array.from({ length: 120 }, (_, k) => mesCorto(k + 1));
  const acc = k => { let s = 0; return M[k].slice(0, 120).map(v => (s += v)); };
  const inv10 = r.inv10, ext = r.ext, ext0 = -Math.min(...M.acumulado.slice(0, 120)), mMin = M.acumulado.indexOf(Math.min(...M.acumulado)) + 1;
  main.append(seccion(`Cómo se financia la inversión de la propuesta ${i}, 2027 a 2036`,
    `La propuesta ${i} invierte ${usd(inv10)} en sus primeros diez años, con reposiciones y capital de trabajo. La caja acumulada toca su punto más bajo, ${usd(-Math.min(...M.acumulado))}, en ${mesTxt(mMin)}. Con un mes de reserva la Orden aporta ${usd(ext)}. El resto de la inversión lo pagan las ventas de la propia explotación a medida que entran.`,
    el, nota('Cada área muestra un componente acumulado. Las ventas suben; la inversión, el capital de trabajo, los costos y la mano de obra bajan. La línea negra es la caja acumulada: su punto más bajo es el déficit acumulado máximo. Cada obra se paga según el calendario constructivo, en general en la estación seca anterior al año en que se usa.')));
  const comp = [['ventas', 'Ventas cobradas', '#3f7a5a'], ['inversion_fija', 'Inversión fija', '#8b5e3c'], ['capital_trabajo', 'Capital de trabajo', '#b8913a'], ['reposicion', 'Reposiciones', '#c48a4a'], ['costos', 'Costos operativos', '#9b3b2f'], ['mano_obra_estructura', 'Mano de obra contratada y estructura', '#5c6f82']];
  grafico(el, { aria: 'Componentes acumulados de la caja', xAxis: { type: 'category', data: meses }, yAxis: ejeUSD(),
    series: [...comp.map(([k, n, c]) => ({ name: n, type: 'line', stack: k === 'ventas' ? 'pos' : 'neg', areaStyle: { opacity: .55 }, symbol: 'none', lineStyle: { width: 0 }, color: c, data: acc(k) })),
      { name: 'Caja acumulada', type: 'line', symbol: 'none', color: '#111', lineStyle: { width: 3 }, data: M.acumulado.slice(0, 120) }] });
}

// ------------------------------------------------------------------ plazos
function plazos(main, D) {
  const filas = [];
  const acts = D.actividades.filter(a => ['POC', 'CEK', 'CEC', 'TIL', 'CHP', 'PRE', 'GUL', 'FRU', 'CAC', 'CAF'].includes(a.a));
  acts.forEach(a => {
    const v = IMPLS.map(i => a.por_impl[i] ? `${a.por_impl[i].inicio} a ${a.por_impl[i].pleno}` : 'no la incluye');
    const pC = a.por_impl.C && a.por_impl.C.pleno, pA = a.por_impl.A && a.por_impl.A.pleno;
    let causa = 'Igual en las tres.';
    if (pA && pC && pA > pC) causa = `A espera ${pA - pC} año${pA - pC > 1 ? 's' : ''} más por falta de efectivo.`;
    if (pA && pC && pA === pC) causa = ['GUL', 'PRE'].includes(a.a) ? 'No depende del dinero: la guadua tarda cuatro años en dar caña.' : 'No depende del dinero en estas propuestas.';
    if (a.a === 'CEK') causa += ' Además depende del segundo sitio y de Agrocalidad.';
    if (a.a === 'TIL') causa += ' Además depende de la prueba de infiltración.';
    filas.push([a.n, ...v, causa]);
  });
  main.append(seccion('Por qué una propuesta llega antes que otra', 'Inicio y plena producción de cada actividad. La última columna separa las demoras por falta de efectivo de las que no se resuelven con más dinero.',
    tabla(['Actividad', ...IMPLS, 'Causa de la diferencia'], filas),
    nota('Ruta crítica: respuesta de Agrocalidad → sitio de granjas y camino → primera sección de galpón → primeros lotes y ventas → ampliaciones con excedentes. La guadua, que tarda cuatro años en dar caña, y la prueba de infiltración corren en paralelo y no se aceleran con dinero.')));
}

// ------------------------------------------------------------------ conclusiones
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
  main.append(seccion('Conclusión de cada propuesta', null, w));
}

