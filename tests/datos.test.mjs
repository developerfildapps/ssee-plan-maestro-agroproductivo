// Controles de los datos publicados: cifras de control, identidades contables, balances y ausencia de referencias internas.
import { readFileSync, existsSync } from 'node:fs';
const D = JSON.parse(readFileSync(new URL('../public/data/proyecto.json', import.meta.url)));
let n = 0, fallas = 0;
const ok = (c, m) => { n++; if (!c) { fallas++; console.error('FALLA', m); } };
const cerca = (a, b, t, m) => ok(Math.abs(a - b) <= t, `${m}: ${a} frente a ${b}`);
const sum = a => a.reduce((s, x) => s + x, 0), reg = a => sum(a.slice(15, 25)) / 10;
// cifras de control aprobadas (valores redondeados de referencia)
const CTRL = {
  A: { tope: 100000, ext: 93203, sin: 6797, vancj: 240454, e20: 113046, bind: 354285, treg: 133831, evit: 26723, cobT: 42.7, cob41: 10.7, cob51: 24.9, T41: 247753, T51: 1586060, ev51: 525454, prim: 2032, prims: 2038, madur: 2042, tir_mon: 21.6, tir_inst: 34.0, emp: 19.5 },
  B: { tope: 200000, ext: 158507, sin: 41493, vancj: 193935, e20: 65688, bind: 284913, treg: 162378, evit: 26874, cobT: 50.3, cob41: 6.5, cob51: 25.9, T41: 48351, T51: 1672129, ev51: 526382, prim: 2039, prims: 2039, madur: 2042, tir_mon: 15.6, tir_inst: 23.1, emp: 28.5 },
  C: { tope: 300000, ext: 158507, sin: 141493, vancj: 193935, e20: 65688, bind: 284913, treg: 162378, evit: 26874, cobT: 50.3, cob41: 6.5, cob51: 25.9, T41: 48351, T51: 1672129, ev51: 526382, prim: 2039, prims: 2039, madur: 2042, tir_mon: 15.6, tir_inst: 23.1, emp: 28.5 } };
