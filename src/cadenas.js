// Modelo de las cadenas productivas, armado con los datos del plan.
// Cada relación sale de un campo publicado: salida y maíz de cada actividad, agua por unidad, balance de productos de 2051,
// maíz comprado, cañas usadas en obras propias y la lista de actividades que necesita cada obra según el motor de cálculo.
import { fmt, sum } from './util.js';

// actividades que dependen de la regla de crecimiento: en A y B la de 2036; en C la de fines de 2027
export const CONDICIONADAS = ['POC', 'CEC', 'CEK', 'CER', 'CHP', 'POL', 'CRP'];
export const reglaTxt = p => p === 'C' ? 'la regla de decisión de fines de 2027' : 'la regla de crecimiento de 2036';
export function estadoAct(D, a, p) {
  const x = D.props[p].actividades[a];
  if (!x || x.nivel_reg <= 1e-6) return { k: 'no', t: `No forma parte de la estrategia ${p}` };
  if (CONDICIONADAS.includes(a)) return { k: 'cond', t: `Condicionada a ${reglaTxt(p)}, desde ${x.inicio}` };
  return { k: 'si', t: `Incluida desde ${x.inicio}` };
}

// actividades que necesita cada obra, tal como las usa el motor de cálculo del modelo
export const REQUIERE = { BOD: ['ARR', 'CEC', 'POC', 'CEK', 'GAP'], MOL: ['POL', 'CER', 'GAP'], BEN: ['CAF', 'CFT'], EXT: ['MIE'], VIV: ['CAF', 'CFT', 'FRU', 'CAC'], RIE: ['HUE', 'CAC'],
  MOL2: ['CEC', 'POC', 'CEK', 'CRP'], SALA: ['CHP'], TOS: ['MAN'], PRES: ['PRE'], SIT: ['CEC', 'POC'], CAM: ['CEC', 'POC'], SALm: ['POC'], PIL: ['POC', 'CEC', 'CEK', 'CHP', 'CRP'], SIT2: ['CEK', 'CRP'],
  SITc1: ['CRP', 'POC'], SITc2: ['CRP', 'POC'], INCc: ['NDP'], BOVcer: ['BOV'], BOVagu: ['BOV'], BOVtra: ['BOV'], BOVcor: ['BOV'], BOVdiv: ['BOV'], BOVpas2032: ['BOV'], BOVpas2035: ['BOV'], BOVfrz: ['BOV'] };
export const OBRAS_AGUA = ['ALB', 'POZO2', 'POZO3', 'TEC', 'RES1', 'RES2'];
export const LOCALES = ['LOC_JIP', 'LOC_PAJ'];

export const CORTO = { GUR: 'Guadua en riberas', GUL: 'Guadua en laderas fuertes', GUB: 'Guadua en el bajo', PRE: 'Preservado y secado de caña', MZP: 'Maíz en plano', MZS: 'Maíz del bloque norte', MNS: 'Maní del bloque norte', DES: 'Descanso con abono verde', CFT: 'Café con manejo técnico',
  ARR: 'Arroz de invierno', MNI: 'Maní de invierno', LEG: 'Fréjol o maní intercalado', MAN: 'Procesado de maní', FRU: 'Frutales', HUE: 'Huerta con riego', PLA: 'Plátano y yuca',
  CAF: 'Café bajo sombra', CAC: 'Cacao con riego', MIE: 'Apicultura', TIL: 'Tilapia en estanques', GAP: 'Gallinas ponedoras', POC: 'Pollos parrilleros', POL: 'Pollos en el núcleo',
  CEC: 'Cerdos de ciclo completo', CEK: 'Cerdos en el segundo sitio', CER: 'Cerdos de engorde', CHP: 'Chorizo parrillero',
  CRP: 'Cerdos con reproducción propia', NDP: 'Aves de doble propósito', BOV: 'Cría bovina' };
