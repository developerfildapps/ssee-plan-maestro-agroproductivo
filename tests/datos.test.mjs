// Controles de los datos publicados: cifras de control, identidades contables, balances y ausencia de referencias internas.
import { readFileSync, existsSync } from 'node:fs';
const D = JSON.parse(readFileSync(new URL('../public/data/proyecto.json', import.meta.url)));
let n = 0, fallas = 0;
const ok = (c, m) => { n++; if (!c) { fallas++; console.error('FALLA', m); } };
const cerca = (a, b, t, m) => ok(Math.abs(a - b) <= t, `${m}: ${a} frente a ${b}`);
const sum = a => a.reduce((s, x) => s + x, 0), reg = a => sum(a.slice(15, 25)) / 10;
// cifras de control aprobadas (valores redondeados de referencia)
const CTRL = {
  // A y C con la rotación del maní con 2,75 ha de vegetación secundaria del norte (corrección del 17/12/2026)
  A: { tope: 100000, ext: 95732, sin: 4268, vancj: 236267, e20: 108045, bind: 349926, treg: 133262, evit: 26723, cobT: 42.5, cob41: 10.6, cob51: 24.8, T41: 243172, T51: 1575791, ev51: 525454, prim: 2032, prims: 2038, madur: 2042, tir_mon: 21.2, tir_inst: 33.4, emp: 19.6 },
  B: { tope: 200000, ext: 158507, sin: 41493, vancj: 193935, e20: 65688, bind: 284913, treg: 162378, evit: 26874, cobT: 50.3, cob41: 6.5, cob51: 25.9, T41: 48351, T51: 1672129, ev51: 526382, prim: 2039, prims: 2039, madur: 2042, tir_mon: 15.6, tir_inst: 23.1, emp: 28.5 },
  // C: cría bovina en el lote anexado, con calendario mensual de pagos de sus obras (corrección del 16/12/2026)
  C: { tope: 200000, ext: 151665, sin: 48335, vancj: 197680, e20: 52061, bind: 316677, treg: 118912, evit: 27101, cobT: 38.8, cob41: 12.7, cob51: 24.3, T41: 333465, T51: 1522580, ev51: 537563, prim: 2031, prims: 2038, madur: 2042, tir_mon: 17.9, tir_inst: 26.3, emp: 20.5 } };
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
// C: granja porcina con reproducción propia, núcleo de aves y cría bovina para la casa; sin producción láctea
const PCc = D.props.C, RO = PCc.rodeo;
ok(['CRP', 'NDP', 'BOV'].every(a => PCc.actividades[a] && D.actividades_def[a]), 'C con sus actividades propias definidas');
ok(!['leche', 'queso', 'suero'].some(q => q in PCc.productos), 'C sin producción láctea');
cerca(Math.round(sum(PCc.actividades.CRP.inversion) + sum(PCc.actividades.NDP.inversion) + sum(PCc.actividades.BOV.inversion)) > 0 ? 1 : 0, 1, 0, 'inversiones propias de C');
cerca(Math.round(RO.auto_37_51 * 1000) / 10, 50.8, 1e-9, 'carne vacuna propia 2037-2051');
ok(RO.tabla.length === 25 && RO.tabla[0].stock_inicial === 4, 'rodeo inicial de 4 cabezas');
ok(RO.tabla.every(t => t.uso <= 1 + 1e-9), 'rodeo dentro de la capacidad del lote');
ok(RO.tabla.every(t => t.carne_cons <= t.demanda + 1e-9), 'carne propia sin superar la demanda');
for (let y = 0; y < 25; y++) cerca(PCc.productos.res.autoconsumo[y], RO.tabla[y].carne_cons, 1e-6, `carne vacuna al comedor ${2027 + y}`);
// sensibilidad de la guadua de C: misma grilla que A y B, y la celda central reproduce el caso central de C
const GC = D.guadua.grilla.filter(x => x.propuesta === 'C');
ok(GC.length === 12 && ['A', 'B'].every(q => D.guadua.grilla.filter(x => x.propuesta === q).length === 12), 'grilla de guadua con doce celdas por estrategia');
const gc0 = GC.find(x => x.rendimiento === 1 && x.curva === 'modelo');
ok(gc0 && gc0.ext === Math.round(PCc.ind.ext) && Math.abs(gc0.e20 - PCc.ind.e20) < 0.01, 'celda central de la grilla de C igual al caso central');
for (const [r, c, e] of [[1, 'prudente', 'cosecha_lenta'], [0.8, 'modelo', 'rend_0,8'], [0.73, 'modelo', 'rend_0,73'], [0.8, 'prudente', 'rend_0,8_lenta']]) {
  const g = GC.find(x => x.rendimiento === r && x.curva === c), f = D.escenarios.resultados.C[e].fijo;
  ok(g && g.ext === f.ext && Math.abs(g.e20 - f.e20) < 0.01, `grilla de C igual al escenario ${e} con plan fijo`); }
