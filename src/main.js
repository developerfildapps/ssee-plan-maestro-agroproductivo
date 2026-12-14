import '@fontsource/public-sans/400.css';
import '@fontsource/public-sans/600.css';
import '@fontsource/public-sans/700.css';
import '@fontsource/eb-garamond/500.css';
import '@fontsource/eb-garamond/600.css';
import 'leaflet/dist/leaflet.css';
import './style.css';
import { $, $$, h, esc, state, setState, onState, leerURL, fijarRuta, escribirURL, sinAcento, enlace } from './util.js';
import { liberar } from './charts.js';

const NAV = [
  ['El proyecto', [['inicio', 'Resumen ejecutivo'], ['proposito', 'Por qué existe el proyecto']]],
  ['El establecimiento', [['territorio', 'Territorio y diagnóstico'], ['mapa', 'Mapa interactivo'], ['agua', 'Agua']]],
  ['La producción', [['actividades', 'Actividades productivas'], ['sistema', 'Cómo se integran las actividades'], ['huerta', 'Huerta y frutales'], ['avicola', 'Unidad avícola'], ['infraestructura', 'Infraestructura'], ['destino', 'Destino de la producción'], ['comercializacion', 'Comercialización']]],
  ['Las propuestas', [['definitivo', 'Tres propuestas según el presupuesto'], ['comparador', 'Qué cambia entre A, B y C'], ['propuestas', 'Plan de cada propuesta']]],
  ['Los números', [['inversiones', 'Inversión y financiación'], ['economia', 'Ingresos y rentabilidad'], ['transferencias', 'Aporte al seminario'], ['seminario', 'Gasto del seminario'], ['trabajo', 'Trabajo y empleo']]],
  ['La ejecución', [['cronograma', 'Cronograma'], ['ejecucion', 'Plan de 2027'], ['riesgos', 'Riesgos y validaciones']]],
  ['Consulta', [['presentacion', 'Presentación ejecutiva'], ['documentacion', 'Metodología, indicadores y fuentes'], ['suero', 'Anexo: suero de quesería']]]
];
// rutas de publicaciones anteriores: llevan a la sección vigente equivalente
const REDIR = { historial: 'definitivo', refinamiento: 'economia', comercial: 'comercializacion' };
const MODS = {
  inicio: () => import('./secciones/inicio.js'), proposito: () => import('./secciones/inicio.js'), comparador: () => import('./secciones/comparador.js'), propuestas: () => import('./secciones/propuestas.js'),
  definitivo: () => import('./secciones/definitivo.js'), transferencias: () => import('./secciones/transferencias.js'),
  territorio: () => import('./secciones/territorio.js'), mapa: () => import('./secciones/mapa.js'), sistema: () => import('./secciones/sistema.js'),
  destino: () => import('./secciones/destino.js'), huerta: () => import('./secciones/huerta.js'), suero: () => import('./secciones/suero.js'), actividades: () => import('./secciones/actividades.js'), avicola: () => import('./secciones/avicola.js'), infraestructura: () => import('./secciones/infraestructura.js'),
  agua: () => import('./secciones/agua.js'), comercializacion: () => import('./secciones/comercial.js'), trabajo: () => import('./secciones/trabajo.js'),
  seminario: () => import('./secciones/seminario.js'), economia: () => import('./secciones/economia.js'), inversiones: () => import('./secciones/inversiones.js'), cronograma: () => import('./secciones/cronograma.js'),
  riesgos: () => import('./secciones/riesgos.js'), ejecucion: () => import('./secciones/ejecucion.js'), presentacion: () => import('./secciones/presentacion.js'),
  documentacion: () => import('./secciones/documentacion.js')
};
const TITULOS = Object.fromEntries(NAV.flatMap(g => g[1]));
let D = null, limpiar = null, modActual = null, ctxActual = null;

