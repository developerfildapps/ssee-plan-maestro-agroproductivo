// Análisis compartidos de las tres estrategias: uso del territorio, trabajo con definiciones homogéneas y sensibilidades.
// Los accesos a los datos y los gráficos comparativos están en comparar.js.
import { h, s, fmt, usd, usdS, state, PROPS, COLP, nomLargo, bloque, tabla, prosa, seg, sum, MES3, marginal, TXT_UMBRAL, cifra } from '../util.js';
import { figura, scaleLinear, T } from '../graf.js';
import { cfgU, cfgClase, siguiendo, selectorCmp, FUENTE, tablaCmp, panelesTiempo, unir } from '../comparar.js';

const DIAS_MES = 250 / 12;
const minus = t => t.charAt(0).toLowerCase() + t.slice(1);
const usdM = (d, base) => marginal(d, base) ? (Math.abs(d) < 0.5 ? 'igual' : `${usdS(d)}, prácticamente igual`) : usdS(d);

// ---------------- uso del territorio de las tres estrategias
const CATC = { agricola: '#E2CC85', agroforestal: '#86A36F', forestal: '#B59A52', pecuaria: '#86B6D1', infraestructura: '#7A7F78' };
export function usoTerritorio(D) {
  const U = D.territorio.uso, R = D.territorio.resto, CN = D.territorio.categorias, cats = Object.keys(CN);
  const CL = D.territorio.clases, clases = Object.keys(CL).filter(c => !CL[c].anexo && CL[c].disponible > 0);
  const ADEF = D.actividades_def;
  const usadas = PROPS.map(p => U[p].usada), maxP = PROPS[usadas.indexOf(Math.max(...usadas))], minP = PROPS[usadas.indexOf(Math.min(...usadas))];
  const extra = h('div', { class: 'cifras tres' }, PROPS.map(p => cifra(`${fmt(U[p].usada, 2)} ha`, `En uso con ${p}`,
    `${fmt(100 * U[p].pct_predio, 1)} % del predio y ${fmt(100 * U[p].pct_clases, 1)} % de las clases productivas. Quedan ${fmt(U[p].libre_total, 2)} ha libres en las clases productivas.${U[p].anexo ? ` Suma el lote anexado de ${fmt(U[p].anexo, 0)} ha, fuera del lindero.` : ''}`)));
  const fig = sel => figura({ titulo: sel.length > 1 ? `${unir(sel.filter(k => U[k].usada === Math.max(...sel.map(q => U[q].usada))))} usa más tierra dentro del lindero: ${fmt(Math.max(...sel.map(q => U[q].usada)), 2)} ha` : `${sel[0]} usa ${fmt(U[sel[0]].usada, 2)} ha dentro del lindero`,
    bajada: 'Hectáreas en uso en régimen por categoría, dentro del lindero medido de 106,98 ha.', fuente: FUENTE, alto: w => sel.length * (w < 560 ? 46 : 38) + 36,
    leyenda: cats.map(c => ({ t: CN[c], color: CATC[c] })),
    datos: { cols: ['Estrategia', ...cats.map(c => CN[c]), 'Total'], filas: sel.map(k => [k, ...cats.map(c => U[k].categorias[c]), U[k].usada]) } },
  ({ svg, w, tip }) => {
    const angosto = w < 560, lab = angosto ? 0 : 150, fh = angosto ? 46 : 38, max = Math.ceil(Math.max(...PROPS.map(k => U[k].usada)) / 5) * 5;
    const x = scaleLinear().domain([0, max]).range([lab, w - 70]);
    [0, 10, 20, 30, 40].filter(v => v <= max).forEach(v => { svg.append(s('line', { x1: x(v), x2: x(v), y1: 4, y2: sel.length * fh + 4, stroke: v ? T.piedra2 : T.tinta }));
      svg.append(s('text', { class: 'g-et', x: x(v), y: sel.length * fh + 22, 'text-anchor': 'middle' }, `${v} ha`)); });
    sel.forEach((k, i) => { const y = i * fh + (angosto ? 20 : 8); let acc = 0;
      svg.append(s('text', { x: 0, y: angosto ? y - 5 : y + 14, 'font-size': 13, fill: T.tinta }, nomLargo(k)));
      cats.forEach(c => { const v = U[k].categorias[c]; if (v <= 0) return;
        svg.append(s('rect', { x: x(acc), y, width: Math.max(0, x(acc + v) - x(acc) - 1), height: 20, fill: CATC[c] })); acc += v; });
      svg.append(s('rect', { x: x(0), y, width: x(acc) - x(0), height: 20, fill: 'none', stroke: COLP[k], 'stroke-width': 2 }));
      svg.append(s('text', { x: x(acc) + 8, y: y + 15, 'font-size': 13, fill: T.tinta, 'font-weight': 500 }, `${fmt(U[k].usada, 1)} ha`));
      const hit = s('rect', { class: 'g-hit', x: 0, y: y - 4, width: w, height: fh - 6 });
      hit.addEventListener('mousemove', () => tip.mostrar(`<b>${nomLargo(k)}</b>${cats.map(c => `<div class="f"><span>${CN[c]}</span><span>${fmt(U[k].categorias[c], 2)} ha</span></div>`).join('')}<div class="f"><span>Total</span><span>${fmt(U[k].usada, 2)} ha</span></div>`, x(acc), y));
      hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
  });
  // tablas por categoría, por unidad territorial y por actividad, con las estrategias elegidas
  const filasCat = [...cats.map(c => ({ k: c, n: CN[c], t: 'ha', v: (D, k) => U[k].categorias[c] })),
    { k: 'tot', n: 'En uso dentro del lindero medido', t: 'ha', v: (D, k) => U[k].usada },
    { k: 'pp', n: 'Parte del predio de 106,98 ha', t: 'pct', v: (D, k) => U[k].pct_predio },
    { k: 'pc', n: 'Parte de las clases productivas del modelo', t: 'pct', v: (D, k) => U[k].pct_clases },
    { k: 'li', n: 'Libre en las clases productivas, reserva para expansión', t: 'ha', v: (D, k) => U[k].libre_total },
    { k: 'de', n: 'En descanso de la rotación, incluido arriba', t: 'ha', v: (D, k) => U[k].descanso_anual[24] },
    { k: 'an', n: 'Lote anexado, fuera del lindero', t: 'ha', v: (D, k) => U[k].anexo || 0 }];
  const filasClase = [...clases.map(c => ({ k: c, n: `${CL[c].n}, ${fmt(CL[c].disponible, 2)} ha disponibles`, t: 'ha', v: (D, k) => cfgClase(D, k, c) })),
    { k: 'tot', n: 'En uso en las clases productivas', t: 'ha', v: (D, k) => clases.reduce((a, c) => a + cfgClase(D, k, c), 0) }];
  const filasAct = sel => { const acts = [...new Set(sel.flatMap(k => Object.keys(U[k].actividades)))].filter(a => ADEF[a]);
    const grupos = [...new Set(acts.map(a => ADEF[a].grupo))];
    return grupos.flatMap(g => [{ g }, ...acts.filter(a => ADEF[a].grupo === g).sort((a, b) => ADEF[a].n.localeCompare(ADEF[b].n)).map(a => ({ k: a, n: ADEF[a].n, t: 'ha', v: (D, k) => a in U[k].actividades ? U[k].actividades[a] : null }))]); };
  let vista = 'cat';
  const tablas = h('div');
  const pintarT = () => tablas.replaceChildren(siguiendo(sel => vista === 'cat' ? tablaCmp(D, sel, filasCat, { caption: 'Hectáreas en régimen por categoría', primera: 'Categoría' })
    : vista === 'clase' ? [tablaCmp(D, sel, filasClase, { caption: 'Hectáreas en régimen por unidad territorial del modelo', primera: 'Unidad territorial' }), h('p', { class: 'chico' }, 'Las unidades territoriales son las clases de tierra del modelo. El bajo, las laderas fuertes y las riberas llevan guadua; el plano, la ladera abierta, el borde del bajo y la vegetación secundaria llevan cultivos, frutales, café y cacao.')]
    : [tablaCmp(D, sel, filasAct(sel), { caption: 'Hectáreas en régimen por actividad', primera: 'Actividad' }), h('p', { class: 'chico' }, 'Galpones y corrales se cuentan con la superficie construida. El fréjol intercalado en el maíz no suma superficie. Una raya indica que la actividad no forma parte de esa estrategia.')]));
  pintarT();
  let serie = 'total_anual';
  const SER = { total_anual: ['Implantadas', 'Hectáreas implantadas cada año, en producción o en crecimiento. Las plantaciones jóvenes de guadua, café y cacao están implantadas antes de producir a pleno. El descanso de la rotación está implantado y no produce.'],
    plena_anual: ['En plena producción', 'Hectáreas en plena producción cada año.'] };
  const evo = h('div');
  const pintarEvo = () => evo.replaceChildren(siguiendo(sel => panelesTiempo(D, sel, {
    titulo: `${serie === 'total_anual' ? 'Hectáreas implantadas' : 'Hectáreas en plena producción'}: en 2051 ${sel.map(k => `${k} ${fmt(U[k][serie][24], 1)} ha`).join(', ')}`,
    bajada: SER[serie][1], valores: k => U[k][serie], fmtV: x => fmt(x, 1) + ' ha', fmtEje: x => fmt(x, 0), decision: false, ymin: 0 })));
  pintarEvo();
  return bloque('uso-territorio', 'Uso del territorio de las tres estrategias',
    prosa(`El lindero medido tiene ${fmt(D.territorio.total_ha, 2)} ha. Las clases productivas del modelo suman ${fmt(U.A.clases_productivas, 2)} ha. El resto es bosque del bloque sur que se conserva (${fmt(R.bosque, 2)} ha), laderas muy fuertes sin intervención (${fmt(R.proteccion, 2)} ha), el núcleo con sus servicios (${fmt(R.existente, 2)} ha) y franjas de riberas y de vegetación secundaria que el modelo no asigna (${fmt(R.fuera_clases, 2)} ha).`,
      `Las tres estrategias usan 6,0 ha de la vegetación secundaria del bloque norte en rotación anual, todo el borde del bajo con arroz y la guadua del bajo, las laderas fuertes y las riberas. ${maxP} es la que más tierra pone en uso y ${minP} la que menos.`,
      'Cada hectárea se cuenta una vez. El descanso de la rotación está dentro de la superficie agrícola. El fréjol intercalado en el maíz no suma superficie. El café y el cacao bajo sombra cuentan la superficie de la plantación.'),
    extra,
    selectorCmp({ pegado: true }),
    siguiendo(sel => fig(sel)),
    h('div', { class: 'controles' }, h('label', {}, 'Tabla'), seg([{ k: 'cat', t: 'Por categoría' }, { k: 'clase', t: 'Por unidad territorial' }, { k: 'act', t: 'Por actividad' }], vista, k => { vista = k; pintarT(); }, 'Tabla del uso del territorio')),
    tablas,
    h('div', { class: 'controles' }, h('label', {}, 'Serie'), seg(Object.entries(SER).map(([k, v]) => ({ k, t: v[0] })), serie, k => { serie = k; pintarEvo(); }, 'Serie del gráfico de hectáreas')),
    evo);
}

// ---------------- trabajo con definiciones homogéneas
export function trabajo(D) {
  const TR = D.trabajo.series, MET = D.trabajo.metodos, MR = D.trabajo.metodos_res, Y = 20, REGI = a => sum(a.slice(15)) / 10;
  const filas = [
    ['Jornales requeridos por año, campo, granjas y venta', k => fmt(REGI(TR[k].requeridos))],
    ['Jornales de las siete personas de la Orden', k => fmt(REGI(TR[k].orden))],
    ['Jornales contratados por día de trabajo', k => fmt(REGI(TR[k].contratados))],
    ['Jornales del personal comercial', k => fmt(REGI(TR[k].comercial))],
    ['Puestos contratados equivalentes, de 250 jornales', k => fmt(REGI(TR[k].puestos), 1)],
    ['Mes de mayor demanda, jornales de campo y granjas', k => `${fmt(Math.max(...TR[k].pico_total.slice(15)))} en ${MES3[TR[k].mes_pico[Y] - 1]}`],
    ['Mes de mayor contratación, jornales contratados', k => fmt(Math.max(...TR[k].pico_contratado.slice(15)))],
    ['Puestos equivalentes en el mes de mayor contratación', k => fmt(Math.max(...TR[k].pico_contratado.slice(15)) / DIAS_MES, 1)],
    ['Costo monetario de la mano de obra por año', k => usd(REGI(TR[k].costo_monetario))],
    ['Costo económico, con el trabajo de la Orden a USD 20', k => usd(REGI(TR[k].costo_economico))]];
  const t1 = siguiendo(sel => tabla([{ t: 'Promedio de 2042 a 2051' }, ...sel.map(k => ({ t: nomLargo(k), n: 1 }))], filas.map(([n, fn]) => [n, ...sel.map(fn)]), { caption: 'Mano de obra de las estrategias elegidas, definiciones homogéneas' }));
  let ind = 'bind';
  const IND_M = [{ k: 'bind', t: 'Beneficio institucional' }, { k: 'ext', t: 'Efectivo externo' }, { k: 'vancj', t: 'VAN monetario' }, { k: 'e20', t: 'VAN económico' }];
  const t2 = h('div');
  const pintarT2 = () => t2.replaceChildren(siguiendo(sel => tabla([{ t: 'Forma de contratar' }, ...sel.map(k => ({ t: nomLargo(k), n: 1 }))],
    MET.map(m => [h('span', {}, m.n, h('small', { class: 'chico', style: 'display:block' }, m.que)), ...sel.map(k => usd(MR[k][m.k][ind]))]),
    { caption: `${IND_M.find(x => x.k === ind).t} según la forma de contratar` })));
  pintarT2();
  const mes = siguiendo(sel => { const M = Object.fromEntries(sel.map(k => [k, TR[k].mensual_reg])), cap = TR[sel[0]].capacidad_orden_mes[Y];
    const pico = k => Math.max(...M[k].contratado), mx = sel.reduce((a, k) => pico(k) > pico(a) ? k : a, sel[0]);
    return figura({ titulo: `En 2047, ${mx} contrata hasta ${fmt(pico(mx))} jornales en un mes`,
      bajada: `Jornales de campo y granjas por mes en 2047, una barra por estrategia. Línea: los ${fmt(cap)} jornales por mes que cubren las siete personas de la Orden; el resto se contrata.`, fuente: FUENTE, alto: 300,
      leyenda: [...sel.map(k => ({ t: nomLargo(k), color: COLP[k] })), { t: 'Capacidad de la Orden', color: T.tinta, tipo: 'linea' }],
      datos: { cols: ['Mes', ...sel.map(k => `${k}, total`), ...sel.map(k => `${k}, contratados`)], filas: MES3.map((m, i) => [m, ...sel.map(k => M[k].total[i]), ...sel.map(k => M[k].contratado[i])]) } },
    ({ svg, w, tip }) => {
      const H = 300, mb = 28, mt = 14, x0 = 44, bw = (w - x0 - 8) / 12, max = Math.max(...sel.flatMap(k => M[k].total), cap) * 1.08;
      const y = scaleLinear().domain([0, max]).range([H - mb, mt]).nice(), an = bw * .76 / sel.length;
      y.ticks(4).forEach(v => { svg.append(s('line', { x1: x0, x2: w - 8, y1: y(v), y2: y(v), stroke: v ? T.piedra2 : T.tinta })); svg.append(s('text', { class: 'g-et', x: x0 - 6, y: y(v) + 4, 'text-anchor': 'end' }, fmt(v))); });
      MES3.forEach((m, i) => { const xx = x0 + i * bw;
        sel.forEach((k, j) => svg.append(s('rect', { x: xx + bw * .12 + j * an, y: y(M[k].total[i]), width: an - 1, height: y(0) - y(M[k].total[i]), fill: COLP[k] })));
        svg.append(s('text', { class: 'g-et', x: xx + bw / 2, y: H - 8, 'text-anchor': 'middle' }, w < 560 ? m[0] : m));
        const hit = s('rect', { class: 'g-hit', x: xx, y: mt, width: bw, height: H - mb - mt });
        hit.addEventListener('mousemove', () => tip.mostrar(`<b>${m} de 2047</b>` + sel.map(k => `<div class="f"><span>${k}: total y contratados</span><span>${fmt(M[k].total[i])} y ${fmt(M[k].contratado[i])}</span></div>`).join(''), xx + bw / 2, y(Math.max(...sel.map(k => M[k].total[i])))));
        hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit); });
      svg.append(s('line', { x1: x0, x2: w - 8, y1: y(cap), y2: y(cap), stroke: T.tinta, 'stroke-width': 2 }));
    }); });
  const cae = PROPS.map(p => `${p} pasa de ${usd(MR[p].anterior.bind)} a ${usd(MR[p].compartido_legal.bind)}`);
  return bloque('trabajo', 'Trabajo con definiciones homogéneas',
    prosa('Las tres estrategias usan el mismo método: las siete personas de la Orden cubren hasta 1.650 jornales de campo y granjas por año, el resto se paga por día trabajado a USD 20 y el personal comercial tiene sueldo anual. Un puesto equivalente son 250 jornales por año. No es una cantidad de personas: el mismo trabajo puede repartirse entre más personas con menos días cada una.',
      'El mes de mayor contratación es el que más pesa en la caja y en la búsqueda de personal. Se informa en jornales y en puestos equivalentes de un mes, con 20,8 días por puesto.'),
    selectorCmp({ pegado: true }),
    t1,
    mes,
    h('h3', { style: 'margin:var(--e6) 0 var(--e3)' }, 'Sensibilidad a la forma de contratar'),
    prosa(`Con contratos permanentes con las cargas de ley el beneficio institucional baja con fuerza en las tres estrategias: ${cae.join('; ')}. Es un riesgo que comparten las tres.`),
    h('div', { style: 'margin:0 0 var(--e3)' }, seg(IND_M, ind, k => { ind = k; pintarT2(); }, 'Indicador de la tabla')),
    t2,
    h('p', { class: 'chico' }, 'Los resultados de esta tabla usan el plan del caso central sin la regla de crecimiento. El método del plan reproduce las cifras publicadas.'));
}

// ---------------- sensibilidades del bloque norte, el café técnico, el cacao y el jornal
export function sensibilidades(D) {
  const SL = D.sensibilidades.lista, SV = D.sensibilidades.valores;
  let ind = 'bind';
  const IND_S = [{ k: 'bind', t: 'Beneficio institucional' }, { k: 'ext', t: 'Efectivo externo' }, { k: 'vancj', t: 'VAN monetario' }, { k: 'e20', t: 'VAN económico' }];
  const cont = h('div');
  const pintar = () => cont.replaceChildren(siguiendo(sel => tabla([{ t: 'Caso', w: '34%' }, ...sel.map(k => ({ t: nomLargo(k), n: 1 }))],
    [['Caso central', ...sel.map(k => usd(SV[k].central[ind]))],
      ...SL.map(x => [h('span', {}, x.n, h('small', { class: 'chico', style: 'display:block' }, x.que)),
        ...sel.map(k => x.aplica.includes(k) ? h('span', {}, usd(SV[k][x.k][ind]), h('small', { class: 'chico', style: 'display:block' }, `${usdM(SV[k][x.k][ind] - SV[k].central[ind], SV[k].central[ind])} frente al caso central`)) : h('span', { class: 'chico' }, 'no aplica'))])],
    { caption: `${IND_S.find(x => x.k === ind).t} en cada caso, plan fijo` })));
  pintar();
  const peor = PROPS.map(p => { const ks = SL.filter(x => x.aplica.includes(p) && x.k !== 'jornal_24'); const m = ks.reduce((a, x) => SV[p][x.k].bind < SV[p][a.k].bind ? x : a, ks[0]);
    return `en ${p}, ${minus(m.n)} (${usdS(SV[p][m.k].bind - SV[p].central.bind)})`; });
  return bloque('sensibilidades', 'Sensibilidades del maní, el café, el cacao y el jornal',
    prosa('Estos casos no forman parte de los 23 escenarios comunes. Miden supuestos que pesan en el bloque norte, el café con manejo técnico, el cacao y la mano de obra. Se calculan con el plan fijo, sin la regla de crecimiento.',
      `Fuera del jornal, el caso que más baja el beneficio institucional es ${peor.join('; ')}.${PROPS.every(p => SL.every(x => !x.aplica.includes(p) || SV[p].jornal_24.bind <= SV[p][x.k].bind)) ? ' El jornal de USD 24 pesa más que cualquiera de ellos en las tres estrategias.' : ''}`, TXT_UMBRAL),
    selectorCmp({ pegado: true }),
    h('div', { style: 'display:flex;gap:var(--e3);flex-wrap:wrap;margin:0 0 var(--e3)' }, seg(IND_S, ind, k => { ind = k; pintar(); }, 'Indicador de la tabla')),
    cont);
}
