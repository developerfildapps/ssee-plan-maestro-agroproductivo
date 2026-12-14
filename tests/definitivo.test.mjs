// Versión 30 (14/12/2026): controles del proyecto definitivo. Corren en cada compilación de GitHub Actions.
// La tabla aprobada por la Orden el 14/12/2026 es el resultado esperado: estos valores no se ajustan para que el control pase.
import { readFileSync } from 'node:fs';
const D = JSON.parse(readFileSync(new URL('../public/data/proyecto.json', import.meta.url)));
const H = JSON.parse(readFileSync(new URL('../modelo/archivo/proyecto_historico.json', import.meta.url)));   // archivo de investigación
let ok = true;
const control = (bien, txt) => { console.log(bien ? 'OK  ' : 'FALLA', txt); ok = ok && bien; };
const F = D.definitivo, IM = ['A', 'B', 'C'], s = a => a.reduce((x, y) => x + y, 0), GASTO = 376200;
const APROB = { A: [100000, 96997, 145159, 138775, 26723, 0.440, 19.1], B: [200000, 180309, 109111, 171710, 26874, 0.528, 28.1], C: [300000, 216601, 103346, 172677, 26874, 0.530, 30.5] };

control(D.meta.version === '30' && F && F.version === '30' && D.meta.recomendada === null, 'versión 30 publicada sin propuesta recomendada');
for (const i of IM) {
  const P = F.props[i], m = P.m, [pres, ext, e20, t, ev, cob, emp] = APROB[i], im = D.impl[i];
  control(P.presupuesto === pres && im.tope === pres, `${i}: presupuesto máximo de ${pres}`);
  control(m.ext === ext && m.e20 === e20 && m.treg === t && m.evit === ev, `${i}: reproduce la tabla aprobada (efectivo ${m.ext}, VAN económico ${m.e20}, transferencia ${m.treg}, autoconsumo ${m.evit})`);
  control(Math.abs(m.cobT - cob) < 0.0006 && Math.abs(m.emp - emp) < 0.051, `${i}: cobertura ${(m.cobT * 100).toFixed(1)} % y empleo ${m.emp} como en la tabla aprobada`);
  control(Math.abs((m.treg + m.evit) / GASTO - m.cobT) < 0.0006 && Math.abs(m.apT - (m.treg + m.evit)) <= 1, `${i}: cobertura institucional = (transferencia + autoconsumo) / USD 376.200`);
  control(Math.abs(m.emp - (m.emp_prod + m.emp_com)) < 0.051 && m.ind <= m.emp_prod, `${i}: empleo = productivos + comerciales y los especializados están dentro de los productivos`);
  control(m.ext <= pres && Math.max(...P.serie.aporte_ext_acum) <= pres + 1 && m.holgura === pres - m.ext, `${i}: el efectivo externo y los aportes acumulados no superan el presupuesto`);
  control(Math.abs(s(im.fuentes.anual.aporte) - m.ext) <= Math.max(5, m.ext * 5e-5) && Math.abs(s(P.serie.aporte_ext) - m.ext) <= 2, `${i}: los aportes de fuentes y usos y los del plan suman el efectivo externo`);
  const caja = im.fuentes.mensual.caja, res = im.fuentes.mensual.reserva;
  control(caja.every((c, k) => c >= res[k] - 1), `${i}: la caja financiada nunca baja de la reserva de un mes de egresos`);
  control(P.serie.transf.every(x => x >= 0) && im.fuentes.anual.retiro.length === P.serie.transf.length && im.fuentes.anual.retiro.every((r, y) => Math.abs(r - P.serie.transf[y]) <= 1), `${i}: las transferencias no son negativas y fuentes y usos las reproduce año por año`);   // cada año se publica redondeado al dólar
  control(m.prim <= m.prims && m.prims <= m.madur, `${i}: primera transferencia ${m.prim}, sostenidas desde ${m.prims}, maduración ${m.madur}`);
  control(m.fallas.length === 0, `${i}: el plan cumple tierra, agua, reglas biológicas e instalaciones`);
  control(Math.abs(im.resumen.ext - m.ext) < 1 && Math.abs(im.resumen.e20 - m.e20) < 1 && im.resumen.cobT === m.cobT, `${i}: el resumen de la plataforma usa las métricas del proyecto definitivo`);
  const til = (F.diferencias.actividades.find(x => x.a === 'TIL') || {})[i];
  control(til && Math.abs(til.final - 2) < 1e-6, `${i}: dos hectáreas de tilapia`);
  const R = F.robustez.filas[i];
  control(R.base.ext === m.ext && R.base.e20 === m.e20, `${i}: el caso central de la robustez es la propuesta`);
  control(F.grid[i].p95.ext === R.p95.ext && F.grid[i].p95.e20 === R.p95.e20, `${i}: la grilla de precios y la robustez del laboratorio coinciden con precios −5 %`);
  control(R.nobuyer.e20 < 0 && R.nobuyer.ext > pres, `${i}: sin comprador de caña la propuesta no es rentable y pasa el presupuesto (se informa como limitación)`);
  control(F.planes[i].etapas.every(e => e.aporte_acum <= pres + 1), `${i}: ninguna etapa del plan ejecutable supera el presupuesto`);
  control(F.planes[i].decisiones.length >= 10, `${i}: el plan ejecutable tiene sus decisiones condicionadas`);
}
// la comparación no oculta que A tiene más VAN económico ni que B y C tienen más cobertura y empleo
const M = i => F.props[i].m;
control(M('A').e20 > M('B').e20 && M('A').e20 > M('C').e20 && F.comparacion.hechos[0].startsWith('A tiene el mayor VAN económico'), 'A tiene el mayor VAN económico y la comparación lo dice');
control(M('B').cobT > M('A').cobT && M('C').cobT > M('A').cobT && M('B').emp > M('A').emp && M('C').emp > M('A').emp && /más cobertura y más empleo a cambio de menor eficiencia económica/.test(F.comparacion.hechos[1]), 'B y C tienen más cobertura y empleo y la comparación lo dice');
control(IM.every(i => M(i).cobT < 0.6) && F.limitaciones.some(t => t.includes('60 %')), 'ninguna propuesta llega al 60 % y la limitación está publicada');
// alternativas documentadas y sin cambiar la selección
control(['A30_respaldo', 'C29tem', 'C29cob'].every(k => F.alternativas.some(a => a.id === k && a.pros.length && a.contras.length)), 'C29 temprana, C29 cobertura y A30 con respaldo financiero tienen ventajas y desventajas');
control(F.alternativas.every(a => !IM.includes(a.id)), 'las alternativas no reemplazan a las propuestas seleccionadas');
// oportunidades: no se suman a las proyecciones
control(F.oportunidades.length >= 7 && F.diag60.length >= 2 && F.diag60[F.diag60.length - 1].cobT >= 0.6 && F.diag60[F.diag60.length - 1].ext > 300000, 'el diagnóstico del 60 % se publica como oportunidad y pasa el presupuesto de C');
// sobrantes sin canal de venta: destino explícito, sin valor, documentados
for (const i of IM) {
  const SOB = D.impl[i].sobrantes, fis = D.impl[i].matriz.fis;
  control(Object.keys(SOB).every(p => fis[p].sobrante.every((v, y) => Math.abs(v - SOB[p][y]) < 0.5) && fis[p].sin_destino.every(v => v < 0.5)), `${i}: los sobrantes tienen destino explícito (${Object.keys(SOB).join(', ') || 'ninguno'})`);
}
control(H.inconsistencias.some(x => x.n === 'Sobrantes sin canal de venta') && F.limitaciones.some(t => t.includes('sobrantes')), 'los sobrantes están documentados como limitación y su corrección en el archivo de investigación');
// el plan de 2027 no tiene obra avícola: las carnes empiezan en 2037
control(IM.every(i => D.impl[i].fisico.slice(0, 10).every(f => f.pollitos === 0)) && IM.every(i => !D.gantt[i].some(t => t.tipo === 'obra' && t.id === 'SIT' && t.inicio < 2037)), 'pollos y sitio de granjas desde 2037 en las tres propuestas');
console.log(ok ? '\nRESULTADO definitivo: OK' : '\nRESULTADO definitivo: HAY FALLAS');
process.exit(ok ? 0 : 1);
