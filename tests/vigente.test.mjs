// Controles de la publicación vigente: la plataforma muestra solo el proyecto actual, con el horizonte completo,
// indicadores definidos una sola vez, descargas existentes y sin rutas de historial. Corren en cada compilación.
// Los valores de la tabla son los fijados por la Orden: no se ajustan para que el control pase.
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
const raiz = new URL('../', import.meta.url);
const D = JSON.parse(readFileSync(new URL('public/data/proyecto.json', raiz)));
const H = JSON.parse(readFileSync(new URL('modelo/archivo/proyecto_historico.json', raiz)));
let ok = true;
const control = (bien, txt) => { console.log(bien ? 'OK  ' : 'FALLA', txt); ok = ok && bien; };
const IM = ['A', 'B', 'C'], F = D.definitivo, P = F.props, NA = D.meta.anios.length, GASTO = D.meta.gasto;

// 1. tabla fija de las tres propuestas: presupuesto, efectivo externo, sin comprometer, VAN monetario, VAN económico,
//    transferencia, autoconsumo, cobertura institucional y empleo
const TABLA = {
  A: [100000, 96997, 3003, 267032, 145159, 138775, 26723, 44.0, 19.1],
  B: [200000, 180309, 19691, 231181, 109111, 171710, 26874, 52.8, 28.1],
  C: [300000, 216601, 83399, 225417, 103346, 172677, 26874, 53.0, 30.5],
};
for (const i of IM) {
  const m = P[i].m, t = TABLA[i];
  const v = [P[i].presupuesto, m.ext, P[i].presupuesto - m.ext, Math.round(m.vancj), m.e20, m.treg, m.evit, Math.round(m.cobT * 1000) / 10, Math.round(m.emp * 10) / 10];
  control(v.every((x, k) => x === t[k]), `${i}: la tabla de la propuesta coincide con la fijada (${v.join(' · ')})`);
  control(m.holgura === P[i].presupuesto - m.ext && m.holgura >= 0, `${i}: presupuesto sin comprometer = presupuesto − efectivo externo (${m.holgura})`);
}
control(F.caso.orden === 7 && F.caso.jornal === 20 && F.caso.valor_orden === 20 && F.caso.tilapia_ha === 2 && F.caso.reserva_meses === 1 && F.caso.esp === true, 'siete trabajadores de la Orden, jornal de USD 20, 2 ha de tilapia, transformación contratada y un mes de reserva');
control(JSON.stringify(F.caso.presupuestos) === JSON.stringify({ A: 100000, B: 200000, C: 300000 }), 'presupuestos de USD 100.000, 200.000 y 300.000');
control(P.A.nombre === 'Eficiencia económica' && P.B.nombre === 'Mayor cobertura institucional' && P.C.nombre === 'Máxima cobertura y empleo' && IM.every(i => D.impl[i].nombre === P[i].nombre), 'las propuestas se nombran por lo que priorizan');

// 2. horizonte: evaluación 2027 a 2051 y régimen 2042 a 2051
control(NA === 25 && D.meta.anios[0] === 2027 && D.meta.anios[NA - 1] === 2051 && /2042/.test(D.meta.regimen) && /2051/.test(D.meta.regimen), 'evaluación de 2027 a 2051 y régimen de 2042 a 2051');
const cortas = [];
const largo = (o, ruta) => {
  if (Array.isArray(o)) {
    if (o.length > 12 && o.every(x => typeof x === 'number') && ![NA, 12 * NA].includes(o.length)) cortas.push(`${ruta} (${o.length})`);
    else o.slice(0, 3).forEach((v, k) => largo(v, `${ruta}[${k}]`));
  } else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) if (k !== 'picos') largo(v, `${ruta}.${k}`);   // picos: máximos de contratación de los primeros 14 años, no es serie
};
IM.forEach(i => largo(D.impl[i], `impl.${i}`)); IM.forEach(i => largo(P[i].serie, `props.${i}.serie`));
control(cortas.length === 0, `toda serie anual tiene 25 años y toda serie mensual 300 meses ${cortas.slice(0, 4).join(', ')}`);
control(IM.every(i => D.impl[i].mensual.total.length === 12 * NA && D.impl[i].fuentes.mensual.caja.length === 12 * NA), 'la caja mensual llega a diciembre de 2051');

