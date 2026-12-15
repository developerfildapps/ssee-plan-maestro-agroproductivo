// Gráficos con ECharts. Cada gráfico se publica como figura con título, período, unidad, propuesta, fuente,
// una conclusión cuando ayuda y la tabla de datos accesible ("Ver los datos").
import * as echarts from 'echarts/core';
import { LineChart, BarChart, ScatterChart, HeatmapChart, CustomChart } from 'echarts/charts';
import { GridComponent, TooltipComponent, LegendComponent, MarkLineComponent, MarkAreaComponent, VisualMapComponent } from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import { fmt, h, miles } from './util.js';
echarts.use([LineChart, BarChart, ScatterChart, HeatmapChart, CustomChart, GridComponent, TooltipComponent, LegendComponent, MarkLineComponent, MarkAreaComponent, VisualMapComponent, CanvasRenderer]);

export const COL = { bosque: '#1f3d2b', oliva: '#5f6f2e', tierra: '#8b5e3c', oro: '#a87f2a', agua: '#2f6f9f', rojo: '#9b3b2f', gris: '#8a877c', claro: '#d9d2c3', marfil: '#f6f1e7' };
export const COLP = { A: '#5f6f2e', B: '#8b5e3c', C: '#1f3d2b' };
const vivos = new Set();
const base = () => ({
  textStyle: { fontFamily: 'Public Sans, system-ui, sans-serif', color: '#26261f', fontSize: 13 }, animationDuration: 350,
  grid: { left: 8, right: 18, top: 40, bottom: 8, containLabel: true },
  tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#d9d2c3', textStyle: { color: '#26261f', fontSize: 13 }, valueFormatter: v => typeof v === 'number' ? fmt(v) : v },
  legend: { top: 0, left: 0, type: 'scroll', itemGap: 16, textStyle: { fontSize: 13 } },
});
function mezcla(a, b) {
  if (Array.isArray(b) || typeof b !== 'object' || b === null) return b;
  const o = { ...a }; for (const k in b) o[k] = (k in a && a[k] && typeof a[k] === 'object' && !Array.isArray(a[k])) ? mezcla(a[k], b[k]) : b[k]; return o;
}
export const ejeUSD = (extra = {}) => ({ type: 'value', axisLabel: { formatter: v => miles(v) }, splitLine: { lineStyle: { color: '#ece6da' } }, ...extra });
export const ejePct = (extra = {}) => ({ type: 'value', axisLabel: { formatter: v => fmt(v * 100) + ' %' }, splitLine: { lineStyle: { color: '#ece6da' } }, ...extra });
export const ejeAnios = (anios, extra = {}) => ({ type: 'category', data: anios.map(String), axisLabel: { interval: 'auto' }, axisTick: { alignWithLabel: true }, ...extra });
export const bandaRegimen = (anios = null) => ({ silent: true, itemStyle: { color: 'rgba(168,127,42,.08)' }, label: { show: true, position: 'insideTop', color: '#6b4f12', fontSize: 12, formatter: 'Régimen 2042-2051' }, data: [[{ xAxis: '2042' }, { xAxis: '2051' }]] });

// op: { titulo, sub (período · unidad · propuesta), fuente, concl, alto, datos: {cols, filas} }
export function figura(op, opcion) {
  const g = h('div', { class: 'g', role: 'img', 'aria-label': `${op.titulo}. ${op.sub || ''}. ${op.alt || op.concl || ''}`, style: op.alto ? `height:${op.alto}px` : null });
  const tablaD = h('div', { hidden: true });
  const btn = op.datos ? h('button', { type: 'button', 'aria-expanded': 'false', onclick: () => {
    const ab = tablaD.hidden; tablaD.hidden = !ab; btn.setAttribute('aria-expanded', String(ab)); btn.textContent = ab ? 'Ocultar los datos' : 'Ver los datos';
    if (ab && !tablaD.firstChild) tablaD.append(tablaDatos(op.datos));
  } }, 'Ver los datos') : null;
  const fig = h('figure', { class: 'fig' }, h('figcaption', { class: 't' }, op.titulo), op.sub ? h('div', { class: 'st' }, op.sub) : null, g,
    op.concl ? h('p', { class: 'concl' }, op.concl) : null,
    h('div', { class: 'pie' }, h('span', {}, op.fuente || 'Fuente: modelo del proyecto.'), btn), tablaD);
  requestAnimationFrame(() => dibujar(g, opcion));
  return fig;
}
function tablaDatos({ cols, filas }) {
  return h('div', { class: 'tabla-env', tabindex: 0 }, h('table', { class: 'tabla' }, h('thead', {}, h('tr', {}, cols.map((c, k) => h('th', { class: k ? 'n' : null }, c)))),
    h('tbody', {}, filas.map(f => h('tr', {}, f.map((c, k) => h(k ? 'td' : 'th', { class: k ? 'n' : null }, typeof c === 'number' ? fmt(c, Math.abs(c) < 1 && c !== 0 ? 3 : 0) : c)))))));
}
export function dibujar(el, opcion) {
  if (!el.isConnected) return;
  const c = echarts.init(el, null, { renderer: 'canvas' }); c.setOption(mezcla(base(), opcion)); vivos.add(c);
  const ro = new ResizeObserver(() => c.resize()); ro.observe(el); c.__ro = ro; return c;
}
export function liberar() { vivos.forEach(c => { try { c.__ro && c.__ro.disconnect(); c.dispose(); } catch (e) { } }); vivos.clear(); }
export { echarts };
