import { dato, h, s, fmt, usd, pct, state, ruta, PROPS, COLP, COLA, elegir, elegirVariante, acumular, ANIOS, cifra, cifras, prosa, ep, epc, esAmp, nomCfg, CONFIGS } from '../util.js';
import { cfgP, cfgU, cfgR, siguiendo, panelesTiempo, nombreSel, unir } from '../comparar.js';
import { serieTiempo, T } from '../graf.js';
import { nombreP, FUENTE } from './comun.js';
import { avisoAmpliadas } from './ampliadas.js';

// mapa de la portada: lindero, curvas de nivel del levantamiento de 2025 y bosque del bloque sur, dibujados con los datos del predio
export async function mapaCurvas(cont, { rotulos = true } = {}) {
  const [lim, cur, uni, pts] = await Promise.all(['limite', 'curvas', 'unidades', 'puntos'].map(n => fetch(dato(`./data/geo/${n}.geojson`)).then(r => r.json())));
  const W = 640, H = 760, lon0 = -80.5521, lon1 = -80.5422, lat0 = -1.6645, lat1 = -1.6460, k = Math.cos(1.655 * Math.PI / 180);
  const sx = W / ((lon1 - lon0) * k), sy = H / (lat1 - lat0), esc = Math.min(sx, sy);
  const ox = (W - (lon1 - lon0) * k * esc) / 2, oy = (H - (lat1 - lat0) * esc) / 2;
  const P = ([lo, la]) => [ox + (lo - lon0) * k * esc, oy + (lat1 - la) * esc];
  const d = cs => cs.map((c, i) => (i ? 'L' : 'M') + P(c).map(v => v.toFixed(1)).join(',')).join('');
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, preserveAspectRatio: 'xMidYMid meet', role: 'img', 'aria-label': 'Mapa del predio: lindero, curvas de nivel del bloque norte y bosque del bloque sur.' });
  uni.features.filter(f => f.properties.grupo === 'bosque').forEach(f => { const g = f.geometry, polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
    polys.forEach(pl => svg.append(s('path', { d: pl.map(r => d(r) + 'Z').join(''), fill: '#FFFFFF', opacity: .09 }))); });
  cur.features.forEach(f => { const g = f.geometry, ls = g.type === 'LineString' ? [g.coordinates] : g.coordinates, may = f.properties.z % 10 === 0;
    ls.forEach(l => svg.append(s('path', { d: d(l), fill: 'none', stroke: '#FFFFFF', 'stroke-width': may ? 1.3 : .7, opacity: may ? .75 : .42 }))); });
  lim.features.forEach(f => { const g = f.geometry, ls = g.type === 'LineString' ? [g.coordinates] : g.type === 'Polygon' ? g.coordinates : g.coordinates.flat();
    ls.forEach(l => svg.append(s('path', { d: d(l), fill: 'none', stroke: '#FFFFFF', 'stroke-width': 2 }))); });
  const sem = pts.features.find(f => f.properties.nombre === 'Seminario');
  if (sem && rotulos) { const [x, y] = P(sem.geometry.coordinates); svg.append(s('circle', { cx: x, cy: y, r: 6, fill: '#FFFFFF' }), s('text', { x: x + 12, y: y + 5, fill: '#FFFFFF', 'font-size': 15, 'font-weight': 500 }, 'Seminario')); }
  const [bx, by] = P([-80.5470, -1.6612]); if (rotulos) svg.append(s('text', { x: bx, y: by, fill: '#DCE6E8', 'font-size': 15, 'text-anchor': 'middle' }, 'Bosque que se conserva'));
  cont.prepend(svg);
}

// barra de capital: lo aportado, relleno; lo autorizado sin comprometer, contorno. Sirve para las seis configuraciones.
export function barraCapital(D, p, max = 200000, { ancho = 260, alto = 26 } = {}) {
  const P = p.length > 1 ? cfgP(D, p) : D.props[p], I = P.ind, x = v => v / max * (ancho - 2), c = COLP[p[0]], amp = p.length > 1;
  return s('svg', { width: ancho, height: alto, viewBox: `0 0 ${ancho} ${alto}`, role: 'img', 'aria-label': `${amp ? nomCfg(p) : 'Estrategia ' + p}: aporta ${usd(I.ext)} de un presupuesto de ${usd(P.tope)}` },
    s('rect', { x: 1, y: 6, width: x(P.tope), height: 14, fill: 'none', stroke: c, 'stroke-width': 1.5 }),
    s('rect', { x: 1, y: 6, width: x(I.ext), height: 14, fill: amp ? COLA[p[0]] : c, stroke: amp ? c : 'none', 'stroke-width': amp ? 1.5 : 0, 'stroke-dasharray': amp ? '4 2' : null }));
}

