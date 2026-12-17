// Enrutador, navegación, selector de estrategia, regla del horizonte y buscador.
import '@fontsource-variable/ibm-plex-sans/standard.css';
import '@fontsource-variable/source-serif-4/opsz.css';
import 'leaflet/dist/leaflet.css';
import './style.css';
import { dato, $, h, state, leerEstado, escribirURL, elegir, elegirVariante, alCambiar, limpiarCmp, cmpPorDefecto, PROPS, COLP, NOMBRE_CORTO, sinAcento, ruta } from './util.js';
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
let D = null, AM = null, limpieza = null, render = 0;
const VISTAS = {};
// La plataforma lee siempre la variante elegida a través de una vista: las originales salen de proyecto.json sin cambios,
// las ampliadas de ampliadas.json. Los datos que no dependen de la configuración se comparten.
function vista(v) {
  if (VISTAS[v]) return VISTAS[v];
  if (v !== 'a') return (VISTAS[v] = { ...D, variante: 'o', base: D, am: AM });
  const C0 = D.territorio.clases;
  return (VISTAS[v] = { ...D, variante: 'a', base: D, am: AM,
    props: AM.props, comparacion: AM.comparacion,
    escenarios: { ...D.escenarios, resultados: AM.escenarios.resultados, resumen: AM.escenarios.resumen },
    guadua: { ...D.guadua, grilla: AM.guadua_grilla, precios: { ...D.guadua.precios, filas: AM.guadua_precios } },
    actividades_def: { ...D.actividades_def, ...AM.actividades_def },
    validaciones: [...D.validaciones.filter(v => !v.solo_original), ...AM.validaciones],
    glosario: D.glosario.map(g => g.valores && AM.glosario_valores[g.k] ? { ...g, valores: AM.glosario_valores[g.k] } : g),
    territorio: { ...D.territorio, clases: Object.fromEntries(Object.entries(C0).map(([k, c]) => [k, { ...c, usada: AM.territorio.usada[k] || c.usada }])) },
    regla: { ...D.regla, C: { ...D.regla.C, resultado: AM.regla_C } } });
}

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
  const v = $('#selvar'); v.innerHTML = '';
  [['o', 'Original', 'La configuración aprobada'], ['a', 'Ampliada', 'La misma estrategia con más tierra en uso']].forEach(([k, t, d], i, arr) => v.append(h('button', { role: 'radio', 'aria-checked': String(state.v === k), 'data-v': k, title: d, onclick: () => elegirVariante(k),
    onkeydown: e => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); const q = arr[(i + 1) % 2][0]; elegirVariante(q); $(`#selvar [data-v="${q}"]`).focus(); } } }, t)));
}
function regla() { const c = $('#ctx-hor'); c.innerHTML = ''; c.append(horizonte(vista(state.v), state.p, { ancho: 520, alto: 40 })); }
function marcar() {
  document.querySelectorAll('#selprop button').forEach(b => { b.setAttribute('aria-checked', String(b.dataset.p === state.p)); b.tabIndex = b.dataset.p === state.p ? 0 : -1; });
  document.querySelectorAll('#selvar button').forEach(b => { b.setAttribute('aria-checked', String(b.dataset.v === state.v)); b.tabIndex = b.dataset.v === state.v ? 0 : -1; });
  document.body.dataset.variante = state.v;
  if (D) regla();
}
// rutas de la publicación anterior, para que los enlaces compartidos sigan funcionando
const ALIAS = { mapa: 'predio', territorio: 'predio', comparar: 'comparador', propuestas: 'estrategias', definitivo: 'estrategias', comercial: 'estrategias',
  actividades: 'produccion', sistema: 'produccion', avicola: 'produccion', huerta: 'produccion', agua: 'produccion?v=agua', destino: 'produccion?v=destino',
  transferencias: 'economia', inversiones: 'economia?v=capital', trabajo: 'economia?v=empleo', cronograma: 'implementacion?v=calendario', ejecucion: 'implementacion',
  infraestructura: 'implementacion?v=calendario', documentacion: 'verificar?v=descargas', seminario: 'proyecto', inicio: '' };
