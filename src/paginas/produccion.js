import { h, s, fmt, usd, pct, state, ruta, elegir, COLP, ANIOS, apertura, bloque, tabla, mas, prosa, margen, nota, estado, seg, MES3, sum } from '../util.js';
import { figura, scaleLinear, scaleBand, line, T, ancho, serieTiempo, columnas } from '../graf.js';
import { enVista, siguiente, FUENTE } from './comun.js';
import { cambios } from './ampliadas.js';
import { selectorCmp, siguiendo, tablaCmp, cfgP, cfgADEF, sumaReg } from '../comparar.js';
import { CADENAS, TRANSVERSALES, DESTINOS, DOM_COLOR, CORTO, OBRA_CORTA, LOCALES, OBRAS_AGUA, CONDICIONADAS, GRUPOS_PROD, estadoAct, resumenCadena, grafoCadena, balance, reglaTxt } from '../cadenas.js';
export { CONDICIONADAS, estadoAct };

const DESTV = DESTINOS.filter(d => d.k !== 'merma');
const pctTxt = v => v >= .995 ? '100 %' : v > 0 && v < .01 ? 'menos de 1 %' : fmt(v * 100, 0) + ' %';
function escala(D, a, v) { const u = D.actividades_def[a].u; return u.startsWith('ha') ? `${fmt(v, 2)} ${u}` : `${fmt(v, v < 10 ? 1 : 0)} × ${u}`; }

// barra de destino: 100 % de lo producido en 2051, misma unidad
function barraDestino(b) {
  const tot = b.prod || 1, partes = DESTINOS.map(d => ({ d, v: b[d.k] || 0 })).filter(x => x.v / tot > .004);
  const mayor = partes.slice().sort((x, y) => y.v - x.v)[0];
  return h('div', { class: 'ex-dest' },
    h('div', { class: 'dest-t' }, h('b', { style: 'font-weight:600;color:var(--tinta)' }, b.t || b.n), ` ${fmt(b.prod)} ${b.u}. `, mayor ? `${pctTxt(mayor.v / tot)} ${mayor.d.k === 'comedor' ? 'al comedor' : mayor.d.k === 'venta' ? 'a la venta' : mayor.d.k === 'obras' ? 'a obras propias' : mayor.d.k === 'otro' ? 'de uso interno' : 'de merma'}` : ''),
    h('div', { class: 'dest-b', role: 'img', 'aria-label': `${b.t || b.n}: ` + partes.map(x => `${x.d.n} ${pctTxt(x.v / tot)}`).join(', ') },
      partes.map(x => h('i', { style: `width:${x.v / tot * 100}%;background:${x.d.trama ? 'repeating-linear-gradient(135deg,#C9CEC7 0 2px,#EEF0EC 2px 5px)' : x.d.c}`, title: `${x.d.n}: ${fmt(x.v)} ${b.u}` }))));
}
const claveDestinos = () => h('div', { class: 'ex-cl', style: 'margin:0 0 var(--e3)' }, DESTINOS.map(d => h('span', {}, h('i', { style: `display:inline-block;width:12px;height:12px;background:${d.trama ? 'repeating-linear-gradient(135deg,#C9CEC7 0 2px,#EEF0EC 2px 5px)' : d.c}` }), d.n)));