export const OBRA_CORTA = { BOD: 'Bodega y silos', MOL: 'Molino y mezcladora', MOL2: 'Planta de balanceado', BEN: 'Despulpadora y secado', EXT: 'Extractor apícola', VIV: 'Vivero',
  RIE: 'Cabezal de riego', SALA: 'Sala de despiece', TOS: 'Tostadora', PRES: 'Planta de preservado', SIT: 'Sitio de granjas', CAM: 'Camino a las granjas', SALm: 'Faena avícola',
  PIL: 'Pruebas piloto', SIT2: 'Segundo sitio de granjas', LOC_JIP: 'Local en Jipijapa', LOC_PAJ: 'Local en Paján', ALB: 'Albarrada', POZO2: 'Pozo somero', POZO3: 'Segundo pozo somero',
  TEC: 'Cosecha de lluvia de techos', RES1: 'Reservorio de 6.000 m³', RES2: 'Segundo reservorio',
  SITc1: 'Sitio de granjas, primera etapa', SITc2: 'Sitio de granjas, segunda etapa', INCc: 'Incubadora', BOVcer: 'Alambrado del lote anexado', BOVagu: 'Bebedero del lote anexado',
  BOVtra: 'Tranqueras del lote anexado', BOVcor: 'Corral y manga', BOVdiv: 'Potreros del lote anexado', BOVpas2032: 'Pastura mejorada de 2032', BOVpas2035: 'Pastura mejorada de 2035', BOVfrz: 'Freezer de carne vacuna' };
// color de cada clase de tierra, el mismo del mapa del predio
export const CLASE_COLOR = { PL: '#E2CC85', LAD: '#B59A52', BAJ: '#86B6D1', BJD: '#86B6D1', RIP: '#5E9C96', REC: '#A7A99E', SEC: '#86A36F', GRJ: '#7A7F78', GR2: '#7A7F78', LAN: '#B9C49B' };
const DOM = { Guadua: 'vegetal', Cultivos: 'vegetal', 'Café y cacao': 'vegetal', Apicultura: 'animal', Acuicultura: 'agua', Avicultura: 'animal', Porcicultura: 'animal', 'Ganadería bovina': 'animal', Agroindustria: null };
export const DOM_COLOR = { vegetal: '#5E8A3C', animal: '#A0507E', agua: '#2A86B8' };
// destinos del balance físico
export const DESTINOS = [
  { k: 'comedor', n: 'Comedor del seminario', c: '#0B8DA0' }, { k: 'venta', n: 'Venta', c: '#1A1F24' }, { k: 'obras', n: 'Obras propias del seminario', c: '#C2872A' },
  { k: 'otro', n: 'Uso interno o sin destino', c: '#B8BEB6' }, { k: 'merma', n: 'Merma', c: '#E3E6E1', trama: true }];

const HUERTA = ['tomate', 'pimiento', 'pepino', 'cebolla', 'zapallo', 'camote', 'berenjena', 'acelga', 'lechuga', 'cilantro', 'aromaticas'];
const FRUTAS = ['naranja', 'mandarina', 'limon', 'aguacate', 'guanabana', 'papaya', 'maracuya'];
export const GRUPOS_PROD = { hortalizas: { n: 'Hortalizas', keys: HUERTA, u: 'kg' }, frutas: { n: 'Frutas', keys: FRUTAS, u: 'kg' } };

export const CADENAS = [
  { id: 'guadua', n: 'Guadua y construcción', acts: ['GUR', 'GUL', 'GUB', 'PRE'], barras: [{ t: 'Cañas', u: 'cañas', keys: ['cana_total'] }] },
  { id: 'granos', n: 'Granos y maní', acts: ['MZP', 'ARR', 'MNI', 'MNS', 'MZS', 'DES', 'LEG', 'MAN'], barras: [{ t: 'Arroz y legumbres', u: 'kg', keys: ['arroz', 'legum'] }, { t: 'Maní', u: 'lb', keys: ['mani', 'manic'] }, { t: 'Maíz propio', u: 'kg', keys: ['maiz'] }] },
  { id: 'huerta', n: 'Frutales, huerta y plátano', acts: ['FRU', 'HUE', 'PLA'], barras: [{ t: 'Frutas, hortalizas, plátano y yuca', u: 'kg', keys: [...FRUTAS, ...HUERTA, 'plat'] }] },
  { id: 'cafe', n: 'Café y cacao', acts: ['CAF', 'CFT', 'CAC'], barras: [{ t: 'Café oro', u: 'kg', keys: ['cafe'] }, { t: 'Cacao seco', u: 'quintales', keys: ['cacao'] }] },
  { id: 'miel', n: 'Apicultura', acts: ['MIE'], barras: [{ t: 'Miel', u: 'kg', keys: ['miel'] }] },
  { id: 'tilapia', n: 'Acuicultura', acts: ['TIL'], barras: [{ t: 'Tilapia', u: 'kg', keys: ['tilapia'] }] },
  { id: 'aves', n: 'Avícola', acts: ['GAP', 'NDP', 'POC', 'POL'], barras: [{ t: 'Pollo en canal', u: 'kg', keys: ['pollo'] }, { t: 'Huevos', u: 'cubetas', keys: ['huevo'] }] },
  { id: 'cerdos', n: 'Porcina', acts: ['CEC', 'CEK', 'CER', 'CRP', 'CHP'], barras: [{ t: 'Cerdo en canal', u: 'kg', keys: ['cerdo'] }, { t: 'Cerdo en pie', u: 'kg', keys: ['cerdo_pie'] }, { t: 'Chorizo parrillero', u: 'kg', keys: ['chp'] }] },
  { id: 'bovinos', n: 'Cría bovina', acts: ['BOV'], barras: [{ t: 'Carne vacuna para la casa', u: 'kg', keys: ['res'] }, { t: 'Animales vendidos', u: 'USD', keys: ['ganado'] }] }];
