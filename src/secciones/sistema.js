import { h, fmt, usd, state, seccion, nota, tabla, enlace } from '../util.js';
import { grafico } from '../charts.js';

const PN = { pollo: 'Pollo', cerdo: 'Cerdo', chp: 'Chorizo y embutidos', chl: 'Longaniza', chc: 'Chicharrón', queso: 'Queso', leche: 'Leche', ganado: 'Ganado de descarte', tilapia: 'Tilapia', canap: 'Caña preservada', cana: 'Caña rolliza',
  huevo: 'Huevos', miel: 'Miel', cafe: 'Café', cacao: 'Cacao', hort: 'Hortalizas', fruta: 'Frutas', plat: 'Plátano', arroz: 'Arroz', legum: 'Legumbres', maiz: 'Maíz', mani: 'Maní', lechon: 'Lechones' };
const nombre = p => PN[p] || p;

export function render(main, { D }) {
  const i = state.impl, im = D.impl[i];
  main.append(h('div', { class: 'eyebrow' }, 'Sistema productivo integral'), h('h1', {}, 'Cómo se conectan las actividades'));
  main.append(h('p', { class: 'lede' }, `Implementación ${i}, régimen. El maíz propio y comprado se transforma en alimento para los animales. El cerdo propio se transforma en chacinados, la leche en queso y la caña en caña preservada. Lo producido se vende o lo consume el seminario.`));
  // valor
  const prods = Object.entries(im.prod).filter(([, v]) => v.producido > 0.5);
  const links = [], nodos = new Set(['Venta', 'Consumo del seminario']);
  const PROC = { cerdo: ['chp', 'chl', 'chc'], leche: ['queso'], cana: ['canap'] };
  prods.forEach(([p, v]) => {
    nodos.add(nombre(p));
    if (v.fact > 1) links.push({ source: nombre(p), target: 'Venta', value: Math.round(v.fact) });
    if (v.ahorro > 1) links.push({ source: nombre(p), target: 'Consumo del seminario', value: Math.round(v.ahorro) });
    if (v.proceso > 0.5 && PROC[p]) {
      const ref = v.precio1 || v.precio_auto || 0; const dest = PROC[p].filter(q => im.prod[q] && im.prod[q].producido > 0.5); const val = v.proceso * ref;
      dest.forEach(q => { nodos.add(nombre(q)); links.push({ source: nombre(p), target: nombre(q), value: Math.max(1, Math.round(val / dest.length)), proceso: true }); });
    }
  });
  const el = h('div', { class: 'chart alto' });
  main.append(seccion('Destino de lo producido', 'Valor anual en dólares. Las flechas a la derecha muestran facturación y comida propia valuada a precio de compra. Las flechas entre productos muestran materia prima propia que se transforma, valuada a su precio de venta como referencia: no es facturación.', el));
  grafico(el, { aria: 'Diagrama de flujo de valor de la producción', tooltip: { trigger: 'item', formatter: p => p.dataType === 'edge' ? `${p.data.source} → ${p.data.target}<br>${usd(p.data.value)}${p.data.proceso ? ' (referencia)' : ''}` : `${p.name}` },
    series: [{ type: 'sankey', data: [...nodos].map(n => ({ name: n })), links, nodeGap: 9, emphasis: { focus: 'adjacency' }, lineStyle: { color: 'gradient', opacity: .35 }, label: { fontSize: 12 }, left: 10, right: 160 }] });
  // maíz
  const S = D.sistema, uso = Object.entries(im.fichas.reduce((o, f) => (f.maiz_kg > 1 && (o[f.a] = f.maiz_kg), o), {}));
  const tot = uso.reduce((s, [, v]) => s + v, 0); const propio = im.anual.maiz_prod.slice(15, 20).reduce((a, b) => a + b, 0) / 5, comp = im.anual.maiz_comp.slice(15, 20).reduce((a, b) => a + b, 0) / 5;
  const el2 = h('div', { class: 'chart' });
  main.append(seccion('Maíz para el alimento', `El maíz es el insumo principal de la planta de alimento. La explotación produce ${fmt(propio / 1000)} t por año y compra ${fmt(comp / 1000)} t. Soya, núcleo, polvillo y carbonato se compran según las dietas del modelo.`, el2));
  const actN = a => (D.actividades.find(x => x.a === a) || {}).n || a;
  grafico(el2, { aria: 'Flujo de maíz', tooltip: { trigger: 'item', formatter: p => p.dataType === 'edge' ? `${p.data.source} → ${p.data.target}<br>${fmt(p.data.value / 1000, 1)} t` : p.name },
    series: [{ type: 'sankey', left: 10, right: 220, data: [{ name: 'Maíz propio' }, { name: 'Maíz comprado' }, { name: 'Planta de alimento' }, ...uso.map(([a]) => ({ name: actN(a) }))],
      links: [{ source: 'Maíz propio', target: 'Planta de alimento', value: Math.round(Math.min(propio, tot)) }, { source: 'Maíz comprado', target: 'Planta de alimento', value: Math.round(Math.max(0, tot - Math.min(propio, tot))) },
        ...uso.map(([a, v]) => ({ source: 'Planta de alimento', target: actN(a), value: Math.round(v) }))], lineStyle: { color: 'gradient', opacity: .35 } }] });
  // actividad seleccionada
  const sel = h('select', { 'aria-label': 'Actividad' }, ...D.actividades.filter(a => a.por_impl[i] && a.por_impl[i].escala > 1e-6).map(a => h('option', { value: a.a }, a.n)));
  const panel = h('div');
  const pinta = () => {
    const a = D.actividades.find(x => x.a === sel.value), p = a.por_impl[i], u = a.unidad || {}; const out = u.out || {};
    const ins = Object.entries(out).filter(([, v]) => v < 0).map(([k, v]) => `${nombre(k)} propio: ${fmt(-v * p.escala)} por año`);
    const sal = Object.entries(out).filter(([, v]) => v > 0).map(([k]) => k);
    const dep = D.actividades.filter(b => b.unidad && b.unidad.out && Object.entries(b.unidad.out).some(([k, v]) => v < 0 && sal.includes(k)) && b.por_impl[i] && b.por_impl[i].escala > 0).map(b => b.n);
    const obras = D.instalaciones.filter(x => x.req && x.req.includes(a.a) && x.anios[i]).map(x => x.n);
    panel.innerHTML = '';
    panel.append(h('dl', { class: 'kv' },
      h('dt', {}, 'Recursos propios'), h('dd', {}, [a.clase ? `${fmt(p.superficie, 2)} ha de ${a.clase_n.toLowerCase()}` : null, p.maiz_kg > 0 ? `${fmt(p.maiz_kg / 1000, 1)} t de maíz` : null, `${fmt(p.jornales)} jornales`, ...ins].filter(Boolean).join('; ')),
      h('dt', {}, 'Compra'), h('dd', {}, ({ POC: 'pollitos de un día, soya, núcleo y medicamentos', CEK: 'soya, núcleo y servicios veterinarios', CEC: 'soya y núcleo', TIL: 'alevines y alimento balanceado', VAK: 'vientres al inicio, sales y concentrado', QUE: 'cuajo, envases y energía' })[a.a] || 'insumos según su costo por unidad del modelo'),
      h('dt', {}, 'Produce'), h('dd', {}, Object.entries(p.productos || {}).map(([k, v]) => `${nombre(k)}: ${fmt(v)}`).join('; ') || '—'),
      h('dt', {}, 'Lo transforma'), h('dd', {}, dep.join('; ') || 'ninguna actividad del predio'),
      h('dt', {}, 'Necesita'), h('dd', {}, obras.join('; ') || 'ninguna instalación fija'),
      h('dt', {}, 'Valor anual'), h('dd', {}, `facturación ${usd(p.facturacion)}, consumo propio ${usd(p.ahorro)}, ganancia ${usd(p.ganancia)}`)), h('a', { href: enlace('actividades', a.a) }, 'Ficha completa →'));
  };
  sel.addEventListener('change', pinta);
  main.append(seccion('Una actividad en el sistema', null, sel, panel)); pinta();
  main.append(seccion('Flujos previstos que el modelo no valúa', null, h('ul', {}, ...S.no_modelado.map(t => h('li', {}, t)))));
  main.append(nota('Las transferencias internas no se cuentan como facturación externa. La facturación de la plataforma es solo lo que se vende fuera del predio.'));
}