export function render(el, { D, q }) {
  const p = state.p, PR = D.props[p], AD = D.actividades_def;
  el.append(apertura('Producción', 'El sistema productivo', 'Qué se produce, con qué tierra y qué obras, qué se transforma en el predio y adónde va cada producto.'));
  el.append(enVista(D));

  // ---------------- vista general
  let elegida = q && q.get('c') && [...CADENAS, ...TRANSVERSALES].some(c => c.id === q.get('c')) ? q.get('c') : 'guadua';
  const filas = new Map();
  const filaCadena = ch => { const r = resumenCadena(D, p, ch);
    const pz = (t, o = {}) => h('span', { class: 'pz' + (o.cond ? ' cond' : '') + (o.compra ? ' compra' : ''), style: o.dom ? `--dom:${o.dom}` : null }, t);
    const b = h('button', { type: 'button', class: 'ex-f' + (r.vacia ? ' fuera' : ''), 'aria-pressed': String(ch.id === elegida), 'aria-controls': 'cadena', onclick: () => abrir(ch.id, true) },
      h('div', { class: 'ex-nom' }, h('b', {}, ch.n), r.vacia ? estado('no', `No forma parte de ${p}`) : r.cond ? estado('cond', p === 'C' ? 'Condicionada a 2027' : 'Condicionada a 2036') : r.algunaCond ? estado('cond', 'En parte condicionada') : estado('si', 'Incluida')),
      h('div', { class: 'ex-c', 'data-et': 'Usa' }, r.clases.map(c => pz(c.n, { dom: c.color })), !r.clases.length ? r.prim.map(a => AD[a].ubicacion ? pz(AD[a].ubicacion, { dom: '#A7A99E' }) : null) : null, r.agua ? pz('Agua', { dom: DOM_COLOR.agua }) : null, r.compra ? pz('Maíz comprado', { compra: true }) : null),
      h('div', { class: 'ex-c', 'data-et': 'Produce' }, r.prim.map(a => pz(CORTO[a], { dom: DOM_COLOR[dom(AD[a].grupo)], cond: CONDICIONADAS.includes(a) }))),
      h('div', { class: 'ex-c', 'data-et': 'Transforma' }, r.tr.length ? r.tr.map(a => pz(a === 'BAL' ? 'Balanceado' : CORTO[a], { cond: CONDICIONADAS.includes(a) })) : h('span', { class: 'vinc' }, 'Sin planta propia')),
      h('div', { class: 'ex-c', 'data-et': 'Destino en 2051' }, r.barras.length ? r.barras.map(barraDestino) : h('span', { class: 'vinc' }, 'Sin producción en 2051')));
    filas.set(ch.id, b); return b; };
  const filaTrans = t => { const b = h('button', { type: 'button', class: 'ex-f trans', 'aria-pressed': String(t.id === elegida), 'aria-controls': 'cadena', onclick: () => abrir(t.id, true) },
    h('div', { class: 'ex-nom' }, h('b', {}, t.n)), h('div', { class: 'ex-c', style: 'grid-column:2/-1' }, h('span', { class: 'vinc' }, t.d))); filas.set(t.id, b); return b; };
  el.append(bloque('sistema', 'Nueve cadenas productivas',
    prosa('Cada fila es una cadena. Muestra la tierra y el agua que usa, su producción, sus plantas de transformación y el destino de lo producido en 2051, un año de régimen. Elegí una fila para ver sus relaciones.'),
    margen(p === 'C' ? h('p', {}, 'En C la granja porcina empieza en 2028. Los pollos parrilleros, la faena avícola y los chacinados empiezan en 2036. La regla de decisión de fines de 2027 define si se ejecutan. La cría bovina usa el lote anexado de 11 ha, fuera del predio relevado. No hay compra para reventa.')
      : h('p', {}, 'Las granjas de pollos y cerdos, la faena y los chacinados empiezan en 2037 solo si la regla de crecimiento lo permite en 2036. La cría bovina es solo de C. Todo lo que se vende sale del predio: no hay compra para reventa.')),
    h('div', {}, claveDestinos(),
      h('div', { class: 'explorador', role: 'group', 'aria-label': 'Cadenas productivas' },
        h('div', { class: 'ex-cab', 'aria-hidden': 'true' }, h('div', {}, 'Cadena'), h('div', {}, 'Usa'), h('div', {}, 'Produce'), h('div', {}, 'Transforma'), h('div', {}, 'Destino de lo producido en 2051')),
        CADENAS.map(filaCadena),
        h('div', { class: 'ex-cab sub', 'aria-hidden': 'true' }, h('div', { style: 'grid-column:1/-1' }, 'Vistas que cruzan todas las cadenas')),
        TRANSVERSALES.map(filaTrans)))));

  // ---------------- detalle de la cadena
  const tit = h('h2', { id: 'cadena-t' }), lado = h('div', { class: 'ex-lado' }), cuerpo = h('div', { class: 'ex-grafo' }), selBox = h('div', { class: 'ex-selbox', 'aria-live': 'polite' });
  const clave = h('div', { class: 'ex-cl' }), tablaRel = h('div', {});
  let conObras = true;
  const ctlObras = seg([{ k: 'si', t: 'Con obras' }, { k: 'no', t: 'Solo flujos' }], 'si', v => { conObras = v === 'si'; pintar(); }, 'Obras en el grafo');
  const selCad = h('select', { id: 'sel-cad', onchange: e => abrir(e.target.value, false) }, CADENAS.map(c => h('option', { value: c.id }, c.n)), h('optgroup', { label: 'Vistas que cruzan todas las cadenas' }, TRANSVERSALES.map(c => h('option', { value: c.id }, c.n))));
  const detalle = h('section', { class: 'sec', id: 'cadena', 'aria-labelledby': 'cadena-t' }, tit,
    h('div', { class: 'ex-ctl' }, h('label', { for: 'sel-cad', class: 'chico' }, 'Cadena'), selCad, h('span', { class: 'ex-ctl-obras' }, ctlObras)),
    h('div', { class: 'ex-panel' }, selBox, cuerpo, clave, tablaRel, lado));
  el.append(detalle);

  const angosto = () => window.matchMedia('(max-width: 860px)').matches;
  let turno = 0;
  async function pintar() {
    const yo = ++turno, id = elegida, ch = CADENAS.find(c => c.id === id), tr = TRANSVERSALES.find(c => c.id === id);
    tit.textContent = ch ? `La cadena: ${ch.n.toLowerCase()}` : tr.n;
    selCad.value = id; clave.replaceChildren(); tablaRel.replaceChildren(); selBox.replaceChildren();
    ctlObras.hidden = !!(tr && tr.id !== 'transformacion');
    if (tr && tr.id !== 'transformacion') { cuerpo.replaceChildren(listaTransversal(D, p, tr.id)); lado.replaceChildren(ladoTransversal(D, p, tr.id)); return; }
    let G = grafoCadena(D, p, id);
    if (!G.nodos.length) { cuerpo.replaceChildren(h('p', { class: 'nota' }, `Esta cadena no forma parte de la estrategia ${p}.`)); lado.replaceChildren(); return; }
    if (!conObras) { const fuera = new Set(G.nodos.filter(n => n.tipo === 'infra').map(n => n.id)); G = { nodos: G.nodos.filter(n => !fuera.has(n.id)), rels: G.rels.filter(e => !fuera.has(e.de)) }; }
    lado.replaceChildren(ladoCadena(D, p, ch, tr, G));
    tablaRel.append(mas('Ver las relaciones como tabla', tablaRelaciones(G)));
    const tipos = [...new Set(G.rels.map(e => e.tipo))];
    if (angosto()) { cuerpo.replaceChildren(pasosCadena(G)); return; }
    cuerpo.replaceChildren(h('p', { class: 'chico' }, 'Dibujando las relaciones…'));
    const { dibujarGrafo, claveRelacion } = await import('../grafo.js');
    if (yo !== turno) return;
    await dibujarGrafo(cuerpo, G, { alElegir: n => selBox.replaceChildren(...(n ? [seleccion(G, n)] : [])) });
    if (yo !== turno) return;
    clave.replaceChildren(...tipos.map(t => h('span', {}, claveRelacion(t), { recurso: 'uso de tierra', agua: 'agua', insumo: 'insumo', fisico: 'producto o transformación', destino: 'destino, en el color del destino; la barra del producto muestra cuánto va a cada uno', dependencia: 'necesita la obra' }[t])),
      G.nodos.some(n => n.cond) ? h('span', {}, h('i', { style: `display:inline-block;width:22px;height:12px;border:1.5px dashed ${T.cond}` }), 'condicionada') : null,
      h('span', {}, 'Pasá el cursor o elegí un elemento para seguir sus relaciones.'));
  }
  function abrir(id, desplazar) {
    elegida = id; filas.forEach((b, k) => b.setAttribute('aria-pressed', String(k === id)));
    const qs = new URLSearchParams(location.hash.split('?')[1] || ''); qs.set('c', id); history.replaceState(null, '', `#/produccion?${qs}`);
    pintar(); if (desplazar) detalle.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }
  pintar();
  let ultimoAncho = window.innerWidth;
  const alRedim = () => { if ((ultimoAncho <= 860) !== (window.innerWidth <= 860)) { ultimoAncho = window.innerWidth; pintar(); } };
  window.addEventListener('resize', alRedim);

  // ---------------- actividades
  el.append(bloque('actividades', 'Las actividades',
    prosa('Cada actividad tiene una ficha con su función, escala, ubicación, calendario, costos, trabajo, agua, mercado y validaciones.'),
    h('div', { class: 'act-lista' }, CADENAS.map(ch => h('div', { class: 'act-g' }, h('h3', {}, ch.n),
      h('ul', { class: 'lista-reglada' }, ch.acts.filter(a => AD[a]).map(a => { const e = estadoAct(D, a, p), x = PR.actividades[a];
        return h('li', { class: e.k === 'no' ? 'fuera' : null }, h('a', { href: ruta('actividad/' + a) }, AD[a].n), h('div', { class: 'chico' }, estado(e.k, e.t),
          x && x.nivel_reg > 1e-6 ? h('span', { style: 'margin-left:10px' }, `Escala en régimen: ${escala(D, a, x.nivel_reg)}`) : null)); }))))),
    h('p', {}, h('a', { class: 'btn sec', href: ruta('guadua') }, 'Guadua: unidades, rendimiento y crecimiento condicionado'))));

  el.append(comparaProduccion(D));

  // ---------------- animales propios de C
  el.append(animalesC(D, p));

  // ---------------- destino
  const prods = Object.entries(PR.productos).filter(([, v]) => v.produccion[24] > 0.5);
  const filasD = prods.map(([k, v]) => { const d = D.productos_def[k] || { n: k, u: '' }, i = 24;
    return [d.n, d.u_txt || d.u, fmt(v.produccion[i]), fmt(v.autoconsumo[i]), fmt(v.venta[i]), fmt(v.uso_interno[i] + v.sobrante[i]), fmt(v.residuo[i]), usd(v.ingreso[i])]; });
  filasD.push(['Total facturado', '', '', '', '', '', '', usd(sum(prods.map(([, v]) => v.ingreso[24])))]);
  el.append(bloque('destino', 'Adónde va cada producto',
    prosa(`Balance físico de 2051, un año de régimen, para la estrategia ${p}. La producción neta es igual a lo que va al comedor, más lo vendido, más lo usado dentro de la explotación o sin destino, más la merma. La venta se hace en locales propios, tiendas y mayoristas.`,
      'El cerdo, el maní en cáscara y la caña rolliza se muestran netos: lo que pasa a chorizo, maní tostado y caña preservada se cuenta en esos productos.'),
    margen(h('p', {}, 'La caña rolliza sin destino es la que no pasa por la planta de preservado. La caña usada en obras propias no se cuenta como vendida.')),
    h('div', {}, tabla([{ t: 'Producto' }, { t: 'Unidad' }, { t: 'Producción neta', n: 1 }, { t: 'Comedor', n: 1 }, { t: 'Venta', n: 1 }, { t: 'Uso interno o sin destino', n: 1 }, { t: 'Merma', n: 1 }, { t: 'Facturación', n: 1 }], filasD, { total: true, caption: `Destino de la producción, estrategia ${p}, 2051` })),
    mas('Maíz para balanceado', prosa(`El molino usa ${fmt(PR.anual.maiz_prod[24])} kg de maíz propio y compra ${fmt(PR.anual.maiz_comp[24])} kg por año en régimen. El maíz comprado es un insumo de las granjas: no se revende.`))));

  el.append(cambios(D));

  // ---------------- agua
  const ag = PR.agua;
  el.append(bloque('agua', 'Agua',
    prosa(`En la estación seca la demanda del mes supera el agua que entra ese mes. La diferencia sale del agua almacenada en reservorios y albarrada, con ${fmt(ag.capacidad)} m³ de capacidad en la estrategia ${p}. El modelo no registra faltantes.`),
    margen(h('p', {}, h('b', {}, 'El agua está comprobada. '), 'La bomba existente de 2 HP llena en unas 3 horas dos tanques de 10.000 litros en total; el predio admite nuevas perforaciones y lo cruza un arroyo casi permanente. Lo pendiente es la ubicación de reservorios y albarrada.')),
    figAgua(ag, p),
    siguiente(['Guadua', 'Unidades, precio y regla de crecimiento', 'guadua'], ['Economía', 'Facturación, costos y transferencias', 'economia'], ['El predio', 'Dónde va cada actividad', 'predio'])));
  return () => window.removeEventListener('resize', alRedim);
}
const dom = g => ({ Guadua: 'vegetal', Cultivos: 'vegetal', 'Café y cacao': 'vegetal', Apicultura: 'animal', Acuicultura: 'agua', Avicultura: 'animal', Porcicultura: 'animal', 'Ganadería bovina': 'animal' }[g]);