export const TRANSVERSALES = [
  { id: 'transformacion', n: 'Transformación', d: 'Lo que pasa por una planta del predio antes de salir: caña preservada, maní procesado, chorizo y balanceado.' },
  { id: 'venta', n: 'Comercialización', d: 'Todo lo que se vende y por qué locales sale.' },
  { id: 'comedor', n: 'Autoconsumo', d: 'Todo lo que va al comedor del seminario.' }];

const K = 24; // 2051, un año de régimen
const activa = (PR, a) => PR.actividades[a] && PR.actividades[a].nivel_reg > 1e-6;

// balance de 2051 de un producto o grupo de productos, con los destinos del balance
export function balance(D, p, key) {
  const PR = D.props[p], an = PR.anual, P = PR.productos;
  if (key === 'cana_total') {
    const c = P.cana || {}, pc = P.canap || {}, v = x => (x ? x[K] : 0);
    return { n: 'Caña guadua', u: 'cañas', prod: an.cana_cosecha[K], comedor: 0, venta: v(pc.venta), obras: an.cana_obra[K], otro: v(c.uso_interno) + v(c.sobrante) + v(c.venta) + v(c.autoconsumo), merma: v(c.residuo) + v(pc.residuo) };
  }
  if (key === 'maiz') return { n: 'Maíz propio', u: 'kg', prod: an.maiz_prod[K], comedor: 0, venta: 0, obras: 0, otro: an.maiz_prod[K], merma: 0, nota: 'Todo va al balanceado de aves y cerdos.' };
  const keys = GRUPOS_PROD[key] ? GRUPOS_PROD[key].keys : [key];
  const z = keys.filter(k => P[k]);
  const s = f => sum(z.map(k => f(P[k])));
  const def = D.productos_def[key] || {};
  return { n: GRUPOS_PROD[key] ? GRUPOS_PROD[key].n : def.n || key, u: GRUPOS_PROD[key] ? 'kg' : def.u_txt || def.u || '', prod: s(x => x.produccion[K]), comedor: s(x => x.autoconsumo[K]), venta: s(x => x.venta[K]), obras: 0,
    otro: s(x => x.uso_interno[K] + x.sobrante[K]), merma: s(x => x.residuo[K]), ingreso: s(x => x.ingreso[K]) };
}
export function balanceSuma(D, p, keys, t, u) {
  const bs = keys.map(k => balance(D, p, k));
  const r = { n: t, u, prod: 0, comedor: 0, venta: 0, obras: 0, otro: 0, merma: 0 };
  bs.forEach(b => ['prod', 'comedor', 'venta', 'obras', 'otro', 'merma'].forEach(f => (r[f] += b[f] || 0)));
  return r;
}

