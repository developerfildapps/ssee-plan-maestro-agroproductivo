// Gráficos con ECharts (solo los módulos que se usan) y un tema propio del proyecto.
import * as echarts from 'echarts/core';
import { LineChart, BarChart, SankeyChart, GraphChart, ScatterChart, HeatmapChart } from 'echarts/charts';
import { GridComponent, TooltipComponent, LegendComponent, MarkLineComponent, MarkPointComponent, MarkAreaComponent, DataZoomComponent, TitleComponent, VisualMapComponent } from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import { fmt } from './util.js';
echarts.use([LineChart, BarChart, SankeyChart, GraphChart, ScatterChart, HeatmapChart, GridComponent, TooltipComponent, LegendComponent, MarkLineComponent, MarkPointComponent, MarkAreaComponent, DataZoomComponent, TitleComponent, VisualMapComponent, CanvasRenderer]);

export const COL = { bosque: '#1f3d2b', oliva: '#6b7a3a', tierra: '#8b5e3c', marfil: '#f6f1e7', carbon: '#2b2b2b', agua: '#2f6f9f', oro: '#b8913a', rojo: '#9b3b2f', gris: '#8a8a80', claro: '#d9d2c3' };
export const SERIE = ['#1f3d2b', '#b8913a', '#2f6f9f', '#8b5e3c', '#6b7a3a', '#9b3b2f', '#5c6f82', '#a7a08a', '#3f7a5a', '#c48a4a'];
export const IMPLCOL = { A: '#6b7a3a', B: '#8b5e3c', C: '#1f3d2b', D: '#b8913a' };
const registro = new Set();
const base = {
  color: SERIE, textStyle: { fontFamily: 'Public Sans, system-ui, sans-serif', color: '#2b2b2b' }, animationDuration: 400,
  grid: { left: 64, right: 20, top: 36, bottom: 40, containLabel: true },
  tooltip: { trigger: 'axis', backgroundColor: '#fbf8f2', borderColor: '#d9d2c3', textStyle: { color: '#2b2b2b' }, valueFormatter: v => typeof v === 'number' ? fmt(v) : v },
  legend: { top: 0, type: 'scroll', textStyle: { fontSize: 12 } }
};
function mezclar(a, b) {
  if (Array.isArray(b) || typeof b !== 'object' || b === null) return b;
  const o = { ...a }; for (const k in b) o[k] = (k in a && typeof a[k] === 'object' && !Array.isArray(a[k])) ? mezclar(a[k], b[k]) : b[k]; return o;
}
// ejes numéricos con punto de miles y coma decimal cuando la sección no fija otro formato
const numEje = v => fmt(v, Math.abs(v) < 10 && !Number.isInteger(v) ? 1 : 0);
function formatoEjes(ax, defTipo) {
  if (!ax) return;
  (Array.isArray(ax) ? ax : [ax]).forEach(a => { if ((a.type || defTipo) === 'value' && !(a.axisLabel && a.axisLabel.formatter)) a.axisLabel = { ...(a.axisLabel || {}), formatter: numEje }; });
}
export function grafico(el, opt) {
  formatoEjes(opt.yAxis, 'value'); formatoEjes(opt.xAxis, 'category');
  const c = echarts.init(el, null, { renderer: 'canvas' });
  c.setOption(mezclar(base, opt)); registro.add(c); el._chart = c;
  el.setAttribute('role', 'img'); if (opt.aria) el.setAttribute('aria-label', opt.aria);
  return c;
}
export function liberar() { registro.forEach(c => c.dispose()); registro.clear(); }
let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => registro.forEach(c => c.resize()), 120); });
export const ejeUSD = (nombre = 'USD') => ({ type: 'value', name: nombre, axisLabel: { formatter: v => Math.abs(v) >= 1e6 ? fmt(v / 1e6, 1) + ' M' : Math.abs(v) >= 1e3 ? fmt(v / 1e3) + ' mil' : fmt(v) }, splitLine: { lineStyle: { color: '#ece6da' } } });
export function cascada(el, pasos, titulo) {
  // pasos: [{n, v, tipo:'total'|'delta'}]
  let acc = 0; const base = [], pos = [], neg = [], cats = [];
  pasos.forEach(p => {
    cats.push(p.n);
    if (p.tipo === 'total') { base.push(0); pos.push(p.v >= 0 ? p.v : 0); neg.push(p.v < 0 ? -p.v : 0); acc = p.v; }
    else { const ini = acc, fin = acc + p.v; base.push(Math.min(ini, fin)); pos.push(p.v >= 0 ? p.v : 0); neg.push(p.v < 0 ? -p.v : 0); acc = fin; }
  });
  return grafico(el, {
    aria: titulo, legend: { show: false }, grid: { left: 70, bottom: 70 },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, formatter: ps => { const i = ps[0].dataIndex; return `${cats[i]}<br><b>${pasos[i].v < 0 ? '−' : ''}USD ${fmt(Math.abs(pasos[i].v))}</b>`; } },
    xAxis: { type: 'category', data: cats, axisLabel: { interval: 0, rotate: cats.length > 6 ? 30 : 0, fontSize: 11 } }, yAxis: ejeUSD(),
    series: [{ type: 'bar', stack: 's', itemStyle: { color: 'transparent' }, data: base, emphasis: { disabled: true } },
             { type: 'bar', stack: 's', data: pos.map((v, i) => ({ value: v, itemStyle: { color: pasos[i].tipo === 'total' ? '#1f3d2b' : '#6b7a3a' } })) },
             { type: 'bar', stack: 's', data: neg.map(v => ({ value: v, itemStyle: { color: '#9b3b2f' } })) }]
  });
}
export { echarts };
