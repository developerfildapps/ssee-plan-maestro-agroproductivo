// Controles de los datos publicados: cifras de control, identidades contables, balances y ausencia de referencias internas.
import { readFileSync, existsSync } from 'node:fs';
const D = JSON.parse(readFileSync(new URL('../public/data/proyecto.json', import.meta.url)));
let n = 0, fallas = 0;
const ok = (c, m) => { n++; if (!c) { fallas++; console.error('FALLA', m); } };
const cerca = (a, b, t, m) => ok(Math.abs(a - b) <= t, `${m}: ${a} frente a ${b}`);
const sum = a => a.reduce((s, x) => s + x, 0), reg = a => sum(a.slice(15, 25)) / 10;
// cifras de control de las tres estrategias definitivas: las configuraciones ampliadas publicadas el 17/12/2026
// (efectivo externo, VAN, beneficio institucional, transferencia, autoconsumo, cobertura, primera transferencia y empleo: tabla de control de la Orden)
const CTRL = {
  A: { tope: 100000, ext: 92475, sin: 7525, vancj: 245241, e20: 113025, bind: 359693, treg: 137125, evit: 26977, cobT: 43.6, cob41: 10.9, cob51: 25.4, T41: 251058, T51: 1622305, ev51: 530589, prim: 2032, prims: 2038, madur: 2042, tir_mon: 21.5, tir_inst: 33.8, emp: 20.8 },
  B: { tope: 200000, ext: 153032, sin: 46968, vancj: 202704, e20: 68079, bind: 293661, treg: 164044, evit: 26994, cobT: 50.8, cob41: 6.7, cob51: 26.3, T41: 56793, T51: 1697238, ev51: 528537, prim: 2039, prims: 2039, madur: 2042, tir_mon: 16.0, tir_inst: 23.7, emp: 29.7 },
  C: { tope: 200000, ext: 150874, sin: 49126, vancj: 202731, e20: 57738, bind: 322215, treg: 119872, evit: 27235, cobT: 39.1, cob41: 12.9, cob51: 24.6, T41: 341336, T51: 1540060, ev51: 540661, prim: 2031, prims: 2038, madur: 2042, tir_mon: 18.1, tir_inst: 26.6, emp: 21.1 } };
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
cerca(Math.round(D.comparacion.BA.tir_inst * 1000) / 10, 0.5, 1e-9, 'rentabilidad incremental institucional');
cerca(D.comparacion.CA.capital, D.props.C.ind.ext - D.props.A.ind.ext, 0.01, 'capital adicional de C');
cerca(D.comparacion.CA.bind, D.props.C.ind.bind - D.props.A.ind.bind, 0.01, 'beneficio institucional de C frente a A');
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
// sin alternativas complementarias en la plataforma pública
ok(!('alternativas' in D), 'sin alternativas complementarias');
// validaciones: el agua no es una validación pendiente
ok(!D.validaciones.some(v => /aforo|arroyo|prueba de bombeo/i.test(JSON.stringify(v))), 'sin validaciones de agua');
ok(D.validaciones.every(v => v.que && v.porque && v.como && v.quien && v.cuando && v.inversion && v.desfavorable), 'validaciones completas');
ok(D.validaciones.every((v, i) => v.n === i + 1 && ['general', 'etapa', 'C', 'AB'].includes(v.alcance)), 'validaciones numeradas de 1 en adelante, con alcance conocido');
ok(['Estado y límites del bloque norte', 'Parcela de prueba de café con manejo técnico'].every(t => D.validaciones.some(v => v.tema === t)), 'validaciones del bloque norte y del café con manejo técnico');
// glosario
ok(D.glosario.length >= 25 && D.glosario.every(g => g.n && g.d && g.f && g.u), 'glosario completo');
// sin referencias internas
const txt = JSON.stringify(D);
for (const re of [/\bversi[oó]n\b/i, /\bv\d{2}\b/, /\bH\d\d\b/, /laboratorio/i, /usuario/i, /corrida/i, /archivad/i, /hallazgo/i, /\b[ABC]30\b/, /C29/, /refinada/i, /nueva D|alternativa D|\bD\b/, /misma explotación que B/i, /respaldo financiero/i]) ok(!re.test(txt), `referencia interna ${re}`);
ok(D.parametros.some(x => /camal/i.test(x.n) && x.cert === 'hipotesis'), 'camal como hipótesis, no como cotización');
// descargas
const idx = JSON.parse(readFileSync(new URL('../public/descargas/indice.json', import.meta.url)));
for (const x of idx) ok(existsSync(new URL('../public/descargas/' + x.archivo, import.meta.url)), `descarga ${x.archivo}`);
ok(idx.length === 10, 'diez descargas del plan');
ok(!idx.some(x => /ampliad|variante|original/i.test(x.archivo + ' ' + x.t + ' ' + x.d)), 'descargas sin variantes');