ok(Object.values(D.escenarios.resultados.C).every(x => JSON.stringify(x.fijo) === JSON.stringify(x.adaptativa)), 'C: plan adaptativo igual al fijo en todos los escenarios');
ok(D.guadua.precios.filas.filter(x => x.variante === 'C').every(x => JSON.stringify(x.fijo) === JSON.stringify(x.adaptativa)), 'C: la regla de fines de 2027 no conoce el precio de la caña');
ok(D.regla.C.observables && D.regla.C.no_observables.some(x => /guadua/i.test(x)), 'regla de C con lo observable a fines de 2027');
// calendario de pagos de las obras propias de C
const OBC = PCc.obras.filter(o => /^(BOV|INCc)/.test(o.k));
ok(OBC.length === 9 && OBC.every(o => o.fases && Math.abs(sum(o.fases.map(f => f.monto)) - o.costo) < 0.01 && o.pago && o.puesta_en_marcha), 'obras de C con meses de pago que suman su costo');
ok(OBC.filter(o => o.k.startsWith('BOV')).every(o => o.fases.every(f => f.mes >= 6)), 'obras del lote anexado pagadas después del relevamiento de 2027');
ok(OBC.find(o => o.k === 'BOVdiv').fases.every(f => f.mes < 96), 'potreros pagados antes del pastoreo rotativo de 2035');
ok(PCc.obras.filter(o => /^SIT/.test(o.k)).every(o => /^enero a marzo de \d{4}$/.test(o.pago)), 'sitio de granjas de C pagado de enero a marzo');
cerca(sum(PCc.mensual.flujo.slice(0, 300)), sum(PCc.anual.flujo), 0.5, 'caja mensual de C igual a la anual');
const vl = D.validaciones.find(v => /lote anexado/i.test(v.tema)); ok(vl && vl.anio === 2027 && /agua/.test(vl.que) && /capacidad de carga/.test(vl.que), 'relevamiento del lote en 2027 con agua y capacidad de carga');
ok(RO.politica && RO.politica.hembras_obj === 5 && RO.politica.mejora[0][0] === 2032 && RO.politica.mejora[1][0] === 2035 && RO.politica.rotativo_desde === 2035, 'rodeo con 5 hembras y pasturas en 2032 y 2035');
// dos sitios de cerdos de C sin doble conteo
const SC = D.territorio.sitios_cerdos_C;
ok(SC && SC.sitio2.construida_m2 > 0 && D.territorio.clases.GR2.usada.C > 0, 'segundo sitio de cerdos de C con superficie propia');
cerca(D.territorio.clases.GRJ.usada.C + D.territorio.clases.GR2.usada.C, 0.13287909196, 1e-6, 'techo de las granjas de C repartido sin cambiar el total');
ok(!D.territorio.clases.LAN || D.territorio.clases.LAN.anexo === true, 'el lote anexado no se suma al predio relevado');
ok(D.territorio.clases.LAN && D.territorio.clases.LAN.anexo && D.territorio.total_ha === 106.98, 'lote anexado fuera del predio relevado');
ok(JSON.stringify(D.props.B.anual) !== JSON.stringify(D.props.C.anual), 'C es una explotación distinta de B');
// comparación A → B
cerca(D.comparacion.BA.capital, D.props.B.ind.ext - D.props.A.ind.ext, 0.01, 'capital adicional de B');
cerca(D.comparacion.BA.transferencia, D.props.B.ind.treg - D.props.A.ind.treg, 0.01, 'transferencia adicional de B');
cerca(Math.round(D.comparacion.BA.tir_inst * 1000) / 10, 1.2, 1e-9, 'rentabilidad incremental institucional');
// escenarios
const E = D.escenarios; ok(E.lista.length === 23, '23 escenarios');
for (const v of ['A', 'B', 'C', 'A200']) for (const e of E.lista) ok(E.resultados[v][e.k] && E.resultados[v][e.k].criterios, `${v} ${e.k} sin resultado`);
ok(E.resumen.A200.cumplen_todos === 19, 'A con USD 200.000 cumple todo en 19');
ok(E.resumen.A.cumplen_todos === 14 && E.resumen.B.cumplen_todos === 13 && E.resumen.C.cumplen_todos === 12, 'A cumple todo en 14, B en 13 y C en 12');
ok(E.resumen.C.decisiones['se ejecuta'] === 23, 'C se ejecuta en los 23 escenarios');
for (const v of ['A', 'B', 'C', 'A200']) ok(Object.values(E.resumen[v].cumplen).every(c => c <= E.lista.length) && Object.values(E.resumen[v].decisiones).reduce((s, x) => s + x, 0) === E.lista.length, `${v} conteos sobre ${E.lista.length} escenarios`);
// precio de la caña: conjunto aparte, cinco casos por variante
const PC = D.guadua.precios; ok(PC.escenarios.length === 5 && PC.filas.length === 20, 'cinco casos de precio por variante');
for (const v of ['A', 'B', 'C', 'A200']) { const c = PC.filas.find(x => x.variante === v && x.escenario === 'central'); ok(c && Math.round(c.adaptativa.e20) === Math.round(D.props[v === 'A200' ? 'A' : v].ind.e20), `${v} precio central igual al caso central`); }
ok(PC.escenarios.every(e => !E.lista.some(x => x.k === e.k)), 'precios fuera de los 23 escenarios');
// alternativas
const alt = Object.fromEntries(D.alternativas.map(a => [a.id, a]));
ok(D.alternativas[0].id === 'A_respaldo', 'A con USD 200.000 primero'); cerca(Math.round(alt.B_piloto.ind.ext), 194594, 0, 'B con piloto');
cerca(Math.round(alt.C_sin_rodeo.ind.e20), 92785, 0, 'C sin cría bovina');
ok(!D.alternativas.some(a => /lechería|quesería/i.test(JSON.stringify(a))), 'ninguna alternativa con lechería o quesería');
// validaciones: el agua no es una validación pendiente
ok(!D.validaciones.some(v => /aforo|arroyo|prueba de bombeo/i.test(JSON.stringify(v))), 'sin validaciones de agua');
ok(D.validaciones.every(v => v.que && v.porque && v.como && v.quien && v.cuando && v.inversion && v.desfavorable), 'validaciones completas');
// glosario
ok(D.glosario.length >= 25 && D.glosario.every(g => g.n && g.d && g.f && g.u), 'glosario completo');
// sin referencias internas
const txt = JSON.stringify(D);
for (const re of [/\bversi[oó]n\b/i, /\bv\d{2}\b/, /\bH\d\d\b/, /laboratorio/i, /usuario/i, /corrida/i, /archivad/i, /hallazgo/i, /\b[ABC]30\b/, /C29/, /refinada/i, /nueva D|alternativa D|\bD\b/, /misma explotación que B/i, /respaldo financiero/i]) ok(!re.test(txt), `referencia interna ${re}`);
ok(D.parametros.some(x => /camal/i.test(x.n) && x.cert === 'hipotesis'), 'camal como hipótesis, no como cotización');
// descargas
const idx = JSON.parse(readFileSync(new URL('../public/descargas/indice.json', import.meta.url)));
for (const x of idx) ok(existsSync(new URL('../public/descargas/' + x.archivo, import.meta.url)), `descarga ${x.archivo}`);
ok(idx.length === 12, 'diez descargas del plan aprobado y dos complementarias de las ampliadas');
ok(idx.slice(10).every(x => /variantes ampliadas/.test(x.archivo)), 'las descargas complementarias se identifican como ampliadas');