// 3. diccionario de indicadores: cada indicador con nombre, definición, fórmula, unidad, período, campo de origen y uso; valores iguales a su campo
const DI = D.indicadores_def;
const nombres = ['Facturación', 'Margen directo', 'Excedente operativo', 'Flujo monetario de explotación', 'Transferencia efectiva', 'Autoconsumo', 'Contribución institucional', 'Cobertura monetaria', 'Cobertura institucional', 'VAN monetario', 'VAN económico', 'Beneficio institucional neto descontado'];
control(nombres.every(n => DI.some(d => d.n === n)) && DI.every(d => d.n && d.d && d.f && d.u && d.per && d.campo && d.uso), `el diccionario define los ${nombres.length} conceptos con definición, fórmula, unidad, período, origen y uso`);
const malV = [];
for (const d of DI) for (const [i, v] of Object.entries(d.valores || {})) {
  const ruta = d.campo.replace('<propuesta>', i).replace(/^impl\./, `impl.${i}.`).split('.');
  const x = ruta.reduce((o, k) => (o == null ? o : o[k]), D);
  if (typeof x === 'number' && Math.abs(Math.round(typeof v === 'number' && Math.abs(v) < 2 ? x * 1000 : x) - Math.round(Math.abs(v) < 2 ? v * 1000 : v)) > 1) malV.push(`${d.n} ${i}`);
}
control(malV.length === 0, `los valores del diccionario son los de su campo de origen ${malV.slice(0, 4).join(', ')}`);
const VE = DI.find(d => d.n === 'VAN económico'), VA = DI.find(d => d.n === 'Valor actual del aporte de explotación');
control(VE.campo.endsWith('.e20') && (!VA || VA.campo.endsWith('.van')) && IM.every(i => D.impl[i].resumen.van !== P[i].m.e20), 'el valor actual del aporte no se presenta como VAN económico');

// 4. sumas: transferencia + autoconsumo, coberturas y beneficio
for (const i of IM) {
  const m = P[i].m;
  control(Math.abs(m.apT - (m.treg + m.evit)) <= 1 && Math.abs(m.cobT - m.apT / GASTO) < 6e-4 && Math.abs(m.cobM - m.treg / GASTO) < 6e-4, `${i}: contribución = transferencia + autoconsumo y las coberturas usan el gasto de USD ${GASTO}`);
  const ser = P[i].serie;
  control(ser.transf.every((t, y) => Math.abs(ser.cobertura[y] - (t + ser.autoconsumo[y]) / ser.gasto[y]) <= 5.1e-5),   // la cobertura se publica con cuatro decimales
          `${i}: la cobertura de cada año es (transferencia + autoconsumo) / gasto del año`);
  control(Math.max(...ser.aporte_ext_acum) <= P[i].presupuesto + 1 && Math.abs(Math.max(...ser.aporte_ext_acum) - m.ext) <= 2, `${i}: los aportes acumulados llegan al efectivo externo sin pasar el presupuesto`);
}
control(P.A.m.e20 > P.B.m.e20 && P.B.m.e20 > P.C.m.e20 && P.C.m.cobT > P.B.m.cobT && P.B.m.cobT > P.A.m.cobT, 'A tiene el mayor VAN económico y C la mayor cobertura');
// C se diferencia de B en la escala avícola
{
  const dif = F.diferencias.actividades.filter(a => JSON.stringify(a.B) !== JSON.stringify(a.C)).map(a => a.a);
  control(dif.length > 0 && dif.every(a => /^PO|^GAL|^FAE|POL/.test(a) || ['POC', 'POL', 'FAE', 'SALm'].includes(a)), `B y C solo difieren en pollos (${dif.join(', ')})`);
}
// precios 5 % más bajos: las tres quedan dentro del presupuesto y C pierde rentabilidad
control(IM.every(i => F.grid[i].p95.dentro) && F.grid.C.p95.e20 < 0 && F.grid.A.p95.e20 > 0 && D.validaciones.some(v => /Las tres siguen dentro de su presupuesto/.test(v.porque)), 'con precios 5 % más bajos las tres cumplen el presupuesto, C queda con VAN económico negativo y el texto lo dice');