// panel lateral de una cadena
function ladoCadena(D, p, ch, tr, G) {
  const PR = D.props[p], AD = D.actividades_def;
  const acts = G.nodos.filter(n => n.act && (!ch || ch.acts.includes(n.act)));
  const obras = G.nodos.filter(n => n.tipo === 'infra').map(n => n.obra).sort((a, b) => a.anio - b.anio);
  const conds = [...new Set(obras.filter(o => o.condicion).map(o => o.condicion))];
  const prods = G.nodos.filter(n => n.tipo === 'producto' && n.bal);
  const aguaObras = PR.obras.filter(o => OBRAS_AGUA.includes(o.k));
  const out = [];
  const dl = h('dl', {}), par = (t, d) => dl.append(h('div', {}, h('dt', {}, t), h('dd', {}, d)));
  if (acts.length) par(ch ? 'Actividades' : 'Plantas y actividades que usan sus productos', h('ul', {}, acts.map(n => { const x = PR.actividades[n.act];
    return h('li', {}, h('a', { href: ruta('actividad/' + n.act) }, CORTO[n.act]), `, ${escala(D, n.act, x.nivel_reg)}, desde ${x.inicio}${CONDICIONADAS.includes(n.act) ? ', condicionada' : ''}.`); })));
  const tierra = G.nodos.filter(n => n.tipo === 'recurso' && n.id.startsWith('T:'));
  if (tierra.length) par('Tierra en 2051', tierra.map(n => `${n.n}, ${n.sub}`).join('. ') + '.');
  if (G.nodos.some(n => n.id === 'AGUA')) par('Agua', `Usa agua del predio. Obras de agua del plan: ${aguaObras.map(o => `${OBRA_CORTA[o.k].toLowerCase()} (${o.anio})`).join(', ')}.`);
  if (G.nodos.some(n => n.id === 'I:maiz')) par('Insumo comprado', `Maíz para balanceado: ${fmt(PR.anual.maiz_comp[24])} kg en 2051. No se revende.`);
  if (prods.length) par('Productos en 2051', h('ul', {}, prods.map(n => { const b = n.bal, base = n.bruto || b.prod;
    const partes = DESTINOS.map(d => [d, b[d.k] || 0]).filter(([, v]) => v / (base || 1) > .004).map(([d, v]) => `${d.n.toLowerCase()} ${pctTxt(v / base)}`);
    const aT = n.bruto ? ` ${pctTxt((n.bruto - b.prod) / n.bruto)} pasa a una planta del predio.` : '';
    return h('li', {}, `${b.n}: ${fmt(base)} ${b.u}.${aT} ${partes.length ? partes.join(', ').replace(/^./, c => c.toUpperCase()) + '.' : ''}`); })));
  if (obras.length) par('Obras que necesita', h('ul', {}, obras.map(o => h('li', {}, `${o.n}, ${o.anio}${o.costo ? ', ' + usd(o.costo) : ''}.`))));
  if (conds.length || acts.some(n => CONDICIONADAS.includes(n.act))) par('Condiciones', h('ul', {},
    acts.some(n => CONDICIONADAS.includes(n.act)) ? h('li', {}, `${reglaTxt(p).replace(/^./, c => c.toUpperCase())} decide si se ejecuta.`) : null, conds.map(c => h('li', {}, c + '.'))));
  out.push(dl);
  return h('div', {}, ...out);
}