// grafo de una cadena para la estrategia p: nodos y relaciones tipadas
export function grafoCadena(D, p, cid) {
  const PR = D.props[p], AD = D.actividades_def, an = PR.anual;
  const N = new Map(), E = [];
  const nodo = (id, o) => { if (!N.has(id)) N.set(id, { id, ...o }); return N.get(id); };
  const rel = (de, a, tipo, o = {}) => { if (N.has(de) && N.has(a) && !E.some(e => e.de === de && e.a === a && e.tipo === tipo)) E.push({ id: `${de}>${a}:${tipo}`, de, a, tipo, ...o }); };
  const obra = k => PR.obras.find(o => o.k === k);
  const nivel = a => PR.actividades[a] ? PR.actividades[a].nivel[K] : 0;
  const ch = CADENAS.find(c => c.id === cid);
  const trans = cid === 'transformacion';
  let acts = ch ? ch.acts.filter(a => activa(PR, a)) : ['PRE', 'MAN', 'CHP'].filter(a => activa(PR, a));
  const usaBal = ch ? ['aves', 'cerdos'].includes(cid) : true;
  // actividades
  acts.forEach(a => { const d = AD[a], x = PR.actividades[a], esT = d.grupo === 'Agroindustria';
    nodo('A:' + a, { tipo: esT ? 'transf' : 'actividad', n: CORTO[a] || d.n, sub: `desde ${x.inicio}`, dom: DOM[d.grupo], cond: CONDICIONADAS.includes(a), act: a,
      det: `${d.n}. Desde ${x.inicio}.${CONDICIONADAS.includes(a) ? ` Condicionada a ${reglaTxt(p)}.` : ''}` }); });
  // tierra
  if (ch) acts.forEach(a => { const d = AD[a]; if (!d.clase) return; const x = PR.actividades[a], ha = x.superficie ? x.superficie[K] : 0;
    const t = nodo('T:' + d.clase, { tipo: 'recurso', n: d.clase_n, ha: 0, color: CLASE_COLOR[d.clase] || '#A7A99E' }); t.ha += ha; t.sub = `${fmt(t.ha, t.ha < 1 ? 2 : 1)} ha`; t.det = `${d.clase_n}: ${t.sub} ocupadas por la cadena en 2051.`;
    rel('T:' + d.clase, 'A:' + a, 'recurso'); });
  // agua
  const conAgua = acts.filter(a => AD[a].agua > 0);
  if (conAgua.length) { nodo('AGUA', { tipo: 'recurso', n: 'Agua del predio', sub: 'pozos y reservorios', color: '#2A86B8', det: 'Agua comprobada: bomba, tanques, pozos nuevos, reservorios y albarrada.' });
    conAgua.forEach(a => rel('AGUA', 'A:' + a, 'agua')); }
  // productos de cada actividad
  const prodNodo = key => { const b = balance(D, p, key); return nodo('P:' + key, { tipo: 'producto', n: b.n, sub: `${fmt(b.prod)} ${b.u}`, bal: b, det: `${b.n}: ${fmt(b.prod)} ${b.u} en 2051.` }); };
  acts.forEach(a => { const d = AD[a];
    Object.entries(d.salida || {}).forEach(([k, v]) => { if (v <= 0) return;
      let key = HUERTA.includes(k) ? 'hortalizas' : FRUTAS.includes(k) ? 'frutas' : k === 'cana' ? 'cana_total' : k;
      const b = balance(D, p, key); if (b.prod < .5 && !(key === 'cerdo' && activa(PR, 'CHP'))) return;
      prodNodo(key); rel('A:' + a, 'P:' + key, 'fisico'); });
    if (d.maiz < 0 && an.maiz_prod[K] > .5) { prodNodo('maiz'); rel('A:' + a, 'P:maiz', 'fisico'); } });
  // transformaciones dentro de la cadena
  const entra = (a, key, porUnidad) => { if (!N.has('A:' + a)) return; if (!N.has('P:' + key)) { if (trans) prodNodo(key); else return; }
    rel('P:' + key, 'A:' + a, 'fisico', { cant: nivel(a) * porUnidad, u: N.get('P:' + key).bal.u }); };
  if (trans) acts.forEach(a => Object.entries(AD[a].salida).forEach(([k, v]) => { if (v > 0) { prodNodo(k); rel('A:' + a, 'P:' + k, 'fisico'); } }));
  if (activa(PR, 'PRE')) { if (trans) prodNodo('cana_total'); entra('PRE', 'cana_total', 1000); }
  if (activa(PR, 'MAN')) entra('MAN', 'manic', 1538.4615384615383);
  if (activa(PR, 'CHP')) { if (trans) prodNodo('cerdo'); entra('CHP', 'cerdo', 1200); }
  // balanceado: maíz propio y comprado hacia aves y cerdos
  const comen = ['GAP', 'NDP', 'POC', 'POL', 'CEC', 'CEK', 'CER', 'CRP'].filter(a => activa(PR, a) && AD[a].maiz > 0);
  if (usaBal && comen.length && (cid !== 'granos')) {
    nodo('BAL', { tipo: 'transf', n: 'Balanceado', sub: 'molino del núcleo', det: 'Alimento balanceado elaborado con maíz propio y comprado en el molino y la planta de balanceado.' });
    if (an.maiz_prod[K] > .5) { prodNodo('maiz'); rel('P:maiz', 'BAL', 'insumo', { cant: an.maiz_prod[K], u: 'kg' }); }
    nodo('I:maiz', { tipo: 'insumo', n: 'Maíz comprado', sub: `${fmt(an.maiz_comp[K])} kg`, det: `Maíz comprado como insumo de las granjas: ${fmt(an.maiz_comp[K])} kg en 2051. No se revende.` });
    rel('I:maiz', 'BAL', 'insumo', { cant: an.maiz_comp[K], u: 'kg' });
    (ch ? comen.filter(a => ch.acts.includes(a)) : comen).forEach(a => { if (!N.has('A:' + a)) { const d = AD[a], x = PR.actividades[a];
      nodo('A:' + a, { tipo: 'actividad', n: CORTO[a], sub: `desde ${x.inicio}`, dom: DOM[d.grupo], cond: CONDICIONADAS.includes(a), act: a, det: `${d.n}. Desde ${x.inicio}.` }); }
      rel('BAL', 'A:' + a, 'insumo', { cant: nivel(a) * AD[a].maiz, u: 'kg' }); });
  }
  if (cid === 'granos' && N.has('P:maiz')) { nodo('D:bal', { tipo: 'destino', n: 'Balanceado de aves y cerdos', sub: 'cadenas avícola y porcina', color: '#B8BEB6', det: 'El maíz propio se usa en el balanceado de las granjas.' }); rel('P:maiz', 'D:bal', 'destino', { pct: 1 }); }
  // destinos
  [...N.values()].filter(n => n.tipo === 'producto' && n.id !== 'P:maiz').forEach(n => { const b = n.bal;
    // lo que entra a una transformación sale de su balance neto
    const aTrans = E.filter(e => e.de === n.id && e.tipo === 'fisico').reduce((s, e) => s + (e.cant || 0), 0);
    const base = n.id === 'P:cana_total' ? b.prod : b.prod + aTrans;
    if (n.id !== 'P:cana_total' && aTrans) { n.bruto = base; n.sub = `${fmt(base)} ${b.u}`; }
    DESTINOS.filter(d => d.k !== 'merma').forEach(d => { const v = b[d.k] || 0; if (v < .5) return;
      if (n.id === 'P:cana_total' && d.k === 'venta') return; // la caña que se vende sale preservada
      nodo('D:' + d.k, { tipo: 'destino', n: d.n, color: d.c, det: d.k === 'venta' ? 'Venta en locales propios, tiendas y mayoristas.' : d.n + '.' });
      rel(n.id, 'D:' + d.k, 'destino', { cant: v, u: b.u, pct: v / base }); });
    if (n.id === 'P:cana_total') E.filter(e => e.de === n.id && e.a === 'A:PRE').forEach(e => { e.pct = e.cant / base; }); });
  // obras que necesita cada actividad, y sus condiciones
  const obraNodo = (k, o) => nodo('O:' + k, { tipo: 'infra', n: OBRA_CORTA[k] || o.n, sub: String(o.anio), cond: !!o.condicion, obra: o, det: `${o.n}. Desde ${o.anio}.${o.condicion ? ' Condición: ' + o.condicion + '.' : ''}` });
  Object.entries(REQUIERE).forEach(([k, req]) => { const o = obra(k); if (!o) return;
    // el molino y la planta de balanceado se dibujan contra el balanceado, que es lo que elaboran
    if (N.has('BAL') && (k === 'MOL' || k === 'MOL2')) { obraNodo(k, o); rel('O:' + k, 'BAL', 'dependencia'); return; }
    const usa = req.filter(a => N.has('A:' + a) && (!trans || N.get('A:' + a).tipo === 'transf')); if (!usa.length) return;
    obraNodo(k, o); usa.forEach(a => rel('O:' + k, 'A:' + a, 'dependencia')); });
  return { nodos: [...N.values()], rels: E };
}