function actualRuta() {
  const r = location.hash.replace(/^#\/?/, '').split('?')[0], seg = r.split('/');
  if (seg[0] in ALIAS) { const [nr, nq] = ALIAS[seg[0]].split('?'); const qs = new URLSearchParams(location.hash.split('?')[1] || ''); if (nq) nq.split('&').forEach(x => { const [k, v] = x.split('='); qs.set(k, v); });
    history.replaceState(null, '', `#/${nr}${qs.toString() ? '?' + qs : ''}`); return [nr]; }
  return seg;
}
async function mostrar() {
  const yo = ++render; leerEstado(); if ((state.v === 'a' && !/[?&]var=/.test(location.hash)) || (!cmpPorDefecto() && !/[?&]cmp=/.test(location.hash))) escribirURL(); marcar();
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
  // la presentación ejecutiva es la aprobada: muestra siempre las originales
  const Dv = (pg && pg.r === 'presentacion') ? vista('o') : vista(state.v);
  limpieza = await m.render(cont, { D: Dv, args: resto, q: new URLSearchParams(location.hash.split('?')[1] || '') }) || null;
  const titulo = (pg && pg.r) ? pg.t : (r === 'actividad' ? 'Actividad' : r === 'guadua' ? 'Guadua' : '');
  document.title = (titulo ? titulo + ' | ' : '') + 'Plan Maestro Agroproductivo | Seminario de Pedro Pablo Gómez';
  const ancla = new URLSearchParams(location.hash.split('?')[1] || '').get('v');
  if (ancla && document.getElementById(ancla)) document.getElementById(ancla).scrollIntoView(); else window.scrollTo(0, 0);
  if (yo > 1) main.focus({ preventScroll: true });
}
// ---------------- buscador
let INDICE = [];
function indice() {
  const I = [];
  const add = (t, d, r, kw = '') => I.push({ t, d, r, k: sinAcento(t + ' ' + d + ' ' + kw) });
  [['Comparador de las seis configuraciones', 'Comparador', 'comparador', 'comparar seis originales ampliadas tabla matriz'], ['Respuestas rápidas', 'Comparador', 'comparador?v=respuestas', 'cual menos efectivo mas hectareas transferencia cobertura'],
   ['Tabla comparativa', 'Comparador', 'comparador?v=tabla', 'indicadores matriz original ampliada diferencias'], ['Qué gana y qué arriesga cada ampliada', 'Comparador', 'comparador?v=ampliadas', 'ganancias riesgos ampliada'],
   ['Las seis en el tiempo', 'Economía', 'economia?v=evolucion', 'flujo aportes transferencias cobertura facturacion excedente empleo'], ['Actividades y productos de las seis', 'Producción', 'produccion?v=comparar-produccion', 'superficie escala produccion autoconsumo venta'],
   ['Las seis frente a los escenarios', 'Riesgos', 'riesgos?v=matriz-seis', 'matriz escenarios adversos seis'], ['Cronogramas de las seis', 'Implementación', 'implementacion?v=cronogramas', 'hitos inversiones entrada en produccion capital'],
   ['Qué es el proyecto', 'Inicio', '', 'proposito seminario'], ['La comunidad y su gasto', 'El proyecto', 'proyecto?v=necesidad', 'gasto seminaristas'], ['Recursos con que cuenta', 'El proyecto', 'proyecto?v=recursos', 'agua bomba trabajadores'],
   ['Mapa del predio', 'El predio', 'predio', 'mapa capas bosque riberas'], ['Incompatibilidades territoriales', 'El predio', 'predio?v=pendientes', 'bosque camino reservorio albarrada'],
   ['Fotografías de las recorridas', 'El predio', 'predio?v=fotos', 'fotos'], ['Relieve en 3D', 'El predio', 'predio?v=relieve', 'tridimensional'],
   ['Cómo se relacionan las actividades', 'Producción', 'produccion', 'sistema diagrama insumos'], ['Destino de la producción', 'Producción', 'produccion?v=destino', 'balance autoconsumo venta'],
   ['Guadua y crecimiento condicionado', 'Producción', 'guadua', 'culmos piezas caña regla'], ['Las tres estrategias', 'Estrategias', 'estrategias', 'A B C comparacion'],
   ['Qué obtiene la Orden con más capital', 'Estrategias', 'estrategias?v=comparar', 'rentabilidad incremental'], ['Alternativas complementarias', 'Estrategias', 'estrategias?v=alternativas', 'piloto presupuesto rodeo pasturas'],
   ['Lote anexado de 11 ha', 'El predio', 'predio?v=superficies', 'cria bovina vacas rodeo pasto'],
   ['De la facturación a la transferencia', 'Economía', 'economia', 'cascada excedente'], ['Cuánto aporta la Orden y cuándo', 'Economía', 'economia?v=capital', 'efectivo externo aporte'],
   ['Cobertura a lo largo del tiempo', 'Economía', 'economia?v=cobertura', 'cobertura acumulada'], ['Empleo', 'Economía', 'economia?v=empleo', 'puestos trabajo'],
   ['Escenarios adversos', 'Riesgos', 'riesgos', '23 escenarios robustez'], ['Originales y ampliadas', 'Estrategias', 'estrategias?v=originales-ampliadas', 'variante ampliada criterio tierra'],
   ['Uso del territorio en las seis configuraciones', 'El predio', 'predio?v=uso-territorio', 'hectareas uso ampliada bloque norte'], ['Qué cambia en la ampliada', 'Producción', 'produccion?v=cambios-ampliada', 'mani cafe tecnico rotacion'],
   ['Trabajo con definiciones homogéneas', 'Economía', 'economia?v=trabajo', 'jornales puestos pico contratos'], ['Sensibilidades de las ampliadas', 'Riesgos', 'riesgos?v=sensibilidades', 'mani cafe precio rendimiento'], ['Validaciones antes de invertir', 'Implementación', 'implementacion', 'permisos condiciones'],
   ['Calendario de obras e inversiones', 'Implementación', 'implementacion?v=calendario', 'cronograma gantt'], ['Diccionario de indicadores', 'Verificar', 'verificar', 'definiciones formulas'],
   ['Parámetros y certidumbre', 'Verificar', 'verificar?v=parametros', 'supuestos fuentes'], ['Datos anuales completos', 'Verificar', 'verificar?v=datos', 'series tablas'],
   ['Descargas', 'Verificar', 'verificar?v=descargas', 'excel documento presentacion'], ['Pruebas del modelo', 'Verificar', 'verificar?v=pruebas', 'regresion'], ['Presentación ejecutiva', 'Presentación', 'presentacion', 'diapositivas']]
    .forEach(([t, d, r, kw]) => add(t, d, r, kw));
  Object.values({ ...D.actividades_def, ...AM.actividades_def }).forEach(a => add(a.n, 'Actividad · ' + a.grupo, 'actividad/' + a.a, a.a));
  D.glosario.forEach(g => add(g.n, 'Indicador', 'verificar?v=g-' + g.k, g.d));
  D.validaciones.forEach(v => add(v.tema, 'Validación · ' + v.etapa, 'implementacion?v=val-' + v.n, v.que));
  AM.validaciones.forEach(v => add(v.tema, 'Validación de las ampliadas · ' + v.etapa, 'implementacion?var=ampliada&v=val-' + v.n, v.que));
  D.escenarios.lista.forEach(e => add(e.nombre, 'Escenario adverso', 'riesgos?v=esc-' + e.k, e.grupo_n));
  D.alternativas.forEach(a => add(a.nombre, 'Alternativa', 'estrategias?v=alt-' + a.id, a.que));
  return I;
}
function buscador() {
  const inp = $('#buscar'), res = $('#buscar-res'); let sel = -1, items = [];
  const cerrar = () => { res.hidden = true; inp.setAttribute('aria-expanded', 'false'); sel = -1; };
  const ir = it => { cerrar(); inp.value = ''; const [r, q] = it.r.split('?'); const qs = new URLSearchParams(q || ''); qs.set('p', state.p); if (state.v === 'a' && !qs.has('var')) qs.set('var', 'ampliada'); if (!cmpPorDefecto()) qs.set('cmp', state.cmp.join('-')); location.hash = `#/${r}?${qs}`; };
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
  document.querySelectorAll('.cmp-env').forEach(env => { const t = env.querySelector('table'); env.classList.toggle('cabe', !!t && t.scrollWidth <= env.clientWidth + 1 && window.innerWidth > 1100); });
}
new MutationObserver(() => requestAnimationFrame(medirFijos)).observe(document.getElementById('main'), { childList: true, subtree: true });
window.addEventListener('resize', () => requestAnimationFrame(medirFijos));
async function iniciar() {
  [D, AM] = await Promise.all([fetch(dato('./data/proyecto.json')).then(r => r.json()), fetch(dato('./data/ampliadas.json')).then(r => r.json())]);
  leerEstado(); nav(); selector(); marcar(); INDICE = indice(); buscador();
  window.addEventListener('hashchange', mostrar);
  alCambiar(() => mostrar());
  await mostrar();
}
iniciar().catch(e => { $('#main').innerHTML = '<div class="cargando">No se pudo cargar el plan. Recargá la página.</div>'; console.error(e); });
export { ruta };
