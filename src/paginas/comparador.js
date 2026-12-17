// Comparador: las seis configuraciones en una sola pantalla. La selección se comparte con las demás secciones.
import { h, fmt, usd, pct, state, ruta, PROPS, COLP, NOMBRE_CORTO, CONFIGS, nomCfg, esAmp, epc, apertura, bloque, prosa, seg, acumular, TXT_UMBRAL, mas, lista } from '../util.js';
import { selectorCmp, siguiendo, tablaCmp, tablaDif, respuestas, barrasCfg, panelesTiempo, dispersionCfg, difFamilias, indK, famDe, cfgP, cfgU, fraseLider, mayus, unir, fmtInd, empata, esMarginal, nombreSel, FUENTE6 } from '../comparar.js';
import { gananciasRiesgos } from './ampliadas.js';
import { siguiente } from './comun.js';

// series en el tiempo que se pueden comparar
export const SERIES = [
  { k: 'transferencia', t: 'Transferencia anual', bajada: 'Transferencia anual de la explotación al seminario, en dólares por año.', v: (D, k) => cfgP(D, k).anual.transferencia },
  { k: 'T', t: 'Transferencias acumuladas', bajada: 'Transferencias acumuladas desde 2027, en dólares sin descontar.', v: (D, k) => acumular(cfgP(D, k).anual.transferencia) },
  { k: 'cobertura', t: 'Cobertura del gasto', bajada: 'Cobertura anual del gasto del seminario: transferencia más alimentos propios, sobre el gasto de cada año.', v: (D, k) => cfgP(D, k).anual.cobertura, f: x => pct(x), eje: x => fmt(x * 100, 0) + ' %' },
  { k: 'aporte', t: 'Aporte de la Orden', bajada: 'Aporte acumulado de la Orden, en dólares. La línea fina es el presupuesto autorizado.', v: (D, k) => acumular(cfgP(D, k).anual.aporte_externo), paso: true, refs: (D, p) => D.base.props[p].tope },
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
  let serie = inicial, modo = 'valores';
  const fig = h('div');
  const pintar = () => fig.replaceChildren(siguiendo(sel => { const S = SERIES.find(x => x.k === serie);
    if (modo === 'dif') { const fams = famDe(sel), ks = fams.map(p => p + 'a');
      const dif = k => { const a = S.v(D, k), o = S.v(D, k[0]); return a.map((v, i) => v - o[i]); };
      const reg = k => dif(k).slice(15).reduce((x, y) => x + y, 0) / 10, base = k => S.v(D, k[0]).slice(15).reduce((x, y) => x + y, 0) / 10;
      const tipo = S.k === 'cobertura' ? 'pct' : S.k === 'empleo' ? 'emp' : S.k === 'uso' ? 'ha' : 'usd';
      const marg = ks.filter(k => esMarginal(reg(k), base(k), tipo)).map(k => k[0]);
      return panelesTiempo(D, ks, { titulo: `${S.t}: ampliada menos original${marg.length ? `; en régimen la diferencia queda dentro del umbral de materialidad en ${marg.join(' y ')}` : ''}`,
        bajada: `${S.bajada} Diferencia de la ampliada respecto de su original, año por año. Encima de cero, la ampliada suma; debajo, resta. Cada panel es una familia, con la misma escala.`,
        valores: dif, fmtV: S.f || usd, fmtEje: S.eje, etiqueta: () => 'diferencia', leyenda: fams.map(p => ({ t: `${p}: ampliada menos original`, color: COLP[p] })) }); }
    return panelesTiempo(D, sel, { titulo: tituloSerie(D, S, sel), bajada: S.bajada + ' Cada panel es una familia, con la misma escala.', valores: k => S.v(D, k), fmtV: S.f || usd, fmtEje: S.eje, paso: S.paso, refs: S.refs ? p => S.refs(D, p) : null }); }));
  pintar();
  const ctl = h('div', { class: 'controles' }, h('label', {}, 'Serie'), seg(SERIES.map(x => ({ k: x.k, t: x.t })), serie, k => { serie = k; pintar(); }, 'Serie que se compara'));
  const ctl2 = h('div', { class: 'controles' }, h('label', {}, 'Ver'), seg([{ k: 'valores', t: 'Valores' }, { k: 'dif', t: 'Ampliada menos original' }], modo, k => { modo = k; pintar(); }, 'Valores o diferencias'));
  return sinBloque ? h('div', {}, ctl, ctl2, fig) : [ctl, ctl2, fig];
}