// lo elegido en el grafo: qué recibe y qué entrega
function seleccion(G, sel) {
  const entra = G.rels.filter(e => e.a === sel.id), sale = G.rels.filter(e => e.de === sel.id), nom = id => G.nodos.find(n => n.id === id).n;
  const resto = !sel.det || sel.det === sel.n ? '' : sel.det.startsWith(sel.n) ? sel.det.slice(sel.n.length).replace(/^[.:]\s*/, '') : sel.det;
  return h('div', { class: 'ex-sel' }, h('p', {}, h('b', {}, sel.n + '. '), resto ? resto + ' ' : '',
      sel.act ? h('a', { href: ruta('actividad/' + sel.act) }, 'Abrir la ficha') : null),
    entra.length ? h('p', { class: 'chico' }, 'Recibe de: ' + entra.map(e => nom(e.de) + (e.cant ? ` (${fmt(e.cant)} ${e.u})` : '')).join('; ') + '.') : null,
    sale.length ? h('p', { class: 'chico' }, 'Entrega a: ' + sale.map(e => nom(e.a) + (e.pct !== undefined ? ` (${pctTxt(e.pct)})` : '')).join('; ') + '.') : null);
}
// lista de lo que se vende o va al comedor
function claves(D, p) {
  const P = D.props[p].productos, out = [];
  Object.keys(P).forEach(k => { if (P[k].produccion[24] <= .5) return; const g = Object.entries(GRUPOS_PROD).find(([, x]) => x.keys.includes(k)); const key = g ? g[0] : k === 'cana' ? null : k; if (key && !out.includes(key)) out.push(key); });
  return out;
}
function listaTransversal(D, p, id) {
  const campo = id === 'venta' ? 'venta' : 'comedor';
  const filas = claves(D, p).map(k => balance(D, p, k)).filter(b => b[campo] > .5).sort((a, b) => (b.ingreso || 0) - (a.ingreso || 0));
  const max = 1;
  return h('div', {}, h('p', { class: 'fig-t' }, id === 'venta' ? `${filas.length} productos salen a la venta; el pollo en canal y la caña preservada concentran la facturación` : `${filas.length} productos van al comedor del seminario`),
    h('p', { class: 'fig-b' }, `Cantidad de 2051 y parte de lo producido que va ${id === 'venta' ? 'a la venta' : 'al comedor'}, estrategia ${p}.${id === 'venta' ? ' La facturación está en dólares y se muestra aparte.' : ''}`),
    h('div', { class: 'tabla-env', tabindex: 0, role: 'region', 'aria-label': id === 'venta' ? 'Productos que se venden' : 'Productos que van al comedor' },
      h('table', { class: 'tabla rk' }, h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, 'Producto'), h('th', { class: 'n', scope: 'col' }, 'Cantidad'), h('th', { scope: 'col' }, 'Parte de lo producido'), id === 'venta' ? h('th', { class: 'n', scope: 'col' }, 'Facturación') : null)),
        h('tbody', {}, filas.map(b => { const v = b[campo] / (b.prod || 1);
          return h('tr', {}, h('th', { scope: 'row' }, b.n), h('td', { class: 'n' }, `${fmt(b[campo])} ${b.u}`),
            h('td', {}, h('div', { class: 'rk-b' }, h('i', { style: `width:${v / max * 100}%;background:${id === 'venta' ? T.tinta : '#0B8DA0'}` })), h('span', { class: 'chico' }, pctTxt(v))),
            id === 'venta' ? h('td', { class: 'n' }, usd(b.ingreso)) : null); })))));
}
function ladoTransversal(D, p, id) {
  const PR = D.props[p], I = PR.ind;
  if (id === 'venta') { const locs = PR.obras.filter(o => LOCALES.includes(o.k));
    return h('div', {}, h('h3', {}, 'Comercialización'), h('dl', {}, h('dt', {}, 'Locales propios'), h('dd', {}, h('ul', {}, locs.map(o => h('li', {}, `${o.n}, desde ${o.anio}. ${o.condicion}.`)))),
      h('dt', {}, 'Otros canales'), h('dd', {}, 'Tiendas y mayoristas.'), h('dt', {}, 'Origen'), h('dd', {}, 'Todo lo que se vende sale del predio. No hay compra para reventa.'))); }
  return h('div', {}, h('h3', {}, 'Autoconsumo'), h('dl', {}, h('dt', {}, 'Valor de los alimentos propios'), h('dd', {}, `${usd(I.evit)} por año en régimen, a precio de compra. Es un ahorro del seminario y no un ingreso en dinero.`),
    h('dt', {}, 'Dónde se ve'), h('dd', {}, h('a', { href: ruta('economia', { v: 'autoconsumo' }) }, 'Economía, autoconsumo'))));
}

