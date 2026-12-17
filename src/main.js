// Enrutador, navegación, selector de estrategia, regla del horizonte y buscador.
import '@fontsource-variable/ibm-plex-sans/standard.css';
import '@fontsource-variable/source-serif-4/opsz.css';
import 'leaflet/dist/leaflet.css';
import './style.css';
import { dato, $, h, state, leerEstado, escribirURL, elegir, alCambiar, limpiarCmp, cmpPorDefecto, PROPS, COLP, NOMBRE_CORTO, sinAcento, ruta, fijarP, aplicaVal, pVal } from './util.js';
import { liberar } from './graf.js';
import { horizonte } from './paginas/comun.js';

export const PAGINAS = [
  { r: '', t: 'Inicio', m: () => import('./paginas/inicio.js') },
  { r: 'comparador', t: 'Comparador', m: () => import('./paginas/comparador.js') },
  { r: 'proyecto', t: 'El proyecto', m: () => import('./paginas/proyecto.js') },
  { r: 'predio', t: 'El predio', m: () => import('./paginas/predio.js') },
  { r: 'produccion', t: 'Producción', m: () => import('./paginas/produccion.js') },
  { r: 'estrategias', t: 'Estrategias', m: () => import('./paginas/estrategias.js') },
  { r: 'economia', t: 'Economía', m: () => import('./paginas/economia.js') },
  { r: 'riesgos', t: 'Riesgos', m: () => import('./paginas/riesgos.js') },
  { r: 'implementacion', t: 'Implementación', m: () => import('./paginas/implementacion.js') },
  { r: 'verificar', t: 'Verificar', m: () => import('./paginas/verificar.js') },
  { r: 'presentacion', t: 'Presentación', m: () => import('./paginas/presentacion.js') },
];
const OCULTAS = { actividad: () => import('./paginas/actividad.js'), guadua: () => import('./paginas/guadua.js') };
let D = null, limpieza = null, render = 0;

function nav() {
  const n = $('#nav'); n.innerHTML = '';
  PAGINAS.forEach(pg => n.append(h('a', { href: `#/${pg.r}`, 'data-r': pg.r }, pg.t)));
  $('#btn-menu').onclick = () => { const ab = n.classList.toggle('abierto'); $('#btn-menu').setAttribute('aria-expanded', String(ab)); };
}
function selector() {
  const s = $('#selprop'); s.innerHTML = '';
  PROPS.forEach(p => s.append(h('button', { role: 'radio', 'aria-checked': String(state.p === p), 'data-p': p, title: `Ver la estrategia ${p}: ${D.props[p].nombre.toLowerCase()}`, onclick: () => elegir(p),
    onkeydown: e => { const k = PROPS.indexOf(p); if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); const q = PROPS[(k + (e.key === 'ArrowRight' ? 1 : 2)) % 3]; elegir(q); $(`#selprop [data-p="${q}"]`).focus(); } } },
  h('span', { class: 'l', style: `background:${COLP[p]}` }, p), h('span', { class: 'n' }, NOMBRE_CORTO[p]))));
}
function regla() { const c = $('#ctx-hor'); c.innerHTML = ''; c.append(horizonte(D, state.p, { ancho: 520, alto: 40 })); }
function marcar() {
  document.querySelectorAll('#selprop button').forEach(b => { b.setAttribute('aria-checked', String(b.dataset.p === state.p)); b.tabIndex = b.dataset.p === state.p ? 0 : -1; });
  if (D) regla();
}
// rutas de la publicación anterior, para que los enlaces compartidos sigan funcionando
const ALIAS = { mapa: 'predio', territorio: 'predio', comparar: 'comparador', propuestas: 'estrategias', definitivo: 'estrategias', comercial: 'estrategias',
  actividades: 'produccion', sistema: 'produccion', avicola: 'produccion', huerta: 'produccion', agua: 'produccion?v=agua', destino: 'produccion?v=destino',
  transferencias: 'economia', inversiones: 'economia?v=capital', trabajo: 'economia?v=empleo', cronograma: 'implementacion?v=calendario', ejecucion: 'implementacion',
  infraestructura: 'implementacion?v=calendario', documentacion: 'verificar?v=descargas', seminario: 'proyecto', inicio: '' };
// enlaces de la publicación con seis configuraciones, la original y la ampliada de cada estrategia. La ampliada es hoy la estrategia definitiva.
// Bloques y actividades que ya no existen llevan al equivalente; si no hay equivalente, al comienzo de la misma página.
const ANCLA_VIEJA = { comparador: { ampliadas: 'caracteristicas' }, economia: { 'caja-ampliada': 'capital' }, produccion: { 'cambios-ampliada': 'comparar-produccion' },
  riesgos: { 'matriz-seis': 'matriz' }, estrategias: { 'originales-ampliadas': '', alternativas: '' } };