// hallazgo del gráfico de diferencias: qué sube en todas las familias elegidas y qué pasa con el efectivo externo
function tituloDif(D, fams) {
  const cambio = (k, p) => { const f = indK(k), o = f.v(D, p), a = f.v(D, p + 'a'); return esMarginal(a - o, o, f.t) ? 0 : Math.sign(a - o); };
  const NOM = { bind: 'el beneficio institucional', e20: 'el VAN económico', treg: 'la transferencia', emp: 'el empleo', ha: 'las hectáreas en uso' };
  const suben = Object.keys(NOM).filter(k => fams.every(p => cambio(k, p) > 0)).map(k => NOM[k]);
  const ext = fams.map(p => [p, cambio('ext', p)]), quien = v => ext.filter(([, c]) => c === v).map(([p]) => p);
  const yy = l => l.length > 1 ? l.slice(0, -1).join(', ') + ' y ' + l[l.length - 1] : l[0];
  const partes = [quien(-1).length ? `baja en ${yy(quien(-1))}` : null, quien(0).length ? `queda prácticamente igual en ${yy(quien(0))}` : null, quien(1).length ? `sube en ${yy(quien(1))}` : null].filter(Boolean);
  return `${suben.length ? `Con la ampliada suben ${yy(suben)} en ${fams.length === 3 ? 'las tres familias' : fams.length === 1 ? fams[0] : yy(fams)}` : 'Cambio de cada indicador al pasar a la ampliada'}; el efectivo externo ${yy(partes)}`;
}

