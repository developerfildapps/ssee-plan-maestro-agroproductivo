// Comparador: las tres estrategias en una sola pantalla. La selección se comparte con las demás secciones.
import { h, fmt, usd, pct, ruta, PROPS, COLP, NOMBRE_CORTO, CONFIGS, nomCfg, nomLargo, ep, apertura, bloque, prosa, seg, tabla, acumular, TXT_UMBRAL } from '../util.js';
import { selectorCmp, siguiendo, tablaCmp, respuestas, barrasCfg, panelesTiempo, dispersionCfg, indK, cfgP, cfgU, fraseLider, mayus, unir, fmtInd, empata, nombreSel, perfil, extremos } from '../comparar.js';
import { siguiente } from './comun.js';

// series en el tiempo que se pueden comparar
export const SERIES = [
  { k: 'transferencia', t: 'Transferencia anual', bajada: 'Transferencia anual de la explotación al seminario, en dólares por año.', v: (D, k) => cfgP(D, k).anual.transferencia },
  { k: 'T', t: 'Transferencias acumuladas', bajada: 'Transferencias acumuladas desde 2027, en dólares sin descontar.', v: (D, k) => acumular(cfgP(D, k).anual.transferencia) },
  { k: 'cobertura', t: 'Cobertura del gasto', bajada: 'Cobertura anual del gasto del seminario: transferencia más alimentos propios, sobre el gasto de cada año.', v: (D, k) => cfgP(D, k).anual.cobertura, f: x => pct(x), eje: x => fmt(x * 100, 0) + ' %' },
  { k: 'aporte', t: 'Aporte de la Orden', bajada: 'Aporte acumulado de la Orden, en dólares. La línea fina es el presupuesto autorizado.', v: (D, k) => acumular(cfgP(D, k).anual.aporte_externo), paso: true, refs: (D, p) => D.props[p].tope },
  { k: 'flujo', t: 'Flujo de caja', bajada: 'Flujo monetario anual de la explotación: excedente menos inversión, reposición y capital de trabajo, en dólares por año.', v: (D, k) => cfgP(D, k).anual.flujo },
  { k: 'ventas', t: 'Facturación', bajada: 'Facturación anual, en dólares por año.', v: (D, k) => cfgP(D, k).anual.ventas },
  { k: 'excedente', t: 'Excedente operativo', bajada: 'Excedente operativo anual: facturación menos costos, mano de obra, estructura y faena, en dólares por año.', v: (D, k) => cfgP(D, k).anual.excedente },
  { k: 'empleo', t: 'Empleo', bajada: 'Puestos contratados equivalentes de 250 jornales por año.', v: (D, k) => cfgP(D, k).anual.empleo, f: x => fmt(x, 1) + ' puestos', eje: x => fmt(x, 0) },
  { k: 'uso', t: 'Hectáreas en uso', bajada: 'Superficie en uso dentro del lindero medido, en hectáreas. No incluye el lote anexado de C.', v: (D, k) => cfgU(D, k).total_anual, f: x => fmt(x, 1) + ' ha', eje: x => fmt(x, 0) }];