function tablaRelaciones(G) {
  const nom = id => G.nodos.find(n => n.id === id).n;
  const tipo = { recurso: 'Uso de tierra', agua: 'Agua', insumo: 'Insumo', fisico: 'Producto o transformación', destino: 'Destino', dependencia: 'Necesita la obra' };
  return tabla([{ t: 'Desde' }, { t: 'Hacia' }, { t: 'Relación' }, { t: 'Cantidad en 2051', n: 1 }],
    G.rels.map(e => [nom(e.de), nom(e.a), tipo[e.tipo], e.cant ? `${fmt(e.cant)} ${e.u}${e.pct !== undefined ? ', ' + pctTxt(e.pct) : ''}` : e.pct !== undefined ? pctTxt(e.pct) : '']), { caption: 'Relaciones de la cadena' });
}

// versión para teléfono: la cadena como pasos
function pasosCadena(G) {
  const col = (t, f) => { const ns = G.nodos.filter(f); return ns.length ? h('li', {}, h('h4', {}, t), h('div', { class: 'ex-c' }, ns.map(n => h('span', { class: 'pz' + (n.cond ? ' cond' : '') + (n.tipo === 'insumo' ? ' compra' : ''), style: n.tipo === 'actividad' ? `--dom:${DOM_COLOR[n.dom]}` : n.color ? `--dom:${n.color}` : null },
    n.n, n.sub ? h('small', { style: 'display:block;color:var(--tinta-2)' }, n.sub + (n.cond ? ', condicionada' : '')) : null,
    n.tipo === 'producto' ? h('small', { style: 'display:block;color:var(--tinta-2)' }, G.rels.filter(e => e.de === n.id && e.pct !== undefined).map(e => `${G.nodos.find(x => x.id === e.a).n.toLowerCase()} ${pctTxt(e.pct)}`).join(', ')) : null)))) : null; };
  return h('ol', { class: 'pasos-cad' },
    col('Usa', n => ['recurso', 'insumo'].includes(n.tipo)), col('Obras que necesita', n => n.tipo === 'infra'), col('Produce', n => n.tipo === 'actividad'),
    col('Transforma', n => n.tipo === 'transf'), col('Productos', n => n.tipo === 'producto'), col('Destino', n => n.tipo === 'destino'));
}

