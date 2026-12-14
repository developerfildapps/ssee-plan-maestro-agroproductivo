import { h, fmt, usd, state, setState, seccion, nota, tabla, MES3, enlace, mesTxt, sum } from '../util.js';
import { IMPLCOL } from '../charts.js';
import { IMPLS, selectorComparacion } from './comun.js';

const VISTAS = [['90', 'Primeros 90 días', 2027, 2027.25], ['180', 'Primeros 180 días', 2027, 2027.5], ['2027', 'Año 2027', 2027, 2028], ['3', 'Primeros tres años', 2027, 2030], ['5', 'Primeros cinco años', 2027, 2032], ['10', 'Primeros diez años', 2027, 2037], ['todo', 'Horizonte completo', 2027, 2047]];
const ORDEN = ['Plan 2027 por trimestre', 'Validaciones y permisos', 'Obras e instalaciones', 'Agua', 'Pollos', 'Cerdos', 'Agroindustria', 'Tilapia', 'Guadua', 'Cultivos', 'Comercialización', 'Hitos financieros'];
let vista = '5', escala = 'auto', modo = 'una', sel = null;

export function render(main, { D, q }) {
  main.append(h('div', { class: 'eyebrow' }, 'Cronograma'), h('h1', {}, 'Qué se hace y cuándo'));
  main.append(h('p', { class: 'lede' }, 'El Gantt sale de los planes del modelo: inicio y plena escala de cada actividad, año de cada obra, validaciones y hitos financieros. El modelo decide por año; 2027 tiene además el plan por trimestre. No se inventan fechas más precisas que las del plan.'));
  const ctl = h('div', { class: 'fila no-print' });
  const sv = h('select', { 'aria-label': 'Período' }, ...VISTAS.map(([id, t]) => h('option', { value: id, selected: id === vista ? true : null }, t)));
  const se = h('select', { 'aria-label': 'Escala' }, ...[['auto', 'Escala automática'], ['m', 'Mensual'], ['t', 'Trimestral'], ['a', 'Anual']].map(([id, t]) => h('option', { value: id, selected: id === escala ? true : null }, t)));
  const sm = h('select', { 'aria-label': 'Modo' }, h('option', { value: 'una', selected: modo === 'una' ? true : null }, 'Propuesta elegida'), h('option', { value: 'comp', selected: modo === 'comp' ? true : null }, 'Comparar propuestas'));
  ctl.append(sv, se, sm); main.append(ctl);
  const compSel = h('div'); main.append(compSel);
  const g = h('div', { class: 'gantt', role: 'grid', 'aria-label': 'Diagrama de Gantt' }), det = h('div', { class: 'g-det' });
  main.append(g, det);
  const pinta = () => {
    compSel.innerHTML = ''; if (modo === 'comp') compSel.append(selectorComparacion(D, p => { setState(p, true); pinta(); }));
    const [, , t0, t1] = VISTAS.find(v => v[0] === vista); const span = t1 - t0;
    const esc = escala !== 'auto' ? escala : span <= 1 ? 'm' : span <= 5 ? 't' : 'a';
    const impls = modo === 'comp' ? state.comp : [state.impl];
    const x = t => ((Math.max(t0, Math.min(t1, t)) - t0) / span * 100);
    // filas
    const filas = new Map();
    D.ejecucion.forEach((e, k) => { const q = +e.t.slice(1) - 1, q1 = e.hasta ? +e.hasta.slice(1) : q + 1; const por = Object.fromEntries(impls.filter(i => !e.por_impl || e.por_impl[i]).map(i => [i, { tipo: 'ejec', inicio: 2027 + q * .25, fin: 2027 + q1 * .25, e: e.por_impl ? { ...e, n: e.por_impl[i] } : e }]));
      if (Object.keys(por).length) filas.set('E' + k, { fila: 'Plan 2027 por trimestre', n: e.por_impl ? (e.por_impl[impls[0]] || e.n) : e.n, por }); });
    impls.forEach(i => D.gantt[i].forEach(t => { const k = t.id; if (!filas.has(k)) filas.set(k, { fila: t.fila, n: t.n, por: {} }); filas.get(k).por[i] = t; }));
    g.innerHTML = '';
    const head = h('div', { class: 'g-head' }, h('div', { class: 'g-lbl' }, 'Tarea'), h('div', { class: 'g-ticks' }));
    const ticks = head.lastChild;
    if (esc === 'a') for (let y = Math.ceil(t0); y < t1; y++) ticks.append(h('div', { class: 'g-tick', style: `left:${x(y)}%` }, String(y)));
    else if (esc === 't') for (let t = t0; t < t1 - 1e-9; t += .25) ticks.append(h('div', { class: 'g-tick', style: `left:${x(t)}%` }, `T${Math.round((t % 1) * 4) + 1} ${String(Math.floor(t)).slice(2)}`));
    else for (let t = t0; t < t1 - 1e-9; t += 1 / 12) ticks.append(h('div', { class: 'g-tick', style: `left:${x(t)}%` }, MES3[Math.round((t % 1) * 12) % 12]));
    g.append(head);
    ORDEN.forEach(fila => {
      const fs = [...filas.entries()].filter(([, f]) => f.fila === fila);
      if (!fs.length) return;
      g.append(h('div', { class: 'g-row grupo' }, h('div', { class: 'g-lbl' }, fila), h('div', { class: 'g-track' })));
      fs.forEach(([id, f]) => {
        const tr = h('div', { class: 'g-track', style: modo === 'comp' ? `height:${10 + 9 * impls.length}px` : '' });
        let visible = false;
        impls.forEach((i, k) => {
          const t = f.por[i]; if (!t) return;
          const top = modo === 'comp' ? 5 + k * 9 : null, hh = modo === 'comp' ? 7 : null, st = (a, b, extra = '') => `left:${x(a)}%;width:${Math.max(.6, x(b) - x(a))}%;background:${IMPLCOL[i]};${top !== null ? `top:${top}px;height:${hh}px;` : ''}${extra}`;
          let ini, fin;
          if (t.tipo === 'actividad') { ini = t.inicio_t ?? t.inicio; fin = t.pleno + 1; }
          else if (t.tipo === 'obra') { ini = t.inicio_t ?? t.inicio; fin = t.fin_t ?? t.inicio + 1; }
          else if (t.tipo === 'hito') { ini = t.mes ? 2027 + (t.mes - 1) / 12 : t.inicio; fin = ini; }
          else { ini = t.inicio; fin = t.fin; }
          if (fin < t0 || ini > t1) return; visible = true;
          const click = () => { sel = id; detalle(det, D, id, f, impls); };
          if (t.tipo === 'hito') tr.append(h('div', { class: 'g-bar hito', style: `left:calc(${x(ini)}% - 6px);background:${IMPLCOL[i]};${top !== null ? `top:${top}px;` : ''}`, title: `${f.n}: ${t.detalle}`, onclick: click, tabindex: 0 }));
          else if (t.tipo === 'actividad') { tr.append(h('div', { class: 'g-bar ramp', style: st(ini, fin), title: `${f.n}: inicio ${t.inicio}, plena escala ${t.pleno}`, onclick: click, tabindex: 0 })); if (fin < t1) tr.append(h('div', { class: 'g-bar plen', style: st(fin, t1), onclick: click })); }
          else tr.append(h('div', { class: 'g-bar ' + (t.tipo === 'validacion' ? 'val' : 'obra'), style: t.tipo === 'validacion' ? `left:${x(ini)}%;width:${Math.max(.6, x(fin) - x(ini))}%;${top !== null ? `top:${top}px;height:${hh}px;` : ''}` : st(ini, fin), title: f.n, onclick: click, tabindex: 0 }));
        });
        if (visible) g.append(h('div', { class: 'g-row' }, h('div', { class: 'g-lbl', title: f.n }, f.n), tr));
      });
    });
    if (sel && filas.get(sel)) detalle(det, D, sel, filas.get(sel), impls); else det.innerHTML = '';
  };
  sv.addEventListener('change', () => { vista = sv.value; pinta(); }); se.addEventListener('change', () => { escala = se.value; pinta(); }); sm.addEventListener('change', () => { modo = sm.value; pinta(); });
  pinta();
  main.append(nota('Barra llena: desde el inicio hasta la plena escala. Barra fina: actividad en régimen. Bloque: construcción y pago de la obra. En 2027 ocupa el trimestre del plan de ejecución; desde 2028 se ubica en los meses del calendario constructivo, en general la estación seca anterior al año en que la obra entra en servicio, igual que en la caja mensual. Las reposiciones se pagan de julio a octubre de su año. Rombo: hito financiero. Rayado: validación o permiso. En el modo comparar, cada propuesta tiene su color.'));
}
export function actualiza(st, p, ctx) { ctx.main.innerHTML = ''; render(ctx.main, ctx); }