async function iniciar() {
  D = await (await fetch('./data/proyecto.json', { cache: 'no-cache' })).json();   // revalida con el servidor: el código y los datos de una publicación llegan juntos
  window.__D = D;
  if (D.meta.recomendada && !/[?&]i=/.test(location.hash)) { state.impl = D.meta.recomendada; state.ref = D.meta.recomendada; }   // la propuesta recomendada abre por defecto
  $('#fecha').textContent = D.meta.fecha.split('-').reverse().join('/');
  // navegación lateral
  const side = $('#side');
  NAV.forEach(([g, items]) => side.append(h('div', { class: 'nav-g' }, h('div', { class: 'nav-gt' }, g), ...items.map(([id, t]) => h('a', { href: '#/' + id, 'data-id': id, class: 'nav-a' }, t)))));
  $$('.nav-a', side).forEach(a => a.addEventListener('click', e => { e.preventDefault(); ir(a.dataset.id); cerrarMenu(); }));
  $('#menu-btn').addEventListener('click', () => { const o = document.body.classList.toggle('menu-on'); $('#menu-btn').setAttribute('aria-expanded', o ? 'true' : 'false'); });
  // selectores globales
  const seg = $('#sel-impl');
  D.orden.forEach(i => seg.append(h('button', { role: 'radio', 'data-i': i, title: D.impl[i].nombre, 'aria-label': `${i}. ${D.impl[i].nombre}`, onclick: () => setState({ impl: i }) }, h('b', {}, i), h('span', {}, D.impl[i].corto))));
  const sa = $('#sel-anio'); D.meta.anios.forEach(y => sa.append(h('option', { value: y }, y)));
  sa.addEventListener('change', () => setState({ anio: +sa.value }));
  onState((st, p) => {
    pintarGlobal();
    if (!modActual) return;
    if (modActual.actualiza) { modActual.actualiza(st, p, ctxActual); escribirURL(); }
    else { const y = window.scrollY; render(true).then(() => window.scrollTo(0, y)); }
  });
  // buscador
  armarBuscador();
  window.addEventListener('hashchange', () => render());
  render();
}
function cerrarMenu() { document.body.classList.remove('menu-on'); $('#menu-btn').setAttribute('aria-expanded', 'false'); }
function pintarGlobal() {
  $$('#sel-impl button').forEach(b => { const on = b.dataset.i === state.impl; b.classList.toggle('on', on); b.setAttribute('aria-checked', on ? 'true' : 'false'); });
  $('#sel-anio').value = state.anio;
}
export function ir(seccion, sub = '', extra = {}) { location.hash = enlace(seccion, sub, extra).slice(1); }
window.__ir = ir;
async function render(mismo = false) {
  const { seccion, sub, q } = leerURL();
  const id = MODS[seccion] ? seccion : MODS[REDIR[seccion]] ? REDIR[seccion] : 'inicio';
  fijarRuta(id, sub, Object.fromEntries([...q.entries()].filter(([k]) => !'icyr'.includes(k) || k.length > 1)));
  pintarGlobal();
  $$('.nav-a').forEach(a => a.classList.toggle('on', a.dataset.id === id));
  if (limpiar) { try { limpiar(); } catch (e) { } limpiar = null; }
  liberar();
  const main = $('#main'); main.innerHTML = '';
  document.title = `${TITULOS[id] || 'Inicio'} · Plan Maestro Agroproductivo`;
  try {
    const m = await MODS[id]();
    ctxActual = { D, seccion: id, sub, q, ir, main }; modActual = null;
    const r = await m.render(main, ctxActual); modActual = m;
    if (typeof r === 'function') limpiar = r;
  } catch (e) {
    console.error(e); main.append(h('div', { class: 'error' }, 'No se pudo mostrar esta sección: ' + e.message));
  }
  escribirURL();
  if (!mismo) { window.scrollTo(0, 0); main.focus({ preventScroll: true }); }
}
// ---------------------------------------------------------------- buscador global
function armarBuscador() {
  const idx = [];
  NAV.forEach(([g, items]) => items.forEach(([id, t]) => idx.push({ t, d: 'Sección · ' + g, ir: () => ir(id) })));
  D.actividades.forEach(a => idx.push({ t: a.n, d: `Actividad · ${a.grupo}`, ir: () => ir('actividades', a.a) }));
  D.instalaciones.filter(x => x.usada).forEach(x => idx.push({ t: x.n, d: 'Instalación u obra', ir: () => ir('infraestructura', x.k) }));
  D.validaciones.forEach(v => idx.push({ t: v.n, d: 'Validación · ' + v.cuando, ir: () => ir('riesgos', '', { v: v.id }) }));
  D.fuentes.forEach(f => idx.push({ t: f.t, d: 'Fuente · ' + f.tipo, ir: () => ir('documentacion') }));
  Object.values(D.agro.especies).forEach(e => idx.push({ t: e.n, d: e.g === 'huerta' ? 'Especie de la huerta' : 'Especie frutal', ir: () => ir('huerta') }));
  [['Efectivo externo', 'definitivo'], ['Transferencias al seminario', 'transferencias'], ['Cobertura institucional', 'transferencias'], ['Autoconsumo', 'transferencias'], ['Alternativas fuera de la selección', 'comparador'], ['Oportunidades futuras', 'definitivo'], ['Limitaciones', 'definitivo'], ['Decisiones condicionadas', 'propuestas'], ['Etapas del plan', 'propuestas'], ['Escenarios adversos', 'riesgos'], ['Costo laboral formal', 'trabajo'], ['Densidad de pollos', 'avicola'], ['Agrocalidad', 'avicola'], ['Resolución 0286', 'avicola'], ['Resolución 0287', 'avicola'], ['Tilapia y estanques', 'agua'], ['Balance de agua', 'agua'],
   ['Red comercial', 'comercializacion'], ['Matriz de precios', 'comercializacion'], ['Locales propios', 'comercializacion'], ['Logística y flete contratado', 'comercializacion'], ['Consumo por persona y mercado potencial', 'comercializacion'], ['Gasto del seminario', 'seminario'], ['Destino de la producción', 'destino'], ['Mermas y subproductos', 'destino'], ['Ventas condicionadas', 'destino'], ['Seminaristas, ingresos y egresos', 'seminario'], ['Puestos de trabajo', 'trabajo'], ['Caja mensual', 'economia'], ['Gantt', 'cronograma'], ['Estrés de precios', 'riesgos'], ['Vista 3D del relieve', 'mapa'], ['Fotos de campo', 'territorio'], ['Guadua', 'avicola'], ['Diccionario de indicadores', 'documentacion'], ['Metodología del modelo', 'documentacion'], ['Calendario de siembra', 'huerta'], ['Mapa de sectores de la huerta', 'huerta'], ['Precios por especie', 'huerta'], ['Árboles frutales existentes', 'huerta'], ['Suero de quesería: oportunidad futura', 'suero']]
    .forEach(([t, s]) => idx.push({ t, d: 'Tema', ir: () => ir(s) }));
  const inp = $('#buscar'), res = $('#buscar-res'); let sel = -1, lista = [];
  const pintar = () => {
    const q = sinAcento(inp.value.trim()); if (q.length < 2) { res.hidden = true; return; }
    lista = idx.filter(x => sinAcento(x.t + ' ' + x.d).includes(q)).slice(0, 12); sel = -1;
    res.innerHTML = ''; res.hidden = lista.length === 0;
    lista.forEach((x, i) => res.append(h('div', { class: 'sr', role: 'option', 'data-i': i, onmousedown: e => { e.preventDefault(); x.ir(); inp.value = ''; res.hidden = true; } }, h('b', {}, x.t), h('span', {}, x.d))));
  };
  inp.addEventListener('input', pintar);
  inp.addEventListener('keydown', e => {
    if (res.hidden) return;
    if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, lista.length - 1); e.preventDefault(); }
    else if (e.key === 'ArrowUp') { sel = Math.max(sel - 1, 0); e.preventDefault(); }
    else if (e.key === 'Enter') { const x = lista[Math.max(sel, 0)]; if (x) { x.ir(); inp.value = ''; res.hidden = true; } }
    else if (e.key === 'Escape') { res.hidden = true; }
    $$('.sr', res).forEach((r, i) => r.classList.toggle('on', i === sel));
  });
  inp.addEventListener('blur', () => setTimeout(() => res.hidden = true, 150));
}
leerURL(); iniciar();