// lo que una cadena usa, produce, transforma y adónde va: para la vista general
export function resumenCadena(D, p, ch) {
  const PR = D.props[p], AD = D.actividades_def;
  const acts = ch.acts.filter(a => activa(PR, a));
  const clases = [...new Set(acts.map(a => AD[a].clase).filter(Boolean))].map(c => ({ c, n: AD[acts.find(a => AD[a].clase === c)].clase_n, color: CLASE_COLOR[c] }));
  const agua = acts.some(a => AD[a].agua > 0), compra = acts.some(a => AD[a].maiz > 0);
  const prim = acts.filter(a => AD[a].grupo !== 'Agroindustria'), tr = acts.filter(a => AD[a].grupo === 'Agroindustria');
  if (compra) tr.push('BAL');
  const barras = ch.barras.map(b => b.keys.length === 1 ? { ...balance(D, p, b.keys[0]), t: b.t } : { ...balanceSuma(D, p, b.keys, b.t, b.u), t: b.t }).filter(b => b.prod > .5);
  const cond = acts.length > 0 && acts.every(a => CONDICIONADAS.includes(a)), algunaCond = acts.some(a => CONDICIONADAS.includes(a));
  return { acts, prim, tr, clases, agua, compra, barras, cond, algunaCond, vacia: !acts.length };
}
