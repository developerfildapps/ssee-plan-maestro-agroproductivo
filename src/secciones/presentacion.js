import { h, fmt, usd, pct, state, mesTxt, enlace } from '../util.js';
import { grafico, cascada, ejeUSD, IMPLCOL } from '../charts.js';
import { IMPLS } from './comun.js';

export function render(main, { D }) {
  const i = state.impl, r = D.impl[i].resumen, f = D.impl[i].fisico[19];
  main.append(h('div', { class: 'eyebrow no-print' }, 'Presentación ejecutiva'), h('p', { class: 'nota no-print' }, 'Usa los mismos datos que el resto de la plataforma. Flechas del teclado para avanzar, F para pantalla completa. La implementación y el año elegidos arriba cambian las láminas.'));
  const S = [];
  S.push(['', `<div class="eyebrow">Manabí, Ecuador · versión ${D.meta.version}</div><h2>Plan Maestro Agroproductivo</h2><p>Seminario de Pedro Pablo Gómez · Orden de San Elías</p><p style="max-width:70%">Una explotación propia de 107 ha que produce alimentos, vende lo que produce y transforma, genera trabajo y sostiene una parte del gasto del seminario.</p>`]);
  S.push(['', `<div class="eyebrow">Implementación ${i} · ${D.impl[i].nombre}</div><h2>Resultado en régimen</h2><div class="sl-kpis"><div><b>${pct(r.cobertura, 1)}</b>del gasto de régimen de USD ${fmt(D.meta.gasto)}</div><div><b>${usd(r.aporte)}</b>aporte anual</div><div><b>${fmt(r.emp, 1)}</b>puestos pagados</div><div><b>${r.anio60}</b>año del 60 %</div></div><p>Facturación de ${usd(r.ventas)}. Flujo monetario de ${usd(r.caja)}. Ahorro alimentario de ${usd(r.evitado)}. Son proyecciones del modelo.</p>`]);
  S.push(['claro', `<div class="eyebrow">Qué produce</div><h2>La finca en régimen</h2><ul><li>${fmt(f.pollitos)} pollitos por año en 9 secciones de galpón</li><li>${fmt(f.cerdos)} cerdos y ${fmt(f.chacinados_t, 1)} t de chacinados</li><li>${fmt(f.tilapia_ha, 1)} ha de tilapia y ${fmt(f.vacas)} vacas con quesería</li><li>${fmt(f.guadua_ha, 1)} ha de guadua y ${fmt(f.canas_preservadas)} cañas preservadas</li><li>Café, cacao, miel, huevos, huerta y maíz para la casa</li><li>Venta por ${fmt(f.locales)} locales propios y a ${fmt(f.clientes)} comercios, instituciones y mayoristas</li></ul>`]);
  S.push(['claro', `<div class="eyebrow">De la facturación al aporte</div><h2>La facturación no es ganancia</h2><div class="chart" data-g="cascada"></div>`]);
  S.push(['claro', `<div class="eyebrow">Comparador</div><h2>Tres maneras de llegar</h2><div class="chart" data-g="caja"></div>`]);
  S.push(['claro', `<div class="eyebrow">Comparador</div><h2>Lo que cambia entre las implementaciones</h2>${tablaImpl(D)}`]);
  { const sw = D.causal.swaps, top = par => [...sw[par].efectos].sort((a, b) => Math.abs(b.ext) - Math.abs(a.ext)), ca = top('CA');
    S.push(['', `<div class="eyebrow">Por qué cambia el capital</div><h2>Qué explica la diferencia de efectivo</h2><p>De la recomendada a la de mínimo efectivo la necesidad ${sw.CA.total < 0 ? 'baja' : 'sube'} ${usd(Math.abs(sw.CA.total))}. El grupo que más pesa es ${ca[0].nombre.toLowerCase()}, con ${usd(Math.abs(ca[0].ext))}. Otros ${usd(Math.abs(sw.CA.interaccion))} aparecen solo cuando todo el crecimiento se frena junto y el máximo déficit se corre a ${D.causal.contable.CA.mes_Y_txt}.</p>`]); }
  S.push(['claro', `<div class="eyebrow">Diseño avícola</div><h2>Tres galpones de 12 × 90 m</h2><ul><li>3.240 m² en nueve secciones de 12 × 30 m, un lote cada 6,7 días</li><li>Densidad de 20 a 24 kg/m² según el mes, dentro del manual Ross</li><li>Presupuesto de referencia de USD 100 por m², sin cotización; caña guadua a USD ${fmt(D.avicola.pres.efectivo_m2, 1)} condicionada</li><li>Entran en el sitio sur-sudeste con 20 m entre galpones; no hay lugar para más</li><li>La Resolución 0286 pide 3 km a centros poblados: consulta a Agrocalidad antes de la obra</li></ul>`]);
  S.push(['claro', `<div class="eyebrow">Territorio</div><h2>El predio</h2><div class="chart" data-g="mapa" style="background:#e9e4d8"></div>`]);
  S.push(['', `<div class="eyebrow">Riesgos</div><h2>Lo que hay que verificar</h2><ol>${D.validaciones.slice(0, 6).map(v => `<li>${v.n}: ${v.cuando}</li>`).join('')}</ol><p>Cada punto de precio de las carnes mueve unos ${usd(Math.abs(D.sens.C.control_p95.modelo) / 5)} por año.</p>`]);
  S.push(['', `<div class="eyebrow">2027</div><h2>Cómo empieza</h2><ul><li>Primer trimestre: consulta a Agrocalidad, desmonte, levantamiento, cotizaciones, siembras, guadua y vientres</li><li>Segundo trimestre: camino, sitio, planta de alimento y primera sección de galpón, si Agrocalidad responde a favor</li><li>Tercer trimestre: primer lote, faena y primeras ventas a comercios e instituciones con el camión refrigerado</li><li>Enero de 2028: revisión con ventas reales antes del segundo bloque y del primer local</li></ul>`]);
  S.push(['', `<div class="eyebrow">Para decidir</div><h2>Lo que la Orden tiene que resolver</h2><ol><li>Aprobar el proyecto de producción propia y su plan de 2027.</li><li>Elegir la implementación: ${IMPLS.map(x => `${x} con ${usd(D.impl[x].resumen.ext)}`).join(', ')}.</li><li>Firmar la consulta a Agrocalidad.</li><li>Designar encargado de granja, responsable de ventas y quien lleva los trámites.</li><li>Pedir las cotizaciones de galpones.</li><li>Confirmar el jornal contratado de USD 25 o volver a los USD 20 indicados.</li><li>Decidir si el chorizo fresco tipo cuencano vuelve a la oferta: cuesta unos USD 2.855 por año de aporte.</li></ol>`]);
  const box = h('div', { class: 'slides', tabindex: 0, 'aria-roledescription': 'presentación' });
  S.forEach(([cls, html], k) => box.append(h('div', { class: 'slide ' + cls + (k === 0 ? ' on' : ''), role: 'group', 'aria-label': `Lámina ${k + 1} de ${S.length}`, html })));
  const num = h('div', { class: 'sl-num' }); box.append(num);
  let k = 0; const ir = n => { k = Math.max(0, Math.min(S.length - 1, n)); box.querySelectorAll('.slide').forEach((s, j) => s.classList.toggle('on', j === k)); num.textContent = `${k + 1} / ${S.length}`; dibujar(box.querySelectorAll('.slide')[k], D); };
  box.append(h('div', { class: 'sl-nav' }, h('button', { onclick: () => ir(k - 1), 'aria-label': 'Anterior' }, '←'), h('button', { onclick: () => ir(k + 1), 'aria-label': 'Siguiente' }, '→'), h('button', { onclick: () => box.requestFullscreen && box.requestFullscreen() }, 'Pantalla completa')));
  main.append(box);
  const tecla = e => { if (['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName)) return; if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') { ir(k + 1); e.preventDefault(); } if (e.key === 'ArrowLeft' || e.key === 'PageUp') ir(k - 1); if (e.key === 'f' || e.key === 'F') box.requestFullscreen && box.requestFullscreen(); };
  document.addEventListener('keydown', tecla); ir(0);
  main.append(h('p', { class: 'nota' }, 'La presentación de diapositivas del proyecto también está actualizada a la versión ', D.meta.version, ' y se puede exportar a PowerPoint desde su editor.'));
  return () => document.removeEventListener('keydown', tecla);
}
function tablaImpl(D) {
  const fila = (n, f) => `<tr><td>${n}</td>${IMPLS.map(i => `<td style="text-align:right">${f(i)}</td>`).join('')}</tr>`;
  return `<table class="tabla" style="font-size:clamp(11px,1.4vw,20px)"><tr><th></th>${IMPLS.map(i => `<th style="text-align:right">${i} · ${D.impl[i].corto}</th>`).join('')}</tr>${fila('Efectivo externo', i => usd(D.impl[i].resumen.ext))}${fila('Aporte en régimen', i => usd(D.impl[i].resumen.aporte))}${fila('Año del 60 %', i => D.impl[i].resumen.anio60)}${fila('Plena producción', i => D.impl[i].resumen.madura)}${fila('Valor actual', i => usd(D.impl[i].resumen.van))}${fila('Construcción', i => D.impl[i].metodo === 'guad' ? 'caña guadua' : 'convencional')}</table>`;
}
function dibujar(s, D) {
  const el = s.querySelector('[data-g]'); if (!el || el._chart) return;
  setTimeout(() => {
    const g = el.dataset.g, i = state.impl, c = D.impl[i].cascada;
    if (g === 'cascada') cascada(el, [{ n: 'Facturación', v: c.ventas, tipo: 'total' }, { n: 'Costos', v: -c.costos }, { n: 'Mano de obra', v: -c.mano_obra }, { n: 'Estructura', v: -c.estructura }, { n: 'Inversión y reposición', v: -(c.inversion + c.reposicion) }, { n: 'Flujo monetario', v: c.caja, tipo: 'total' }, { n: 'Ahorro alimentario', v: c.evitado }, { n: 'Aporte', v: c.aporte, tipo: 'total' }], 'Cascada');
    if (g === 'caja') grafico(el, { aria: 'Caja acumulada', xAxis: { type: 'category', data: Array.from({ length: 120 }, (_, k) => k % 12 === 0 ? String(2027 + k / 12) : '') }, yAxis: ejeUSD(), series: IMPLS.map(x => ({ name: `${x} · ${D.impl[x].corto}`, type: 'line', symbol: 'none', color: IMPLCOL[x], data: D.impl[x].mensual.acumulado.slice(0, 120) })) });
    if (g === 'mapa') { el.innerHTML = `<img src="data/img/color_real_20261107.png" alt="Imagen satelital en color real del predio" style="height:100%;max-width:100%;object-fit:contain;display:block;margin:auto">`; el._chart = true; }
  }, 30);
}