// ---------------- tres estrategias definitivas
import { createHash } from 'node:crypto';
const hz = o => createHash('sha256').update(JSON.stringify(o)).digest('hex');
const HUELLA = { A: '89b62b2b584cf43f08eafb94b60cca01b9bf20dc6e99024e98d9c7e008c0f929', B: '5b0ce8fe3fbdd8cdedd0c608936945776ddecb83bb900bbed282ed8e3b879b49', C: 'bbebb6980f324acb38619d6dfa7226ce42da280112768942b4fa37bd8a195b35' };
for (const p of 'ABC') { const P = D.props[p]; ok(hz({ ind: P.ind, anual: P.anual, mensual: P.mensual, actividades: P.actividades, productos: P.productos, obras: P.obras }) === HUELLA[p], `${p}: cifras idénticas a las publicadas el 17/12/2026`); }
ok(hz(D.escenarios.resultados) === 'a33d180398ce8b185d42f6a61ffcdc87bb4331f894872f173622fd586c388023', 'escenarios idénticos a los publicados el 17/12/2026');
ok(Object.keys(D.props).join() === 'A,B,C', 'tres estrategias');
ok(!['MZB', 'RCO', 'RMZ'].some(a => a in D.actividades_def || 'ABC'.split('').some(p => a in D.props[p].actividades)), 'sin actividades de configuraciones retiradas');
// bloque norte de 6,0 ha, arroz en todo el borde del bajo y café con manejo técnico en A y B
for (const p of 'ABC') { const x = D.props[p].actividades, S = k => x[k] ? x[k].superficie : Array(25).fill(0), N = S('MNS').map((v, i) => v + S('DES')[i] + S('MZS')[i]);
  ok(N[0] === 0 && N.slice(3).every(v => Math.abs(v - 6) < 1e-9), `${p}: bloque norte de 6,0 ha en rotación desde 2030`);
  ok(Math.abs(S('ARR')[24] - 1) < 1e-9, `${p}: arroz en toda la hectárea del borde del bajo`);
  cerca(S('CFT')[24], { A: 2, B: 1, C: 0 }[p], 1e-9, `${p}: café con manejo técnico`); }
ok(!!D.props.C.actividades.MZS && !D.props.A.actividades.MZS && !!D.props.A.actividades.DES && !D.props.C.actividades.DES, 'el norte rota con descanso en A y B y con maíz en C');
// territorio
const U = D.territorio.uso, CL = D.territorio.clases;
for (const k of 'ABC') {
  cerca(sum(Object.values(U[k].categorias)), U[k].usada, 0.02, `${k}: las categorías suman la tierra usada, sin doble conteo`);
  ok(U[k].usada <= D.territorio.total_ha && Object.values(U[k].libre).every(v => v >= -1e-6), `${k}: ninguna clase supera su superficie disponible`);
  for (const [c, v] of Object.entries(CL)) if (!v.anexo) ok(v.usada[k] <= v.disponible + 1e-6, `${k}: clase ${c} dentro de lo disponible`);
  cerca(U[k].usada, Object.entries(CL).filter(([, v]) => !v.anexo).reduce((s2, [, v]) => s2 + v.usada[k], 0), 0.02, `${k}: el uso del territorio coincide con el balance`); }
cerca(U.A.usada, 37.71, 0.005, 'A usa 37,71 ha'); cerca(U.B.usada, 37.46, 0.005, 'B usa 37,46 ha'); cerca(U.C.usada, 35.71, 0.005, 'C usa 35,71 ha');
// trabajo, sensibilidades y supuestos
for (const p of 'ABC') { cerca(reg(D.trabajo.series[p].puestos), D.props[p].ind.emp, 0.05, `${p}: los puestos equivalentes reproducen el empleo`);
  cerca(D.sensibilidades.valores[p].central.bind, D.props[p].ind.bind, 1, `${p}: caso central de las sensibilidades`);
  ok(D.sensibilidades.lista.every(x => D.sensibilidades.valores[p][x.k]), `${p}: todas las sensibilidades calculadas`); }
ok(D.sensibilidades.lista.filter(x => /^cafe_(rinde|demora)/.test(x.k)).every(x => Math.abs(D.sensibilidades.valores.C[x.k].bind - D.sensibilidades.valores.C.central.bind) < 1), 'el rendimiento y la demora del café técnico no cambian a C');
ok(D.supuestos.every(x => ['confirmado', 'pendiente'].includes(x.estado)), 'cada supuesto dice si está confirmado o pendiente');
ok(D.pruebas.every(t => t.resultado === 'PASA'), 'pruebas del modelo');
const textos = []; const recorre = o => { if (typeof o === 'string') textos.push(o); else if (o && typeof o === 'object') Object.values(o).forEach(recorre); }; recorre(D);
ok(!textos.some(t => /ampliad|variante|\boriginal/i.test(t)), 'sin referencias a configuraciones retiradas');
console.log(`${n - fallas} de ${n} controles pasan`); if (fallas) process.exit(1);
