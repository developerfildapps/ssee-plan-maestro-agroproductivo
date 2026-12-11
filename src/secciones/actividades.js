import { h, fmt, usd, pct, state, seccion, nota, tabla, enlace, sinAcento } from '../util.js';
import { grafico, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS } from './comun.js';

export function render(main, ctx) {
  const { D, sub } = ctx;
  if (sub) return ficha(main, D, sub);
  const i = state.impl, y = state.anio;
  main.append(h('div', { class: 'eyebrow' }, 'Explorador de actividades'), h('h1', {}, `${D.actividades.length} actividades del modelo`));
  main.append(h('p', { class: 'lede' }, `Cada actividad tiene su ficha con producción, economía, recursos e implementación. Valores de régimen de la implementación ${i} y escala en ${y}.`));
  const grupos = [...new Set(D.actividades.map(a => a.grupo))];
  const fg = h('select', { 'aria-label': 'Grupo' }, h('option', { value: '' }, 'Todos los grupos'), ...grupos.map(g => h('option', { value: g }, g)));
  const fe = h('select', { 'aria-label': 'Estado' }, h('option', { value: '' }, 'Todas'), h('option', { value: 'in' }, 'En la implementación elegida'), h('option', { value: 'out' }, 'Contempladas sin escala'));
  const fb = h('input', { type: 'search', placeholder: 'Filtrar por nombre', 'aria-label': 'Filtrar por nombre' });
  const w = h('div');
  const pinta = () => {
    const filas = D.actividades.filter(a => (!fg.value || a.grupo === fg.value) && (!fb.value || sinAcento(a.n).includes(sinAcento(fb.value))) &&
      (!fe.value || (fe.value === 'in' ? (a.por_impl[i] && a.por_impl[i].escala > 1e-6) : !(a.por_impl[i] && a.por_impl[i].escala > 1e-6))))
      .map(a => { const p = a.por_impl[i] || {}; const ly = (p.Ly || [])[y - 2027] || 0;
        return [`<a href="${enlace('actividades', a.a)}">${a.n}</a><br><small class="nota">${a.a} · ${a.grupo}</small>`, p.escala > 1e-6 ? `${fmt(p.escala, 2)}<br><small class="nota">${a.u}</small>` : '<span class="nota">sin escala</span>', fmt(ly, 2), fmt(p.superficie, 2), usd(p.facturacion), usd(p.ahorro), usd(p.ganancia), usd(p.inversion), fmt(p.jornales), p.inicio || '—', p.pleno || '—']; });
    w.innerHTML = ''; w.append(tabla(['Actividad', 'Escala en régimen', `Escala en ${y}`, 'ha', 'Facturación', 'Consumo propio', 'Ganancia', 'Inversión', 'Jornales', 'Inicio', 'Pleno'], filas, { num: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], ordenable: true }));
  };
  [fg, fe].forEach(x => x.addEventListener('change', pinta)); fb.addEventListener('input', pinta);
  main.append(h('div', { class: 'fila' }, fg, fe, fb), w); pinta();
  main.append(nota('La ganancia es facturación más consumo propio menos costos de la actividad. No descuenta estructura, coordinación ni reposiciones comunes. Las actividades sin escala siguen contempladas en el modelo: el optimizador no las eligió en esta implementación.'));
}