function detalle(el, D, id, f, impls) {
  el.innerHTML = '';
  const filas = impls.map(i => {
    const t = f.por[i]; if (!t) return [i, 'no está en esta propuesta', '', '', '', '', ''];
    if (t.tipo === 'ejec') return [i, `T${Math.round((t.inicio % 1) * 4) + 1} de 2027`, `${Math.round((t.fin - t.inicio) * 12)} meses`, t.e.resp, t.e.estado, t.e.cond ? 'Validación ' + t.e.cond : 'sin dependencia', 'sin inversión propia'];
    const dep = t.tipo === 'actividad' ? D.instalaciones.filter(x => x.req && x.req.includes(t.id) && x.anios[i]).map(x => `${x.n} (${x.anios[i]})`).join('; ') : t.tipo === 'obra' ? (t.req || []).map(a => (D.actividades.find(y => y.a === a) || {}).n).filter(Boolean).join('; ') : t.condiciona || '';
    const y = Math.floor(t.inicio), FA = D.impl[i].fuentes.anual, ky = y - 2027;
    const finan = !t.inversion ? 'sin inversión' : (FA.aporte[ky] || 0) > 0.5 ? `cobros del año y aportes de la Orden: ${usd(FA.aporte[ky])} en ${y}` : 'cobros y caja acumulada de la explotación, sin aportes ese año';
    const dur = t.tipo === 'actividad' ? `${t.pleno - t.inicio + 1} año${t.pleno - t.inicio ? 's' : ''} hasta la plena escala` : t.tipo === 'validacion' ? `${Math.round((t.fin - t.inicio) * 12)} meses` : t.tipo === 'obra' ? (Math.floor(t.inicio) === 2027 ? 'trimestre del plan de 2027' : `construcción y pago de ${MES3[Math.round((t.inicio_t - Math.floor(t.inicio_t)) * 12) % 12]} de ${Math.floor(t.inicio_t)} a ${MES3[(Math.round((t.fin_t - Math.floor(t.fin_t)) * 12) + 11) % 12]} de ${Math.round((t.fin_t - Math.floor(t.fin_t)) * 12) === 0 ? Math.floor(t.fin_t) - 1 : Math.floor(t.fin_t)}; en servicio desde ${t.servicio || t.inicio}`) : 'un momento';
    const cap = t.tipo === 'actividad' ? `${fmt(t.final, 2)} ${t.unidad}` + (t.ampliaciones && t.ampliaciones.length ? `; ampliaciones en ${t.ampliaciones.map(a => a.anio).join(', ')}` : '') : '';
    return [i, t.tipo === 'hito' ? t.detalle : t.tipo === 'actividad' ? `${t.inicio} a ${t.pleno}` : t.tipo === 'validacion' ? `${f.n}` : String(t.inicio), dur, t.inversion ? usd(t.inversion) : 'sin inversión', cap || t.estado || '', dep || 'sin dependencia', finan];
  });
  const ys = impls.map(i => f.por[i] && f.por[i].inicio).filter(Boolean);
  let causa = '';
  if (ys.length > 1 && Math.max(...ys) !== Math.min(...ys)) {
    const tarde = impls.filter(i => f.por[i] && f.por[i].inicio === Math.max(...ys)), temprano = impls.filter(i => f.por[i] && f.por[i].inicio === Math.min(...ys));
    const t = tarde[0], y = Math.floor(f.por[t].inicio);
    const minAntes = Math.min(...D.impl[t].fuentes.mensual.deficit_acum.slice(0, Math.max(1, (Math.floor(f.por[temprano[0]].inicio) - 2027 + 1) * 12)));
    causa = `Empieza en ${Math.min(...ys)} en ${temprano.join(', ')} y en ${y} en ${tarde.join(', ')}. ` + (['CEK', 'SIT2'].includes(id) ? 'Además del efectivo, depende del segundo sitio y de Agrocalidad. ' : ['TIL'].includes(id) ? 'Además depende de la prueba de infiltración. ' : ['GUL', 'GUR', 'GUB', 'PRE'].includes(id) ? 'La caña tarda cuatro años: el dinero no la acelera. ' : '') +
      `En ${t} el déficit acumulado sin aportes llega a ${usd(minAntes)} hasta el año en que la otra propuesta ya hace esta inversión. La obra espera los excedentes de ${y - 1}.`;
  }
  el.append(h('h3', {}, f.n), tabla(['Impl.', 'Fecha', 'Duración', 'Inversión', 'Capacidad o estado', 'Dependencias o condición', 'Financiación'], filas), causa ? h('p', {}, causa) : null);
}