// título con el hallazgo de cada serie para la selección en vista
function tituloSerie(D, S, sel) {
  const v = k => S.v(D, k), reg = k => v(k).slice(15).reduce((a, b) => a + b, 0) / 10;
  const mx = (f, t) => { const b = Math.max(...sel.map(f)); return sel.filter(k => empata(f(k), b, t)); };
  const nombres = ks => unir(ks.map(nomCfg));
  const todas = ks => sel.length > 1 && ks.length === sel.length;
  if (S.k === 'transferencia') { const prim = k => cfgP(D, k).ind.prim, m = Math.min(...sel.map(prim)); return `${nombres(sel.filter(k => prim(k) === m))} transfiere${sel.filter(k => prim(k) === m).length > 1 ? 'n' : ''} desde ${m}; en régimen ${todas(mx(reg, 'usd')) ? 'transfieren prácticamente lo mismo' : 'transfiere más ' + nombres(mx(reg, 'usd'))}`; }
  if (S.k === 'T') { const ks = mx(k => v(k)[24], 'usd'); return `A 2051, ${nombres(ks)} acumula${ks.length > 1 ? 'n' : ''} ${usd(v(ks[0])[24])} en transferencias`; }
  if (S.k === 'cobertura') { const lo = Math.min(...sel.map(reg)), hi = Math.max(...sel.map(reg)); return todas(mx(reg, 'pct')) ? `En régimen la cobertura es prácticamente igual: de ${pct(lo)} a ${pct(hi)} del gasto` : `En régimen la cobertura va de ${pct(lo)} a ${pct(hi)} del gasto; la más alta es ${nombres(mx(reg, 'pct'))}`; }
  if (S.k === 'aporte') { const ult = k => cfgP(D, k).ind.ultimo_aporte; const lo = Math.min(...sel.map(ult)), hi = Math.max(...sel.map(ult)); return lo === hi ? `Todas aportan dentro de su presupuesto; el último aporte es de ${lo}` : `Todas aportan dentro de su presupuesto; el último aporte va de ${lo} a ${hi}`; }
  if (['flujo', 'ventas', 'excedente'].includes(S.k) && todas(mx(reg, 'usd'))) return `En régimen ${nombres(sel)} dan prácticamente ${{ flujo: 'el mismo flujo de caja', ventas: 'la misma facturación', excedente: 'el mismo excedente operativo' }[S.k]}, cerca de ${usd(reg(sel[0]))} por año`;
  if (S.k === 'empleo' && todas(mx(reg, 'emp'))) return `En régimen ${nombres(sel)} dan prácticamente el mismo empleo, cerca de ${fmt(reg(sel[0]), 1)} puestos equivalentes`;
  if (S.k === 'flujo') { return `En régimen el flujo de caja más alto es el de ${nombres(mx(reg, 'usd'))}: ${usd(reg(mx(reg, 'usd')[0]))} por año`; }
  if (S.k === 'ventas') return `En régimen factura más ${nombres(mx(reg, 'usd'))}: ${usd(reg(mx(reg, 'usd')[0]))} por año`;
  if (S.k === 'excedente') return `En régimen el excedente operativo más alto es el de ${nombres(mx(reg, 'usd'))}: ${usd(reg(mx(reg, 'usd')[0]))} por año`;
  if (S.k === 'empleo') return `En régimen da más empleo ${nombres(mx(reg, 'emp'))}: ${fmt(reg(mx(reg, 'emp')[0]), 1)} puestos equivalentes`;
  if (S.k === 'uso') { const ks = mx(k => v(k)[24], 'ha'); return `${nombres(ks)} llega${ks.length > 1 ? 'n' : ''} a ${fmt(v(ks[0])[24], 2)} ha en uso`; }
  return S.t;
}
export function evolucion(D, { inicial = 'transferencia', sinBloque = false } = {}) {
  let serie = inicial;
  const fig = h('div');
  const pintar = () => fig.replaceChildren(siguiendo(sel => { const S = SERIES.find(x => x.k === serie);
    return panelesTiempo(D, sel, { titulo: tituloSerie(D, S, sel), bajada: S.bajada, valores: k => S.v(D, k), fmtV: S.f || usd, fmtEje: S.eje, paso: S.paso, refs: S.refs ? p => S.refs(D, p) : null }); }));
  pintar();
  const ctl = h('div', { class: 'controles' }, h('label', {}, 'Serie'), seg(SERIES.map(x => ({ k: x.k, t: x.t })), serie, k => { serie = k; pintar(); }, 'Serie que se compara'));
  return sinBloque ? h('div', {}, ctl, fig) : [ctl, fig];
}