export function render(el, { D }) {
  el.append(apertura('Comparador', 'Las seis configuraciones, lado a lado',
    'Tres estrategias, cada una en su versión original y en su versión ampliada. Las seis usan el mismo motor de cálculo, el mismo método de mano de obra y los mismos 23 escenarios adversos: sus cifras se comparan fila por fila.'));
  el.append(selectorCmp({ pegado: true, id: 'cmp-barra' }));

  // ---------------- respuestas rápidas
  el.append(bloque('respuestas', 'Respuestas rápidas',
    prosa('Cuál de las configuraciones elegidas sobresale en cada pregunta. Si dos quedan dentro del umbral de materialidad, figuran las dos.'),
    siguiendo(sel => respuestas(D, sel)),
    h('p', { class: 'chico' }, 'Régimen: promedio de 2042 a 2051. Escenarios adversos: los 23 comunes, con la regla de crecimiento. ' + TXT_UMBRAL)));

  // ---------------- tabla ejecutiva y original frente a ampliada
  let modo = 'valores';
  const cont = h('div');
  const pintarT = () => cont.replaceChildren(siguiendo(sel => modo === 'valores'
    ? [tablaCmp(D, sel, undefined, { caption: `${nombreSel(sel)}: indicadores del caso central` }),
      h('p', { class: 'chico' }, 'En negrita, el valor más favorable de cada fila y los que quedan dentro del umbral de materialidad. Presupuesto, inversión, capital sin comprometer y hectáreas no tienen un sentido favorable: no se marcan.')]
    : [tablaDif(D, famDe(sel), undefined, { caption: `Original frente a ampliada de ${famDe(sel).join(', ')}` }),
      h('p', { class: 'chico' }, 'La diferencia es ampliada menos original. Debajo, el cambio en porcentaje, o «prácticamente igual» cuando queda dentro del umbral de materialidad. ' + TXT_UMBRAL)]));
  pintarT();
  el.append(bloque('tabla', 'Tabla comparativa',
    prosa('Los indicadores están agrupados por tema. El nombre de cada indicador lleva a su definición.'),
    h('div', { class: 'controles' }, h('label', {}, 'Ver'), seg([{ k: 'valores', t: 'Valores de cada configuración' }, { k: 'dif', t: 'Original frente a ampliada' }], modo, k => { modo = k; pintarT(); }, 'Modo de la tabla')),
    cont));

  // ---------------- indicadores principales en barras
  const BAR = ['ext', 'treg', 'cobT', 'e20', 'bind', 'emp'].map(indK);
  el.append(bloque('barras', 'Los indicadores principales',
    siguiendo(sel => barrasCfg(D, sel, BAR, { titulo: mayus([fraseLider(D, sel, 'ext', 'pide menos efectivo', 'piden menos efectivo', 'el efectivo externo es prácticamente igual'),
        fraseLider(D, sel, 'treg', 'transfiere más por año', 'transfieren más por año', 'la transferencia anual es prácticamente igual'),
        fraseLider(D, sel, 'bind', 'deja más beneficio institucional', 'dejan más beneficio institucional', 'el beneficio institucional es prácticamente igual')].join('; ')),
        bajada: 'Cada panel tiene su propia escala, desde cero. Régimen: promedio de 2042 a 2051. Cobertura en porcentaje del gasto.' }))));

  // ---------------- 25 años
  el.append(bloque('tiempo', 'Cómo evoluciona cada configuración de 2027 a 2051',
    prosa('Cada familia en su panel, con la misma escala para las tres. La original va con línea continua y la ampliada con línea punteada.'),
    ...evolucion(D)));

  // ---------------- capital, territorio y beneficio
  el.append(bloque('dispersion', 'Capital, territorio y beneficio',
    prosa('Cada punto es una configuración. La línea une la original con la ampliada de la misma familia: muestra hacia dónde se mueve al poner más tierra en uso.'),
    siguiendo(sel => { const fams = famDe(sel).filter(p => sel.includes(p) && sel.includes(p + 'a'));
      const mejora = fams.length && fams.every(p => { const o = cfgP(D, p).ind, a = cfgP(D, p + 'a').ind; return a.bind > o.bind && !esMarginal(a.bind - o.bind, o.bind, 'usd') && (a.ext <= o.ext || esMarginal(a.ext - o.ext, o.ext, 'usd')); });
      return dispersionCfg(D, sel, { titulo: mejora ? `En ${fams.length === 3 ? 'las tres familias' : fams.join(' y ')}, la ampliada deja más beneficio institucional con un efectivo externo menor o prácticamente igual`
        : 'Beneficio institucional frente al efectivo externo y a las hectáreas en uso', bajada: 'Efectivo externo necesario y hectáreas en uso (horizontal) frente al beneficio institucional descontado (vertical), caso central.' }); })));

  // ---------------- qué gana y qué arriesga cada ampliada
  el.append(bloque('ampliadas', 'Qué gana y qué arriesga cada ampliada',
    prosa(D.am.meta.criterio.regla, D.am.meta.criterio.no_superior),
    siguiendo(sel => { const fams = famDe(sel);
      return [difFamilias(D, fams, { titulo: tituloDif(D, fams),
        bajada: 'Cambio de la original a la ampliada, en porcentaje de la original, con la misma escala para las tres familias. Las barras vacías quedan dentro del umbral de materialidad.' }),
        gananciasRiesgos(D, fams)]; })));

  // ---------------- actividades que cambian
  const C = D.am.cambios, ADEF = { ...D.base.actividades_def, ...D.am.actividades_def };
  const TIPO = { nueva: 'nueva', ampliada: 'más escala', reducida: 'menos escala', eliminada: 'sale del plan', 'sin cambio de escala': 'misma escala' };
  el.append(bloque('actividades', 'Qué actividades productivas cambian',
    prosa('Las granjas, la guadua, la agroindustria y el rodeo de C son iguales en la original y en la ampliada. Cambian los cultivos del bloque norte, el café con manejo técnico de A y B y el arroz del borde del bajo.'),
    siguiendo(sel => h('div', { class: 'cols3 cmp-act' }, famDe(sel).map(p => h('div', { style: `--fam:${COLP[p]}` }, h('h3', { class: 'cmp-act-t' }, epc(p + 'a'), `${p} ampliada`),
      h('p', { class: 'chico' }, `+${fmt(cfgU(D, p + 'a').usada - cfgU(D, p).usada, 2)} ha en uso sobre ${p} original. ${D.am.meta.familias[p].resumen.split(': ').slice(1).join(': ').replace(/^./, c => c.toUpperCase())}`),
      h('ul', { class: 'lista-reglada' }, C[p].actividades.filter(x => x.tipo !== 'sin cambio de escala').map(x => h('li', {}, h('a', { href: ruta('actividad/' + x.a) }, ADEF[x.a] ? ADEF[x.a].n : x.n), h('span', { class: 'chico', style: 'display:block' }, `${TIPO[x.tipo]}: ${fmt(x.superficie.o, 2)} → ${fmt(x.superficie.a, 2)} ha en régimen`)))))))),
    h('p', {}, h('a', { href: ruta('produccion', { v: 'comparar-produccion' }) }, 'Ver actividades y productos de las seis configuraciones en Producción'), '.')));

  el.append(siguiente(['Economía', 'Flujos, aportes, transferencias y rentabilidad de las seis', 'economia'], ['Riesgos', 'Las seis frente a los 23 escenarios adversos', 'riesgos'], ['Implementación', 'Cronogramas, hitos e inversiones de las seis', 'implementacion']));
}