function ficha(main, D, id) {
  const a = D.actividades.find(x => x.a === id); if (!a) { main.append(h('p', {}, 'No existe esa actividad.')); return; }
  const i = state.impl, p = a.por_impl[i] || {}, u = a.unidad || {};
  main.append(h('p', {}, h('a', { href: enlace('actividades') }, '← Todas las actividades')));
  main.append(h('div', { class: 'eyebrow' }, a.grupo + ' · ' + a.a), h('h1', {}, a.n));
  main.append(h('p', { class: 'lede' }, a.estado === 'incluida en la recomendada' ? `Incluida en la implementación recomendada.` : `Estado: ${a.estado}.`));
  const inst = D.instalaciones.filter(x => x.req && x.req.includes(a.a));
  main.append(h('div', { class: 'ficha-sec' },
    bloque('Producción', [['Unidad del modelo', a.u], ['Ubicación', `${a.clase_n}${a.ubicacion ? '. ' + a.ubicacion : ''}`], ['Superficie', fmt(p.superficie, 2) + ' ha'], ['Escala en régimen', fmt(p.escala, 2)],
      ['Producción anual', Object.entries(p.productos || {}).map(([k, v]) => `${k}: ${fmt(v)}`).join('; ') || '—'], ['Vida útil de la instalación', u.vida ? u.vida + ' años' : '—']]),
    bloque('Economía (régimen)', [['Facturación', usd(p.facturacion)], ['Consumo propio valuado', usd(p.ahorro)], ['Costos', usd(p.costo)], ['Ganancia', usd(p.ganancia)], ['Inversión', usd(p.inversion)], ['Capital de trabajo', usd(p.capital_trabajo)],
      ['Inversión por unidad', usd(u.inv)], ['Costo por unidad y año', usd(u.cost)]]),
    bloque('Recursos', [['Jornales por año', fmt(p.jornales)], ['Jornales por unidad', fmt(u.jor, 1)], ['Maíz por año', fmt((p.maiz_kg || 0) / 1000, 1) + ' t'], ['Agua en mes seco', fmt(p.agua_mes_seco) + ' m³'],
      ['Instalaciones que usa', inst.map(x => x.n).join('; ') || 'ninguna fija']]),
    bloque('Implementación', [['Inicio', p.inicio], ['Plena escala', p.pleno], ...IMPLS.map(x => [`Implementación ${x}`, a.por_impl[x] && a.por_impl[x].escala > 1e-6 ? `${a.por_impl[x].inicio} a ${a.por_impl[x].pleno}, escala ${fmt(a.por_impl[x].escala, 2)}` : 'sin escala'])])));
  const el = h('div', { class: 'chart' });
  main.append(seccion('Evolución de la escala', `Nivel de la actividad por año en cada implementación, en ${a.u}.`, el));
  grafico(el, { aria: 'Escala por año', xAxis: { type: 'category', data: D.meta.anios }, yAxis: { type: 'value', name: a.u },
    series: IMPLS.map(x => ({ name: `${x} · ${D.impl[x].corto}`, type: 'line', step: 'end', symbol: 'none', color: IMPLCOL[x], lineStyle: { width: x === i ? 4 : 2 }, data: (a.por_impl[x] || {}).Ly || [] })) });
  const links = h('div', { class: 'fila' }, h('a', { class: 'btn sec', href: enlace('mapa') }, 'Ver en el mapa'), h('a', { class: 'btn sec', href: enlace('inversiones') }, 'Inversiones'), h('a', { class: 'btn sec', href: enlace('cronograma') }, 'Cronograma'),
    h('a', { class: 'btn sec', href: enlace('trabajo') }, 'Empleo'), h('a', { class: 'btn sec', href: enlace('riesgos') }, 'Riesgos'));
  main.append(links);
  const cond = { CEK: 'Condicionada a ubicar el segundo sitio y a la respuesta de Agrocalidad.', TIL: 'Condicionada a la prueba de infiltración del bajo.', POC: 'Condicionada a la consulta a Agrocalidad, al desmonte del sitio y a la verificación térmica.', CAC: 'Condicionada a la prueba de bombeo.', PRE: 'Depende de la caña de la plantación propia desde 2031.', GUL: 'Sin comprador de caña curada confirmado.' }[a.a];
  if (cond) main.append(nota(cond, 'cond'));
  main.append(nota('Fuente: corridas del modelo de la versión ' + D.meta.version + '. Las cifras son proyecciones.'));
}
const bloque = (t, kv) => h('div', { class: 'bloque-f' }, h('h3', {}, t), h('dl', { class: 'kv' }, ...kv.flatMap(([k, v]) => [h('dt', {}, k), h('dd', {}, v === undefined || v === null ? '—' : String(v))])));