// agua por mes: lo que entra y lo que se usa, en barras; lo almacenado, en línea
function figAgua(ag, p) {
  const datos = { cols: ['Mes', 'Entra (m³)', 'Se usa (m³)', 'Almacenada (m³)'], filas: MES3.map((m, k) => [m, ag.oferta[k], ag.demanda[k], ag.nivel[k]]) };
  const sec = ag.demanda.map((d, k) => d > ag.oferta[k]).map((x, k) => x ? k : -1).filter(k => k >= 0);
  return figura({ titulo: `De junio a noviembre se usa más agua de la que entra; el almacenamiento baja hasta ${fmt(Math.min(...ag.nivel))} m³ y no se vacía`,
    bajada: `Agua que entra y agua que se usa cada mes, y agua almacenada a fin de mes, en m³. Estrategia ${p}, régimen.`, datos, alto: w => w < 560 ? 280 : 320,
    fuente: 'Fuente: modelo del proyecto, lluvia y evapotranspiración de referencia ERA5 2021-2025.' },
  ({ svg, w, h: H, tip }) => {
    const m = { t: 20, r: w < 560 ? 96 : 140, b: 30, l: 0 };
    const x = scaleBand().domain(MES3).range([m.l, w - m.r]).paddingInner(.3).paddingOuter(.1);
    const y = scaleLinear().domain([0, Math.max(...ag.nivel, ...ag.oferta, ...ag.demanda, ag.capacidad)]).nice(4).range([H - m.b, m.t]);
    if (sec.length) svg.append(s('rect', { x: x(MES3[sec[0]]) - 4, y: m.t - 10, width: x(MES3[sec[sec.length - 1]]) + x.bandwidth() - x(MES3[sec[0]]) + 8, height: H - m.b - m.t + 10, fill: T.piedra }),
      s('text', { class: 'g-et', x: x(MES3[sec[0]]), y: m.t + 2 }, 'se usa más de lo que entra'));
    y.ticks(4).forEach(v => { const yy = Math.round(y(v)) + .5; if (v) svg.append(s('line', { class: 'g-grid', x1: m.l, x2: w - m.r, y1: yy, y2: yy, stroke: T.piedra2 })); svg.append(s('text', { class: 'g-eje', x: m.l, y: yy - 5, 'font-size': 13, fill: T.tinta2 }, fmt(v))); });
    svg.append(s('line', { x1: m.l, x2: w - m.r, y1: y(0) + .5, y2: y(0) + .5, stroke: T.tinta }));
    const bw = Math.min(11, x.bandwidth() / 2 - 1);
    MES3.forEach((mm, k) => { const x0 = x(mm) + x.bandwidth() / 2;
      svg.append(s('rect', { x: x0 - bw - 1, y: y(ag.oferta[k]), width: bw, height: y(0) - y(ag.oferta[k]), fill: T.agua }));
      svg.append(s('rect', { x: x0 + 1, y: y(ag.demanda[k]), width: bw, height: y(0) - y(ag.demanda[k]), fill: T.sale }));
      svg.append(s('text', { class: 'g-eje', x: x0, y: H - m.b + 18, 'text-anchor': 'middle', 'font-size': 13, fill: T.tinta2 }, w < 560 ? mm[0].toUpperCase() : mm)); });
    const pts = ag.nivel.map((v, k) => [x(MES3[k]) + x.bandwidth() / 2, y(v)]);
    svg.append(s('path', { d: line()(pts), fill: 'none', stroke: T.tinta, 'stroke-width': 2 }));
    pts.forEach(([a, b]) => svg.append(s('circle', { cx: a, cy: b, r: 3.5, fill: T.tinta, stroke: T.papel, 'stroke-width': 1.5 })));
    svg.append(s('line', { class: 'g-ref', x1: m.l, x2: w - m.r, y1: y(ag.capacidad), y2: y(ag.capacidad) }));
    const xe = w - m.r + 8;
    svg.append(s('text', { class: 'g-dir', x: xe, y: y(ag.capacidad) + 4, 'font-size': 13, fill: T.tinta2 }, w < 560 ? 'capacidad' : `capacidad, ${fmt(ag.capacidad)}`));
    const ets = [{ t: 'almacenada', y: y(ag.nivel[11]) }, { t: 'entra', y: y(ag.oferta[11]) - 8, c: T.agua }, { t: 'se usa', y: y(ag.demanda[11]) - 8, c: T.sale }].sort((a, b) => a.y - b.y);
    for (let i = 1; i < ets.length; i++) if (ets[i].y - ets[i - 1].y < 16) ets[i].y = ets[i - 1].y + 16;
    ets.forEach(e => svg.append(s('text', { class: 'g-dir', x: xe, y: e.y + 4, 'font-size': 13, 'font-weight': 600, fill: T.tinta }, e.t)));
    const hit = s('rect', { class: 'g-hit', x: m.l, y: m.t, width: w - m.r - m.l, height: H - m.t - m.b });
    hit.addEventListener('mousemove', ev => { const px = ev.clientX - svg.getBoundingClientRect().left, k = Math.max(0, Math.min(11, Math.floor((px - x(MES3[0])) / x.step())));
      tip.mostrar(`<b>${MES3[k]}</b><div class="f"><span><i style="background:${T.agua}"></i>Entra</span><span>${fmt(ag.oferta[k])} m³</span></div><div class="f"><span><i style="background:${T.sale}"></i>Se usa</span><span>${fmt(ag.demanda[k])} m³</span></div><div class="f"><span><i style="background:${T.tinta}"></i>Almacenada</span><span>${fmt(ag.nivel[k])} m³</span></div>`, x(MES3[k]) + x.bandwidth() / 2, y(Math.max(ag.oferta[k], ag.nivel[k]))); });
    hit.addEventListener('mouseleave', () => tip.ocultar()); svg.append(hit);
  });
}

// rodeo bovino, granja porcina y núcleo de aves de C: existencias y carne para la casa
// política aprobada del rodeo: hembras de cría, fechas de las pasturas y carga del lote antes de la mejora
function politicaRodeo(RO, t) {
  const P = RO.politica, m = P.mejora, antes = t.filter(r => r.anio < m[0][0] + 1);
  const usoMax = Math.max(...antes.map(r => r.uso)), compra = antes.reduce((a, r) => a + r.ms_comprada, 0);
  return `El rodeo mantiene hasta ${P.hembras_obj} hembras reproductivas, entre vacas y vaquillonas. La pastura mejorada se siembra en ${m[0][0]} y en ${m[1][0]}, ${fmt(m[0][1], 1)} ha cada vez, si la decisión de fines de ${P.decision_pasturas} lo aprueba. Cada siembra da pasto desde el año siguiente. El corral se construye en ${P.corral} y el pastoreo rotativo en potreros empieza en enero de ${P.rotativo_desde}. Hasta ${m[0][0]} el pasto actual sostiene el rodeo con la venta de terneros al destete. La carga llega como máximo al ${pct(usoMax, 0)} de la capacidad del lote y el modelo compra ${fmt(compra)} kg de forraje en todo el período.`;
}

