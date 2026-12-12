import { h, fmt, usd, pct, state, seccion, nota, tabla, kpi, sum } from '../util.js';
import { grafico, ejeUSD } from '../charts.js';
import L from 'leaflet';

export const CN = { MAY: 'Mayoristas y distribuidores', MIN: 'Comercio minorista independiente', INS: 'Institucional y gastronómico', LOC: 'Locales propios', ORI: 'Gran volumen en origen' };
const CC = { MAY: 'Mayorista', MIN: 'Comercio', INS: 'Institucional', LOC: 'Local propio', ORI: 'En origen' };
export const CCOL = { MAY: '#5c6f82', MIN: '#b8913a', INS: '#2f6f9f', LOC: '#1f3d2b', ORI: '#8b5e3c' };
const ORD = ['LOC', 'MIN', 'INS', 'MAY', 'ORI'];
const REG = [15, 16, 17, 18, 19];
const prom = a => a.length ? sum(a) / a.length : 0;

export async function render(main, { D }) {
  const i = state.impl, d = D.impl[i], C = D.comercial, ci = C.impl[i], y = state.anio, k = y - 2027, S = ci.serie;
  const LN = Object.fromEntries(C.localidades.map(l => [l.id, l.n])); LN.FIN = 'Finca';
  main.append(h('div', { class: 'eyebrow' }, 'Comercialización'), h('h1', {}, 'Red comercial de la producción propia'));
  main.append(h('p', { class: 'lede' }, 'La producción propia se vende a comercios minoristas independientes, a restaurantes, hoteles e instituciones, a mayoristas y distribuidores, en locales propios y a compradores que retiran grandes volúmenes en la finca. No hay venta por pedidos a hogares ni reparto a domicilio. Los locales venden solo productos de la finca.'));
  main.append(nota('Todas las capacidades de canal son demanda estimada. No hay compradores identificados, compras validadas ni compromisos firmados. ' + D.mercado.consumidor_equivalente));
  const rg = f => prom(REG.map(t => f(S[t])));
  main.append(h('div', { class: 'kpis' },
    kpi(usd(rg(s => s.ventas)), 'Ventas por año, 2042 a 2046'), kpi(usd(rg(s => s.costo_total)), 'Costo comercial por año'),
    kpi(fmt(S[19].locales.length), 'Locales propios en 2046'), kpi(fmt(S[19].camiones), 'Camiones refrigerados'),
    kpi(fmt(ci.clientes_red), 'Clientes en la red, 2042 a 2046'), kpi(fmt(rg(s => s.fte), 1), 'Puestos comerciales')));

  // ---- red: qué se vende, a quién y dónde
  main.append(seccion('Qué se vende, a quién y dónde', `Implementación ${i} · ${d.nombre}. Promedio de 2042 a 2046. El costo comercial incluye personal de venta, local, incobrables y logística asignada por kilo. La compra por cliente es una hipótesis hasta las pruebas con establecimientos reales.`,
    tabla(['Canal', 'Localidad', 'Clientes', 'Venta semanal por cliente o local', 'kg semanales por cliente o local', 'Entregas por semana', 'Plazo de pago', 'Ventas por año', 'Costo comercial', 'Margen comercial', 'Productos principales'],
      ci.red.map(r => {
        const n = r.canal === 'LOC' ? 1 : Math.max(1, Math.ceil(r.clientes - 0.05));   // clientes enteros: el modelo los trata como continuos
        return [CN[r.canal], LN[r.loc], r.canal === 'LOC' ? 'un local' : fmt(n), r.por_cliente_sem ? usd(r.por_cliente_sem * (r.canal === 'LOC' ? 1 : r.clientes / n)) : 'no aplica',
          r.kg_cliente_sem ? fmt(r.kg_cliente_sem * (r.canal === 'LOC' ? 1 : r.clientes / n)) : 'no aplica',
          fmt(r.frecuencia), r.plazo ? `${r.plazo} ${r.plazo === 1 ? 'día' : 'días'}` : 'contado', usd(r.ing), usd(r.costo), usd(r.margen), r.productos.map(p => p[0]).join(', ')];
      }),
      { num: [2, 3, 4, 5, 7, 8, 9], ordenable: true }),
    nota('El modelo trata la cantidad de clientes como una variable continua. La tabla la redondea hacia arriba y reparte la venta de la fila entre esos clientes.')));

  const el = h('div', { class: 'chart' });
  main.append(seccion('Ventas por canal', 'La red empieza en 2027 con comercios e instituciones. El primer local abre en 2028. Los mayoristas reciben lo que la red todavía no coloca en los años de crecimiento.', el));
  grafico(el, { aria: 'Ventas por canal y año', tooltip: { trigger: 'axis' }, legend: { top: 0 }, grid: { top: 64 }, xAxis: { type: 'category', data: S.map(s => s.anio) }, yAxis: ejeUSD(),
    series: ORD.map(c => ({ name: CN[c], type: 'bar', stack: 'v', color: CCOL[c], data: S.map(s => Math.round(s.canal[c] || 0)) })) });
  const pc = ci.prod_canal_anual || {};
  const filasPC = Object.entries(pc).map(([p, v]) => [p, ORD.map(c => (v[c] || [])[k] || 0)]).filter(([, a]) => sum(a) > 1).sort((a, b) => sum(b[1]) - sum(a[1]));
  main.append(seccion(`Ventas por producto y canal en ${y}`, 'Facturación del año por canal. El año se cambia en el selector superior.',
    tabla(['Producto', ...ORD.map(c => CC[c]), 'Total'], filasPC.map(([p, a]) => [(D.productos[p] || {}).n || p, ...a.map(v => v ? usd(v) : 'sin venta'), usd(sum(a))]), { num: [1, 2, 3, 4, 5, 6], ordenable: true }),
    tabla(['Localidad', 'Ventas', 'Local propio abierto'], Object.entries(S[k].loc).sort((a, b) => b[1] - a[1]).map(([l, v]) => [LN[l], usd(v), S[k].locales.includes(l) ? 'sí' : 'no']).concat([['Total', usd(S[k].ventas), `${fmt(S[k].locales.length)} locales, ${fmt(S[k].camiones)} camión y ${fmt(S[k].clientes)} clientes`]]), { num: [1], caption: `Año ${y}` })));

  // ---- matriz de precios
  const pr = (o, c) => !o[c] ? 'no se vende' : (Math.abs(o[c].pueblo - o[c].ciudad) > 0.005 ? `${usd(o[c].pueblo, 2)} · ciudad ${usd(o[c].ciudad, 2)}` : usd(o[c].pueblo, 2));
  const porCanal = o => ORD.filter(c => o[c] !== undefined).map(c => `${CC[c]} ${usd(o[c], 2)}`).join('<br>');
  main.append(seccion('Matriz de precios por canal', 'Precio neto que recibe la Orden por unidad, antes de sus costos comerciales. El precio de ciudad rige en Portoviejo, Manta y Guayaquil. El costo comercial por canal y el margen neto son de la implementación C en régimen, para Pedro Pablo Gómez, Jipijapa, Paján y Puerto López.',
    tabla(['Producto', 'Unidad', 'Mayorista', 'Comercio minorista', 'Institucional', 'Local propio', 'En origen', 'Costo comercial por canal', 'Margen neto por canal', 'Certeza', 'Origen del dato'],
      C.matriz.map(f => [f.n, f.u, pr(f.precios, 'MAY'), pr(f.precios, 'MIN'), pr(f.precios, 'INS'), pr(f.precios, 'LOC'), pr(f.precios, 'ORI'), porCanal(f.costo), porCanal(f.margen), f.cert, f.fuente]), { ordenable: true }),
    nota('Se distinguen el precio al consumidor (local propio), el precio al comercio (precio al público menos el margen del comercio), el precio institucional (punto medio entre ambos, hipótesis) y el precio al mayorista o en origen. Los precios están netos de IVA. El costo comercial suma personal de venta, local, incobrables, merma valorizada, costo financiero del plazo de pago a 10 % anual y logística por kilo.')));

  // ---- mapa regional y localidades
  const m = h('div', { style: 'height:440px;border-radius:10px;border:1px solid var(--linea)' });
  const ley = h('div', { class: 'nota', html: '<b>Referencias.</b> Círculo verde oscuro: local propio previsto, con su año de apertura. Círculo ocre: localidad con compradores potenciales que la red atiende. Círculo gris: localidad estudiada que la red no atiende. Línea: ruta del camión desde la finca, más gruesa cuanto más volumen. Compradores confirmados: ninguno. Todo lo que muestra el mapa es proyección.' });
  main.append(seccion('Mapa de la red comercial proyectada', `Implementación ${i}, régimen. Las ubicaciones son las de cada ciudad; ningún establecimiento está identificado.`, m, ley));
  const lim = await fetch('./data/geo/limite.geojson').then(x => x.json());
  const map = L.map(m, { scrollWheelZoom: false }).setView([-1.45, -80.45], 9);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© <a href="https://www.openstreetmap.org/copyright">colaboradores de OpenStreetMap</a>' }).addTo(map);
  L.geoJSON(lim, { style: { color: '#9b3b2f', weight: 2 } }).bindTooltip('Finca del seminario').addTo(map);
  const vmax = Math.max(...C.localidades.map(l => l.impl[i].total), 1);
  C.localidades.forEach(l => {
    const e = l.impl[i], ll = [l.lat, l.lon], loc = e.local, at = e.total > 1;
    if (at) L.polyline([C.finca, ll], { color: loc ? '#1f3d2b' : '#b8913a', weight: 2 + 8 * e.total / vmax, opacity: .7, dashArray: loc ? null : '6 6' }).addTo(map);
    const can = Object.entries(e.canales).map(([c, v]) => `${CN[c]}: ${usd(v)}`).join('<br>') || 'Sin ventas';
    L.circleMarker(ll, { radius: 7 + Math.sqrt(l.pob) / 90, color: '#1f3d2b', weight: 1.5, fillColor: loc ? '#1f3d2b' : at ? '#b8913a' : '#a7a08a', fillOpacity: .85 })
      .bindPopup(`<b>${l.n}</b><br>${fmt(l.pob)} habitantes (censo 2022), área de compra ${fmt(l.area)}<br>${fmt(l.km)} km por camino desde la finca (estimado)<br>${fmt(l.tiendas_est)} tiendas estimadas (una cada 113 habitantes)<br>Mercado potencial de pollo: ${fmt(l.mercado.pollo.u / 1000)} t por año<br><br>${can}<br>${loc ? `Local propio desde ${loc}<br>` : ''}<i>${e.razon}</i>`)
      .bindTooltip(`${l.n}${loc ? ' · local desde ' + loc : ''}`).addTo(map);
  });
  main.append(seccion('Localidades', 'Mercado potencial con el consumo por persona y el área de compra. La participación alcanzable de la Orden en cada canal es una hipótesis. Ninguna cifra representa compradores identificados.',
    tabla(['Localidad', 'Población 2022', 'Área de compra', 'km por camino', 'Tiendas estimadas', 'Mercado de pollo, t por año', 'Canales en régimen', 'Ventas por año', 'Local propio', 'Decisión'],
      C.localidades.map(l => { const e = l.impl[i]; return [l.n, fmt(l.pob), fmt(l.area), fmt(l.km), fmt(l.tiendas_est), fmt(l.mercado.pollo.u / 1000), Object.keys(e.canales).map(c => CC[c]).join(', ') || 'ninguno', usd(e.total), e.local || 'no', e.razon]; }),
      { num: [1, 2, 3, 4, 5, 7], ordenable: true }),
    nota('Guayaquil queda solo para mayoristas: está a unos 135 km, el pollo se paga a USD 1,40 la libra en sus mercados y a USD 1,08 por mayor, y las integradoras dominan el abastecimiento. Portoviejo y Manta entran cuando la producción supera lo que absorben las localidades cercanas.')));

  // ---- locales propios
  const LE = C.locales_eval;
  main.append(seccion('Locales propios', 'Evaluación de un local de 50 m² en cada localidad, con la implementación C. El margen adicional es lo que el local cobra por encima de vender lo mismo a comercios de la localidad, después de su merma. El equilibrio es la venta anual que paga alquiler, servicios, permisos, encargado, un vendedor y la depreciación del equipamiento. No se usa el costo anterior por cada 1.000 consumidores.',
    tabla(['Localidad', 'Alquiler por año', 'Adecuación y equipos', 'Personal mínimo por año', 'Costo fijo por año', 'Margen adicional', 'Venta de equilibrio', 'Capacidad', 'Venta proyectada', 'Margen operativo', 'Recupero', 'Empleo', 'Efectivo para abrir', 'Decisión'],
      LE.map(e => [e.n, usd(e.renta), usd(e.adecuacion), usd(e.personal_min), usd(e.fijo), pct(e.tasa), e.equilibrio ? usd(e.equilibrio) : 'no se alcanza', usd(e.capacidad), usd(e.ventas), usd(e.margen), e.recupero ? `${fmt(e.recupero, 1)} años` : 'no abre', fmt(e.empleo), usd(e.caja), e.decision]),
      { num: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], ordenable: true }),
    tabla(['Partida del local', 'USD', 'Origen'], LE[0].equipos.map(q => [q[0], usd(q[1]), q[2]]), { num: [1] }),
    tabla(['Red de locales', 'Locales y apertura', 'Aporte por año', 'VAN a 10 %', 'Efectivo externo'], C.locales_comp.map(e => [e.n, e.locales.map(x => `${LN[x[0]]} ${x[1]}`).join(', ') || 'ninguno', usd(e.aporte), usd(e.van), usd(e.ext)]), { num: [2, 3, 4], caption: 'Implementación C con la misma producción' }),
    nota('Condiciones para abrir un local: un año de ventas a comercios de la localidad, tres locales relevados con contrato modelo, permiso de funcionamiento de ARCSA y patente municipal, cámara y vitrinas instaladas, y venta proyectada por encima del equilibrio con la rampa de los primeros años.')));

  // ---- logística
  const G = ci.logistica;
  main.append(seccion('Logística', `Entregas consolidadas con camión liviano de chasis 3 t y furgón refrigerado (USD ${fmt(G.camion)}, reposición cada ${G.vida} años), chofer y ayudante. La cadena de frío va de la cámara de la finca al local o al comercio. El flete contratado queda para cargas completas a mayoristas. Promedio de 2042 a 2046.`,
    h('div', { class: 'kpis' }, kpi(fmt(G.camiones), 'Camiones'), kpi(fmt(G.km), 'km por año'), kpi(fmt(G.viajes), 'Viajes por año'), kpi(usd(G.por_km, 2), 'Costo por km'),
      kpi(usd(G.por_viaje), 'Costo por viaje'), kpi(usd(G.por_kg, 2), 'Costo por kg'), kpi(usd(G.por_cliente), 'Costo por cliente y año')),
    tabla(['Localidad', 'km por camino', 'Viajes por semana', 'De ellos con flete', 'kg por año', 'Costo logístico por año', 'Costo por kg'],
      G.por_loc.filter(r => r.kg > 0).map(r => [r.n, fmt(r.km_camino), fmt(r.viajes_sem, 1), fmt(r.viajes_flete_sem, 1), fmt(r.kg), usd(r.costo), usd(r.por_kg, 2)]), { num: [1, 2, 3, 4, 5, 6] }),
    tabla(['Canal', 'kg por año', 'Costo logístico asignado'], Object.entries(G.por_canal).map(([c, v]) => [CN[c], fmt(v.kg), usd(v.costo_log)]), { num: [1, 2] }),
    nota(`Costo anual propio: USD ${fmt(G.fijo)} fijos (tripulación de USD ${fmt(G.tripulacion)}, seguro y depreciación) y USD ${fmt(G.variable)} variables. Con flete contratado a USD ${fmt(G.flete_km, 2)} por km el mismo recorrido costaría USD ${fmt(G.flete_todo)}. El camión propio conviene por encima de ${fmt(G.km_equilibrio)} km por año. El retiro por el comprador solo se usa para caña, ganado, lechones, cacao, café y maní en cáscara.`)));

  // ---- personal
  const AN = [2027, 2028, 2030, 2032, 2035, 2040, 2046];
  main.append(seccion('Personal comercial', 'Puestos formales con salario, décimos, aporte patronal y fondos de reserva. En 2027 se contrata desde julio. La cantidad de vendedores sale de los clientes activos (60 por vendedor) y la de vendedores de local de la venta de cada local.',
    tabla(['Puesto', 'Sueldo mensual', 'Costo anual por puesto', ...AN.map(String)], ci.personal.roles.map(r => [r.n, usd(r.sueldo), usd(r.costo_anual), ...AN.map(a => fmt(r.serie[a - 2027]))]).concat([['Total en puestos equivalentes', '', '', ...AN.map(a => fmt(ci.personal.fte[a - 2027], 1))]]), { num: [1, 2, 3, 4, 5, 6, 7, 8, 9] })));

  // ---- capital de trabajo
  const el2 = h('div', { class: 'chart' });
  main.append(seccion('Crédito a clientes y capital de trabajo', 'Comercios a 7 días, instituciones a 30 y mayoristas a 15. Los locales y la venta en origen cobran al contado. El capital de trabajo suma las cuentas por cobrar y el stock de cámara y locales. La caja del modelo descuenta cada año su aumento.', el2,
    tabla(['Año', 'Facturado', 'Cobrado', 'Cuentas por cobrar', 'Stock', 'Aumento del capital de trabajo'], S.slice(0, 12).map(s => [s.anio, usd(s.ventas), usd(s.cobrado), usd(s.cxc), usd(s.stock), usd(s.ctc)]), { num: [1, 2, 3, 4, 5] })));
  grafico(el2, { aria: 'Cuentas por cobrar y stock', tooltip: { trigger: 'axis' }, legend: { top: 0 }, grid: { top: 64 }, xAxis: { type: 'category', data: S.map(s => s.anio) }, yAxis: ejeUSD(),
    series: [{ name: 'Cuentas por cobrar', type: 'bar', stack: 'c', color: '#2f6f9f', data: S.map(s => s.cxc) }, { name: 'Stock', type: 'bar', stack: 'c', color: '#b8913a', data: S.map(s => s.stock) }] });

  // ---- producción y calendario comercial
  const cf = D.avicola.conf && D.avicola.conf.medio ? D.avicola.conf.medio[1] : null;
  main.append(seccion('Producción y calendario comercial', cf ? `La faena de pollos da entre ${fmt(cf.kg_sem_min)} y ${fmt(cf.kg_sem_max)} kg por semana. El camión sale dos veces por semana a cada localidad atendida y la cámara de la finca guarda dos días de faena en fresco.` : null,
    tabla(['Producto', 'Vida útil', 'Despacho', 'Stock objetivo', 'Estacionalidad'], C.vida),
    nota('Vida útil de referencia general para producto refrigerado; se ajusta con el registro sanitario de cada producto.')));

  // ---- estrategias
  main.append(seccion('Estrategias comparadas', 'La misma producción de la implementación C vendida con distintos conjuntos de canales. La venta en origen de caña, ganado, cacao y maní en cáscara está en todas.',
    tabla(['Estrategia', 'Aporte por año', 'VAN a 10 %', 'Efectivo externo', 'Sin vender en régimen', 'Locales'], C.estrategias.map(e => [e.n, usd(e.aporte), usd(e.van), usd(e.ext), e.sin_vender_usd ? usd(e.sin_vender_usd) + ' por año' : 'nada', e.locales.map(x => `${LN[x[0]]} ${x[1]}`).join(', ') || 'ninguno']), { num: [1, 2, 3, 4], ordenable: true }),
    tabla(['Sensibilidad de la implementación C', 'Aporte por año', 'VAN a 10 %', 'Efectivo externo', '60 % del gasto'], C.sensibilidad.map(e => [e.n, usd(e.aporte), usd(e.van), usd(e.ext), e.a60 || 'no llega']), { num: [1, 2, 3] })));

  // ---- hoja de ruta
  main.append(seccion('Hoja de ruta comercial', 'Secuencia de la implementación C. Ningún establecimiento se contacta en nombre de la Orden sin su autorización.',
    tabla(['Año', 'Hito', 'Localidad'], C.hoja_ruta.map(e => [e.anio, e.tipo === 'apertura de local' ? 'Apertura del local propio' : `Primera venta: ${CN[e.canal].toLowerCase()}`, LN[e.loc]])),
    h('ol', {}, ...[
      'Agosto a diciembre de 2027: lotes propios ofrecidos a carnicerías, pollerías, tiendas, restaurantes, hoteles e instituciones de Pedro Pablo Gómez, Jipijapa, Paján y Puerto López, con precio por escrito y planilla por establecimiento.',
      'Prioridad de establecimientos: carnicerías y pollerías para pollo y cerdo, tiendas y minimercados para huevos, queso y chacinados, restaurantes y hoteles de Puerto López para pollo, tilapia y queso, verdulerías y mercados municipales para hortalizas y frutas.',
      'Condiciones de venta iniciales: contado o 7 días a comercios, hasta 30 días a instituciones con orden de compra, 15 días a mayoristas; dos entregas por semana.',
      'Responsable comercial con un vendedor y un administrativo; chofer y ayudante en el camión refrigerado.',
      'Meta de captación: los clientes y volúmenes de la tabla de la red para cada año, con revisión trimestral de precio, recompra y devoluciones.',
      'Primer local en Jipijapa en 2028 si se cumplen sus condiciones; los siguientes según la tabla de locales.',
      'Mayoristas cotizados por escrito antes de 2029 para el pollo que la red todavía no coloque.'].map(t => h('li', {}, t)))));

  // ---- antes y después
  const fv = (t, v) => v === null || v === undefined ? 'no llega' : t === 'usd' ? usd(v) : t === 'usd2' ? usd(v, 2) : t === 'pct' ? pct(v) : t === 'n1' ? fmt(v, 1) : String(v);
  main.append(seccion('Modelo anterior y modelo comercial profesional', `Implementación ${i}. La columna anterior es la venta por pedidos individuales que la Orden eliminó el 11/12/2026. La producción no cambia.`,
    tabla(['Indicador', 'Modelo anterior', 'Modelo comercial profesional', 'Diferencia', 'Causa'], d.antes_comercial.map(f => [f.n, fv(f.tipo, f.antes), fv(f.tipo, f.despues), f.tipo === 'anio' ? 'no aplica' : fv(f.tipo === 'pct' ? 'pct' : f.tipo, f.dif), f.causa]), { num: [1, 2, 3] })));

  // ---- productos y volúmenes
  const P = D.productos, F = d.flujos;
  const tablaProd = reg => {
    const v = arr => !arr ? 0 : reg ? arr.slice(15, 25).reduce((s, x) => s + x, 0) / 10 : (arr[k] || 0);
    const filas = Object.keys(F).map(p => { const f = Object.fromEntries(Object.entries(F[p]).map(([kk, a]) => [kk, v(a)])), pr_ = P[p] || {};
      return { p, f, pr_, fac: f.fac || 0 }; }).filter(x => x.f.bruto > 0.5).sort((a, b) => b.fac - a.fac);
    return tabla(['Producto', 'Unidad', 'Producido', 'A transformación u obra propia', 'Uso interno', 'Consumo del seminario', 'Venta', 'Merma', 'Precio neto promedio', 'Facturación'],
      filas.map(({ p, f, pr_, fac }) => [pr_.n || p, pr_.u_txt || '', fmt(f.bruto), fmt(f.proceso + f.obra), fmt(f.uso || 0), fmt(f.auto), fmt(f.v1 + f.v2), fmt(f.merma || 0), f.v1 + f.v2 > 0.5 ? usd(fac / (f.v1 + f.v2), 2) : 'no se vende', usd(fac)]),
      { num: [2, 3, 4, 5, 6, 7, 8, 9], ordenable: true, caption: reg ? 'Promedio anual de 2042 a 2051' : `Año ${y}` });
  };
  main.append(seccion('Productos y volúmenes', 'Cada producto en su unidad. Lo que va a transformación propia no se vende como materia prima. El precio neto promedio resulta de la mezcla de canales del año.', tablaProd(true), tablaProd(false),
    nota('El detalle de destino por producto está en <a href="#/destino">Destino de la producción</a>.')));

  // ---- fuentes e hipótesis
  main.append(seccion('Fuentes e hipótesis comerciales', null,
    tabla(['Dato', 'Fuente', 'Certeza'], C.fuentes), tabla(['Hipótesis', 'Valor', 'Certeza'], C.hipotesis)));
  main.querySelectorAll('table.tabla').forEach(t => t.classList.add('com'));
  return () => map.remove();
}
