// Controles de consistencia de public/data/proyecto.json. Corren en cada compilación de GitHub Actions.
import { readFileSync } from 'node:fs';
const D = JSON.parse(readFileSync(new URL('../public/data/proyecto.json', import.meta.url)));
let ok = true;
const control = (bien, txt) => { console.log(bien ? 'OK  ' : 'FALLA', txt); ok = ok && bien; };

control(['A', 'B', 'C', 'D'].every(i => D.impl[i]), 'existen las cuatro implementaciones');
for (const i of ['A', 'B', 'C', 'D']) {
  const im = D.impl[i], r = im.resumen, m = im.mensual;
  // la caja mensual sumada reproduce el efectivo externo máximo
  let acc = 0, min = 0, mesMin = -1;
  m.total.forEach((v, k) => { acc += v; if (acc < min) { min = acc; mesMin = k; } });
  // la réplica mensual por componentes redondea cada mes; se admite una diferencia de 0,005 % del pico
  control(Math.abs(-min - r.ext) < Math.max(2, r.ext * 5e-5), `${i}: efectivo externo máximo desde la caja mensual ${Math.round(-min)} ≈ ${Math.round(r.ext)}`);
  control(mesMin + 1 === r.mes_ext, `${i}: mes del pico ${mesMin + 1} = ${r.mes_ext}`);
  // los componentes mensuales suman el total
  const comp = ['inversion_fija', 'capital_trabajo', 'reposicion', 'costos', 'mano_obra_estructura', 'ventas'];
  const dif = Math.max(...m.total.map((t, k) => Math.abs(comp.reduce((s, c) => s + m[c][k], 0) - t)));
  control(dif < 2, `${i}: los componentes mensuales suman el total (diferencia máxima ${dif.toFixed(2)})`);
  control(Math.abs(m.acumulado[m.acumulado.length - 1] - m.total.reduce((s, v) => s + v, 0)) < 2, `${i}: el acumulado cierra con la suma mensual`);
  // la cascada del régimen cierra
  const c = im.cascada;
  const caja = c.ventas - c.costos - c.mano_obra - c.estructura - c.inversion - c.reposicion;
  control(Math.abs(caja - c.caja) < 5 && Math.abs(c.caja + c.evitado - c.aporte) < 5, `${i}: la cascada del régimen cierra (caja ${Math.round(caja)}, aporte ${Math.round(c.aporte)})`);
  control(Math.abs(c.aporte - r.aporte) < 5, `${i}: cascada y resumen dan el mismo aporte`);
  control(r.cobertura > 0 && r.cobertura < 1.5 && Math.abs(r.aporte / D.meta.gasto - r.cobertura) < 0.001, `${i}: cobertura del gasto ${(r.cobertura * 100).toFixed(1)} %`);
  // el ahorro alimentario no entra en la caja
  control(r.caja <= r.aporte && Math.abs(r.aporte - r.caja - r.evitado) < 5, `${i}: el ahorro alimentario queda fuera de la caja`);
  control(Array.isArray(D.gantt[i]) && D.gantt[i].length > 10, `${i}: el cronograma tiene ${D.gantt[i]?.length} filas`);
}
// caña guadua: la caña que va a la obra no se vende (versión 13.2)
for (const i of ['A', 'B', 'C', 'D']) {
  const c = D.impl[i].canas, guadua = D.impl[i].metodo !== 'conv';
  const exceso = c.cosecha.map((x, y) => c.vendidas_rollizas[y] + c.vendidas_preservadas[y] + c.obra[y] - c.compradas[y] - x);
  control(Math.max(...exceso) <= 2, `${i}: ninguna caña se usa en obra y se vende a la vez (exceso máximo ${Math.max(...exceso)})`);
  if (guadua) control(c.obra.slice(4).some(x => x > 0) && c.obra.slice(0, 4).every(x => x === 0), `${i}: la obra de guadua usa caña propia desde ${c.desde} (${c.obra.reduce((s, x) => s + x, 0)} cañas)`);
  else control(c.obra.every(x => x === 0), `${i}: la construcción convencional no usa caña propia`);
}
// auditoría de cierre: la cifra fija de 31 actividades se reemplaza por la conciliación con el plan de C.
// La reoptimización de la auditoría deja fuera el chorizo fresco tipo cuencano (hallazgo H22): C tiene 30.
const enC = D.actividades.filter(a => a.en_recomendada).length, planC = Object.values(D.impl.C.econ_act).filter(e => Math.max(...e.anual.escala) > 1e-6).length;
control(enC === planC, `actividades de la recomendada: ${enC} = actividades con escala en el plan de C (${planC})`);
control(D.actividades.every(a => a.a && a.n && a.por_impl), 'cada actividad tiene código, nombre y datos por implementación');
// ------------------------------------------------------------------ auditoría de cierre
const IM = ['A', 'B', 'C', 'D'], s = a => a.reduce((x, y) => x + y, 0);
// actividades descartadas por la Orden y alternativas sin escala en ninguna implementación
const DESC = ['CEE', 'CEB', 'GUF', 'VAF', 'VAFr', 'POB'];
for (const i of IM) {
  const Ly = D.impl[i].Ly;
  control(DESC.every(a => !Ly[a] || Math.max(...Ly[a]) < 1e-6), `${i}: ninguna actividad descartada tiene escala (${DESC.join(', ')})`);
  control(!D.actividades.some(a => DESC.includes(a.a)), `${i}: las descartadas no figuran entre las actividades del proyecto`);
}
control(D.catalogo.filter(c => c.clase === 'descartada').map(c => c.a).sort().join() === ['CEB', 'CEE', 'GUF', 'VAF', 'VAFr'].sort().join(), 'catálogo de descartadas por la Orden completo');
// fuentes y usos: identidad anual, suma de meses, caja nunca negativa, aportes = efectivo externo
for (const i of IM) {
  const F = D.impl[i].fuentes, A = F.anual, M = F.mensual, r = D.impl[i].resumen;
  const id = Math.max(...A.cobros.map((_, y) => Math.abs(A.caja_inicial[y] + A.cobros[y] + A.aporte[y] - A.gastos[y] - A.inv_fija[y] - A.capital_trabajo[y] - A.reposicion[y] - A.retiro[y] - A.caja_final[y])));
  control(id <= 3, `${i}: fuentes y usos cierran cada año (diferencia máxima ${id.toFixed(1)})`);
  const sm = Math.max(...['cobros', 'aporte', 'gastos', 'inv_fija', 'capital_trabajo', 'reposicion', 'retiro'].flatMap(k => A[k].map((v, y) => Math.abs(s(M[k].slice(y * 12, y * 12 + 12)) - v))));
  control(sm <= 3, `${i}: cada año es la suma de sus meses (diferencia máxima ${sm.toFixed(1)})`);
  control(Math.min(...M.caja) >= -1, `${i}: la caja financiada nunca es negativa`);
  // la caja mensual del modelo se guarda redondeada al dólar: se admite la misma tolerancia que el control del pico
  control(Math.abs(s(A.aporte) - r.ext) <= Math.max(2, r.ext * 5e-5), `${i}: los aportes suman el efectivo externo (${Math.round(s(A.aporte))} ≈ ${Math.round(r.ext)})`);
  control(A.caja_inicial.slice(1).every((v, y) => Math.abs(v - A.caja_final[y]) <= 3), `${i}: la caja inicial de cada año es la final del anterior`);
  const inv = A.inv_fija.map((v, y) => v + A.capital_trabajo[y]);
  control(Math.max(...inv.map((v, y) => Math.abs(v - D.impl[i].anual.inversion[y]))) <= 5, `${i}: inversión fija más capital de trabajo = inversión del modelo, sin duplicar el capital de trabajo`);
  const d27 = D.desembolsos27[i];
  control(Math.abs(d27.T1 + d27.T2 + d27.S2 - inv[0]) <= 5, `${i}: los desembolsos de 2027 por trimestre suman la inversión de 2027`);
}
// economía por actividad conciliada con el modelo
for (const i of IM) {
  const EA = Object.values(D.impl[i].econ_act), C = D.impl[i].conciliacion, A = D.impl[i].anual;
  let dv = 0, dc = 0, da = 0;
  for (let y = 0; y < 20; y++) {
    const f = s(EA.map(e => e.anual.facturacion[y])), c = s(EA.map(e => e.anual.costo_directo[y])), mg = s(EA.map(e => e.anual.margen[y])), ah = s(EA.map(e => e.anual.ahorro[y]));
    dv = Math.max(dv, Math.abs(f + C.teca[y] + C.otros_ventas[y] - A.ventas[y]));
    dc = Math.max(dc, Math.abs(c + C.otros_costos[y] - A.costos[y]));
    da = Math.max(da, Math.abs(mg + ah + C.teca[y] + C.otros_ventas[y] - C.otros_costos[y] - A.mo_contratada[y] - A.estructura[y] - A.coord[y] - A.inversion[y] - A.reposicion[y] - A.aporte[y]));
  }
  control(dv <= 6 && dc <= 6 && da <= 8, `${i}: la economía por actividad concilia con el modelo (ventas ${dv.toFixed(1)}, costos ${dc.toFixed(1)}, aporte ${da.toFixed(1)})`);
  control(Math.max(...Object.values(D.impl[i].conciliacion.otros_costos).map(Math.abs)) < 0.2 * Math.max(...A.costos), `${i}: los costos no asignados a actividades son menores que el 20 % del costo`);
}
// flujos físicos: producido = transformado + obra + consumo + venta + sin destino; nada negativo; venta ≤ producción
for (const i of IM) {
  let mal = [];
  for (const [p, f] of Object.entries(D.impl[i].flujos)) for (let y = 0; y < 25; y++) {
    const suma = f.proceso[y] + f.obra[y] + f.auto[y] + f.v1[y] + f.v2[y] + f.desp[y];
    if (Math.abs(suma - f.bruto[y]) > 1 || ['bruto', 'proceso', 'obra', 'auto', 'v1', 'v2', 'desp'].some(k => f[k][y] < -0.5) || f.v1[y] + f.v2[y] > f.bruto[y] + 1) mal.push(`${p} ${2027 + y}`);
  }
  control(mal.length === 0, `${i}: los flujos físicos cierran para cada producto y año ${mal.slice(0, 3).join(', ')}`);
  // lo transformado no supera lo disponible: el cerdo que va a chacinados no supera la carne producida
  const fc = D.impl[i].flujos.cerdo;
  control(!fc || fc.proceso.every((v, y) => v <= fc.bruto[y] + 1), `${i}: la carne que va a chacinados no supera la producida`);
}
// rezago biológico: sin cerdo propio en 2027; el traspatio no produce el año de su construcción
for (const i of IM) {
  const fc = D.impl[i].flujos.cerdo;
  control(!fc || fc.bruto[0] < 1, `${i}: no hay cerdo propio en 2027 (${fc ? Math.round(fc.bruto[0]) : 0} kg)`);
  const ch = ['chp', 'chl', 'chc'].reduce((x, p) => x + (D.impl[i].flujos[p] ? D.impl[i].flujos[p].bruto[0] : 0), 0);
  control(ch < 1, `${i}: no hay chacinados en 2027`);
}
// unidad avícola: nunca más de 9 secciones ni de 181.550 pollitos; la obra se paga por secciones enteras
for (const i of IM) {
  const f = D.impl[i].fisico;
  control(f.every(x => x.secciones <= 9 && x.pollitos <= 181550 && x.galpon_construido_m2 === 360 * x.secciones && x.galpon_construido_m2 >= x.galpon_m2), `${i}: galpón por secciones de 360 m², nueve como máximo y 181.550 pollitos como tope`);
}
// vacas: el conteo incluye las vacas de retención
for (const i of IM) {
  const ea = D.impl[i].econ_act, vac = ['VAK', 'VAS', 'VAB', 'VAKr', 'VASr', 'VABr'].reduce((x, a) => x + (ea[a] ? ea[a].anual.fisico[19] : 0), 0);
  control(Math.abs(vac - D.impl[i].fisico[19].vacas) <= 1, `${i}: vacas de 2046 con retención (${Math.round(vac)} = ${D.impl[i].fisico[19].vacas})`);
}
// trabajo: puestos pagados con producción y administración, mismo denominador
for (const i of IM) {
  const T = D.impl[i].trabajo;
  control(T.puestos_pagados.every((p, y) => Math.abs(p - (T.contratados[y] + T.adm_pagada[y]) / 250) <= 0.06), `${i}: puestos pagados = (jornales contratados + administración pagada) / 250`);
}
// nombres de productos y unidades: sin códigos ni rótulos equivocados
control(D.productos.chc.n === 'Chorizo fresco tipo cuencano' && D.productos.manic.n === 'Maní en cáscara propio', 'nombres de chacinados y maní del catálogo del modelo');
control(Object.values(D.productos).every(p => p.n && p.u_txt && !/^[a-z]{2,6}$/.test(p.n)), 'cada producto tiene nombre y unidad legibles');
control(!JSON.stringify([D.productos, D.actividades.map(a => a.n), D.sistema]).includes('Chicharrón'), 'ningún producto ni actividad se llama «Chicharrón»');
// el plan de 2027 sale del plan de cada implementación
control(D.ejecucion.filter(e => e.por_impl).length >= 5, 'las tareas de siembra, animales, galpón, plantas y guadua dependen de la implementación');
control(!/vientres/.test(D.ejecucion.find(e => e.por_impl && /Compra/.test(e.por_impl.C)).por_impl.A || ''), 'A no compra vientres lecheros en 2027');
// hallazgos de la auditoría documentados con todas sus columnas
control(D.auditoria.hallazgos.length >= 20 && D.auditoria.hallazgos.every(x => x.id && x.sev && x.prob && x.causa && x.corr && x.estado), `matriz de hallazgos completa (${D.auditoria.hallazgos.length})`);
// selector de año: cada serie anual tiene 20 años y el régimen es 2042-2051
control(IM.every(i => Object.values(D.impl[i].econ_act).every(e => e.anual.facturacion.length === 20)), 'las series por actividad cubren de 2027 a 2046');
control(/2042/.test(D.meta.regimen) && /2051/.test(D.meta.regimen), `régimen definido como ${D.meta.regimen}`);
// ------------------------------------------------------------------ corrección demográfica del 11/12/2026
const DM = D.demografia, PA = DM.param, CEN = DM.central, MV = PA.mes_vacaciones - 1;
const gastoAnual = n => n * PA.gasto_mes * PA.meses;
control(gastoAnual(20) === 99000 && PA.gasto_actual === 99000, `gasto actual anualizado: 20 personas = USD ${gastoAnual(20)}`);
control(gastoAnual(76) === 376200 && D.meta.gasto === 376200, `gasto de régimen: 76 personas = USD ${gastoAnual(76)}`);
control(gastoAnual(100) === 495000 && D.meta.gasto_max === 495000, `gasto máximo: 100 personas = USD ${gastoAnual(100)}`);
const previas = CEN.cohortes.filter(c => c.ingreso < 2027);
control(s(previas.map(c => c.personas)) === 16 && PA.padres === 4 && CEN.mensual.residentes[0] === 20, `población inicial: ${s(previas.map(c => c.personas))} seminaristas y ${PA.padres} padres, ${CEN.mensual.residentes[0]} residentes en enero de 2027`);
control(CEN.cohortes.every(c => c.egreso - c.ingreso === 9), 'cada cohorte egresa al completar nueve años');
// la cohorte que ingresa en el mes m de un año egresa en el mismo mes nueve años después: 108 meses
const M = CEN.mensual, mi = PA.mes_ingreso - 1;
let ok9 = true; for (let y = 0; y + 9 < 25; y++) if (Math.abs(M.ingresos[12 * y + mi] - M.egresos[12 * (y + 9) + mi]) > 1e-9) ok9 = false;
control(ok9, 'los egresos repiten los ingresos 108 meses después');
control(M.egresos.every((v, k) => v === 0 || k % 12 === mi) && M.ingresos.every((v, k) => v === 0 || k % 12 === mi), 'ingresos y egresos solo en el mes de ingreso supuesto');
control(M.residentes.every((v, k) => k % 12 !== MV || v === M.residentes[k - 1]) && M.presentes.every((v, k) => k % 12 !== MV || v === 0), 'las vacaciones vacían la casa sin contarse como egresos');
control(Math.max(...M.residentes) <= 100 && Math.max(...DM.alternativa.mensual.residentes) <= 100, `la población nunca supera 100 residentes (máximo ${Math.max(...M.residentes)})`);
control(CEN.anual.ingresos.every(v => v <= PA.ingreso) && Math.abs(CEN.anual.residentes[20] - 76) < 1e-9, `no se fuerza la llegada a 100: régimen de ${CEN.anual.residentes[20]} residentes con 8 ingresos por año`);
control(CEN.anual.gasto.every((g, y) => Math.abs(g - s(M.presentes.slice(12 * y, 12 * y + 12)) * PA.gasto_mes) < 0.01), 'el gasto de cada año suma sus meses con la casa ocupada');
control(CEN.anual.gasto.every((g, y) => Math.abs(g - CEN.anual.residentes[y] * PA.gasto_persona) < 0.05), 'la reducción por vacaciones se aplica una sola vez');
for (const i of IM) {
  const CA = D.impl[i].cobertura_anual, r = D.impl[i].resumen, ap = D.impl[i].anual.aporte;
  control(CA.gasto.every((g, y) => g === CEN.anual.gasto[y]), `${i}: usa la misma evolución demográfica`);
  control(CA.economica.every((c, y) => Math.abs(c - ap[y] / CA.gasto[y]) < 0.01) && Math.abs(r.cobertura - r.aporte / 376200) < 1e-3, `${i}: las coberturas usan el gasto de cada año`);
  const a60 = ap.findIndex((v, y) => v >= 0.6 * CA.gasto[y]);
  control(r.anio60 === (a60 < 0 ? null : 2027 + a60), `${i}: año del 60 % con el gasto de cada año (${r.anio60})`);
  const c = D.impl[i].cascada;
  control(Math.abs(c.caja + c.evitado - c.aporte) < 5 && Math.abs(s(Object.values(D.impl[i].econ_act).map(e => e.reg.ahorro)) - c.evitado) < 5, `${i}: el ahorro alimentario se cuenta una sola vez`);
}
// el autoconsumo no se factura: la facturación de cada año es venta local más venta a otros destinos, maíz vendido y teca
for (const i of IM) {
  const F = D.impl[i].flujos, C = D.impl[i].conciliacion, V = D.impl[i].anual.ventas; let peor = 0;
  for (let y = 0; y < 20; y++) {
    const fac = s(Object.entries(F).filter(([p]) => D.productos[p]).map(([p, f]) => f.v1[y] * D.productos[p].precio_local + f.v2[y] * (D.productos[p].precio_otro || 0)));
    peor = Math.max(peor, Math.abs(fac + C.maiz_vendido[y] + C.teca[y] - V[y]) / Math.max(V[y], 1));
  }
  control(peor < 1e-4, `${i}: la facturación sale solo de lo vendido, sin el consumo de la casa (diferencia relativa máxima ${peor.toExponential(1)})`);
}
// decisiones productivas y parámetros: iguales a los publicados antes de la corrección
const SN = JSON.parse(readFileSync(new URL('./decisiones_aprobadas.json', import.meta.url)));
for (const i of IM) {
  const im = D.impl[i], sn = SN.impl[i];
  control(JSON.stringify(im.Ly) === JSON.stringify(sn.Ly), `${i}: escalas productivas de cada año sin cambios`);
  control(JSON.stringify(im.fix) === JSON.stringify(sn.fix) && JSON.stringify(im.wat) === JSON.stringify(sn.wat), `${i}: obras, instalaciones y calendario sin cambios`);
  control(JSON.stringify(Object.keys(im.econ_act).sort()) === JSON.stringify(sn.actividades), `${i}: ni actividades eliminadas ni actividades nuevas`);
  control(JSON.stringify(im.tierra) === JSON.stringify(sn.tierra), `${i}: superficies sin cambios`);
  control(JSON.stringify(im.anual.inversion) === JSON.stringify(sn.inversion) && JSON.stringify(im.anual.jornales) === JSON.stringify(sn.jornales), `${i}: inversión y jornales de cada año sin cambios`);
  control(im.run === sn.run && im.metodo === sn.metodo && im.nombre === sn.nombre, `${i}: la implementación ${sn.nombre} se conserva`);
}
control(JSON.stringify(D.productos) === JSON.stringify(SN.productos), 'precios y unidades de los productos sin cambios');
control(D.actividades.length === Object.keys(SN.unidades).length && D.actividades.every(a => JSON.stringify(a.unidad) === JSON.stringify(SN.unidades[a.a])), 'parámetros técnicos de las actividades sin cambios');
control(JSON.stringify(D.avicola.base) === JSON.stringify(SN.avicola_base), 'diseño avícola sin cambios');
// privacidad: sin correos, teléfonos ni claves en los datos publicados
const txt = readFileSync(new URL('../public/data/proyecto.json', import.meta.url), 'utf8') + readFileSync(new URL('../public/data/fotos.json', import.meta.url), 'utf8');
control(!/[\w.+-]+@[\w-]+\.(com|ec|org|net)\b/.test(txt), 'sin direcciones de correo en los datos');
control(!/(?:\+593|\b09\d{8}\b)/.test(txt), 'sin números de teléfono en los datos');
control(!/(ghp_|github_pat_|AKIA|AIza|sk-[A-Za-z0-9]{20})/.test(txt), 'sin claves ni tokens en los datos');
process.exit(ok ? 0 : 1);