const PCT = ['cobT', 'cob41', 'cob51', 'tir_mon', 'tir_inst'];
for (const p of 'ABC') {
  const I = D.props[p].ind, a = D.props[p].anual, c = CTRL[p];
  for (const [k, v] of Object.entries(c)) {
    const x = k === 'tope' ? D.props[p].tope : k === 'sin' ? I.sin_comprometer : I[k];
    if (PCT.includes(k)) cerca(Math.round(x * 1000) / 10, v, 1e-9, `${p} ${k}`);
    else if (k === 'emp') cerca(Math.round(x * 10) / 10, v, 1e-9, `${p} ${k}`);
    else cerca(Math.round(x), v, 0, `${p} ${k}`);
  }
  for (let y = 0; y < 25; y++) {
    cerca(a.excedente[y], a.ventas[y] - a.costos[y] - a.mano_obra[y] - a.estructura[y] - a.camal[y], 0.01, `${p} excedente ${2027 + y}`);
    cerca(a.flujo[y], a.excedente[y] - a.reposicion[y] - a.capital_trabajo[y] - a.inversion[y], 0.01, `${p} flujo ${2027 + y}`);
    cerca(a.cobertura[y], (a.transferencia[y] + a.autoconsumo[y]) / a.gasto[y], 1e-9, `${p} cobertura ${2027 + y}`);
    ok(a.transferencia[y] >= -1e-6, `${p} transferencia negativa ${2027 + y}`);
  }
  cerca(sum(D.props[p].mensual.flujo), sum(a.flujo), 1, `${p} caja mensual y flujo anual en el horizonte`);
  for (let y = 0; y < 25; y++) cerca(sum(D.props[p].mensual.flujo.slice(12 * y, 12 * y + 12)), a.flujo[y], 0.01, `${p} flujo ${2027 + y} igual a la suma de sus doce meses`);
  cerca(sum(a.aporte_externo), I.ext, 0.01, `${p} suma de aportes`);
  cerca(sum(D.props[p].mensual.aporte), I.ext, 0.01, `${p} suma de aportes mensuales`);
  cerca(I.sin_comprometer, D.props[p].tope - I.ext, 0.01, `${p} sin comprometer`);
  cerca(I.treg, reg(a.transferencia), 0.01, `${p} transferencia de régimen`);
  cerca(I.evit, reg(a.autoconsumo), 0.01, `${p} autoconsumo de régimen`);
  ok(I.ext <= D.props[p].tope, `${p} dentro del presupuesto`);
  for (const [k, v] of Object.entries(D.props[p].productos)) for (let y = 0; y < 25; y++)
    cerca(v.produccion[y], v.autoconsumo[y] + v.venta[y] + v.uso_interno[y] + v.sobrante[y] + v.residuo[y], 0.01, `${p} balance ${k} ${2027 + y}`);
  ok(D.props[p].agua.faltante === 0, `${p} faltante de agua`);
}
for (const k of ['ventas', 'transferencia', 'aporte_externo', 'autoconsumo', 'empleo']) ok(JSON.stringify(D.props.B.anual[k]) === JSON.stringify(D.props.C.anual[k]), `C igual a B en ${k}`);
// comparación A → B
cerca(D.comparacion.BA.capital, D.props.B.ind.ext - D.props.A.ind.ext, 0.01, 'capital adicional de B');
cerca(D.comparacion.BA.transferencia, D.props.B.ind.treg - D.props.A.ind.treg, 0.01, 'transferencia adicional de B');
cerca(Math.round(D.comparacion.BA.tir_inst * 1000) / 10, 0.7, 1e-9, 'rentabilidad incremental institucional');
// escenarios
const E = D.escenarios; ok(E.lista.length === 23, '23 escenarios');
for (const v of ['A', 'B', 'C', 'A200']) for (const e of E.lista) ok(E.resultados[v][e.k] && E.resultados[v][e.k].criterios, `${v} ${e.k} sin resultado`);
ok(E.resumen.A200.cumplen_todos === 19, 'A con USD 200.000 cumple todo en 19');
ok(E.resumen.A.cumplen_todos === 14 && E.resumen.B.cumplen_todos === 13 && E.resumen.C.cumplen_todos === 13, 'A cumple todo en 14, B y C en 13');
for (const v of ['A', 'B', 'C', 'A200']) ok(Object.values(E.resumen[v].cumplen).every(c => c <= E.lista.length) && Object.values(E.resumen[v].decisiones).reduce((s, x) => s + x, 0) === E.lista.length, `${v} conteos sobre ${E.lista.length} escenarios`);
// precio de la caña: conjunto aparte, cinco casos por variante
const PC = D.guadua.precios; ok(PC.escenarios.length === 5 && PC.filas.length === 20, 'cinco casos de precio por variante');
for (const v of ['A', 'B', 'C', 'A200']) { const c = PC.filas.find(x => x.variante === v && x.escenario === 'central'); ok(c && Math.round(c.adaptativa.e20) === Math.round(D.props[v === 'A200' ? 'A' : v].ind.e20), `${v} precio central igual al caso central`); }
ok(PC.escenarios.every(e => !E.lista.some(x => x.k === e.k)), 'precios fuera de los 23 escenarios');
// alternativas
const alt = Object.fromEntries(D.alternativas.map(a => [a.id, a]));
ok(D.alternativas[0].id === 'A_respaldo', 'A con USD 200.000 primero'); cerca(Math.round(alt.BC_piloto.ind.ext), 194594, 0, 'B con piloto');
ok(alt.tempranas.cuidados.some(c => c.includes('lácteo')), 'aviso del componente lácteo');
// validaciones: el agua no es una validación pendiente
ok(!D.validaciones.some(v => /aforo|arroyo|prueba de bombeo/i.test(JSON.stringify(v))), 'sin validaciones de agua');
ok(D.validaciones.every(v => v.que && v.porque && v.como && v.quien && v.cuando && v.inversion && v.desfavorable), 'validaciones completas');
// glosario
ok(D.glosario.length >= 25 && D.glosario.every(g => g.n && g.d && g.f && g.u), 'glosario completo');
// sin referencias internas
const txt = JSON.stringify(D);
for (const re of [/\bversi[oó]n\b/i, /\bv\d{2}\b/, /\bH\d\d\b/, /laboratorio/i, /usuario/i, /corrida/i, /archivad/i, /hallazgo/i, /\b[ABC]30\b/, /C29/]) ok(!re.test(txt), `referencia interna ${re}`);
ok(D.parametros.some(x => /camal/i.test(x.n) && x.cert === 'hipotesis'), 'camal como hipótesis, no como cotización');
// descargas
const idx = JSON.parse(readFileSync(new URL('../public/descargas/indice.json', import.meta.url)));
for (const x of idx) ok(existsSync(new URL('../public/descargas/' + x.archivo, import.meta.url)), `descarga ${x.archivo}`);
ok(idx.length === 10, 'diez descargas');
console.log(`${n - fallas} de ${n} controles pasan`); if (fallas) process.exit(1);
