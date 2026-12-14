// Controles del sistema comercial profesional (corrección estructural del 11/12/2026).
import { readFileSync } from 'node:fs';
const D = JSON.parse(readFileSync(new URL('../public/data/proyecto.json', import.meta.url)));
const NA = D.meta.anios.length;   // horizonte de evaluación: 2027 a 2051
const AC = JSON.parse(readFileSync(new URL('./antes_comercial.json', import.meta.url)));
let ok = true;
const control = (bien, txt) => { console.log(bien ? 'OK  ' : 'FALLA', txt); ok = ok && bien; };
const s = a => a.reduce((x, v) => x + (+v || 0), 0);
const IM = ['A', 'B', 'C'], CAN = ['MAY', 'MIN', 'INS', 'LOC', 'ORI'], RET = ['PD', 'PD2', 'PV', 'FLE'];
const C = D.comercial;

// 1 y 2. sin canal de pedidos individuales ni reparto a domicilio
control(JSON.stringify(C.canales.map(c => c.id)) === JSON.stringify(CAN), 'solo los cinco canales autorizados: mayoristas, comercio minorista, institucional, locales propios y origen');
control(IM.every(i => !RET.some(a => D.impl[i].Ly[a] && Math.max(...D.impl[i].Ly[a]) > 1e-9)), 'ninguna implementación tiene escala en venta por pedidos, segundo nivel de pedidos, punto de venta por consumidores o camión por consumidores');
control(IM.every(i => D.impl[i].fisico.every(f => f.consumidores === undefined)), 'ningún año publica consumidores equivalentes como escala comercial');
// textos: fuera de los registros históricos y de la comparación con el modelo anterior no se mencionan pedidos individuales, domicilio, canastas ni WhatsApp
const HIST = new Set(['cambios', 'antes_comercial', 'ajuste_comercial', 'catalogo', 'inconsistencias', 'historico', 'antes', 'antes_demo', 'antes_destino', 'antes_agro', 'hist', 'auditoria', 'textos', 'fuentes', 'inventario', 'metodos']);
const malos = [];
const PROH = [/venta por pedidos/i, /por pedidos/i, /pedidos? individuales?/i, /whatsapp/i, /a domicilio/i, /reparto domiciliario/i, /canastas?\b/i, /consumidores? equivalentes?(?! se usa| es una herramienta)/i, /costo por (cada )?1\.000 consumidores/i];
const recorrer = (o, ruta) => {
  if (typeof o === 'string') { if (PROH.some(r => r.test(o)) && !/no hay venta por pedidos|no representa clientes, pedidos|herramienta estadística|eliminó la venta por pedidos|eliminada por la Orden|reemplazado/i.test(o)) malos.push(ruta + ': ' + o.slice(0, 90)); return; }
  if (Array.isArray(o)) return o.forEach((v, k) => recorrer(v, ruta + '[' + k + ']'));
  if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) if (!HIST.has(k)) recorrer(v, ruta + '.' + k);
};
recorrer(D, 'D');
control(malos.length === 0, `sin referencias vigentes a pedidos individuales, domicilio, canastas, WhatsApp ni costo por consumidor ${malos.slice(0, 4).join(' | ')}`);

// 3 y 5. todo lo vendido es producción propia y lo vendido no supera lo producido
for (const i of IM) {
  const F = D.impl[i].flujos, M = D.impl[i].matriz.fis; const mal = [];
  for (const [p, f] of Object.entries(F)) for (let y = 0; y < NA; y++) {
    if (f.v1[y] + f.v2[y] > f.bruto[y] - f.proceso[y] - f.obra[y] - f.auto[y] + 0.5) mal.push(`${p} ${2027 + y}`);
  }
  for (const [p, f] of Object.entries(M)) if (p !== 'maiz') for (let y = 0; y < NA; y++) if (f.venta[y] > f.produccion[y] + 0.5) mal.push(`${p} ${2027 + y}`);
  control(mal.length === 0, `${i}: lo vendido sale de la producción propia y no supera lo producido ${mal.slice(0, 3).join(', ')}`);
}