function animalesC(D, p) {
  if (p !== 'C') return bloque('animales', 'Cría bovina y animales propios',
    prosa('La cría bovina, la granja porcina con reproducción propia y el núcleo de aves de doble propósito son de la estrategia C.'),
    h('p', {}, h('button', { class: 'btn sec', type: 'button', onclick: () => elegir('C') }, 'Ver la plataforma con C')));
  const C = D.props.C, RO = C.rodeo, t = RO.tabla, cer = C.granjas.cerdos, av = C.granjas.aves, k = a => a - 2027;
  const est = t.findIndex((r, i) => i > 0 && t.slice(i).every(x => Math.abs(x.stock_final - t[24].stock_final) / t[24].stock_final < .06));
  const anioEst = est > 0 ? t[est].anio : null, desde = t.findIndex(r => r.auto >= .45);
  const AN = [2027, 2029, 2031, 2034, 2036, 2038, 2041, 2045, 2051];
  return bloque('animales', 'Cría bovina y animales propios de C',
    prosa(`C empieza en 2027 con dos vacas Cebú y sus dos crías en el lote anexado de ${fmt(RO.lote_ha)} ha. El rodeo crece con sus propias crías: retiene hembras como vientres y faena los machos para la casa. Vende solo los animales que el lote no sostiene. No hay lechería ni quesería.`,
      `La granja porcina cría con madres propias desde 2028. Vende cerdos en pie hasta ${cer.venta_en_pie_hasta} y desde 2035 faena en camal para el chorizo, el comedor y la venta. El núcleo de unas 20 gallinas de doble propósito da huevos y pollo de campo para la casa.`),
    margen(h('p', {}, h('b', {}, 'Lote sin relevamiento. '), `El modelo supone ${pct(RO.aprovechable, 0)} aprovechable, ${fmt(RO.util_ha, 1)} ha. El relevamiento está programado para el primer semestre de 2027. La forma y la ubicación del lote no están dibujadas en el mapa.`)),
    RO.politica ? prosa(politicaRodeo(RO, t)) : null,
    serieTiempo({ titulo: `El rodeo crece con sus propias crías: de ${fmt(t[0].stock_inicial)} cabezas en 2027 a entre ${Math.floor(Math.min(...t.slice(15).map(r => r.stock_final)))} y ${Math.ceil(Math.max(...t.slice(15).map(r => r.stock_final)))}${anioEst ? ` desde ${anioEst}` : ''}`, bajada: 'Bovinos al cierre de cada año y vacas en producción, en cabezas. Promedios del modelo: pueden tener decimales.',
      series: [{ nombre: 'Bovinos al cierre del año', etiqueta: 'bovinos', corto: 'bovinos', valores: t.map(r => r.stock_final), color: COLP.C, ancho: 3 }, { nombre: 'Vacas', etiqueta: 'vacas', corto: 'vacas', valores: t.map(r => r.vacas), color: T.tinta, ancho: 2, guion: true }],
      fmtV: v => fmt(v, 1) + ' cabezas', fmtEje: v => fmt(v), ymin: 0, regimen: true, decision: false, fuente: 'Fuente: modelo del proyecto, estrategia C, caso central.' }),
    columnas({ titulo: desde > 0 ? `Desde ${t[desde].anio} el rodeo da cerca de la mitad de la carne vacuna de la casa` : 'Carne vacuna propia frente a lo que consume la casa',
      bajada: 'Carne vacuna aprovechable del rodeo para la casa (columnas) y consumo de la casa (línea), en kilos por año. Lo que falta se compra.',
      series: [{ nombre: 'Carne propia para la casa', valores: RO.carne_kg, color: COLP.C }], lineas: [{ nombre: 'Consumo de la casa', valores: RO.demanda_kg, color: T.tinta }],
      fmtV: v => fmt(v) + ' kg', regimen: true, fuente: 'Fuente: modelo del proyecto, estrategia C, caso central.', alto: w => w < 560 ? 260 : 300 }),
    tabla([{ t: 'Año', n: 1 }, { t: 'Bovinos al cierre', n: 1 }, { t: 'Vacas', n: 1 }, { t: 'Carne vacuna propia (kg)', n: 1 }, { t: 'Consumo de la casa (kg)', n: 1 }, { t: 'Parte propia', n: 1 }, { t: 'Madres porcinas', n: 1 }, { t: 'Cerdos terminados', n: 1 }, { t: 'Cerdo vendido en pie (kg)', n: 1 }, { t: 'Gallinas', n: 1 }],
      AN.map(a => [String(a), fmt(t[k(a)].stock_final, 1), fmt(t[k(a)].vacas, 1), fmt(RO.carne_kg[k(a)]), fmt(RO.demanda_kg[k(a)]), pct(RO.carne_kg[k(a)] / RO.demanda_kg[k(a)], 0), fmt(cer.madres[k(a)], 1), fmt(cer.faenados[k(a)]), fmt(cer.kg_pie[k(a)]), fmt(av.gallinas[k(a)])]),
      { caption: 'Existencias y producción animal de C, años seleccionados' }),
    h('p', { class: 'chico' }, `Entre 2037 y 2051 el rodeo da ${pct(RO.auto_37_51)} de la carne vacuna de la casa. Las cabezas son promedios del modelo y se cuentan al cierre de cada año. El rodeo pide unos ${fmt(RO.jornales[24])} jornales por año en régimen.`));
}

