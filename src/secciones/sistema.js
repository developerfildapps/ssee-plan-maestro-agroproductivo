import { h, fmt, usd, state, seccion, nota, tabla, enlace, sum } from '../util.js';
import { grafico, ejeUSD } from '../charts.js';

// Cadenas productivas: origen → cantidad producida → transformación → cantidad final → consumo propio o venta → valor.
// Todo sale de los flujos físicos de la simulación del modelo (public/data/proyecto.json, impl.flujos), sin repartos arbitrarios.
let vista = 'anio';
const COL = { venta: '#1f3d2b', propio: '#b8913a', proceso: '#2f6f9f', obra: '#8b5e3c', sin: '#c9c2b2', compra: '#9b3b2f' };

export function render(main, ctx) {
  const { D } = ctx, i = state.impl, y = state.anio, im = D.impl[i], k = y - 2027, F = im.flujos, P = D.productos;
  const reg = vista === 'reg';
  const v = (arr) => !arr ? 0 : reg ? arr.slice(15, 25).reduce((s, x) => s + x, 0) / 10 : (arr[k] || 0);
  const fl = p => F[p] ? Object.fromEntries(Object.entries(F[p]).map(([kk, a]) => [kk, v(a)])) : null;
  const n = p => (P[p] || {}).n || p, u = p => (P[p] || {}).u_txt || '';
  const precio = p => (P[p] || {}).precio_local || (P[p] || {}).precio_otro || 0;
  const periodo = reg ? 'promedio anual de 2042 a 2051' : `año ${y}`;
  main.append(h('div', { class: 'eyebrow' }, 'Sistema productivo'), h('h1', {}, 'Qué se produce, qué se transforma y adónde va'));
  main.append(h('p', { class: 'lede' }, `Implementación ${i} · ${im.nombre}, ${periodo}. Cada cadena va del origen al destino final en su propia unidad física: no se suman kilos, litros y cañas entre sí. Producir, transformar, consumir en la casa y vender son cosas distintas y figuran por separado.`));
  main.append(h('div', { class: 'fila', role: 'radiogroup', 'aria-label': 'Período' }, ...[['anio', `Año ${y}`], ['reg', 'Régimen: promedio de 2042 a 2051']].map(([id, txt]) =>
    h('button', { class: 'btn ' + (vista === id ? '' : 'sec'), role: 'radio', 'aria-checked': vista === id ? 'true' : 'false', onclick: () => { vista = id; main.innerHTML = ''; render(main, ctx); } }, txt))));

  const barra = (partes, total) => {
    const t = total || sum(partes.map(p => p[1])) || 1;
    return h('div', { class: 'cadena-barra', role: 'img', 'aria-label': partes.filter(p => p[1] > 0.5).map(p => `${p[0]}: ${fmt(p[1])}`).join('; ') },
      ...partes.filter(p => p[1] > 0.5).map(([nom, val, col]) => h('div', { style: `width:${Math.max(1.5, 100 * val / t)}%;background:${col}`, title: `${nom}: ${fmt(val)}` }, 100 * val / t > 12 ? nom : '')));
  };
  const destino = (p, extra = []) => {
    const f = fl(p); if (!f) return null;
    const venta = f.v1 + f.v2;
    return [['Venta por pedidos', f.v1, COL.venta], ['Venta a otros compradores', f.v2, '#3f7a5a'], ['Consumo de la casa', f.auto, COL.propio], ...extra, ['Merma', f.merma || 0, '#a7a08a'], ['Sin destino', f.desp, COL.sin]];
  };
  const cadenas = [];
  const card = (titulo, pasos, partes, total, valor, notaTxt) => h('div', { class: 'card cadena' }, h('h3', {}, titulo),
    h('ol', { class: 'pasos-cadena' }, ...pasos.filter(Boolean).map(t => h('li', { html: t }))), partes ? barra(partes, total) : null,
    partes ? h('p', { class: 'leyenda-cadena' }, ...partes.filter(p => p[1] > 0.5).map(([nom, val, col]) => h('span', {}, h('i', { style: `background:${col}` }), `${nom}: ${fmt(val)}`))) : null,
    valor ? h('p', { class: 'nota', html: valor }) : null, notaTxt ? h('p', { class: 'nota' }, notaTxt) : null);
  const ea = a => im.econ_act[a];
  const escala = a => ea(a) ? (reg ? ea(a).reg.fisico : (ea(a).anual.fisico[k] || 0)) : 0;
  const prodAct = (a, p) => ea(a) && ea(a).produccion[p] ? (reg ? ea(a).produccion_reg[p] : (ea(a).produccion[p][k] || 0)) : 0;
  const valor = (p) => { const f = fl(p); if (!f) return ''; const pr = P[p] || {}; return `Facturación ${usd(f.v1 * (pr.precio_local || 0) + f.v2 * (pr.precio_otro || 0))}; consumo de la casa valuado a precio de compra ${usd(f.auto * (pr.precio_compra || 0))}.`; };

  // pollos
  const fp = fl('pollo');
  if (fp && fp.bruto > 0.5) {
    const pollitos = escala('POC'), faen = pollitos * D.avicola.base.faenados / D.avicola.base.pollitos;
    cadenas.push(card('Pollos', [`Ingresan ${fmt(pollitos)} pollitos BB comprados y se faenan unos ${fmt(faen)} pollos, con 5 % de mortalidad.`, `Dan ${fmt(fp.bruto)} kg de pollo en canal, a ${fmt(fp.bruto / Math.max(faen, 1), 2)} kg por pollo.`, `Destino del pollo en canal, en kg:`],
      destino('pollo'), fp.bruto, valor('pollo')));
  }
  // cerdos y chacinados
  const fc = fl('cerdo');
  if (fc && fc.bruto > 0.5) {
    const kgCerdo = 73.5, chac = ['chp', 'chl', 'chc'].filter(q => F[q]);
    const usoChac = chac.map(q => { const act = q.toUpperCase(); const ua = (D.actividades.find(a => a.a === act) || {}).unidad || {}; const r = ua.out ? -ua.out.cerdo / ua.out[q] : 1.2; return [q, prodAct(act, q) * r]; });
    cadenas.push(card('Cerdos y chacinados', [`El plantel propio da unos ${fmt(fc.bruto / kgCerdo)} cerdos terminados, con ${fmt(kgCerdo, 1)} kg de canal por cerdo: ${fmt(fc.bruto)} kg de canal.`,
      ...usoChac.filter(([, x]) => x > 0.5).map(([q, x]) => `${fmt(x)} kg de cerdo van a ${n(q).toLowerCase()} y dan ${fmt(fl(q).bruto)} kg, de los que se venden ${fmt(fl(q).v1 + fl(q).v2)} kg y la casa consume ${fmt(fl(q).auto)} kg.`),
      'Destino de la carne de cerdo, en kg de canal:'], destino('cerdo', [['A chacinados', fc.proceso, COL.proceso]]), fc.bruto,
      `${valor('cerdo')} Chacinados: facturación ${usd(sum(chac.map(q => { const f = fl(q); return f.v1 * precio(q); })))}. El cerdo que va a chacinados no se factura dos veces: se cobra como chacinado.`));
  }
  // leche y queso
  const fle = fl('leche');
  if (fle && fle.bruto > 0.5) {
    const vacas = ['VAK', 'VAS', 'VAB', 'VAKr', 'VASr', 'VABr'].reduce((s, a) => s + escala(a), 0), fq = fl('queso');
    cadenas.push(card('Leche y queso', [`${fmt(vacas)} vacas dan ${fmt(fle.bruto)} litros de leche, ${fmt(fle.bruto / Math.max(vacas, 1))} litros por vaca y por año en el promedio del rodeo. El modelo no separa vacas en ordeño y secas.`,
      fq ? `${fmt(fle.proceso)} litros van a la quesería y dan ${fmt(fq.bruto)} lb de queso fresco: se venden ${fmt(fq.v1 + fq.v2)} lb y la casa consume ${fmt(fq.auto)} lb.` : null, 'Destino de la leche, en litros:'],
      destino('leche', [['A queso', fle.proceso, COL.proceso], ['Cría de terneros', fle.uso || 0, COL.obra]]), fle.bruto, `${fq ? valor('queso') : ''} La leche no se vende cruda. Lo que no consume la casa va a queso, hasta 10 % sobre el volumen nominal de la planta; la que la planta no puede recibir queda para los terneros.`));
  }
  // suero de la quesería a la ración porcina (11/12/2026)
  const SQ = im.suero;
  if (SQ && Math.max(...SQ.generado) > 0.5) {
    const sv = key => reg ? sum(SQ[key].slice(15, 20)) / 5 : SQ[key][k];
    cadenas.push(card('Suero de la quesería', [`La quesería deja ${fmt(sv('generado'))} litros de suero, unos 7 por kilo de queso.`,
      sv('usado') > 0.5 ? `${fmt(sv('usado'))} litros entran líquidos en la ración de los cerdos en crecimiento y reemplazan ${fmt(sv('dmaiz'))} kg de maíz y ${usd(sv('dresto'))} de soya y otros insumos.` : 'En este período el ahorro no cubre el manejo y el suero va a la compostera.',
      'Destino del suero, en litros:'], [['Ración de los cerdos', sv('usado'), COL.propio], ['Compostera', sv('no_usado'), COL.obra], ['Pérdida de manejo', sv('perdida'), '#a7a08a']], sv('generado'),
      `Ahorro neto de la ración: ${usd(sv('ahorro') - sv('costo') - sv('jornales') * SQ.param.jornal)}. Es transferencia interna: no se factura. Detalle en <a href="#/suero">Suero en la ración porcina</a>.`));
  }
  // caña guadua
  const fca = fl('cana');
  if (fca && fca.bruto > 0.5) {
    const fpz = fl('canap') || { v1: 0, v2: 0, obra: 0, bruto: 0 }, cn = im.canas, compr = cn ? v(cn.compradas) : 0;
    cadenas.push(card('Caña guadua', [`La plantación propia cosecha ${fmt(fca.bruto)} cañas.`, fca.proceso > 0.5 ? `${fmt(fca.proceso)} se preservan en la planta; de ellas se venden ${fmt(fpz.v1 + fpz.v2)}${fpz.obra > 0.5 ? ` y ${fmt(fpz.obra)} van a la obra de galpones` : ''}.` : 'La planta de preservado todavía no funciona.',
      fca.obra > 0.5 ? `${fmt(fca.obra)} cañas sin preservar van a la obra de galpones.` : null, compr > 0.5 ? `Para la obra se compran ${fmt(compr)} cañas.` : null, 'Destino de las cañas cosechadas:'],
      [['Venta rolliza', fca.v1 + fca.v2, COL.venta], ['Preservada y vendida', fpz.v1 + fpz.v2, '#3f7a5a'], ['Obra de galpones', fca.obra + fpz.obra, COL.obra], ['Sin destino', fca.desp + fpz.desp, COL.sin]], fca.bruto,
      `Facturación: caña rolliza ${usd((fca.v1 + fca.v2) * precio('cana'))}, preservada ${usd((fpz.v1 + fpz.v2) * precio('canap'))}. La caña de obra no se vende.`));
  }
  // maíz
  const A = im.anual, mzP = v(A.maiz_prod), mzU = v(A.maiz_uso), mzC = v(A.maiz_comp), mzV = v(A.maiz_vend);
  if (mzU > 0.5 || mzP > 0.5) {
    const usos = Object.entries(im.econ_act).map(([a, e]) => [a, reg ? e.reg.maiz_kg : (e.anual.maiz_kg[k] || 0)]).filter(([, x]) => x > 0.5).sort((a, b) => b[1] - a[1]);
    const nomA = a => (D.actividades.find(x => x.a === a) || {}).n || a;
    cadenas.push(card('Maíz para el alimento', [`La finca produce ${fmt(mzP / 1000, 1)} t de maíz y compra ${fmt(mzC / 1000, 1)} t como insumo.`, `La planta de alimento usa ${fmt(mzU / 1000, 1)} t: ${usos.map(([a, x]) => `${nomA(a).toLowerCase()} ${fmt(x / 1000, 1)} t`).join('; ')}.`, mzV > 0.5 ? `Se venden ${fmt(mzV / 1000, 1)} t de maíz propio.` : null, 'Origen del maíz que usa la planta, en kg:'],
      [['Maíz propio', Math.min(mzP, mzU), COL.propio], ['Maíz comprado', mzC, COL.compra]], mzU, 'El maíz propio que va al alimento es una transferencia interna: no se factura. El comprado es un costo de las actividades que lo usan.'));
  }
  // maní
  const fmc = fl('manic');
  if (fmc && fmc.bruto > 0.5) { const fm = fl('mani'); cadenas.push(card('Maní', [`El maní de invierno da ${fmt(fmc.bruto)} lb en cáscara.`, `${fmt(fmc.proceso)} lb van al procesado y dan ${fmt(fm ? fm.bruto : 0)} lb de maní tostado, pasta y sal prieta.`, 'Destino del maní en cáscara, en lb:'], destino('manic', [['A procesado', fmc.proceso, COL.proceso]]), fmc.bruto, fm ? valor('mani') : '')); }
  // productos sin transformación
  const simples = ['tilapia', 'huevo', 'miel', 'cafe', 'cacao', ...Object.keys(D.agro.especies), 'plat', 'arroz', 'legum'].filter(p => F[p] && fl(p).bruto > 0.5);
  main.append(seccion('Cadenas productivas', `Valores del ${periodo}. Las barras muestran el destino de cada producto en su unidad.`, h('div', { class: 'grid g2' }, ...cadenas)));
  main.append(seccion('Productos que se venden o se consumen tal como salen', null, tabla(['Producto', 'Unidad', 'Producido', 'Venta', 'Consumo de la casa', 'Merma', 'Facturación', 'Consumo valuado'],
    simples.map(p => { const f = fl(p), pr = P[p] || {}; return [n(p), u(p), fmt(f.bruto), fmt(f.v1 + f.v2), fmt(f.auto), fmt(f.merma || 0), usd(f.v1 * (pr.precio_local || 0) + f.v2 * (pr.precio_otro || 0)), usd(f.auto * (pr.precio_compra || 0))]; }), { num: [2, 3, 4, 5, 6, 7] })));

  // flujo económico
  const prods = Object.keys(F).filter(p => fl(p) && fl(p).bruto > 0.5);
  const filas = prods.map(p => { const f = fl(p), pr = P[p] || {}; const fac = f.v1 * (pr.precio_local || 0) + f.v2 * (pr.precio_otro || 0), aho = f.auto * (pr.precio_compra || 0);
    const tr = (f.proceso + f.obra) * (pr.precio_local || pr.precio_otro || pr.precio_compra || 0); return [n(p), fac, aho, tr]; }).filter(r => r[1] + r[2] + r[3] > 0.5).sort((a, b) => b[1] - a[1]);
  const facTot = sum(filas.map(r => r[1])), ventasModelo = v(A.ventas);
  const ee = h('div', { class: 'chart alto' });
  main.append(seccion('Flujo económico', `Facturación externa por producto, ${periodo}. El consumo de la casa se valúa al precio que la casa pagaría y no es dinero. La materia prima propia que se transforma figura aparte, a precio de referencia, y no se suma a la facturación.`, ee,
    tabla(['Producto', 'Facturación externa', 'Consumo de la casa valuado', 'Materia prima propia entregada a otra actividad (referencia, no facturación)'], [...filas.map(r => [r[0], usd(r[1]), usd(r[2]), r[3] > 0.5 ? usd(r[3]) : '0']),
      Object.assign(['<b>Total</b>', `<b>${usd(facTot)}</b>`, `<b>${usd(sum(filas.map(r => r[2])))}</b>`, 'no se suma'], { _cls: 'total' })], { num: [1, 2, 3] }),
    h('p', { class: 'nota' }, `Facturación total del modelo en el mismo período: ${usd(ventasModelo)}. La diferencia, ${usd(ventasModelo - facTot)}, es el maíz vendido y la teca de lindero.`)));
  grafico(ee, { aria: 'Facturación externa por producto', grid: { left: 190 }, xAxis: ejeUSD(), yAxis: { type: 'category', data: filas.map(r => r[0]).reverse(), axisLabel: { width: 180, overflow: 'truncate' } },
    series: [{ name: 'Facturación externa', type: 'bar', data: filas.map(r => Math.round(r[1])).reverse(), color: COL.venta }, { name: 'Consumo de la casa valuado', type: 'bar', data: filas.map(r => Math.round(r[2])).reverse(), color: COL.propio }], legend: {} });
  const SB = D.sistema.subproductos || {};
  main.append(seccion('Subproductos', 'Implementación C, promedio de 2042 a 2046. Cantidades estimadas con coeficientes técnicos. Ninguno se factura.', tabla(['Subproducto', 'Cantidad por año', 'Destino', 'Nota'],
    Object.values(SB).map(s => [s.n, `${fmt(s.reg)} ${s.u}`, s.destino, s.nota]), { num: [1] }), h('ul', {}, ...D.sistema.no_modelado.map(t => h('li', {}, t)))));
  main.append(nota(`Fuente: flujos físicos de la simulación del modelo para la implementación ${i}. Cada cifra se concilia con la producción del modelo: producido = transformado + obra y uso interno + venta + consumo de la casa + merma. La matriz completa está en <a href="#/destino">Destino de la producción</a>. Ver la economía por actividad en <a href="${enlace('actividades')}">Actividades</a>.`));
}
export function actualiza(st, p, ctx) { ctx.main.innerHTML = ''; render(ctx.main, ctx); }