// 4. precios por canal para todo lo que se vende
const MZ = Object.fromEntries(C.matriz.map(f => [f.p, f]));
for (const i of IM) {
  const PC = C.impl[i].prod_canal_anual, mal = [];
  for (const [p, v] of Object.entries(PC)) for (const c of Object.keys(v)) if (!MZ[p] || !MZ[p].precios[c] || !(MZ[p].precios[c].pueblo > 0)) mal.push(`${p} ${c}`);
  control(mal.length === 0, `${i}: cada producto vendido tiene precio en cada canal por el que se vende ${mal.slice(0, 3).join(', ')}`);
}
control(C.matriz.every(f => f.cert && f.fuente && Object.keys(f.precios).every(c => CAN.includes(c))), 'cada precio de la matriz tiene origen y certeza');
control(C.matriz.filter(f => f.precios.LOC && f.precios.MIN).every(f => f.precios.LOC.pueblo >= f.precios.MIN.pueblo && (!f.precios.INS || (f.precios.INS.pueblo <= f.precios.LOC.pueblo && f.precios.INS.pueblo >= f.precios.MIN.pueblo))),
  'el precio al comercio y el institucional no superan el precio al público');
control(!C.matriz.some(f => /^(tomate|pimiento|pepino|cebolla|zapallo|camote|berenjena|acelga|lechuga|cilantro|aromaticas|naranja|mandarina|limon|aguacate|guanabana|papaya|maracuya|legum|plat)$/.test(f.p) && (f.precios.MAY || f.precios.ORI)),
  'hortalizas, frutas, legumbres y plátano sin mayoristas ni acopio supuestos');

// 6. lo vendido no supera la capacidad comercial modelada
for (const i of IM) {
  const mal = C.impl[i].control_cap.filter(([p, c, l, q, cap]) => q > cap + 0.5);
  control(C.impl[i].control_cap.length > 0 && mal.length === 0, `${i}: la venta de régimen no supera la capacidad de cada canal y localidad ${mal.slice(0, 3).map(x => x.slice(0, 3).join(' ')).join(', ')}`);
}

// 7. costos logísticos completos
for (const i of IM) {
  const S = C.impl[i].serie, mal = [];
  S.forEach(a => {
    const fuera = s(Object.entries(a.canal).filter(([c]) => c !== 'ORI').map(([, v]) => v));
    // versión 18: el reparto puede ir con camión propio (tripulación, combustible y seguro) o con flete contratado; en los dos casos tiene costo
    const propio = a.camiones >= 1 && a.personal.choferes === a.camiones && a.personal.ayudantes === a.camiones && a.costos.combustible_mant + a.costos.flete > 0 && a.costos.seguro_camion > 0;
    const contratado = a.camiones === 0 && a.costos.flete > 0;
    if (fuera > 1 && !(propio || contratado)) mal.push(a.anio);
  });
  const G = C.impl[i].logistica;
  control(mal.length === 0 && G.por_kg > 0 && G.variable > 0 && (G.fijo > 0 || S.every(a => a.camiones === 0)), `${i}: toda venta entregada tiene su logística pagada: camión con tripulación, combustible y seguro, o flete contratado ${mal.slice(0, 3).join(', ')}`);
}

// 8. los locales propios tienen su capacidad y sus costos
for (const i of IM) {
  const S = C.impl[i].serie, mal = [];
  S.forEach(a => {
    const n = a.locales.length;
    if (n && !(a.costos.locales > 0 && a.personal.encargados === n && a.personal.vendedores_local >= n)) mal.push(a.anio);
    if ((a.canal.LOC || 0) > n * C.param.local_max + 1) mal.push(a.anio + ' capacidad');
  });
  control(mal.length === 0, `${i}: cada local abierto tiene alquiler, servicios, encargado y vendedores, y vende dentro de su capacidad ${mal.slice(0, 3).join(', ')}`);
  control(S.every(a => a.anio >= C.param.local_desde || a.locales.length === 0), `${i}: ningún local abre antes de ${C.param.local_desde}`);
}
control(C.locales_eval.every(e => e.renta > 0 && e.adecuacion > 0 && e.fijo > 0 && e.capacidad > 0), 'la evaluación de locales tiene alquiler, adecuación, costo fijo y capacidad propios');

// 9. cuentas por cobrar integradas a la caja
for (const i of IM) {
  const S = C.impl[i].serie, AJ = { ctc: D.impl[i].anual.ctc };
  control(Math.abs(s(S.map(a => a.ctc)) - (S[S.length - 1].cxc + S[S.length - 1].stock)) <= 20, `${i}: la suma de los aumentos de capital de trabajo comercial es el saldo final de cuentas por cobrar y stock`);
  control(S.every((a, y) => Math.abs(a.cobrado - (a.ventas - (a.cxc - (y ? S[y - 1].cxc : 0)))) <= 2), `${i}: lo cobrado es lo facturado menos el aumento de las cuentas por cobrar`);
  const mens = D.impl[i].mensual.capital_trabajo;
  control(AJ.ctc.every((v, y) => s(mens.slice(y * 12, y * 12 + 12)) <= -v + 7 || v <= 0), `${i}: el crédito a clientes entra en el capital de trabajo de la caja mensual`);
}