// ---------------- actividades y productos de las configuraciones elegidas
// promedio anual de 2042 a 2051; una celda con raya indica que la actividad no forma parte de esa configuración
const CAD_EXTRA = { MNS: 'granos', DES: 'granos', MZS: 'granos', CFT: 'cafe' };
function comparaProduccion(D) {
  const ADEF = cfgADEF(D), PDEF = D.productos_def;
  const cadDe = a => (CADENAS.find(c => c.acts.includes(a)) || CADENAS.find(c => c.id === CAD_EXTRA[a]) || {}).n || ADEF[a].grupo;
  const MET_A = [
    { k: 'sup', t: 'Superficie', n: 'hectáreas en régimen', v: x => sumaReg(x.superficie), f: v => `${fmt(v, 2)} ha` },
    { k: 'esc', t: 'Escala', n: 'escala en régimen, en la unidad de cada actividad', v: x => x.nivel_reg, f: (v, a) => escalaU(ADEF, a, v) },
    { k: 'ini', t: 'Inicio', n: 'año en que empieza', v: x => x.inicio, f: v => String(v) },
    { k: 'ing', t: 'Ingreso', n: 'ingreso por año en régimen', v: x => sumaReg(x.ingreso), f: v => usd(v) },
    { k: 'jor', t: 'Jornales', n: 'jornales por año en régimen', v: x => sumaReg(x.jornales), f: v => fmt(v) }];
  const MET_P = [
    { k: 'produccion', t: 'Producción', n: 'producción neta por año en régimen' }, { k: 'autoconsumo', t: 'Autoconsumo', n: 'consumo de la casa por año en régimen' },
    { k: 'venta', t: 'Venta', n: 'venta por año en régimen' }, { k: 'ingreso', t: 'Ingreso', n: 'ingreso por venta por año en régimen', usd: true }];
  let ma = 'sup', mp = 'produccion', solo = true;
  const difiere = vals => { const n = vals.filter(v => v !== null); if (n.length !== vals.length) return true; const lo = Math.min(...n), hi = Math.max(...n); return hi - lo > 1e-6 * Math.max(1, Math.abs(hi)); };
  const tActs = h('div'), tProds = h('div');
  const pintarA = () => tActs.replaceChildren(siguiendo(sel => { const M = MET_A.find(x => x.k === ma);
    const acts = [...new Set(sel.flatMap(k => Object.entries(cfgP(D, k).actividades).filter(([, x]) => x.nivel_reg > 1e-6).map(([a]) => a)))].filter(a => ADEF[a]);
    const val = (a, k) => { const x = cfgP(D, k).actividades[a]; return x && x.nivel_reg > 1e-6 ? M.v(x) : null; };
    const vis = acts.filter(a => !solo || difiere(sel.map(k => val(a, k))));
    const grupos = [...new Set(vis.map(cadDe))];
    const filas = grupos.flatMap(g => [{ g }, ...vis.filter(a => cadDe(a) === g).map(a => ({ n: h('a', { href: ruta('actividad/' + a) }, ADEF[a].n), t: 'num', v: (D, k) => val(a, k), fmt: v => M.f(v, a) }))]);
    return [tablaCmp(D, sel, filas, { caption: `Actividades: ${M.n}${solo ? ', solo las que cambian entre las configuraciones elegidas' : ''}`, primera: 'Actividad' }),
      h('p', { class: 'chico' }, `${vis.length} de ${acts.length} actividades. Una raya indica que la actividad no forma parte de esa configuración.`)]; }));
  const pintarP = () => tProds.replaceChildren(siguiendo(sel => { const M = MET_P.find(x => x.k === mp);
    const qs = [...new Set(sel.flatMap(k => Object.entries(cfgP(D, k).productos).filter(([, v]) => sumaReg(v.produccion) > .5).map(([q]) => q)))];
    const val = (q, k) => { const v = cfgP(D, k).productos[q]; return v && sumaReg(v.produccion) > .5 ? sumaReg(v[M.k]) : null; };
    const vis = qs.filter(q => !solo || difiere(sel.map(k => val(q, k))));
    const nom = q => { const d = PDEF[q] || { n: q }; const u = M.usd ? '' : d.u_txt || d.u || ''; return `${d.n}${u ? ` (${u})` : ''}`; };
    const filas = vis.map(q => ({ n: nom(q), t: 'num', v: (D, k) => val(q, k), fmt: v => M.usd ? usd(v) : fmt(v) }));
    return [tablaCmp(D, sel, filas, { caption: `Productos: ${M.n}${solo ? ', solo los que cambian' : ''}`, primera: 'Producto' }),
      h('p', { class: 'chico' }, `${vis.length} de ${qs.length} productos. La producción es neta: lo que pasa a chorizo, maní tostado y caña preservada se cuenta en esos productos.`)]; }));
  pintarA(); pintarP();
  return bloque('comparar-produccion', 'Las actividades y los productos en las configuraciones elegidas',
    prosa('Qué cambia entre configuraciones en superficie, escala, año de inicio, ingreso, producción, autoconsumo y venta. Los rendimientos por hectárea y por animal son parámetros del modelo y son los mismos en las seis: la producción cambia con la superficie, la escala y el año de inicio.'),
    selectorCmp({ pegado: true }),
    h('div', { class: 'controles' }, h('label', {}, 'Mostrar'), seg([{ k: 'cambia', t: 'Solo lo que cambia' }, { k: 'todo', t: 'Todas las filas' }], 'cambia', k => { solo = k === 'cambia'; pintarA(); pintarP(); }, 'Filas de las tablas')),
    h('div', { class: 'controles' }, h('label', {}, 'Actividades'), seg(MET_A.map(x => ({ k: x.k, t: x.t })), ma, k => { ma = k; pintarA(); }, 'Medida de la tabla de actividades')),
    tActs,
    h('div', { class: 'controles' }, h('label', {}, 'Productos'), seg(MET_P.map(x => ({ k: x.k, t: x.t })), mp, k => { mp = k; pintarP(); }, 'Medida de la tabla de productos')),
    tProds);
}
const escalaU = (ADEF, a, v) => { const u = ADEF[a].u || ''; return u.startsWith('ha') ? `${fmt(v, 2)} ${u}` : `${fmt(v, v < 10 ? 1 : 0)} × ${u}`; };
