import { h, fmt, usd, state, ruta, ANIOS, PROPS, apertura, bloque, tabla, prosa, estado, p as P, COLP, sum, listaReglada, pVal } from '../util.js';
import { serieTiempo, T } from '../graf.js';
import { estadoAct, CADENAS } from '../cadenas.js';
import { siguiente } from './comun.js';

const VALID = { Guadua: [2, 3, 4, 5], Avicultura: [7, 8, 9, 10], Porcicultura: [7, 8, 9, 10], Acuicultura: [6], Agroindustria: [], 'Ganadería bovina': [13, 14, 15, 16] };
const VALID_ACT = { CRP: [7, 8, 9, 10, 11, 12], NDP: [], MNI: [18, 20], MNS: [17, 18, 20], MZS: [17, 20], DES: [17], ARR: [20], CFT: [19] };
// actividades propias de C: sus valores por unidad son promedios de régimen y su costo anual sale de la serie del modelo
const SINT = ['CRP', 'NDP', 'BOV'];
const FUNCION = {
  Guadua: 'Produce caña para vender preservada y para las obras propias. Ocupa tierra que no admite cultivos anuales y protege laderas y riberas.',
  Cultivos: 'Produce alimentos para el comedor del seminario y vende el excedente.',
  'Café y cacao': 'Usa la vegetación secundaria con cultivos perennes. El café va al comedor y el cacao se vende.',
  Apicultura: 'Produce miel con colmenas en el borde del bosque, sin intervenirlo.',
  Acuicultura: 'Produce pescado para el comedor y para la venta en estanques del bajo.',
  Avicultura: 'Produce carne de pollo para la venta y huevos para el comedor.',
  Porcicultura: 'Produce carne de cerdo para la venta y para los chacinados.',
  'Ganadería bovina': 'Produce carne vacuna para el comedor del seminario.',
  Agroindustria: 'Transforma producción propia para venderla con más valor.' };
// texto propio cuando el del grupo no describe bien a la actividad
const FUNCION_ACT = {
  MZP: 'Produce maíz para el alimento balanceado de las gallinas, los pollos y los cerdos. El maíz propio no se vende ni va al comedor.',
  MNI: 'Produce maní en cáscara para el procesado de maní del núcleo. Lo que no se procesa se vende en cáscara. Desde 2028 alterna con el bloque norte de 6,0 ha para no repetir maní en la misma tierra.',
  MNS: 'Produce maní en cáscara en la vegetación secundaria del bloque norte, en rotación anual con el descanso en A y B y con el maíz en C. Va al procesado del núcleo, donde lo hay, y a la venta en cáscara.',
  MZS: 'Produce maíz en la rotación del bloque norte, solo en C. Va al alimento balanceado de las granjas. El maíz propio no se vende ni va al comedor.',
  DES: 'Descanso con abono verde en la rotación del bloque norte, en A y B. Evita repetir maní en la misma tierra. No produce para la venta.',
  CFT: 'Café de variedad resistente con manejo técnico bajo sombra, en A y B. Supone un rendimiento mayor que el del café del núcleo y requiere una parcela de prueba antes de plantar.',
  GAP: 'Produce huevos para el comedor del seminario y vende el excedente.',
  POC: 'Produce carne de pollo para la venta y una parte para el comedor.',
  POL: 'Produce carne de pollo para la venta y una parte para el comedor.',
  CEC: 'Produce carne de cerdo para el chorizo, el comedor y la venta.',
  CEK: 'Produce carne de cerdo para el chorizo, el comedor y la venta.',
  CER: 'Produce carne de cerdo para el chorizo, el comedor y la venta.',
  CRP: 'Cría cerdos con madres propias. Vende cerdos en pie hasta 2034. Desde 2035 los faena en camal para el chorizo, el comedor y la venta.',
  NDP: 'Produce huevos y pollos de campo para el comedor del seminario con gallinas de doble propósito e incubadora propia.',
  BOV: 'Cría vacas Cebú en el lote anexado de 11 ha para la carne vacuna de la casa. Vende solo los terneros y animales que el lote no sostiene. No produce leche ni queso para la venta.' };
const nomProd = (D, k) => (D.productos_def[k] || {}).n || k;
const uProd = (D, k) => (D.productos_def[k] || {}).u_txt || (D.productos_def[k] || {}).u || '';