// ---------------- variantes ampliadas
import { createHash } from 'node:crypto';
ok(createHash('sha256').update(JSON.stringify(D.props)).digest('hex') === 'a2cc63d3fd8aa69be22ebdeacc271e5eae1b2ed8d6ee0b69e7f1691b6ec9bd0c', 'las originales son las del 17/12/2026, con la rotación del maní en A y C');
ok(createHash('sha256').update(JSON.stringify(D.props.B)).digest('hex') === 'b71129a61efe5c512188adcf74aebe90e6b42dc29f0669c4555b2a5dff4ce6f3', 'B es la publicada el 16/12/2026, sin cambios');
// rotación del maní: misma superficie y producción de maní, bloque de 2,75 ha en la vegetación secundaria desde 2028
for (const [p, hoja] of [['A', 'RCO'], ['C', 'RMZ']]) {
  const x = D.props[p].actividades, sup = x[hoja].superficie;
  ok(sup[0] === 0 && sup[1] > 0 && sup.slice(2, 25).every(v => Math.abs(v - 2.75) < 1e-9), `${p}: bloque de rotación de 2,75 ha desde 2028`);
  ok(x.MNI.superficie.slice(1, 25).every(v => Math.abs(v - 2.75) < 1e-9), `${p}: el maní conserva 2,75 ha por año`);
  ok(!x[hoja === 'RCO' ? 'RMZ' : 'RCO'] || Math.max(...x[hoja === 'RCO' ? 'RMZ' : 'RCO'].superficie) === 0, `${p}: una sola hoja de rotación`);
  ok(D.actividades_def[hoja] && D.actividades_def[hoja].clase === 'SEC', `${p}: la hoja de rotación ocupa vegetación secundaria`);
}
cerca(D.props.A.productos.manic.produccion[24], D.props.C.productos.manic.produccion[24], 1e-6, 'A y C producen el mismo maní');
ok(!D.props.B.actividades.RCO && !D.props.B.actividades.RMZ, 'B no rota maní');
ok(D.validaciones.some(v => v.familias === 'AC' && v.solo_original), 'validación del bloque de rotación para A y C');
const AM = JSON.parse(readFileSync(new URL('../public/data/ampliadas.json', import.meta.url)));
const CTRL_A = { A: { ext: 92475, vancj: 245241, bind: 359693 }, B: { ext: 153032, vancj: 202704, bind: 293661 }, C: { ext: 150874, vancj: 202731, bind: 322215 } };
for (const p of 'ABC') {
  const I = AM.props[p].ind, a = AM.props[p].anual, o = D.props[p];
  for (const [k, v] of Object.entries(CTRL_A[p])) cerca(Math.round(I[k]), v, 0, `${p} ampliada ${k}`);
  ok(AM.props[p].tope === o.tope, `${p} ampliada con el presupuesto de la original`);
  ok(JSON.stringify(Object.keys(AM.props[p]).sort()) === JSON.stringify(Object.keys(o).sort()), `${p} ampliada con la misma forma de datos`);
  for (let y = 0; y < 25; y++) {
    cerca(a.excedente[y], a.ventas[y] - a.costos[y] - a.mano_obra[y] - a.estructura[y] - a.camal[y], 0.01, `${p} ampliada excedente ${2027 + y}`);
    cerca(a.flujo[y], a.excedente[y] - a.reposicion[y] - a.capital_trabajo[y] - a.inversion[y], 0.01, `${p} ampliada flujo ${2027 + y}`);
    cerca(a.cobertura[y], (a.transferencia[y] + a.autoconsumo[y]) / a.gasto[y], 1e-9, `${p} ampliada cobertura ${2027 + y}`);
    ok(a.transferencia[y] >= -1e-6, `${p} ampliada transferencia negativa ${2027 + y}`);
    cerca(sum(AM.props[p].mensual.flujo.slice(12 * y, 12 * y + 12)), a.flujo[y], 0.01, `${p} ampliada flujo ${2027 + y} igual a la suma de sus doce meses`);
    cerca(a.agua_dem[y], o.anual.agua_dem[y], 1e-6, `${p} ampliada misma demanda de agua ${2027 + y}`);
  }
  ok([AM.props[p].agua.faltante].flat(Infinity).every(x => x === 0), `${p} ampliada sin faltantes de agua`);
  for (const k of ['GUR', 'GUL', 'GUB', 'POC', 'CEC', 'CEK', 'CRP', 'TIL', 'BOV', 'CHP', 'PRE'])
    ok(JSON.stringify((o.actividades[k] || {}).superficie) === JSON.stringify((AM.props[p].actividades[k] || {}).superficie), `${p} ampliada: ${k} sin cambios`);
  // escenarios comunes: los mismos 23 y el caso central igual a la configuración
  ok(D.escenarios.lista.every(e => AM.escenarios.resultados[p][e.k]), `${p} ampliada con los 23 escenarios`);
  cerca(AM.escenarios.resultados[p].central.adaptativa.ext, I.ext, 1, `${p} ampliada: caso central de los escenarios`);
}
const U = AM.territorio.uso, CL = D.territorio.clases;
for (const k of ['A', 'Aa', 'B', 'Ba', 'C', 'Ca']) {
  cerca(sum(Object.values(U[k].categorias)), U[k].usada, 0.02, `${k}: las categorías suman la tierra usada, sin doble conteo`);
  ok(U[k].usada <= D.territorio.total_ha && Object.values(U[k].libre).every(v => v >= -1e-6), `${k}: ninguna clase supera su superficie disponible`);
}
for (const p of 'ABC') for (const [c, u] of Object.entries(AM.territorio.usada)) if (CL[c] && !CL[c].anexo) ok(u[p] <= CL[c].disponible + 1e-6, `${p} ampliada: clase ${c} dentro de lo disponible`);
cerca(U.Aa.usada - U.A.usada, 5.25, 0.02, 'A ampliada usa 5,25 ha más'); cerca(U.Ba.usada - U.B.usada, 7, 0.02, 'B ampliada usa 7 ha más'); cerca(U.Ca.usada - U.C.usada, 3.25, 0.02, 'C ampliada usa 3,25 ha más');
for (const p of 'ABC') { const c = AM.criterio_eleccion[p]; ok(c.efectivo && c.van && 2 * c.escenarios > c.total, `${p} ampliada cumple el criterio de elección frente a la original`); }
for (const p of 'ABC') { const g = AM.sensibilidades.gana[p]; ok(g.supera + g.igual + g.debajo === 23, `${p}: los 23 escenarios comunes se clasifican con el umbral de materialidad`); }
ok(!/mejores en todo|no es mejor en todo/i.test(JSON.stringify(AM.meta)), 'las ampliadas no se comunican con diferencias marginales como desventaja');
for (const p of 'ABC') cerca(U[p].usada, Object.entries(CL).filter(([, v]) => !v.anexo).reduce((s2, [, v]) => s2 + v.usada[p], 0), 0.02, `${p}: el uso del territorio coincide con el balance publicado`);
ok(AM.validaciones.every(v => v.que && v.porque && v.como && v.quien && v.cuando && v.inversion && v.desfavorable && v.alcance === 'ampliadas'), 'validaciones de las ampliadas completas');
ok(AM.pruebas.every(t => t.resultado === 'PASA'), 'pruebas de las ampliadas');
ok(AM.meta.supuestos.every(x => ['confirmado', 'pendiente'].includes(x.estado)), 'cada supuesto de las ampliadas dice si está confirmado o pendiente');
const txtA = JSON.stringify(AM);
for (const re of [/\bversi[oó]n\b/i, /laboratorio/i, /usuario/i, /corrida/i, /hallazgo/i, /\blab\d/i, /alternativa D|\b[DEF] ampliada/]) ok(!re.test(txtA), `ampliadas sin referencia interna ${re}`);
console.log(`${n - fallas} de ${n} controles pasan`); if (fallas) process.exit(1);