// 10. márgenes
for (const i of IM) control(C.impl[i].red.every(r => Math.abs(r.margen - (r.ing - r.costo)) <= 1), `${i}: margen comercial = ventas − costo comercial en cada canal y localidad`);
control(C.matriz.every(f => Object.keys(f.margen).every(c => Math.abs(f.margen[c] - (f.precios[c].pueblo - f.costo[c])) <= 0.011)), 'margen neto de la matriz = precio − costo comercial por unidad');

// 11. sin doble conteo
for (const i of IM) {
  const S = C.impl[i].serie;
  control(S.every(a => Math.abs(s(Object.values(a.canal)) - a.ventas) <= 2 && Math.abs(s(Object.values(a.loc)) - a.ventas) <= 2), `${i}: la venta de cada año es una sola: suma por canal = suma por localidad`);
  const PC = C.impl[i].prod_canal_anual, F = D.impl[i].flujos;
  control(Object.entries(PC).every(([p, v]) => F[p] && F[p].fac.every((x, y) => Math.abs(x - s(Object.values(v).map(a => a[y]))) <= 2)), `${i}: la facturación de cada producto es la suma de sus canales`);
  control(Math.abs(s(D.impl[i].anual.ventas) - s(S.map(a => a.ventas)) - s(D.impl[i].anual.maiz_vend.map((_, y) => D.impl[i].conciliacion.maiz_vendido[y] + D.impl[i].conciliacion.teca[y]))) <= 50,
    `${i}: ventas del modelo = red comercial + maíz vendido + teca`);
}

// 12 a 14. escalas, implementaciones y demografía intactas
// el horizonte pasa de 20 a 25 años: los 20 años de referencia no cambian y los 5 nuevos salen del mismo modelo demográfico
control(D.meta.gasto_serie.length === NA && JSON.stringify(D.meta.gasto_serie.slice(0, AC.gasto_serie.length)) === JSON.stringify(AC.gasto_serie) && D.meta.gasto_serie.every((g, y) => Math.abs(g - D.demografia.central.anual.gasto[y]) < 0.01), 'el gasto del seminario de cada año no cambia y el horizonte llega a 2051 con el mismo modelo demográfico');
{ const { supuestos: s1, ...d1 } = D.demografia, { supuestos: s2, ...d2 } = AC.demografia;   // los supuestos se redactan sin fechas de pedidos; las cifras no cambian
  control(JSON.stringify(d1) === JSON.stringify(d2) && s1.length === s2.length, 'el modelo demográfico no cambia'); }
control(IM.every(i => ['metodo', 'nombre'].every(k => D.impl[i][k]) && D.definitivo.props[i].run) && IM.every(i => D.impl[i].tope === D.definitivo.props[i].presupuesto && D.impl[i].nombre === D.definitivo.props[i].nombre), 'las tres propuestas tienen corrida, método, tope y nombre descriptivo');
control(C.estrategias.length >= 7 && C.estrategias.some(e => e.id === D.definitivo.props[D.meta.recomendada || D.meta.base].run) && C.locales_comp.length >= 4, 'se comparan estrategias de canales y redes de locales con la producción de la propuesta recomendada');
const integ = C.estrategias.find(e => e.id === D.definitivo.props[D.meta.recomendada || D.meta.base].run);
control(C.estrategias.every(e => e.van <= integ.van + 1), 'la estrategia integrada no es superada en valor actual por ninguna estrategia con menos canales');
control(C.localidades.every(l => IM.every(i => l.impl[i] && (l.impl[i].total > 1 || /No se atiende/.test(l.impl[i].razon)))), 'cada localidad tiene su decisión explicada en las tres propuestas');
control(C.hipotesis.length >= 8 && C.fuentes.length >= 10, 'fuentes e hipótesis comerciales publicadas');

console.log(ok ? '\nRESULTADO comercial: OK' : '\nRESULTADO comercial: HAY FALLAS');
process.exit(ok ? 0 : 1);