// 5. sin historial en la plataforma publicada
const ARCH = ['auditoria', 'historico', 'refin', 'reopt', 'cambios', 'inconsistencias', 'inventario', 'estres', 'catalogo', 'textos', 'metiso'];
const ARCHI = ['hist', 'antes', 'antes_demo', 'antes_destino', 'antes_agro', 'antes_comercial', 'calculo_a', 'run_prev', 'agua_cambios', 'ajuste_comercial'];
control(ARCH.every(k => !(k in D)) && IM.every(i => ARCHI.every(k => !(k in D.impl[i]))), 'los objetos de historial no están en los datos publicados');
control(['auditoria', 'refin', 'reopt', 'cambios', 'inconsistencias'].every(k => H[k]) && IM.every(i => H.impl[i].antes_comercial), 'el historial completo está en el archivo de investigación');
const NOID = new Set(['id', 'run', 'plan', 'plan_lab', 'nom', 'cond', 'req', 'url', 'k', 'campo', 'archivo']);
const PALABRAS = /\bversi[oó]n(es)? (anterior|\d)|\bv\d{1,2}(\.\d)?\b|laboratorio|\bcorridas?\b|iteraci[oó]n|optimizador|reoptimiz|antes de la auditor|qu[eé] cambi[oó]|\b(A30|B30|C30|C29|B29)\b|implementaci[oó]n/i;
const malos = [];
const recorre = (o, ruta, clave) => {
  if (typeof o === 'string') { if (!NOID.has(clave) && PALABRAS.test(o)) malos.push(`${ruta}: ${o.slice(0, 60)}`); return; }
  if (Array.isArray(o)) o.forEach((v, k) => recorre(v, `${ruta}[${k}]`, clave));
  else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) if (!['fuentes', 'metodos', 'capital_lab'].includes(k)) recorre(v, `${ruta}.${k}`, k);
};
recorre(D, 'D', '');
control(malos.length === 0, `ningún texto publicado habla de versiones, laboratorio, corridas o códigos internos ${malos.slice(0, 3).join(' | ')}`);
// la lechería, la quesería y el camión propio no son componentes de ninguna propuesta
control(IM.every(i => !['VAK', 'VAS', 'VAB', 'QUE'].some(a => D.impl[i].Ly[a] && Math.max(...D.impl[i].Ly[a]) > 1e-6)), 'ninguna propuesta tiene lechería ni quesería');
control(!D.validaciones.some(v => v.id === 'V10') && IM.every(i => !D.gantt[i].some(t => /queser|lecher/i.test(t.n))), 'el cronograma y las validaciones no incluyen la quesería');

// 6. navegación sin historial y rutas antiguas redirigidas
const MAIN = readFileSync(new URL('src/main.js', raiz), 'utf8');
const NAVTXT = MAIN.slice(MAIN.indexOf('const NAV'), MAIN.indexOf('];', MAIN.indexOf('const NAV')));
control(!/historial|refinamiento|'comercial'/.test(NAVTXT) && /const REDIR = \{ historial: 'definitivo', refinamiento: 'economia', comercial: 'comercializacion' \}/.test(MAIN), 'el menú no tiene historial ni refinamiento y sus rutas llevan a secciones vigentes');
control(!existsSync(new URL('src/secciones/historial.js', raiz)) && !existsSync(new URL('src/secciones/refinamiento.js', raiz)), 'no quedan módulos de historial en la plataforma');
const SECC = readdirSync(new URL('src/secciones/', raiz)).filter(f => f.endsWith('.js'));
const textoSecc = SECC.map(f => readFileSync(new URL('src/secciones/' + f, raiz), 'utf8')).join('\n');
control(!/D\.(auditoria|refin|reopt|cambios|inconsistencias|historico|catalogo)\b|\.antes_(demo|destino|agro|comercial)\b|Qué cambió|D\.meta\.version/.test(textoSecc), 'ninguna sección lee objetos de historial ni muestra la versión');
control(!/slice\(0, 20\)|\[19\]|2042 a 2046|15, 20\)/.test(textoSecc), 'ninguna sección recorta el horizonte a 20 años');

// 7. descargas: existen, pesan lo que dice el índice y no traen historial
const DES = new URL('public/descargas/', raiz);
const IDX = JSON.parse(readFileSync(new URL('indice.json', DES)));
const enDisco = readdirSync(DES).filter(f => f !== 'indice.json');
control(IDX.every(x => existsSync(new URL(x.archivo, DES)) && statSync(new URL(x.archivo, DES)).size === x.tamano), `cada descarga del índice existe y pesa lo indicado (${IDX.length})`);
control(enDisco.every(f => IDX.some(x => x.archivo === f)), 'no hay archivos publicados fuera del índice');
control(!IDX.some(x => /v\d|13_2|histor|antes/i.test(x.archivo + x.titulo + x.desc)), 'las descargas tienen nombres y descripciones sin versiones');
const listaZip = buf => {   // directorio central del ZIP
  let e = buf.length - 22; while (e >= 0 && buf.readUInt32LE(e) !== 0x06054b50) e--;
  const n = buf.readUInt16LE(e + 10); let p = buf.readUInt32LE(e + 16); const out = [];
  for (let k = 0; k < n; k++) { const ln = buf.readUInt16LE(p + 28), lx = buf.readUInt16LE(p + 30), lc = buf.readUInt16LE(p + 32); out.push(buf.slice(p + 46, p + 46 + ln).toString()); p += 46 + ln + lx + lc; }
  return out;
};
for (const z of IDX.filter(x => x.archivo.endsWith('.zip'))) {
  const nombres = listaZip(readFileSync(new URL(z.archivo, DES)));
  control(nombres.length > 0 && !nombres.some(n => /modelo\/archivo|descargas|proyecto_historico|\.env|credencial|token/i.test(n)), `${z.archivo}: ${nombres.length} archivos y ninguno del archivo histórico ni de credenciales`);
}

console.log(ok ? '\nRESULTADO vigente: OK' : '\nRESULTADO vigente: HAY FALLAS');
process.exit(ok ? 0 : 1);
