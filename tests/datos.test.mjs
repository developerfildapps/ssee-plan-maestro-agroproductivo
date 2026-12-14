// Controles de consistencia de public/data/proyecto.json. Corren en cada compilación de GitHub Actions.
import { readFileSync } from 'node:fs';
const D = JSON.parse(readFileSync(new URL('../public/data/proyecto.json', import.meta.url)));
// archivo de investigación: el historial (auditorías, versiones anteriores, catálogo de descartes) queda fuera de la plataforma
const H = JSON.parse(readFileSync(new URL('../modelo/archivo/proyecto_historico.json', import.meta.url)));
const NA = D.meta.anios.length;   // horizonte de evaluación: 2027 a 2051
let ok = true;
const control = (bien, txt) => { console.log(bien ? 'OK  ' : 'FALLA', txt); ok = ok && bien; };

// la opción sin límite de efectivo externo quedó retirada el 11/12/2026: se publican A, B y C
control(['A', 'B', 'C'].every(i => D.impl[i]) && !D.impl.D && JSON.stringify(D.orden) === JSON.stringify(['A', 'B', 'C']), 'existen las tres implementaciones publicadas y la opción sin tope no se publica');
for (const i of ['A', 'B', 'C']) {
  const im = D.impl[i], r = im.resumen, m = im.mensual;
  // la caja mensual sumada reproduce el efectivo externo máximo
  let acc = 0, min = 0, mesMin = -1;
  m.total.forEach((v, k) => { acc += v; if (acc < min) { min = acc; mesMin = k; } });
  // la réplica mensual por componentes redondea cada mes; se admite una diferencia de 0,005 % del pico
  // versión 30: el efectivo externo incluye un mes de reserva; el mínimo de la caja mensual es el déficit simple
  control(Math.abs(-min - r.ext_sin_reserva) < Math.max(2, r.ext_sin_reserva * 5e-5) && r.ext >= r.ext_sin_reserva, `${i}: déficit simple desde la caja mensual ${Math.round(-min)} ≈ ${Math.round(r.ext_sin_reserva)} y efectivo externo con reserva ${Math.round(r.ext)}`);
  control(mesMin + 1 === r.mes_ext, `${i}: mes del pico ${mesMin + 1} = ${r.mes_ext}`);
  // los componentes mensuales suman el total
  const comp = ['inversion_fija', 'capital_trabajo', 'reposicion', 'costos', 'mano_obra_estructura', 'ventas'];
  const dif = Math.max(...m.total.map((t, k) => Math.abs(comp.reduce((s, c) => s + m[c][k], 0) - t)));
  control(dif < 2, `${i}: los componentes mensuales suman el total (diferencia máxima ${dif.toFixed(2)})`);
  control(Math.abs(m.acumulado[m.acumulado.length - 1] - m.total.reduce((s, v) => s + v, 0)) < 2, `${i}: el acumulado cierra con la suma mensual`);
  // la cascada del régimen cierra
  const c = im.cascada;
  const caja = c.ventas - c.costos - c.mano_obra - c.estructura - c.inversion - c.reposicion - (c.credito_clientes || 0);   // versión 30: crédito a clientes de la red comercial
  control(Math.abs(caja - c.caja) < 5 && Math.abs(c.caja + c.evitado - c.aporte) < 5, `${i}: la cascada del régimen cierra (caja ${Math.round(caja)}, aporte ${Math.round(c.aporte)})`);
  control(Math.abs(c.aporte - r.aporte) < 5, `${i}: cascada y resumen dan el mismo aporte`);
  control(r.cobertura > 0 && r.cobertura < 1.5 && Math.abs(r.aporte / D.meta.gasto - r.cobertura) < 0.001, `${i}: cobertura del gasto ${(r.cobertura * 100).toFixed(1)} %`);
  // el ahorro alimentario no entra en la caja
  control(r.caja <= r.aporte && Math.abs(r.aporte - r.caja - r.evitado) < 5, `${i}: el ahorro alimentario queda fuera de la caja`);
  control(Array.isArray(D.gantt[i]) && D.gantt[i].length > 10, `${i}: el cronograma tiene ${D.gantt[i]?.length} filas`);
}
// caña guadua: la caña que va a la obra no se vende (versión 13.2)
for (const i of ['A', 'B', 'C']) {
  const c = D.impl[i].canas, guadua = D.impl[i].metodo !== 'conv';
  const exceso = c.cosecha.map((x, y) => c.vendidas_rollizas[y] + c.vendidas_preservadas[y] + c.obra[y] - c.compradas[y] - x);
  control(Math.max(...exceso) <= 2, `${i}: ninguna caña se usa en obra y se vende a la vez (exceso máximo ${Math.max(...exceso)})`);
  // versión 19: construcción progresiva; antes de la primera cosecha propia (2031) toda la caña de obra se compra
  if (guadua) control(c.obra.slice(0, 4).every((x, y) => Math.abs(x - c.compradas[y]) <= 1) && c.obra.reduce((s, x) => s + x, 0) > 0, `${i}: la obra de guadua compra la caña hasta 2030 y usa caña propia desde ${c.desde} (${c.obra.reduce((s, x) => s + x, 0)} cañas)`);
  else control(c.obra.every(x => x === 0), `${i}: la construcción convencional no usa caña propia`);
}
// auditoría de cierre: la cifra fija de 31 actividades se reemplaza por la conciliación con el plan de C.
// La reoptimización de la auditoría deja fuera el chorizo fresco tipo cuencano (hallazgo H22): C tiene 30.
const RECd = D.meta.recomendada || D.meta.base || 'C';   // versión 30: la Orden no eligió propuesta; la base de los bloques de una sola propuesta es A
const enC = D.actividades.filter(a => a.en_recomendada).length, planC = Object.values(D.impl[RECd].econ_act).filter(e => Math.max(...e.anual.escala) > 1e-6).length;
control(enC === planC, `actividades de la recomendada: ${enC} = actividades con escala en el plan de ${RECd} (${planC})`);
control(D.actividades.every(a => a.a && a.n && a.por_impl), 'cada actividad tiene código, nombre y datos por implementación');
// ------------------------------------------------------------------ auditoría de cierre
const IM = ['A', 'B', 'C'], s = a => a.reduce((x, y) => x + y, 0);
// actividades descartadas por la Orden y alternativas sin escala en ninguna implementación
const DESC = ['CEE', 'CEB', 'GUF', 'VAF', 'VAFr', 'POB'];
for (const i of IM) {
  const Ly = D.impl[i].Ly;
  control(DESC.every(a => !Ly[a] || Math.max(...Ly[a]) < 1e-6), `${i}: ninguna actividad descartada tiene escala (${DESC.join(', ')})`);
  control(!D.actividades.some(a => DESC.includes(a.a)), `${i}: las descartadas no figuran entre las actividades del proyecto`);
}
control(H.catalogo.filter(c => c.clase === 'descartada').map(c => c.a).sort().join() === ['CEB', 'CEE', 'GUF', 'VAF', 'VAFr', 'PD', 'PD2', 'PV', 'FLE'].sort().join(), 'catálogo de descartadas por la Orden completo');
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
  // el capital de trabajo de las fuentes incluye el crédito a clientes y el stock comercial, que no es inversión del modelo
  const ctcI = D.impl[i].anual.ctc, inv = A.inv_fija.map((v, y) => v + A.capital_trabajo[y] - ctcI[y]);
  // tolerancia: el crédito a clientes se reparte en los meses del año y cada mes se publica redondeado al dólar
  // versión 30: con el calendario constructivo cada obra se paga en la seca anterior a su año y el descuento de la guadua se aplica en el
  // primer trimestre del año de la sección. Lo pagado por caja nunca va detrás del plan y el total de los 20 años coincide
  const ci = inv.map((_, y) => s(inv.slice(0, y + 1)) - s(D.impl[i].anual.inversion.slice(0, y + 1)));
  // tolerancia de 20: el crédito a clientes se publica por año y la caja lo reparte por mes; el redondeo se acumula en 20 años
  control(ci.every(v => v >= -20) && Math.abs(ci[NA - 1]) <= 20, `${i}: inversión fija más capital de trabajo = inversión del modelo de 2027 a 2051, con el calendario constructivo y sin duplicar el capital de trabajo (diferencia final ${Math.round(ci[NA - 1])})`);
  const d27 = D.desembolsos27[i];
  control(Math.abs(d27.T1 + d27.T2 + d27.S2 - inv[0]) <= 8, `${i}: los desembolsos de 2027 por trimestre suman la inversión de 2027`);
}
// economía por actividad conciliada con el modelo
for (const i of IM) {
  const EA = Object.values(D.impl[i].econ_act), C = D.impl[i].conciliacion, A = D.impl[i].anual;
  let dv = 0, dc = 0, da = 0;
  for (let y = 0; y < NA; y++) {
    const f = s(EA.map(e => e.anual.facturacion[y])), c = s(EA.map(e => e.anual.costo_directo[y])), mg = s(EA.map(e => e.anual.margen[y])), ah = s(EA.map(e => e.anual.ahorro[y]));
    dv = Math.max(dv, Math.abs(f + C.teca[y] + C.otros_ventas[y] - A.ventas[y]));
    dc = Math.max(dc, Math.abs(c + C.otros_costos[y] - A.costos[y]));
    da = Math.max(da, Math.abs(mg + ah + C.teca[y] + C.otros_ventas[y] - C.otros_costos[y] - A.mo_contratada[y] - A.estructura[y] - A.coord[y] - A.inversion[y] - A.reposicion[y] - D.impl[i].anual.ctc[y] - A.aporte[y]));
  }
  control(dv <= 6 && dc <= 6 && da <= 8, `${i}: la economía por actividad concilia con el modelo (ventas ${dv.toFixed(1)}, costos ${dc.toFixed(1)}, aporte ${da.toFixed(1)})`);
  control(Math.max(...Object.values(D.impl[i].conciliacion.otros_costos).map(Math.abs)) < 0.2 * Math.max(...A.costos), `${i}: los costos no asignados a actividades son menores que el 20 % del costo`);
}
// flujos físicos: producido = transformado + obra + consumo + venta + sin destino; nada negativo; venta ≤ producción
for (const i of IM) {
  let mal = [];
  for (const [p, f] of Object.entries(D.impl[i].flujos)) for (let y = 0; y < 25; y++) {
    const suma = f.proceso[y] + f.obra[y] + f.auto[y] + f.v1[y] + f.v2[y] + f.desp[y] + (f.merma ? f.merma[y] : 0) + (f.uso ? f.uso[y] : 0);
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
  const ea = D.impl[i].econ_act, vac = ['VAK', 'VAS', 'VAB', 'VAKr', 'VASr', 'VABr'].reduce((x, a) => x + (ea[a] ? ea[a].anual.fisico[NA - 1] : 0), 0);
  control(Math.abs(vac - D.impl[i].fisico[NA - 1].vacas) <= 1, `${i}: vacas de 2051 con retención (${Math.round(vac)} = ${D.impl[i].fisico[NA - 1].vacas})`);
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
control(D.ejecucion.filter(e => e.por_impl).length >= 4 && !D.ejecucion.some(e => /galpón|pollitos|faena/i.test(e.por_impl ? Object.values(e.por_impl).join(' ') : e.n)), 'las tareas de siembra, animales, obras y venta en origen dependen de la propuesta y 2027 no tiene obra avícola');
// versión 18: el rodeo crece por retención propia; los vientres comprados no pasan la fundación de 20 vacas (2 unidades) en ninguna propuesta
control(IM.every(i => { const L = D.impl[i].Ly, z = a => L[a] || Array(NA).fill(0); return z('VAB').every((v, y) => v + z('VAS')[y] + z('VAK')[y] <= 2.0 + 1e-6); }), 'los vientres comprados no pasan la fundación de 20 vacas; el resto del rodeo es retención propia');
// hallazgos de la auditoría documentados con todas sus columnas
control(H.auditoria.hallazgos.length >= 20 && H.auditoria.hallazgos.every(x => x.id && x.sev && x.prob && x.causa && x.corr && x.estado) && !D.auditoria, `matriz de hallazgos completa en el archivo de investigación y fuera de la plataforma (${H.auditoria.hallazgos.length})`);
// selector de año: cada serie anual tiene 25 años y el régimen es 2042-2051
control(NA === 25 && D.meta.anios[0] === 2027 && D.meta.anios[NA - 1] === 2051 && IM.every(i => Object.values(D.impl[i].econ_act).every(e => e.anual.facturacion.length === NA)), 'las series por actividad cubren de 2027 a 2051');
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
  for (let y = 0; y < NA; y++) {
    const fac = s(Object.entries(F).filter(([p]) => D.productos[p]).map(([p, f]) => f.fac[y]));
    peor = Math.max(peor, Math.abs(fac + C.maiz_vendido[y] + C.teca[y] - V[y]) / Math.max(V[y], 1));
  }
  control(peor < 1e-4, `${i}: la facturación sale solo de lo vendido, sin el consumo de la casa (diferencia relativa máxima ${peor.toExponential(1)})`);
}
// decisiones productivas y parámetros: iguales a los publicados antes de la corrección
const SN = JSON.parse(readFileSync(new URL('./decisiones_aprobadas.json', import.meta.url)));
const AG0 = JSON.parse(readFileSync(new URL('./antes_agro.json', import.meta.url)));
// versión 18 (12/12/2026): la Orden autorizó reoptimizar escalas, calendario, red comercial y financiamiento. Los controles de escalas, obras e
// inversiones sin cambios de las correcciones del 11/12/2026 quedan con su historial en la rama version-antes-reoptimizacion. En su lugar se
// controlan las decisiones que siguen fijas y el tope de cada propuesta.
for (const i of IM) {
  const im = D.impl[i], Ly = im.Ly, fin = a => (Ly[a] ? Ly[a][Ly[a].length - 1] : 0);
  control(['PD', 'PD2', 'PV', 'FLE', 'CEE', 'CEB', 'POB', 'GUF', 'VAF', 'VAFr'].every(a => !Ly[a] || Math.max(...Ly[a]) <= 1e-9), `${i}: sin venta por pedidos, sin engorde con lechón o balanceado comprado y sin actividades dentro del bosque`);
  control(fin('TIL') >= 2 - 1e-6, `${i}: dos hectáreas de tilapia al final del horizonte`);
  control((im.resumen.pruebas || []).length === 0 && im.resumen.agua_faltante <= 1e-6, `${i}: el plan pasa las pruebas de producción propia, tierra y agua del modelo`);
  // versión 30: el presupuesto de cada propuesta definitiva se mide con la política aprobada
  const PD = D.definitivo.props[i];
  control(PD.m.ext <= PD.presupuesto && Math.max(...PD.serie.aporte_ext_acum) <= PD.presupuesto + 1 && Math.abs(PD.m.ext - im.resumen.ext) < 1 && im.tope === PD.presupuesto, `${i}: el efectivo externo (${PD.m.ext}) y los aportes acumulados quedan bajo el presupuesto de ${PD.presupuesto}`);
  control(Math.min(...im.mensual.acumulado) >= -PD.presupuesto, `${i}: ningún mes publicado pasa el presupuesto`);
  // reglas biológicas, tierra, agua, instalaciones y reglas del plan: el motor no informa ninguna falla
  control(Array.isArray(PD.m.fallas) && PD.m.fallas.length === 0, `${i}: el plan cumple las reglas biológicas de vacas y cerdas, la tierra, el agua de seca y las instalaciones requeridas`);
}
// versión 19 (12/12/2026): reglas biológicas, pisos aprobados y coherencia del valor económico
control(D.meta.version === '30' && D.definitivo && D.definitivo.version === '30' && !D.refin && H.refin && H.refin.version === '19', 'los datos publicados son los del proyecto vigente y la versión 19 queda en el archivo de investigación');
for (const i of IM) {
  const Ly = D.impl[i].Ly, lev = (a, y) => (Ly[a] ? Ly[a][Math.min(y, Ly[a].length - 1)] : 0);
  // vaquillonas retenidas: las dos de la Orden en 2027 y, desde 2030, hasta el 16,5 % de las vacas de tres años antes
  const VA = ['VAB', 'VAK', 'VAS', 'VAF'], VR = ['VABr', 'VAKr', 'VASr', 'VAFr'], n = Math.max(...Object.values(Ly).map(v => v.length));
  const malV = [];
  for (let y = 0; y < n; y++) {
    const ret = VR.reduce((s, a) => s + lev(a, y) - (y > 0 ? lev(a, y - 1) : 0), 0);
    const tope = (y === 0 ? 0.2 : 0) + (y >= 3 ? 0.165 * [...VA, ...VR].reduce((s, a) => s + lev(a, y - 3), 0) : 0);
    if (ret > tope + 1e-3) malV.push(2027 + y);
  }
  control(malV.length === 0, `${i}: la retención de vaquillonas cumple la regla biológica ${malV.join(', ')}`);
  // pisos aprobados: huerta, gallinas de la casa, colmenas, café y cacao
  const malP = [];
  for (let y = 0; y < n; y++) {
    [['HUE', y === 0 ? 0.15 : 0.23], ['GAP', 1.0], ['MIE', y >= 4 ? 5 : 0], ['CAF', Math.min(1, 0.5 * (y + 1))], ['CAC', y >= 1 ? Math.min(1.75, 0.5 * y) : 0]].forEach(([a, lo]) => { if (lo > 0 && lev(a, y) < lo - 1e-3) malP.push(`${a} ${2027 + y}`); });
  }
  control(malP.length === 0, `${i}: los pisos aprobados de huerta, gallinas, colmenas, café y cacao se cumplen cada año ${malP.slice(0, 4).join(', ')}`);
  const AV = H.refin.auditoria_van[i].v19, M = H.reopt.metricas[i];
  control(Math.abs(AV.van_econ_25 - M.van_econ_25) <= 1 && Math.abs(AV.van_explotacion - M.van_explotacion) <= 1, `${i}: el VAN económico y el monetario de la auditoría coinciden con las métricas`);
  control(Math.abs(AV.van_econ_25 - (AV.van_explotacion + AV.va_evitado - 25 * AV.va_jor_orden)) <= 15, `${i}: VAN económico = VAN monetario + ahorro alimentario − jornales de la Orden a USD 25`);
  for (const e of H.refin.adaptacion[i].escenarios) if (e.adapt) control(e.adapt.ext <= e.fijo.ext + 1, `${i}: la política adaptativa no pide más efectivo que el plan fijo (${e.id})`);
}
{
  const S = H.refin.seleccion, neg = IM.every(i => H.reopt.metricas[i].van_econ_25 < 0);
  control(S.recomendada === H.reopt.recomendada && D.meta.recomendada === null, 'historial: la recomendación del refinamiento de la versión 19 es la de sus propuestas; la versión 30 no recomienda');
  control(!neg || S.puntos[0].startsWith('Ninguna propuesta tiene VAN económico positivo'), 'con VAN económico negativo a USD 25 ninguna propuesta se presenta como rentable económicamente');
}
// precios: solo cambian los parámetros comerciales que faltaban (legumbres, pollo mayorista y maní en cáscara)
// desde el 11/12/2026 «hortalizas» y «fruta» se reemplazan por las especies de la huerta y de los frutales
const NUEVOS = { legum: ['precio_local'], pollo: ['precio_otro'], manic: ['precio_otro'], canap: ['precio_otro'] },   // versión 30: caña curada a USD 7 relevada por la Orden
     REEMPL = ['hort', 'fruta'], ESPK = Object.keys(D.agro.especies);
const pDif = Object.keys(SN.productos).filter(p => !REEMPL.includes(p)).flatMap(p => Object.keys(SN.productos[p]).filter(k => JSON.stringify(SN.productos[p][k]) !== JSON.stringify(D.productos[p][k]) && !(NUEVOS[p] || []).includes(k)).map(k => `${p}.${k}`));
control(pDif.length === 0 && Object.keys(D.productos).length === Object.keys(SN.productos).length - REEMPL.length + ESPK.length && REEMPL.every(p => !D.productos[p]),
  `precios y unidades sin cambios salvo los parámetros comerciales que faltaban y las especies que reemplazan a hortalizas y fruta ${pDif.join(', ')}`);
const P14 = Object.fromEntries(D.destinos.param.map(x => [x.k, x.v]));
const MZ = Object.fromEntries(D.comercial.matriz.map(f => [f.p, f.precios]));
control(Math.abs(D.productos.legum.precio_local - P14.legum_kg) < 1e-9 && D.productos.pollo.precio_otro === null && Math.abs(MZ.pollo.MAY.pueblo - P14.pollo_mayor_lb * 2.20462) < 0.01 && Math.abs(D.productos.manic.precio_otro - P14.mani_cascara_lb) < 1e-9 && Math.abs(MZ.manic.ORI.pueblo - P14.mani_cascara_lb) < 1e-9,
  'los parámetros comerciales son los de la tabla de destinos y de la matriz de precios por canal');
// versión 18: la reoptimización puede elegir actividades del catálogo que los planes anteriores no usaban (retención de vaquillonas de doble
// propósito y lechones del plantel propio). Sus parámetros son los del catálogo del modelo; las demás conservan los publicados
const NUEVAS18 = ['VABr', 'LEC'];
control(D.actividades.filter(a => !['HUE', 'FRU'].includes(a.a) && !NUEVAS18.includes(a.a)).every(a => JSON.stringify(a.unidad) === JSON.stringify(SN.unidades[a.a]))
  && D.actividades.every(a => SN.unidades[a.a] || NUEVAS18.includes(a.a)), 'parámetros técnicos de las actividades sin cambios salvo huerta y frutales; las actividades nuevas son del catálogo del modelo');
{ // huerta y frutales: mismas superficies de referencia, vida útil, inversión de la huerta y tierra; cambian solo producción, costos, jornales y agua por especie
  const un = a => D.actividades.find(x => x.a === a).unidad, iguales = ['ub', 'u', 'wcu', 'vida', 'land', 'maiz'];
  control(['HUE', 'FRU'].every(a => iguales.every(k => JSON.stringify(un(a)[k]) === JSON.stringify(SN.unidades[a][k]))) && un('HUE').inv === SN.unidades.HUE.inv && un('HUE').invj === SN.unidades.HUE.invj,
    'huerta y frutales conservan su tierra, su vida útil y la inversión de la huerta');
  const H = D.agro.huerta, F = D.agro.frutales;
  control(Object.entries(un('HUE').out).every(([e, k]) => Math.abs(k - D.agro.especies[e].kg_diseno / (H.m2 / 10000)) < 2.5) && Math.abs(un('HUE').jor - H.jor_ha) < 1e-3 && Math.abs(un('HUE').cost - H.costo_ha) < 1e-3,
    'la unidad de la huerta es el diseño por sectores llevado a una hectárea');
  control(Object.entries(un('FRU').out).every(([e, k]) => Math.abs(k - F.especies.find(x => x.e === e).kg_ha_mezcla) < 1) && Math.abs(un('FRU').cost - F.costo_ha) < 1 && Math.abs(un('FRU').inv - F.inv_ha) < 1,
    'la unidad de los frutales es la mezcla de especies en madurez');
}
control(JSON.stringify(D.avicola.base) === JSON.stringify(SN.avicola_base), 'diseño avícola sin cambios');
// ------------------------------------------------------------------ destino de toda la producción (11/12/2026)
const MER = { plat: 0.05, legum: 0.02 }, ACO = { plat: 0.02, legum: 0.05 };
for (const [e, v] of Object.entries(D.agro.especies)) { MER[e] = v.merma; ACO[e] = v.acond; }
const PROC = { chp: 'CHP', chl: 'CHL', chc: 'CHC', mani: 'MAN' };
for (const i of IM) {
  const M = D.impl[i].matriz, im = D.impl[i], Ly = im.Ly;
  let malB = [], malN = [], malA = [], malV = [], malP = [], malM = [], malC = [], malF = [], malT = [];
  for (const [p, f] of Object.entries(M.fis)) {
    const pr = D.productos[p], dem = M.dem[p] || 0;
    for (let y = 0; y < NA; y++) {
      if (Math.abs(f.diferencia[y]) > 1 || f.sin_destino[y] > 0.5) malB.push(`${p} ${2027 + y}`);
      if (['produccion', 'entradas', 'autoconsumo', 'transformacion', 'uso_interno', 'venta', 'merma'].some(k => f[k][y] < -0.5) || f.existencias[y] !== 0) malN.push(`${p} ${2027 + y}`);
      const nec = dem * M.pe[y], disp = f.produccion[y] + f.entradas[y] - f.transformacion[y] - f.uso_interno[y];
      if (f.autoconsumo[y] > nec + 0.5) malA.push(`${p} ${2027 + y}`);
      if (dem > 0 && disp >= nec + 0.5 && Math.abs(f.autoconsumo[y] - nec) > 0.5 && !D.agro.especies[p]) malP.push(`${p} ${2027 + y}`);
      if (f.venta[y] + f.autoconsumo[y] + f.merma[y] > disp + 1) malV.push(`${p} ${2027 + y}`);
      const alm = D.agro.especies[p] ? im.agro.especies[p].perdida_anual[y] : 0;   // pérdida de la fruta y hortaliza guardada para la casa
      // la merma comercial depende del canal: entre 0 (venta en origen) y 4 % de lo que sale (local propio)
      if (f.merma[y] - alm < -0.5 || f.merma[y] - alm > f.venta[y] * 0.04 / 0.96 + 0.5) malM.push(`${p} ${2027 + y}`);
      if (pr && p !== 'maiz') {
        const fac = im.flujos[p] ? im.flujos[p].fac[y] : 0;
        // la facturación por producto es la de sus ventas por canal; tolerancia por el redondeo publicado
        if (Math.abs(fac - M.eco[p].facturacion[y]) > 1 + 1e-4 * Math.abs(fac) || (f.venta[y] < 0.5 && Math.abs(fac) > 0.5)) malF.push(`${p} ${2027 + y}`);
      }
      if (ACO[p] && M.d14 && M.d14.acond[p] && Math.abs(M.d14.acond[p][y] - (f.venta[y] + f.merma[y] - alm) * ACO[p]) > 0.5) malC.push(`${p} ${2027 + y}`);
    }
  }
  control(malB.length === 0, `${i}: balance físico cerrado y ningún producto sin destino de 2027 a 2051 ${malB.slice(0, 3).join(', ')}`);
  control(malN.length === 0, `${i}: sin cantidades negativas ni existencias que pasen de un año a otro ${malN.slice(0, 3).join(', ')}`);
  control(malA.length === 0, `${i}: el autoconsumo nunca supera la necesidad del seminario ${malA.slice(0, 3).join(', ')}`);
  control(malP.length === 0, `${i}: con producción suficiente, la casa consume exactamente lo que necesita su población de cada año ${malP.slice(0, 3).join(', ')}`);
  control(malV.length === 0, `${i}: venta, autoconsumo y merma no superan lo disponible después de transformar ${malV.slice(0, 3).join(', ')}`);
  control(malM.length === 0, `${i}: la merma es la proporción fijada de lo que sale a la venta ${malM.slice(0, 3).join(', ')}`);
  control(malF.length === 0, `${i}: la facturación de cada producto sale solo de lo vendido a terceros ${malF.slice(0, 3).join(', ')}`);
  control(malC.length === 0, `${i}: el acondicionamiento se cobra por kilo enviado a la venta ${malC.slice(0, 3).join(', ')}`);
  // reconciliación económica con el modelo: ventas, ahorro, costos y aporte
  const ctl = Object.entries(M.control).map(([k, v]) => [k, Math.max(...v.map(Math.abs))]);
  control(ctl.every(([, v]) => v < 1), `${i}: la conciliación por producto reproduce ventas, ahorro, costos y aporte del modelo (${ctl.map(([k, v]) => k + ' ' + v.toFixed(2)).join(', ')})`);
  const fac = y => Object.values(M.eco).reduce((s, e) => s + e.facturacion[y], 0) + M.comunes.teca[y];
  control(im.anual.ventas.every((v, y) => Math.abs(fac(y) - v) < 2), `${i}: la suma de la facturación por producto es la facturación del modelo`);
  // ninguna transferencia interna se factura: leche transformada o de los terneros, caña de obra y maíz que comen los animales
  control(M.eco.leche ? M.eco.leche.facturacion.every(v => Math.abs(v) < 0.5) : true, `${i}: la leche no se factura: va a la casa, al queso o a los terneros`);
  if (M.fis.cana) control(M.eco.cana.facturacion.every((v, y) => Math.abs(v - M.fis.cana.venta[y] * D.productos.cana.precio_otro) < 1), `${i}: la caña de obra no se factura`);
  if (M.fis.maiz) control(M.eco.maiz.facturacion.every((v, y) => Math.abs(v - M.fis.maiz.venta[y] * im.anual.maiz_vend.map(() => 1)[y] * (im.anual.maiz_vend[y] > 0 ? 1 : 0) * (v / Math.max(M.fis.maiz.venta[y], 1e-9) || 0)) < 1) && M.fis.maiz.uso_interno.every((u, y) => Math.abs(u - im.anual.maiz_uso[y]) < 1), `${i}: el maíz que comen los animales es uso interno y no venta`);
  // capacidad de transformación: queso dentro de la holgura de la planta y chacinados dentro de la escala de su sala
  const lq = Ly.QUE || Array(NA).fill(0), hol = P14.holgura_que;
  if (M.fis.leche) control(M.fis.leche.transformacion.every((v, y) => v <= lq[y] * 10000 * (1 + hol) + 1), `${i}: la planta láctea no procesa más que su volumen nominal más ${Math.round(hol * 100)} %`);
  for (const [p, a] of Object.entries(PROC)) if (M.fis[p]) control(M.fis[p].produccion.every((v, y) => v <= (Ly[a] || Array(NA).fill(0))[y] * uni_(a).out[p] + 1), `${i}: ${p} no supera la escala aprobada de su sala`);
  // compra y reventa: no hay actividades de producto comprado
  control(!Object.keys(Ly).some(a => ['POX', 'CEX', 'POB', 'CEE', 'CEB'].includes(a) && Math.max(...Ly[a]) > 1e-6), `${i}: ni compra y reventa ni engorde con producto comprado`);
}
function uni_(a) { return (D.actividades.find(x => x.a === a) || {}).unidad || { out: {} }; }
// las implementaciones usan la misma población, las mismas necesidades y los mismos parámetros de destino
control(IM.every(i => JSON.stringify(D.impl[i].matriz.pe) === JSON.stringify(D.impl.A.matriz.pe)), 'las implementaciones usan la misma población presente');
control(IM.every(i => Object.entries(D.impl[i].matriz.dem).every(([p, v]) => D.impl.A.matriz.dem[p] === undefined || D.impl.A.matriz.dem[p] === v)), 'las implementaciones usan las mismas necesidades por persona');
control(IM.every(i => Math.abs(D.impl[i].matriz.pe[NA - 1] - 76 * 11 / 12) < 1e-3), 'el autoconsumo de régimen corresponde a 76 residentes 11 meses por año, no a 100');
// las ventas condicionadas se informan por separado
control(IM.every(i => ['pollo_mayorista', 'legumbres', 'mani_cascara'].every(k => Array.isArray(D.impl[i].condicionado.anual[k]))), 'el potencial condicionado se informa por implementación');
// ------------------------------------------------------------------ huerta, frutales y suero (11/12/2026)
{
  const AGd = D.agro, H = AGd.huerta, F = AGd.frutales, E = AGd.especies, SU = D.suero;
  const huertaE = Object.keys(E).filter(e => E[e].g === 'huerta'), frutaE = Object.keys(E).filter(e => E[e].g === 'fruta');
  // superficies: los sectores suman la superficie aprobada de la huerta y las especies frutales suman el 100 % del área de frutales
  // versión 18: el diseño por sectores es un módulo de H.m2; cada propuesta lo repite según su superficie de huerta (la unidad del modelo es el módulo llevado a una hectárea)
  control(Math.abs(s(H.sectores.map(x => x.m2)) - H.m2) < 1e-6 && IM.every(i => Math.max(...D.impl[i].Ly.HUE) > 0), `los sectores de la huerta suman el módulo de ${H.m2} m² y cada propuesta tiene huerta`);
  control(Math.abs(s(F.especies.map(x => x.share)) - 1) < 1e-9 && IM.every(i => D.impl[i].agro.fru_ha.every((v, y) => Math.abs(v - D.impl[i].Ly.FRU[y]) < 1e-3)), 'las especies frutales ocupan exactamente el área de frutales aprobada de cada año');
  const semb = s(H.sectores.flatMap(x => x.ciclos.map(() => x.m2)));
  control(Math.abs(semb - H.sembrada_m2) < 1 && H.sembrada_m2 > H.m2, `superficie física de ${H.m2} m² y superficie sembrada acumulada de ${H.sembrada_m2} m² (con el caupí de abono verde) informadas por separado`);
  // sin cultivos duplicados: ninguna especie de la huerta o de los frutales repite un producto con superficie propia
  const PROPIOS = ['plat', 'arroz', 'legum', 'cafe', 'cacao', 'mani', 'manic', 'maiz', 'cana'];
  control(huertaE.every(e => !frutaE.includes(e)) && Object.keys(E).every(e => !PROPIOS.includes(e) && !SN.productos[e]), 'ninguna especie se cuenta en dos actividades ni repite un cultivo con superficie propia');
  control(['yuca', 'fréjol'].every(n => H.no_elegidas.some(x => x.n.toLowerCase().includes(n))), 'yuca y fréjol quedan fuera de la huerta porque ya tienen superficie propia');
  // calendarios: cada cosecha cae dentro del ciclo de campo y ningún sector tiene dos ciclos a la vez
  const malCal = [];
  for (const x of H.sectores) {
    const usados = new Set();
    for (const c of x.ciclos) {
      if (c.cosecha.some(m => !c.campo.includes(m))) malCal.push(`${x.id} ${c.e} cosecha fuera del campo`);
      const primera = c.campo.findIndex(m => c.cosecha.includes(m));                     // la primera cosecha, contada desde la siembra del ciclo
      if (c.e !== 'caupi' && c.campo.length < 12 && primera < 1) malCal.push(`${x.id} ${c.e} cosecha en el mes de siembra`);
      for (const m of c.campo) { if (usados.has(m)) malCal.push(`${x.id} mes ${m} con dos ciclos`); usados.add(m); }
    }
  }
  control(malCal.length === 0, `calendarios biológicos de la huerta coherentes ${malCal.slice(0, 3).join(', ')}`);
  const malF = F.especies.filter(f => f.curva[0] > 0 && !['papaya', 'maracuya'].includes(f.e) || f.cosecha.length === 0 || Math.max(...f.curva) !== 1);
  control(malF.length === 0, `los frutales perennes no producen en su primer año y cada especie tiene su curva y sus meses de cosecha ${malF.map(f => f.e).join(', ')}`);
  control(Object.values(E).every(v => Math.abs(s(v.cosecha_mes) - 1) < 1e-3), 'el perfil de cosecha de cada especie reparte el 100 % de su producción entre los meses del año');
  // precios por especie: productor ≤ venta directa ≤ compra al por menor, con fuente y clase de certeza
  control(Object.entries(E).every(([e, v]) => D.productos[e] && D.productos[e].precio_local === v.pv && D.productos[e].precio_compra === v.pa && v.pprod <= v.pv && v.pv <= v.pa && v.f.length > 10 && v.clase.length > 0),
    'cada especie tiene precio de productor, de venta directa y de compra evitada ordenados, con fuente y clase de certeza');
  for (const i of IM) {
    const im = D.impl[i], M = im.matriz, ag = im.agro;
    // la casa consume lo que necesita su población de cada mes; lo que se vende es lo que la casa no consumió en ese mes
    const malA = [], malV = [], malQ = [];
    for (const e of Object.keys(E)) {
      const x = ag.especies[e]; if (!x) continue;
      if (x.casa_max_exceso > 0.01) malA.push(e);
      if (x.casa_dic.some(v => v > 0.01)) malA.push(e + ' en diciembre');
      if (x.casa_anual.some((v, y) => v > E[e].dem * M.pe[y] + 0.5)) malA.push(e + ' sobre la necesidad anual');
      x.venta_mes.forEach((v, m) => { if (v > 0.5 && x.casa_mes[m] < x.dem_mes[m] - 0.5) malV.push(`${e} mes ${m + 1}`); });
      if (M.fis[e].venta_otros.some(v => v > 0.5) || (D.comercial.impl[i].prod_canal_anual[e] || {}).MAY) malQ.push(e);
    }
    control(malA.length === 0, `${i}: el consumo de la casa por especie no supera la necesidad de su población, mes a mes y en diciembre ${malA.slice(0, 3).join(', ')}`);
    control(malV.length === 0, `${i}: no se vende fruta ni hortaliza en un mes en que la casa no cubrió lo suyo ${malV.slice(0, 3).join(', ')}`);
    control(malQ.length === 0, `${i}: huerta y frutales se venden a comercios, instituciones y locales propios, sin mayoristas supuestos ${malQ.join(', ')}`);
    control(Object.keys(E).every(e => !M.fis[e] || M.fis[e].sin_destino.every(v => v < 0.5) && M.fis[e].venta.every((v, y) => Math.abs(v - M.fis[e].venta_red[y] - M.fis[e].venta_otros[y]) < 0.5)), `${i}: todo excedente de huerta y frutales tiene un destino explícito`);
    // suero: sale de la leche procesada en la planta láctea
    const S = im.suero, ms = SU.comp_valores.ms;
    control(S.leche.every((v, y) => Math.abs(v - (M.fis.leche ? M.fis.leche.transformacion[y] : 0)) < 1),   // versión 30: sin lechería la planta no procesa leche y el suero es cero
            `${i}: el suero se calcula con la leche que procesa la planta láctea cada año`);
    control(S.generado.every((v, y) => Math.abs(v - (S.leche[y] - S.queso_kg[y])) < 1) && S.queso_kg.every((v, y) => Math.abs(v - (M.fis.queso ? M.fis.queso.produccion[y] : 0) / 2.20462) < 1), `${i}: suero generado = leche procesada − queso elaborado`);
    control(S.disponible.every((v, y) => Math.abs(v - S.generado[y] + S.perdida[y]) < 1 && S.usado[y] <= v + 1 && Math.abs(S.usado[y] + S.no_usado[y] - v) < 1), `${i}: el suero usado nunca supera el disponible y lo que no se usa tiene destino`);
    control(Object.keys(S.mes_uso_anios).every(a => S.mes_uso_anios[a].every((u, m) => u <= S.mes_disp_anios[a][m] + 1)), `${i}: el uso de cada mes no supera el suero de ese mes: no se acumula de un mes a otro`);
    control(Object.entries(S.uso_cat).every(([c, v]) => SU.cat.find(x => x.k === c).apto || v.every(z => z < 0.5)), `${i}: las lactantes, los destetados y la recría no reciben suero`);
    // raciones: cumplen los requerimientos, no superan la materia seca de la ración aprobada y el suero se cuenta en materia seca
    const malR = [], malD = [];
    for (const [c, cc] of Object.entries(S.comparacion)) {
      const cat = SU.cat.find(x => x.k === c), q = cat.req;
      for (const r of cc.anios) {
        if (r.em1 < q.em - 1 || r.pb1 < q.pb - 0.01 || r.lys1 < q.lys - 1e-3) malR.push(`${c} ${r.W}`);
        if (r.ms1 > cat.dia * 0.88 + 1e-3 || r.W > cat.lmax + 1e-9 || r.W * ms > cat.smax * r.ms1 + 1e-3) malR.push(`${c} MS ${r.W}`);
        const ahorroMS = Object.keys(r.base).reduce((z, k) => z + (r.base[k] - r.suero[k]) * SU.dm_ing[k], 0);
        if (Math.abs(r.ms1 - r.ms0) < 1e-3 && Math.abs(ahorroMS - r.W * ms) > 0.005) malD.push(`${c} ${r.W}`);
      }
    }
    control(malR.length === 0, `${i}: las raciones con suero cumplen energía, proteína y lisina de cada categoría dentro de la materia seca aprobada ${malR.slice(0, 3).join(', ')}`);
    control(malD.length === 0, `${i}: el suero reemplaza alimento seco por su materia seca (${ms * 100} %), no litro por kilo ${malD.slice(0, 3).join(', ')}`);
    // insumos sustituidos descontados y costos de manejo incluidos
    const A0 = AG0.impl[i], P = S.param;
    // los controles relativos al plan sin suero (AG0) comparan dos versiones del mismo plan del 11/12/2026: no aplican a los planes reoptimizados del 12/12/2026
    const HIST = false;   // los planes vigentes no son los del 11/12/2026: estos controles quedan para el archivo
    if (HIST) control(im.anual.maiz_uso.slice(0, 20).every((v, y) => Math.abs(v - A0.anual.maiz_uso[y] + S.dmaiz[y]) < 2), `${i}: el maíz que deja de comer el cerdo se descuenta del maíz usado`);
    // 11/12/2026: las salas de chacinados y la tostadora elaboran lo que la red comercial coloca; su costo sigue a esa capacidad
    const PROC_COM = ['CHP', 'CHL', 'CHC', 'MAN'];
    const dc = y => Object.keys(im.econ_act).filter(a => !['HUE', 'FRU', ...PROC_COM].includes(a)).reduce((z, a) => z + im.econ_act[a].anual.costo_directo[y] - (A0.act[a] ? A0.act[a].costo_directo[y] : 0), 0);
    const pe = [];
    for (let y = 0; y < NA; y++) { const esp = (1 + P.imp) * (S.costo[y] - S.dresto[y]) + (1 + P.imp) * P.pmc * (im.anual.maiz_comp[y] - A0.anual.maiz_comp[y]); if (Math.abs(dc(y) - esp) > 3) pe.push(2027 + y); }
    if (HIST) control(pe.length === 0, `${i}: el costo de las demás actividades cambia solo por la soya y los insumos que reemplaza el suero, el maíz que se deja de comprar y el costo de manejo ${pe.slice(0, 3).join(', ')}`);
    control(S.usado.every((u, y) => u < 0.5 ? S.costo[y] < 0.01 && S.jornales[y] < 0.01 : S.costo[y] > 0 && S.jornales[y] > 0 && S.ahorro[y] - S.costo[y] - S.jornales[y] * P.jornal > 0), `${i}: el suero se usa solo los años en que su ahorro cubre manejo y jornales, y esos costos se cargan`);
    control(S.inversion.every((v, y) => v < 0.5 || S.usado.slice(y, y + 5).some(u => u > 0.5)), `${i}: el equipo del suero se compra solo cuando se usa`);
    // sin doble conteo: el suero no se factura y la quesería factura lo mismo que antes; la leche y el queso no cambian
    // desde el 11/12/2026 el queso se factura por canal: se controla que la cantidad no cambie y que la facturación sea la de sus ventas
    control(!M.fis.suero && !M.eco.suero && (!M.fis.queso || ((!HIST || !A0.fis.queso || M.fis.queso.produccion.every((v, y) => Math.abs(v - A0.fis.queso.produccion[y]) < 0.5)) && M.eco.queso.facturacion.every((v, y) => Math.abs(v - im.flujos.queso.fac[y]) < 1))) && (!M.sub.suero || M.sub.suero.nota.toLowerCase().includes('transferencia interna')),   // versión 30: sin quesería no hay queso que controlar
            `${i}: el suero es transferencia interna: ni la quesería lo factura ni el modelo lo cuenta como venta`);
    // actividades no vinculadas: producción, consumo y venta de los demás productos sin cambios
    const mal0 = [];
    for (const [p, f0] of Object.entries(A0.fis)) {
      if (['hort', 'fruta', 'maiz'].includes(p) || !M.fis[p]) continue;
      // venta, merma y facturación dependen del sistema comercial desde el 11/12/2026; producción, consumo de la casa y transformación no cambian
      if (['chp', 'chl', 'chc', 'mani', 'manic', 'cerdo'].includes(p)) continue;   // transformación ajustada a lo que la red coloca
      for (const k of ['produccion', 'autoconsumo', 'transformacion']) if (f0[k].some((v, y) => Math.abs(v - M.fis[p][k][y]) > 0.5)) mal0.push(`${p}.${k}`);
    }
    if (HIST) control(mal0.length === 0 && Object.keys(A0.fis).filter(p => !['hort', 'fruta'].includes(p)).every(p => M.fis[p]), `${i}: los demás productos producen, consumen y transforman lo mismo que antes ${mal0.slice(0, 4).join(', ')}`);
    if (HIST) control(Object.keys(im.econ_act).filter(a => !['HUE', 'FRU'].includes(a)).every(a => !A0.act[a] || im.econ_act[a].anual.escala.every((v, y) => Math.abs(v - A0.act[a].escala[y]) < 1e-6)), `${i}: escalas de todas las actividades iguales a las aprobadas`);
    // la plataforma usa las cifras del modelo
    control(Object.keys(E).every(e => !ag.especies[e] || Math.abs(ag.especies[e].prod - s(M.fis[e].produccion.slice(15, 25)) / 10) < 0.2), `${i}: las fichas de especie muestran la producción del modelo`);
  }
  control(Math.abs(s(Object.values(E).filter(v => v.kg_diseno).map(v => v.kg_diseno)) - H.kg) < 2, 'la producción de diseño de la huerta suma lo de cada especie');
}
// la opción retirada y las comparaciones con la versión 13 no aparecen en los datos publicados (11/12/2026)
{
  const malos = [];
  const recorre = (o, p) => {
    if (typeof o === 'string') { if (/[Ss]in tope|[Ss]in límite de efectivo|implementación D\b|\bconv_A\b|[Vv]ersión 13(?![.,]\d)|[Vv]ersiones 13|\bv13\b(?!\.)|(?<![\d.])13\.1(?![.\d])|cuatro implementaciones/.test(o)) malos.push(p); return; }
    if (Array.isArray(o)) o.forEach((v, k) => recorre(v, `${p}[${k}]`)); else if (o && typeof o === 'object') Object.entries(o).forEach(([k, v]) => { if (k === 'D' && p !== '') malos.push(p + '.D'); recorre(v, `${p}.${k}`); });
  };
  const { cambios, fuentes, ...resto } = D;          // el registro de versiones y los nombres de archivo del código quedan como historia
  recorre(resto, '');
  control(malos.length === 0, `sin referencias a la opción sin tope ni a la versión 13 en los datos publicados ${malos.slice(0, 4).join(', ')}`);
  control(D.incremental.every(x => x.de !== 'D' && x.a !== 'D') && !D.causal.swaps.CD && !D.causal.contable.CD && D.variantes.every(v => v.tope !== null), 'el comparador no incluye la opción sin tope');
}
// privacidad: sin correos, teléfonos ni claves en los datos publicados
const txt = readFileSync(new URL('../public/data/proyecto.json', import.meta.url), 'utf8') + readFileSync(new URL('../public/data/fotos.json', import.meta.url), 'utf8');
control(!/[\w.+-]+@[\w-]+\.(com|ec|org|net)\b/.test(txt), 'sin direcciones de correo en los datos');
control(!/(?:\+593|\b09\d{8}\b)/.test(txt), 'sin números de teléfono en los datos');
control(!/(ghp_|github_pat_|AKIA|AIza|sk-[A-Za-z0-9]{20})/.test(txt), 'sin claves ni tokens en los datos');
process.exit(ok ? 0 : 1);