// actividades que tiene cada estrategia y no las otras, o que comparte solo con una
function actividadesPropias(D) {
  const tiene = (p, a) => !!D.props[p].actividades[a];
  const todas = [...new Set(PROPS.flatMap(p => Object.keys(D.props[p].actividades)))].filter(a => D.actividades_def[a]);
  const grupos = [['A'], ['B'], ['C'], ['A', 'B'], ['A', 'C'], ['B', 'C']].map(ps => ({ ps, acts: todas.filter(a => PROPS.every(p => tiene(p, a) === ps.includes(p))) })).filter(g => g.acts.length);
  const comunes = todas.filter(a => PROPS.every(p => tiene(p, a)));
  return { grupos, comunes };
}

export function render(el, { D }) {
  el.append(apertura('Comparador', 'Las tres estrategias, lado a lado',
    'A, B y C usan el mismo motor de cálculo, el mismo método de mano de obra y los mismos 23 escenarios adversos: sus cifras se comparan fila por fila. Por omisión se ven las tres; la barra permite dejar dos o una.'));
  el.append(selectorCmp({ pegado: true, id: 'cmp-barra' }));

  // ---------------- respuestas rápidas
  el.append(bloque('respuestas', 'Respuestas rápidas',
    prosa('Cuál de las estrategias elegidas sobresale en cada pregunta. Si dos quedan dentro del umbral de materialidad, figuran las dos.'),
    siguiendo(sel => respuestas(D, sel)),
    h('p', { class: 'chico' }, 'Régimen: promedio de 2042 a 2051. Escenarios adversos: los 23 comunes, con la regla de crecimiento. ' + TXT_UMBRAL)));

  // ---------------- tabla ejecutiva
  el.append(bloque('tabla', 'Tabla comparativa',
    prosa('Los indicadores están agrupados por tema. El nombre de cada indicador lleva a su definición.'),
    siguiendo(sel => [tablaCmp(D, sel, undefined, { caption: `${mayus(nombreSel(sel))}: indicadores del caso central` }),
      h('p', { class: 'chico' }, 'En negrita, el valor más favorable de cada fila y los que quedan dentro del umbral de materialidad. Presupuesto, inversión, capital sin comprometer y hectáreas no tienen un sentido favorable: no se marcan.')])));

  // ---------------- qué distingue a cada estrategia
  el.append(bloque('caracteristicas', 'Qué distingue a cada estrategia',
    prosa('Lo que cada estrategia hace mejor y peor que las otras dos, con el criterio de materialidad, y en qué caso conviene. Las tres comparten la guadua, el bloque norte de 6,0 ha y el arroz en todo el borde del bajo.'),
    h('div', { class: 'cols3 cmp-act' }, PROPS.map(p => { const P = D.props[p], E = extremos(D, p), Q = perfil(D, p);
      const item = x => h('li', {}, `${x.f.n.replace(', de 23', '')}: ${fmtInd(x.v, x.f.t)}`);
      return h('div', { style: `--fam:${COLP[p]}` }, h('h3', { class: 'cmp-act-t' }, ep(p), `${p}, ${P.nombre.toLowerCase()}`),
        h('p', {}, Q.que),
        E.a.length ? [h('p', { class: 'chico', style: 'margin:var(--e3) 0 2px;font-weight:600' }, 'La mejor de las tres en'), h('ul', { class: 'lista-reglada' }, E.a.map(item))] : null,
        E.c.length ? [h('p', { class: 'chico', style: 'margin:var(--e3) 0 2px;font-weight:600' }, 'La menos favorable de las tres en'), h('ul', { class: 'lista-reglada' }, E.c.map(item))] : null,
        h('p', { class: 'chico' }, `${fmt(cfgU(D, p).usada, 2)} ha en uso dentro del lindero. Conviene si ${Q.si}`)); }))));

  // ---------------- indicadores principales en barras
  const BAR = ['ext', 'treg', 'cobT', 'e20', 'bind', 'emp'].map(indK);
  el.append(bloque('barras', 'Los indicadores principales',
    siguiendo(sel => barrasCfg(D, sel, BAR, { titulo: mayus([fraseLider(D, sel, 'ext', 'pide menos efectivo', 'piden menos efectivo', 'el efectivo externo es prácticamente igual'),
        fraseLider(D, sel, 'treg', 'transfiere más por año', 'transfieren más por año', 'la transferencia anual es prácticamente igual'),
        fraseLider(D, sel, 'bind', 'deja más beneficio institucional', 'dejan más beneficio institucional', 'el beneficio institucional es prácticamente igual')].join('; ')),
        bajada: 'Cada panel tiene su propia escala, desde cero. Régimen: promedio de 2042 a 2051. Cobertura en porcentaje del gasto.' }))));

  // ---------------- 25 años
  el.append(bloque('tiempo', 'Cómo evoluciona cada estrategia de 2027 a 2051',
    prosa('Una línea por estrategia, con el nombre al final de cada línea. La franja gris marca el régimen y la línea vertical de 2036, la decisión de crecimiento de A y B.'),
    ...evolucion(D)));

  // ---------------- capital, territorio y beneficio
  el.append(bloque('dispersion', 'Capital, territorio y beneficio',
    prosa('Cada punto es una estrategia: arriba, más beneficio institucional; a la izquierda, menos efectivo externo.'),
    siguiendo(sel => dispersionCfg(D, sel, { titulo: mayus([fraseLider(D, sel, 'bind', 'deja más beneficio institucional', 'dejan más beneficio institucional', 'el beneficio institucional es prácticamente igual'),
        fraseLider(D, sel, 'ext', 'pide menos efectivo externo', 'piden menos efectivo externo', 'el efectivo externo es prácticamente igual')].join('; ')),
      bajada: 'Efectivo externo necesario y hectáreas en uso (horizontal) frente al beneficio institucional descontado (vertical), caso central.' }))));

  // ---------------- actividades propias de cada estrategia
  const AP = actividadesPropias(D), ADEF = D.actividades_def;
  el.append(bloque('actividades', 'Qué produce cada estrategia',
    prosa(`Las tres comparten ${AP.comunes.length} actividades, entre ellas la guadua, el maní del bloque norte, el arroz del bajo, los frutales, el cacao y la tilapia. Estas son las que distinguen a cada una:`),
    h('div', { class: 'cols3 cmp-act' }, AP.grupos.map(g => h('div', { style: `--fam:${g.ps.length === 1 ? COLP[g.ps[0]] : 'var(--tinta-3)'}` },
      h('h3', { class: 'cmp-act-t' }, g.ps.map(ep), g.ps.length === 1 ? `Solo en ${g.ps[0]}` : `En ${unir(g.ps)}`),
      h('ul', { class: 'lista-reglada' }, g.acts.map(a => h('li', {}, h('a', { href: ruta('actividad/' + a) }, ADEF[a].n))))))),
    (() => { const CA = D.comparacion.actividades || {}, esc = Object.keys(CA).filter(a => ADEF[a] && CA[a].A > 0 && CA[a].B > 0 && Math.abs(CA[a].B - CA[a].A) / Math.max(CA[a].A, CA[a].B) >= .2);
      const n = v => fmt(v, v < 10 ? 2 : 1);
      return esc.length ? [h('h3', { class: 'h-lista' }, 'A y B: las mismas actividades con otra escala'),
        tabla([{ t: 'Actividad' }, { t: 'Unidad' }, { t: 'A', n: 1 }, { t: 'B', n: 1 }], esc.map(a => [h('a', { href: ruta('actividad/' + a) }, ADEF[a].n), ADEF[a].u, n(CA[a].A), n(CA[a].B)]),
          { caption: 'Escala en régimen de las actividades que A y B comparten con distinta escala' })] : null; })(),
    h('p', {}, h('a', { href: ruta('produccion', { v: 'comparar-produccion' }) }, 'Ver superficie, escala, producción y destino de cada actividad en Producción'), '.')));

  el.append(siguiente(['Economía', 'Flujos, aportes, transferencias y rentabilidad de las tres', 'economia'], ['Riesgos', 'Las tres frente a los 23 escenarios adversos', 'riesgos'], ['Implementación', 'Cronogramas, hitos e inversiones de las tres', 'implementacion']));
}