export function render(el, { D, args }) {
  const a = D.actividades_def[args[0]];
  if (!a) { el.append(apertura('Producción', 'Actividad no encontrada'), P(h('a', { href: ruta('produccion') }, 'Volver al sistema productivo'))); return; }
  const p = state.p, x = D.props[p].actividades[a.a], e = estadoAct(D, a.a, p);
  const cad = CADENAS.find(c => c.acts.includes(a.a));
  el.append(h('p', { class: 'migas' }, h('a', { href: ruta('produccion', { v: 'actividades' }) }, 'Producción'), ' / ', cad ? h('a', { href: ruta('produccion', { c: cad.id, v: 'cadena' }) }, cad.n) : a.grupo));
  el.append(apertura(a.grupo, a.n, FUNCION_ACT[a.a] || FUNCION[a.grupo] || ''));
  el.append(h('p', { style: 'margin:0 0 var(--e6)' }, estado(e.k, `Estrategia ${p}: ${e.t}`)));

  const filas = [['Ubicación', a.ubicacion || a.clase_n || 'Núcleo'], ['Unidad de escala', a.u]];
  PROPS.forEach(q => { const y = D.props[q].actividades[a.a]; filas.push([`Escala en régimen, ${q}`, y && y.nivel_reg > 1e-6 ? `${fmt(y.nivel_reg, y.nivel_reg < 10 ? 2 : 1)} ${a.u}, desde ${y.inicio}` : 'No incluida']); });
  if (a.curva && a.curva.some(v => v > 0)) { const k = a.curva.findIndex(v => v >= 1), k0 = a.curva.findIndex(v => v > 0), cult = ['Guadua', 'Cultivos', 'Café y cacao'].includes(a.grupo);
    const año = n => n === 1 ? 'primer año' : `año ${n}`;
    filas.push(['Calendario productivo', k <= 0 ? 'Produce a pleno desde el primer año' : k0 > 0 ? `${cult ? 'Sin cosecha' : 'Sin producción'} ${k0 === 1 ? 'el primer año' : `los primeros ${k0} años`}; producción plena desde el ${año(k + 1)} ${cult ? 'de la plantación' : 'de funcionamiento'}` : `Produce desde el primer año, al ${fmt(a.curva[0] * 100)}\u00a0%; producción plena desde el ${año(k + 1)}`]); }
  const sint = SINT.includes(a.a);
  filas.push([sint ? 'Inversión de 2027 a 2051 por unidad de régimen' : 'Inversión por unidad', usd(a.inv)], [sint ? 'Costo directo por unidad y año, promedio de régimen' : 'Costo directo por unidad y año', usd(a.costo)], [sint ? 'Jornales por unidad y año, promedio de régimen' : 'Jornales por unidad y año', fmt(a.jor, 1)]);
  if (a.agua) filas.push(['Agua por unidad', fmt(a.agua, 1) + ' m³ por mes']);
  // salida: positivo es lo que la actividad produce; negativo, lo propio que consume. El maíz negativo es maíz producido
  const produce = Object.entries(a.salida || {}).filter(([, v]) => v > 0).map(([k, v]) => `${nomProd(D, k)}: ${fmt(v, v < 10 ? 2 : 0)} ${uProd(D, k)}`);
  if (a.maiz < 0) produce.push(`Maíz: ${fmt(-a.maiz)} kg, todo para el balanceado`);
  const usa = Object.entries(a.salida || {}).filter(([, v]) => v < 0).map(([k, v]) => `${nomProd(D, k)}: ${fmt(-v, -v < 10 ? 2 : 0)} ${uProd(D, k)}`);
  if (a.maiz > 0) usa.push(`Maíz para el balanceado: ${fmt(a.maiz)} kg`);
  if (produce.length) filas.push(['Producción por unidad y año', produce.join('; ') + '.']);
  if (usa.length) filas.push(['Insumos propios por unidad y año', usa.join('; ') + '.']);
  if (a.vida && a.vida < 99) filas.push(['Vida útil', a.vida + ' años']);
  el.append(bloque('ficha', 'Ficha', h('dl', { class: 'dl-filas ficha' }, filas.flatMap(([t, v]) => [h('dt', {}, t), h('dd', {}, v)])),
    h('p', { class: 'chico' }, 'Parámetros del modelo del proyecto. Precios y rendimientos son referencias o hipótesis a validar, salvo los informados por la Orden.')));

  // mercado
  const prods = (a.productos || []).filter(k => !(a.salida && a.salida[k] < 0)).map(k => [k, D.productos_def[k]]).filter(([, d]) => d);
  if (prods.length) {
    el.append(bloque('mercado', 'Producto y mercado', tabla([{ t: 'Producto' }, { t: 'Unidad' }, { t: 'Precio de venta local', n: 1 }, { t: 'Precio en otros canales', n: 1 }, { t: 'Valor en el comedor', n: 1 }],
      prods.map(([, d]) => [d.n, d.u_txt || d.u, d.precio_local ? usd(d.precio_local, 2) : 'sin dato', d.precio_otro ? usd(d.precio_otro, 2) : 'sin dato', d.precio_compra ? usd(d.precio_compra, 2) : 'no va al comedor']), { caption: 'Precios por unidad usados en el modelo' }),
    ...prods.map(([k, d]) => { const v = D.props[p].productos[k]; if (!v || v.produccion[24] < 0.5) return null;
      const t = v.produccion[24]; return h('p', {}, `En 2051, con la estrategia ${p}: ${fmt(t)} ${d.u} producidos; ${fmt(v.autoconsumo[24] / t * 100)} % al comedor y ${fmt(v.venta[24] / t * 100)} % a la venta.`); })));
  }

  // series
  if (x) {
    // en hectáreas, la escala se dibuja contra la tierra disponible de su clase para no agrandar una parcela chica
    const cl = a.u === 'ha' && a.clase && D.territorio.clases[a.clase], disp = cl ? cl.disponible : null;
    const maxV = Math.max(disp || 0, ...PROPS.flatMap(q => (D.props[q].actividades[a.a] || { nivel: [0] }).nivel));
    const dec = maxV < 1 ? 2 : maxV < 10 ? 1 : 0, nr = x.nivel_reg;
    const EN = { PL: 'el plano del núcleo', LAD: 'la ladera abierta', BAJ: 'el borde del bajo', SEC: 'la vegetación secundaria', BJD: 'el bajo', REC: 'las laderas fuertes', RIP: 'las riberas' };
    const titulo = disp ? (nr > 1e-6 ? `En ${p}, la actividad ocupa ${fmt(nr, Math.abs(nr * 10 - Math.round(nr * 10)) > 1e-6 ? 2 : 1)} ha de las ${fmt(disp, 1)} ha disponibles en ${EN[a.clase] || cl.n.toLowerCase()}` : `La actividad no se siembra en la estrategia ${p}`) : `Escala de la actividad en ${a.u}`;
    el.append(bloque('serie', 'Escala, ingreso y costo en el tiempo',
      serieTiempo({ titulo, bajada: `Nivel de la actividad cada año, en ${a.u}.${disp ? ' La línea punteada marca la tierra disponible de su clase, compartida con otras actividades.' : ''}`, fuente: 'Fuente: modelo del proyecto, caso central.',
        fmtV: v => fmt(v, 2) + '\u00a0' + a.u, fmtEje: v => fmt(v, dec), regimen: true, decision: ['A', 'B'].some(q => D.props[q].actividades[a.a] && D.props[q].actividades[a.a].nivel_reg > 1e-6) ? 'AB' : false, ymax: disp ? disp * 1.15 : undefined, refs: disp ? [{ valor: disp, texto: `${cl.n.toLowerCase()}, ${fmt(disp, 1)} ha` }] : [],
        series: PROPS.filter(q => D.props[q].actividades[a.a] && D.props[q].actividades[a.a].nivel_reg > 1e-6 || q === p).map(q => ({ nombre: q, valores: (D.props[q].actividades[a.a] || { nivel: ANIOS.map(() => 0) }).nivel, color: COLP[q], paso: true, ancho: q === p ? 3 : 2 })) }),
      tabla([{ t: `Estrategia ${p}` }, { t: '2027-2041', n: 1 }, { t: '2042-2051', n: 1 }], [
        ['Facturación directa', usd(sum(x.ingreso.slice(0, 15))), usd(sum(x.ingreso.slice(15)))],
        sint ? [a.maiz > 0 ? 'Costo directo, con el maíz del balanceado' : 'Costo directo', usd(sum(x.costo.slice(0, 15))), usd(sum(x.costo.slice(15)))]
          : [a.maiz > 0 ? 'Costo directo, sin el maíz del balanceado' : 'Costo directo', usd(sum(x.nivel.slice(0, 15)) * a.costo), usd(sum(x.nivel.slice(15)) * a.costo)],
        ['Inversión', usd(sum(x.inversion.slice(0, 15))), usd(sum(x.inversion.slice(15)))],
        ['Jornales', fmt(sum(x.jornales.slice(0, 15))), fmt(sum(x.jornales.slice(15)))]], { caption: 'Totales por período' }),
      h('p', { class: 'chico' }, a.maiz < 0 ? 'Esta actividad no factura: su maíz va entero al balanceado y reemplaza maíz que habría que comprar.' : 'La facturación directa de la actividad no incluye el valor de lo que va al comedor ni el de los productos que se transforman en otra actividad.')));
  }

  // validaciones
  const vs = [1, ...(VALID_ACT[a.a] || VALID[a.grupo] || [])].map(n => D.validaciones.find(v => v.n === n)).filter(Boolean);
  if (a.a === 'CHP') vs.push(...[8, 10].map(n => D.validaciones.find(v => v.n === n)));
  el.append(bloque('validaciones', 'Qué hay que validar', listaReglada(vs.map(v => h('span', {}, h('a', { href: ruta('implementacion', { v: 'val-' + v.n, p: pVal(v) }) }, v.tema), `. ${v.etapa}.`))),
    siguiente(['Todas las actividades', 'Volver al sistema productivo', 'produccion'], ['Validaciones', 'Matriz completa por etapa', 'implementacion'])));
}
