import { h, fmt, usd, state, seccion, nota, tabla, descargarCSV, enlace } from '../util.js';
import { IMPLS } from './comun.js';

const CLAVE = 'ssee-avance-2027';
export function render(main, { D }) {
  const i = state.impl;
  main.append(h('div', { class: 'eyebrow' }, 'Plan de ejecución'), h('h1', {}, 'Qué hacer en 2027'));
  main.append(h('p', { class: 'lede' }, `Tareas por trimestre de la implementación ${i} · ${D.impl[i].nombre}, con responsable, estado y condición. Las siembras, las compras de animales y las obras salen del plan de 2027 del modelo. Ninguna tarea figura como realizada: no hay evidencia de avance todavía.`));
  let marcas = {}; try { marcas = JSON.parse(localStorage.getItem(CLAVE) || '{}'); } catch (e) { }
  main.append(nota('Las marcas de avance se guardan solo en este navegador y en este dispositivo. No se comparten con nadie ni reemplazan un registro de la Orden.', 'cond'));
  const des = D.desembolsos27[i];
  main.append(h('div', { class: 'kpis' }, ...[[usd(des.T1), 'Desembolso estimado del primer trimestre'], [usd(des.T2), 'Segundo trimestre'], [usd(des.S2), 'Segundo semestre'], [usd(des.T1 + des.T2 + des.S2), `Total de 2027, implementación ${i}`]]
    .map(([a, b]) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, a), h('div', { class: 'kpi-l' }, b)))));
  const T = { T1: 'Primer trimestre: enero a marzo', T2: 'Segundo trimestre: abril a junio', T3: 'Tercer trimestre: julio a septiembre', T4: 'Cuarto trimestre: octubre a diciembre' };
  Object.entries(T).forEach(([t, n]) => {
    const box = h('div', { class: 'card', style: 'margin-bottom:12px' }, h('h3', {}, n));
    D.ejecucion.map((e, k) => [e, k]).filter(([e]) => e.t === t && (!e.por_impl || e.por_impl[i])).forEach(([e0, k]) => {
      const e = e0.por_impl ? { ...e0, n: e0.por_impl[i] } : e0;
      const id = 'e' + k, cb = h('input', { type: 'checkbox', checked: marcas[id] ? true : null, 'aria-label': 'Marcar como hecha en este navegador: ' + e.n });
      cb.addEventListener('change', () => { marcas[id] = cb.checked; try { localStorage.setItem(CLAVE, JSON.stringify(marcas)); } catch (x) { } });
      const cond = e.estado.startsWith('condicion') || e.estado.startsWith('pendiente');
      box.append(h('div', { class: 'tarea' }, cb, h('div', {}, h('b', {}, e.n), h('div', { class: 'nota', style: 'margin:0' }, `${e.tipo} · ${e.resp}`, e.cond ? h('span', {}, ' · ', h('a', { href: enlace('riesgos', '', { v: e.cond }) }, 'validación ' + e.cond)) : null)),
        h('span', { class: 'est ' + (cond ? 'est-cond' : 'est-planificada') }, e.estado)));
    });
    main.append(box);
  });
  main.append(h('div', { class: 'fila no-print' }, h('button', { class: 'btn', onclick: () => window.print() }, 'Imprimir'),
    h('button', { class: 'btn sec', onclick: () => descargarCSV('plan-2027.csv', [['Trimestre', 'Tarea', 'Tipo', 'Responsable', 'Estado', 'Validación', 'Marcada en este navegador'], ...D.ejecucion.map((e, k) => [e, k]).filter(([e]) => !e.por_impl || e.por_impl[i]).map(([e, k]) => [e.t, e.por_impl ? e.por_impl[i] : e.n, e.tipo, e.resp, e.estado, e.cond || '', marcas['e' + k] ? 'sí' : 'no'])]) }, 'Exportar a CSV')));
  main.append(seccion('Inversión de 2027 por implementación', null, tabla(['Implementación', 'Primer trimestre', 'Segundo trimestre', 'Segundo semestre', 'Total'], IMPLS.map(x => { const d = D.desembolsos27[x]; return [`${x} · ${D.impl[x].corto}`, usd(d.T1), usd(d.T2), usd(d.S2), usd(d.T1 + d.T2 + d.S2)]; }), { num: [1, 2, 3, 4] }),
    nota('Clasificación de las partidas de 2027 por trimestre, la misma que usa la caja mensual del modelo: siembras, vientres, colmenas, gallinas, guadua y café al primero; camino, sitio, bodega, planta de alimento, faena, corral de traspatio y pruebas comerciales al segundo; el camión refrigerado en julio, un mes antes de la primera venta; la primera sección de galpón, mitad en el segundo trimestre y mitad en el tercero; el resto al segundo semestre. Incluye el capital de trabajo. La obra avícola espera la respuesta de Agrocalidad.')));
}