export function render(el, { D }) {
  const M = D.meta, pr = D.props, p = state.p, I = pr[p].ind;
  const lado = h('div', { class: 'mapa-curvas' }, h('p', { class: 'pie-mapa' }, `Lindero de las ${fmt(D.territorio.total_ha, 2)} ha y curvas de nivel cada 2 m del levantamiento de 2025.`));
  const portada = h('section', { class: 'portada', 'aria-label': 'Presentación' }, h('div', { class: 'portada-in' },
    h('div', { class: 'texto' }, h('p', { class: 'rotulo' }, 'Orden de San Elías. Jipijapa, Manabí, Ecuador'),
      h('h1', {}, 'Un plan para que el seminario produzca, dé trabajo y se sostenga'),
      h('p', { class: 'lede' }, `El Seminario de Pedro Pablo Gómez tiene ${fmt(D.territorio.total_ha, 2)} ha. Este plan ordena qué producir, con qué capital, en qué orden y con qué condiciones, para cubrir con producción propia una parte creciente del gasto de la comunidad.`),
      h('div', { style: 'display:flex;gap:12px;flex-wrap:wrap' }, h('a', { class: 'btn', href: ruta('comparador') }, 'Comparar las seis configuraciones'), h('a', { class: 'btn sec', href: ruta('estrategias') }, 'Las tres estrategias'), h('a', { class: 'btn sec', href: ruta('presentacion') }, 'Presentación ejecutiva'))),
    lado));
  el.before(portada); mapaCurvas(lado).catch(() => {});

  // la decisión: las seis configuraciones, agrupadas por estrategia, con el capital y lo que devuelve cada una
  const U = k => cfgU(D, k);
  const fila = k => { const P = cfgP(D, k), x = P.ind, amp = esAmp(k), q = k[0], enVista = q === p && (amp ? D.variante === 'a' : D.variante !== 'a');
    return h('div', { class: 'dec-f' + (amp ? ' amp' : ' orig') + (enVista ? ' on' : ''), role: 'row', style: `--fam:${COLP[q]}` },
      h('div', { class: 'dec-n', role: 'rowheader' }, epc(k), h('div', {}, h('b', {}, amp ? `${q} ampliada` : `${q}, ${P.nombre.toLowerCase()}`),
        h('span', {}, amp ? `+${fmt(U(k).usada - U(q).usada, 2)} ha en uso sobre la original` : `Presupuesto de ${usd(P.tope)}`))),
      h('div', { class: 'dec-barra', role: 'cell' }, barraCapital(D, k), h('div', { class: 'chico' }, `Aporta ${usd(x.ext)}. Quedan ${usd(x.sin_comprometer)} sin comprometer.`)),
      h('div', { class: 'dec-v', role: 'cell' }, usd(x.treg), h('small', {}, 'por año en régimen')),
      h('div', { class: 'dec-v', role: 'cell' }, pct(x.cobT), h('small', {}, 'del gasto en régimen')),
      h('div', { class: 'dec-v', role: 'cell' }, String(x.prim), h('small', {}, 'primera transferencia')),
      h('div', { class: 'dec-v', role: 'cell' }, fmt(x.emp, 1), h('small', {}, 'puestos contratados')),
      h('div', { class: 'dec-v', role: 'cell' }, fmt(U(k).usada, 2) + ' ha', h('small', {}, 'en uso'))); };
  const masHa = PROPS.map(q => U(q + 'a').usada - U(q).usada);
  el.append(h('section', { class: 'sec', 'aria-labelledby': 'dec-t', style: 'margin-top:var(--e8)' },
    h('h2', { id: 'dec-t' }, 'Seis configuraciones según el capital que la Orden autorice'),
    prosa(`Tres estrategias usan el mismo predio y el mismo método. Cambian las granjas, el capital que piden y lo que devuelven. Cada una tiene una versión original y una ampliada que pone en uso entre ${fmt(Math.min(...masHa), 2)} y ${fmt(Math.max(...masHa), 2)} ha más del predio, con el mismo método y los mismos escenarios. C cría además ganado vacuno en un lote anexado de 11 ha, fuera del predio relevado.`),
    h('div', { class: 'decision seis', role: 'table', 'aria-label': 'Capital y resultados de las seis configuraciones' },
      h('div', { class: 'dec-f cab', role: 'row' }, h('div', { role: 'columnheader' }, 'Configuración'), h('div', { role: 'columnheader' }, 'Capital: aportado sobre autorizado'), h('div', { role: 'columnheader' }, 'Transferencia'), h('div', { role: 'columnheader' }, 'Cobertura'), h('div', { role: 'columnheader' }, 'Desde'), h('div', { role: 'columnheader' }, 'Empleo'), h('div', { role: 'columnheader' }, 'Tierra')),
      CONFIGS.map(fila)),
    h('p', { class: 'chico', style: 'margin-top:var(--e3)' }, `Régimen: promedio de 2042 a 2051. Original: barra llena; ampliada: barra clara con borde punteado. Con un presupuesto de USD 200.000, la explotación de A cumple todos los criterios evaluados en ${D.base.escenarios.resumen.A200.cumplen_todos} de los ${D.escenarios.lista.length} escenarios adversos. `, h('a', { href: ruta('riesgos') }, 'Ver los escenarios')),
    h('div', { style: 'display:flex;gap:12px;flex-wrap:wrap;margin-top:var(--e4)' }, h('a', { class: 'btn', href: ruta('comparador') }, 'Abrir el comparador'),
      ...PROPS.map(q => h('button', { class: 'btn sec', type: 'button', onclick: () => elegir(q) }, q === p ? `Explorando ${q}` : `Explorar ${q}`)))));

  el.append(h('figure', { class: 'franja-foto', style: 'background-image:url(fotos/f3-10.jpg);margin-left:calc(50% - 50vw);margin-right:calc(50% - 50vw)' },
    h('figcaption', {}, h('div', {}, 'El bajo junto a Lepanto en la recorrida del 9 de diciembre de 2026, en la estación de lluvias. Ahí se proyectan guadua y estanques de tilapia.'))));

  // qué obtiene la Orden
  const pos = k => { const P = cfgP(D, k), t = acumular(P.anual.transferencia), a = acumular(P.anual.aporte_externo); return t.map((v, j) => v - a[j]); };
  const cruce = k => { const v = pos(k); const j = v.findIndex((x, i) => x > 0 && v.slice(i).every(y => y > 0)); return j >= 0 ? ANIOS[j] : null; };
  const kv = D.variante === 'a' ? p + 'a' : p;
  el.append(h('section', { class: 'sec', 'aria-labelledby': 'res-t' }, h('h2', { id: 'res-t' }, `Qué obtiene la Orden con ${nomCfg(kv)}`),
    h('div', { class: 'cifras tres' }, cifra(usd(I.treg), 'transferencia anual en régimen', 'Dinero que la explotación entrega cada año, promedio de 2042 a 2051.'),
      cifra(usd(I.evit), 'alimentos propios por año', 'Lo que el seminario deja de comprar.'),
      cifra(pct(I.cobT), 'del gasto cubierto en régimen', 'Transferencia más alimentos propios.'),
      cifra(pct(I.cob41), 'del gasto cubierto hasta 2041', 'Los primeros quince años cubren poco: la producción madura.'),
      cifra(usd(I.ext), 'aporte de la Orden', `Último aporte en ${I.ultimo_aporte}.`),
      cifra(fmt(I.emp, 1), 'puestos contratados', 'Además de las siete personas de la Orden.')),
    siguiendo(sel => { const cs = sel.map(k => [k, cruce(k)]).filter(([, a]) => a), lo = Math.min(...cs.map(x => x[1])), hi = Math.max(...cs.map(x => x[1]));
      return [panelesTiempo(D, sel, { titulo: cs.length ? `Lo recibido por la Orden supera a lo aportado desde ${lo} con ${unir(cs.filter(x => x[1] === lo).map(x => nomCfg(x[0])))}${hi > lo ? (u => `; ${u.length > 1 ? 'las últimas en llegar son' : 'la última en llegar es'} ${unir(u)}, en ${hi}`)(cs.filter(x => x[1] === hi).map(x => nomCfg(x[0]))) : ''}` : 'Lo que recibe la Orden frente a lo que aporta',
        bajada: 'Transferencias acumuladas menos aportes acumulados, en dólares sin descontar. Debajo de cero, la Orden puso más de lo que recibió. No incluye los alimentos propios. Cada panel es una familia, con la misma escala.',
        valores: k => pos(k) }),
        h('p', { class: 'chico' }, `Configuraciones en el gráfico: ${nombreSel(sel).toLowerCase()}. `, h('a', { href: ruta('comparador') }, 'Cambiarlas en el comparador'), '.')]; }),
    h('p', {}, h('a', { href: ruta('economia') }, 'Cómo se llega a estas cifras'), '. ', h('a', { href: ruta('riesgos') }, 'Qué pasa si algo sale peor'), '.')));

  // qué tiene que decidir la Orden
  el.append(h('section', { class: 'sec', 'aria-labelledby': 'que-t' }, h('h2', { id: 'que-t' }, 'Qué tiene que decidir la Orden'),
    h('ol', { class: 'pasos' },
      h('li', {}, h('b', {}, 'El presupuesto que autoriza'), h('span', {}, 'USD 100.000 para A o USD 200.000 para B o para C. El presupuesto es un techo: la Orden aporta solo lo que la explotación necesita.')),
      h('li', {}, h('b', {}, 'La prioridad de la explotación'), h('span', {}, `A rinde más por dólar invertido. B cubre más gasto en régimen y da más empleo contratado, con transferencias desde ${pr.B.ind.prim}. C transfiere desde ${pr.C.ind.prim} y produce carne para la casa, con el menor VAN económico de las tres.`)),
      h('li', {}, h('b', {}, 'El sitio de las granjas'), h('span', {}, 'El sitio sur-sudeste tiene bosque. La Orden decide si lo autoriza antes de la primera obra de granjas: en 2027 con C, hasta 2036 con A o B.')),
      h('li', {}, h('b', {}, 'Las validaciones de los primeros años'), h('span', {}, 'Régimen tributario, comprador y unidad de la caña, inventario del guadual y ubicación de reservorios y albarrada. Con C, además, rodeo inicial, genética porcina y compradores de cerdo en pie.'))),
    h('p', { style: 'margin-top:var(--e4)' }, h('a', { href: ruta('implementacion') }, 'Ver todas las validaciones y el calendario'))));

  // la comunidad y el predio
  el.append(h('section', { class: 'sec', 'aria-labelledby': 'pre-t' }, h('h2', { id: 'pre-t' }, 'La comunidad y el predio'),
    h('div', { class: 'cols2' },
      h('div', {}, prosa(`La comunidad gasta hoy ${usd(M.gasto_actual)} por año. Con ocho seminaristas que ingresan cada año y nueve años de formación, el gasto llega a un promedio de ${usd(M.gasto_regimen)} por año entre 2042 y 2051.`,
        `El bloque norte reúne el seminario, la obra de Lepanto, el núcleo con la bomba y los tanques, la tierra abierta y un bajo que se anega con lluvias fuertes. El bloque sur está cubierto de bosque en ${fmt(48.83, 2)} ha y se conserva.`,
        'La tierra abierta es poca. Por eso la guadua ocupa laderas, riberas y el bajo, y los cultivos anuales quedan en el plano y la ladera abierta. En A y C el maní alterna cada año con 2,75 ha de vegetación secundaria del bloque norte. Todo lo que se vende es producción propia.'),
        h('p', {}, h('a', { class: 'btn sec', href: ruta('predio') }, 'Abrir el mapa del predio'))),
      h('figure', { style: 'margin:0' }, h('img', { src: 'data/img/color_real_20261107.png', alt: 'Imagen satelital en color real del predio, 7 de noviembre de 2026', style: 'width:100%;max-height:520px;object-fit:contain;background:#E4E7E2' }),
        h('figcaption', { class: 'chico', style: 'margin-top:8px' }, 'Imagen satelital en color real del 7 de noviembre de 2026, Sentinel-2.')))));

  el.append(h('section', { class: 'sec', 'aria-labelledby': 'ruta-t' }, h('h2', { id: 'ruta-t' }, 'Por dónde empezar'),
    h('div', { class: 'rutas cinco' },
      ruta4('Comparar', 'Las seis configuraciones lado a lado: capital, transferencias, cobertura, tierra y riesgos.', 'comparador'),
      ruta4('Autoridades de la Orden', 'Las tres estrategias, el efecto de más capital y las decisiones pendientes.', 'estrategias'),
      ruta4('Lectura económica', 'Facturación, excedente, inversión, aportes, transferencias, VAN y TIR.', 'economia'),
      ruta4('Lectura técnica', 'El predio, el sistema productivo, el agua y la guadua.', 'produccion'),
      ruta4('Puesta en marcha', 'Validaciones por etapa, calendario de obras y riesgos.', 'implementacion'))));
}
const ruta4 = (t, d, r) => h('a', { class: 'ruta', href: ruta(r) }, h('b', {}, t), h('span', {}, d));