const ACT_VIEJA = { MZB: 'MZS', RMZ: 'MZS', RCO: 'DES' };
function limpiarEnlaceViejo() {
  const [r0, q0] = location.hash.replace(/^#\/?/, '').split('?'); const seg = r0.split('/'), qs = new URLSearchParams(q0 || ''); let cambio = false;
  // la variante se borra; en la vista ampliada las validaciones 18 a 21 eran las que hoy llevan los números 17 a 20
  if (qs.has('var')) {
    const m = /^val-(\d+)$/.exec(qs.get('v') || '');
    if (qs.get('var') === 'ampliada' && seg[0] === 'implementacion' && m && +m[1] >= 18 && +m[1] <= 21) qs.set('v', 'val-' + (+m[1] - 1));
    qs.delete('var'); cambio = true;
  }
  // selección del comparador con códigos que no son A, B ni C: Aa, Ba y Ca pasan a A, B y C; si no quedan dos estrategias distintas, se comparan las tres
  if (qs.has('cmp')) {
    const t = qs.get('cmp').split('-');
    if (t.some(k => !PROPS.includes(k))) { const sel = PROPS.filter(k => t.includes(k) || t.includes(k + 'a')); qs.set('cmp', (sel.length >= 2 ? sel : PROPS).join('-')); cambio = true; }
  }
  const v = qs.get('v'), mapa = ANCLA_VIEJA[seg[0]];
  if (v && mapa) {
    const base = v.replace(/-t$/, '');
    if (base in mapa || (seg[0] === 'estrategias' && /^alt-/.test(base))) { const nueva = mapa[base] || ''; if (nueva) qs.set('v', nueva + (v.endsWith('-t') ? '-t' : '')); else qs.delete('v'); cambio = true; }
  }
  if (seg[0] === 'actividad' && ACT_VIEJA[seg[1]]) { seg[1] = ACT_VIEJA[seg[1]]; cambio = true; }
  if (cambio) history.replaceState(null, '', `#/${seg.join('/')}${qs.toString() ? '?' + qs : ''}`);
  return cambio;
}
function actualRuta() {
  const r = location.hash.replace(/^#\/?/, '').split('?')[0], seg = r.split('/');
  if (seg[0] in ALIAS) { const [nr, nq] = ALIAS[seg[0]].split('?'); const qs = new URLSearchParams(location.hash.split('?')[1] || ''); if (nq) nq.split('&').forEach(x => { const [k, v] = x.split('='); qs.set(k, v); });
    history.replaceState(null, '', `#/${nr}${qs.toString() ? '?' + qs : ''}`); return [nr]; }
  return seg;
}
async function mostrar() {
  const yo = ++render; const viejo = limpiarEnlaceViejo(); leerEstado();
  // una validación que no corresponde a la estrategia elegida se abre en la estrategia que la tiene
  { const r0 = location.hash.replace(/^#\/?/, '').split('?')[0], m = /^val-(\d+)$/.exec(new URLSearchParams(location.hash.split('?')[1] || '').get('v') || ''), val = r0 === 'implementacion' && m && D.validaciones.find(x => x.n === +m[1]);
    if (val && !aplicaVal(val, state.p)) { fijarP(pVal(val)); escribirURL(); } }
  const conCmp = /[?&]cmp=/.test(location.hash);
  if (viejo || /[?&]var=/.test(location.hash) || (conCmp && cmpPorDefecto()) || (!cmpPorDefecto() && !conCmp)) escribirURL(); marcar();
  const [r, ...resto] = actualRuta();
  let pg = PAGINAS.find(x => x.r === r), mod;
  if (pg) mod = pg.m; else if (OCULTAS[r]) mod = OCULTAS[r]; else { pg = PAGINAS[0]; mod = pg.m; if (r) history.replaceState(null, '', '#/'); }
  const activa = pg ? pg.r : 'produccion';
  document.querySelectorAll('#nav a').forEach(a => { if (a.dataset.r === activa) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
  $('#nav').classList.remove('abierto'); $('#btn-menu').setAttribute('aria-expanded', 'false');
  const m = await mod(); if (yo !== render) return;
  if (limpieza) { try { limpieza(); } catch (e) { } limpieza = null; }
  liberar(); limpiarCmp();
  document.body.dataset.ruta = activa || 'inicio';
  const main = $('#main'); main.innerHTML = '';
  const cont = h('div', { class: 'pag' }); main.append(cont);
  limpieza = await m.render(cont, { D, args: resto, q: new URLSearchParams(location.hash.split('?')[1] || '') }) || null;
  const titulo = (pg && pg.r) ? pg.t : (r === 'actividad' ? 'Actividad' : r === 'guadua' ? 'Guadua' : '');
  document.title = (titulo ? titulo + ' | ' : '') + 'Plan Maestro Agroproductivo | Seminario de Pedro Pablo Gómez';
  const ancla = new URLSearchParams(location.hash.split('?')[1] || '').get('v');
  if (ancla && document.getElementById(ancla)) document.getElementById(ancla).scrollIntoView();
  else {
    window.scrollTo(0, 0);
    // un ancla que la página no tiene sale de la dirección: el enlace que queda lleva a lo que se ve
    if (ancla) { const [r1, q1] = location.hash.split('?'); const qs = new URLSearchParams(q1 || ''); qs.delete('v'); history.replaceState(null, '', `${r1}${qs.toString() ? '?' + qs : ''}`); }
  }
  if (yo > 1) main.focus({ preventScroll: true });
}
// ---------------- buscador
let INDICE = [];
function indice() {
  const I = [];
  const add = (t, d, r, kw = '') => I.push({ t, d, r, k: sinAcento(t + ' ' + d + ' ' + kw) });
  [['Comparador de las tres estrategias', 'Comparador', 'comparador', 'comparar A B C tabla matriz'], ['Respuestas rápidas', 'Comparador', 'comparador?v=respuestas', 'cual menos efectivo mas hectareas transferencia cobertura'],
   ['Tabla comparativa', 'Comparador', 'comparador?v=tabla', 'indicadores matriz'], ['Qué distingue a cada estrategia', 'Comparador', 'comparador?v=caracteristicas', 'ventajas diferencias cuando conviene'],
   ['Las tres en el tiempo', 'Economía', 'economia?v=evolucion', 'flujo aportes transferencias cobertura facturacion excedente empleo'], ['Actividades y productos de las tres', 'Producción', 'produccion?v=comparar-produccion', 'superficie escala produccion autoconsumo venta'],
   ['Las tres frente a los escenarios', 'Riesgos', 'riesgos?v=matriz', 'matriz escenarios adversos'], ['Cronogramas de las tres', 'Implementación', 'implementacion?v=cronogramas', 'hitos inversiones entrada en produccion capital'],
   ['Qué es el proyecto', 'Inicio', '', 'proposito seminario'], ['La comunidad y su gasto', 'El proyecto', 'proyecto?v=necesidad', 'gasto seminaristas'], ['Recursos con que cuenta', 'El proyecto', 'proyecto?v=recursos', 'agua bomba trabajadores'],
   ['Mapa del predio', 'El predio', 'predio', 'mapa capas bosque riberas'], ['Incompatibilidades territoriales', 'El predio', 'predio?v=pendientes', 'bosque camino reservorio albarrada'],
   ['Fotografías de las recorridas', 'El predio', 'predio?v=fotos', 'fotos'], ['Relieve en 3D', 'El predio', 'predio?v=relieve', 'tridimensional'],
   ['Cómo se relacionan las actividades', 'Producción', 'produccion', 'sistema diagrama insumos'], ['Destino de la producción', 'Producción', 'produccion?v=destino', 'balance autoconsumo venta'],
   ['Guadua y crecimiento condicionado', 'Producción', 'guadua', 'culmos piezas caña regla'], ['Las tres estrategias', 'Estrategias', 'estrategias', 'A B C comparacion'],
   ['Qué obtiene la Orden con más capital', 'Estrategias', 'estrategias?v=comparar', 'rentabilidad incremental'],
   ['Lote anexado de 11 ha', 'El predio', 'predio?v=superficies', 'cria bovina vacas rodeo pasto'],
   ['De la facturación a la transferencia', 'Economía', 'economia', 'cascada excedente'], ['Cuánto aporta la Orden y cuándo', 'Economía', 'economia?v=capital', 'efectivo externo aporte'],
   ['Cobertura a lo largo del tiempo', 'Economía', 'economia?v=cobertura', 'cobertura acumulada'], ['Empleo', 'Economía', 'economia?v=empleo', 'puestos trabajo'],
   ['Escenarios adversos', 'Riesgos', 'riesgos', '23 escenarios robustez'],
   ['Uso del territorio', 'El predio', 'predio?v=uso-territorio', 'hectareas uso bloque norte cafe arroz'],
   ['Trabajo con definiciones homogéneas', 'Economía', 'economia?v=trabajo', 'jornales puestos pico contratos'], ['Sensibilidades del maní, el café y el jornal', 'Riesgos', 'riesgos?v=sensibilidades', 'mani cafe cacao precio rendimiento'], ['Validaciones antes de invertir', 'Implementación', 'implementacion', 'permisos condiciones'],
   ['Calendario de obras e inversiones', 'Implementación', 'implementacion?v=calendario', 'cronograma gantt'], ['Diccionario de indicadores', 'Verificar', 'verificar', 'definiciones formulas'],
   ['Parámetros y certidumbre', 'Verificar', 'verificar?v=parametros', 'supuestos fuentes'], ['Datos anuales completos', 'Verificar', 'verificar?v=datos', 'series tablas'],
   ['Descargas', 'Verificar', 'verificar?v=descargas', 'excel documento presentacion'], ['Pruebas del modelo', 'Verificar', 'verificar?v=pruebas', 'regresion'], ['Presentación ejecutiva', 'Presentación', 'presentacion', 'diapositivas']]
    .forEach(([t, d, r, kw]) => add(t, d, r, kw));
  Object.values(D.actividades_def).forEach(a => add(a.n, 'Actividad · ' + a.grupo, 'actividad/' + a.a, a.a));
  D.glosario.forEach(g => add(g.n, 'Indicador', 'verificar?v=g-' + g.k, g.d));
  D.validaciones.forEach(v => { add(v.tema, 'Validación · ' + v.etapa, 'implementacion?v=val-' + v.n, v.que); I[I.length - 1].val = v; });
  D.escenarios.lista.forEach(e => add(e.nombre, 'Escenario adverso', 'riesgos?v=esc-' + e.k, e.grupo_n));
  return I;
}
function buscador() {
  const inp = $('#buscar'), res = $('#buscar-res'); let sel = -1, items = [];
  const cerrar = () => { res.hidden = true; inp.setAttribute('aria-expanded', 'false'); sel = -1; };
  const ir = it => { cerrar(); inp.value = ''; const [r, q] = it.r.split('?'); const qs = new URLSearchParams(q || ''); qs.set('p', it.val ? pVal(it.val) : state.p); if (!cmpPorDefecto()) qs.set('cmp', state.cmp.join('-')); location.hash = `#/${r}?${qs}`; };
  inp.addEventListener('input', () => {
    const q = sinAcento(inp.value.trim()); res.innerHTML = '';
    if (q.length < 2) return cerrar();
    const pal = q.split(/\s+/); items = INDICE.filter(x => pal.every(w => x.k.includes(w))).slice(0, 12);
    if (!items.length) res.append(h('div', { class: 'br' }, 'Sin resultados.'));
    items.forEach((it, k) => res.append(h('a', { class: 'br', role: 'option', id: 'br' + k, href: '#', onclick: e => { e.preventDefault(); ir(it); } }, it.t, h('span', {}, it.d))));
    res.hidden = false; inp.setAttribute('aria-expanded', 'true');
  });
  inp.addEventListener('keydown', e => {
    if (res.hidden) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(0, Math.min(items.length - 1, sel + (e.key === 'ArrowDown' ? 1 : -1))); res.querySelectorAll('.br').forEach((b, k) => b.classList.toggle('on', k === sel)); inp.setAttribute('aria-activedescendant', 'br' + sel); }
    if (e.key === 'Enter' && items[Math.max(0, sel)]) { e.preventDefault(); ir(items[Math.max(0, sel)]); }
    if (e.key === 'Escape') cerrar();
  });
  document.addEventListener('click', e => { if (!e.target.closest('.buscar')) cerrar(); });
}
// alturas de lo que queda fijo arriba: la barra del sitio y la barra del comparador; las tablas comparativas se fijan debajo
function medirFijos() {
  const top = $('.top'); if (top) document.documentElement.style.setProperty('--alto-top', top.offsetHeight + 'px');
  const cmp = document.querySelector('.cmp-sel.pegado'); document.documentElement.style.setProperty('--alto-cmp', (cmp ? cmp.offsetHeight : 0) + 'px');
  document.querySelectorAll('.cmp-env').forEach(env => { const t = env.querySelector('table'); env.classList.toggle('cabe', !!t && t.scrollWidth <= env.clientWidth + 1); });
}
new MutationObserver(() => requestAnimationFrame(medirFijos)).observe(document.getElementById('main'), { childList: true, subtree: true });
window.addEventListener('resize', () => requestAnimationFrame(medirFijos));
async function iniciar() {
  D = await fetch(dato('./data/proyecto.json')).then(r => r.json());
  leerEstado(); nav(); selector(); marcar(); INDICE = indice(); buscador();
  window.addEventListener('hashchange', mostrar);
  alCambiar(() => mostrar());
  await mostrar();
}
iniciar().catch(e => { $('#main').innerHTML = '<div class="cargando">No se pudo cargar el plan. Recargá la página.</div>'; console.error(e); });
export { ruta };
