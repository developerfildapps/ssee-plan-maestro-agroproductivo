import { dato, h, fmt, usd, pct, state, ruta, ANIOS, PROPS, COLP, apertura, bloque, tabla, mas, p as P, listaReglada, regimen, descargarCSV, mesTxt, MES3, ep, prosa, estado } from '../util.js';
import { avisoAmpliadas } from './ampliadas.js';
import { enVista } from './comun.js';

const SERIES = [['ventas', 'Facturación'], ['costos', 'Costos directos'], ['mano_obra', 'Mano de obra contratada'], ['estructura', 'Estructura y coordinación'], ['camal', 'Faena porcina contratada'],
  ['excedente', 'Excedente operativo'], ['inversion', 'Inversión pagada en el año'], ['reposicion', 'Reposición'], ['capital_trabajo', 'Capital de trabajo'], ['flujo', 'Flujo monetario de la explotación'],
  ['aporte_externo', 'Aporte de la Orden'], ['transferencia', 'Transferencia al seminario'], ['autoconsumo', 'Autoconsumo'], ['gasto', 'Gasto del seminario'], ['cobertura', 'Cobertura del gasto'],
  ['reserva', 'Reserva operativa'], ['fondo_reposicion', 'Fondo de reposición'], ['saldo', 'Saldo de caja al cierre'], ['empleo', 'Puestos contratados'], ['empleo_comercial', 'Puestos comerciales'],
  ['jornales', 'Jornales totales'], ['jornales_orden', 'Jornales de la Orden'], ['cana_cosecha', 'Cañas cosechadas'], ['cana_obra', 'Cañas usadas en obras propias'], ['maiz_prod', 'Maíz propio (kg)'], ['maiz_comp', 'Maíz comprado (kg)'],
  ['agua_dem', 'Demanda de agua (m³ por mes)'], ['agua_disp', 'Agua disponible (m³ por mes)'], ['inversion_puesta_en_marcha', 'Inversión por año de puesta en marcha (presupuesto, no es caja)']];
const fmtSerie = (k, v) => k === 'cobertura' ? pct(v) : ['empleo', 'empleo_comercial'].includes(k) ? fmt(v, 1) : fmt(v);

function valorGlos(D, g, p) {
  const [raiz, ...r] = g.campo.split('.');
  let v = null;
  if (raiz === 'ind') v = D.props[p].ind[r[0]];
  else if (raiz === 'anual') v = regimen(D.props[p].anual[r[0]]);
  else if (raiz === 'comparacion') { if (p === 'A') return ''; const c = D.comparacion[p + 'A'][r[1]]; return c === null || c === undefined ? `sin tasa: el dinero adicional no se recupera (de A a ${p})` : pct(c) + ` (de A a ${p})`; }
  else if (raiz === 'props') { if (r[0] !== p || r[2] === 'tabla') return ''; v = r.slice(1).reduce((o, k) => o && o[k], D.props[p]); }
  if (v === null || v === undefined) return 'Ver la ficha de cada actividad';
  return g.u.startsWith('%') ? pct(v) : g.u === 'año' ? String(v) : g.u === 'puestos' ? fmt(v, 1) : usd(v);
}

export async function render(el, { D, q }) {
  el.append(apertura('Verificar', 'Definiciones, supuestos, método y datos',
    'Para quien quiera revisar las cifras: qué significa cada indicador y cómo se calcula, de dónde sale cada supuesto, cómo funciona el modelo, qué pruebas pasa y todas las series anuales y mensuales.'));
  { const av = avisoAmpliadas(D, 'verificar'); if (av) el.append(av); }
  const SECC = [['diccionario', 'Diccionario'], ['parametros', 'Supuestos'], ['metodo', 'Método'], ['limitaciones', 'Limitaciones'], ['pruebas', 'Pruebas'], ['datos', 'Datos anuales'], ['mensual', 'Caja mensual'], ['descargas', 'Descargas']];
  const indice = h('nav', { class: 'doc-indice', 'aria-label': 'Secciones de esta página' }, SECC.map(([id, t]) => h('a', { href: ruta('verificar', { v: id }), 'data-id': id }, t)));
  const cuerpo = h('div', { class: 'doc-cuerpo' });
  el.append(h('div', { class: 'doc' }, indice, cuerpo));
  const ap = x => cuerpo.append(x);

  // diccionario
  ap(bloque('diccionario', 'Diccionario de indicadores',
    prosa('Cada indicador con su definición, su cálculo, la unidad, el período y el valor en cada estrategia.'),
    h('div', { class: 'glosas' }, D.glosario.map(g => h('article', { class: 'glosa', id: 'g-' + g.k },
      h('div', {}, h('h3', {}, g.n), h('p', {}, g.d),
        h('p', { class: 'chico' }, h('b', {}, 'Cálculo. '), g.f, '. ', h('b', {}, 'Unidad. '), g.u, '. ', g.per ? [h('b', {}, 'Período. '), g.per, '.'] : null)),
      g.k === 'conversion' || g.k === 'ua' ? h('div', {}) : h('div', { class: 'vals' }, PROPS.map(p => { const v = valorGlos(D, g, p); return v ? h('div', {}, h('span', {}, ep(p)), h('span', {}, v)) : null; })))))));

  // parámetros
  ap(bloque('parametros', 'Supuestos principales y su certidumbre',
    tabla([{ t: 'Supuesto' }, { t: 'Valor' }, { t: 'Certidumbre' }, { t: 'Fuente' }], D.parametros.map(x => [x.n, x.v, D.certidumbre[x.cert] || x.cert, x.fuente]), { caption: 'Supuestos del caso central' }),
    mas('Qué significa cada nivel de certidumbre', tabla([{ t: 'Nivel' }, { t: 'Significado' }], Object.entries(D.certidumbre).map(([k, v]) => [k[0].toUpperCase() + k.slice(1), v]))),
    h('h3', { class: 'h-lista', style: 'margin-top:var(--e6)' }, 'Fuentes'), tabla([{ t: 'Fuente' }, { t: 'Tipo' }, { t: 'Fecha' }], D.fuentes.map(f => [f.t, f.tipo, f.fecha || '']), { caption: 'Fuentes de datos y referencias' })));

  // método
  ap(bloque('metodo', 'Cómo funciona el modelo', listaReglada([
    `Simula la explotación mes a mes entre 2027 y 2051: ${ANIOS.length * 12} meses. Régimen es el promedio de 2042 a 2051.`,
    'Para cada actividad calcula superficie, animales, producción, insumos, agua, maíz y jornales. Para cada producto cierra el balance físico: lo producido va al comedor, a la venta, a otra actividad o es merma.',
    'Respeta la tierra disponible por clase, el agua mensual con almacenamiento, los jornales de la Orden con su tope y la capacidad de venta de cada canal.',
    `La caja mensual mantiene una reserva de un mes de egresos y un fondo de reposición. La Orden aporta cuando la caja no alcanza; la explotación transfiere en diciembre lo que sobra después de retener lo necesario.`,
    `Los valores se descuentan al ${pct(D.meta.tasa, 0)} anual. Todo está en dólares constantes.`,
    'El trabajo de las siete personas de la Orden se valora a USD 20 por jornal en el VAN económico. El autoconsumo se valora a precio de compra y no entra en la caja.',
    'Las estrategias salen de una búsqueda heurística sobre el modelo. No hay un certificado matemático de que sean el óptimo global.',
    'La regla de crecimiento condicionado decide en 2036, antes de julio, con la información observable a esa fecha y antes de pagar las obras de la etapa. Si no la ejecuta, se eliminan las obras, rutas de reparto y costos futuros que solo servían a la etapa; lo ya pagado se conserva.',
    'Las obras se pagan en la estación seca anterior a su puesta en marcha. El flujo anual, el VAN monetario y la TIR de la explotación usan la caja de cada año calendario. La inversión por año de puesta en marcha se informa aparte como presupuesto.',
    'Los escenarios adversos se calculan cada uno desde los mismos parámetros base.'])));

  ap(bloque('limitaciones', 'Limitaciones conocidas', listaReglada([
    'El caso central no incluye impuesto a la renta. El régimen tributario de la Orden está sin confirmar.',
    'La tarifa de faena porcina de USD 8 por cerdo es un supuesto, no una cotización.',
    'La unidad comercial de la guadua, su rendimiento y el precio de USD 7 no están probados.',
    'Si la etapa pecuaria no se ejecuta, la cisterna de techos de galpones ya está pagada y queda sin galpones que la alimenten. Sin la etapa, el balance de agua no la necesita.',
    'La participación en el mercado de carnes, el precio del pollo y los compradores de chorizo no se pueden observar antes de la decisión de 2036.',
    'El relieve del bloque sur es estimado, con error de varios metros. Las superficies del sitio de granjas son estimaciones.',
    'La ubicación de reservorios y albarrada no está definida. El sitio de granjas tiene bosque y no tiene autorización.',
    'La antigüedad de los seminaristas actuales y el mes de ingreso y egreso son supuestos provisionales.',
    'Los permisos sanitarios y ambientales están pendientes.'])));

  // pruebas
  ap(bloque('pruebas', 'Pruebas del modelo',
    P(`El modelo pasa ${D.pruebas.filter(t => t.resultado === 'PASA').length} de ${D.pruebas.length} pruebas de integridad. Las pruebas comparan identidades contables, balances y reproducciones independientes.`),
    tabla([{ t: 'Prueba' }, { t: 'Grupo' }, { t: 'Resultado' }], D.pruebas.map(t => [t.n, t.grupo, estado(t.resultado === 'PASA' ? 'si' : 'falla', t.resultado === 'PASA' ? 'Pasa' : 'No pasa')]), { caption: 'Pruebas de integridad' }),
    P('La plataforma tiene además pruebas propias: los datos publicados reproducen los indicadores de las tres estrategias, las planillas coinciden con los datos y las identidades contables se cumplen en cada año.'),
    h('h3', { style: 'margin:var(--e5) 0 var(--e3)' }, 'Pruebas de las variantes ampliadas'),
    P(`Las ampliadas pasan ${D.am.pruebas.filter(t => t.resultado === 'PASA').length} de ${D.am.pruebas.length} pruebas propias.`),
    tabla([{ t: 'Prueba' }, { t: 'Resultado' }], D.am.pruebas.map(t => [t.n, estado(t.resultado === 'PASA' ? 'si' : 'falla', t.resultado === 'PASA' ? 'Pasa' : 'No pasa')]), { caption: 'Pruebas de las variantes ampliadas' })));

  // datos anuales
  const selP = h('select', { 'aria-label': 'Estrategia de la tabla' }, PROPS.map(p => h('option', { value: p, selected: p === state.p || null }, `Estrategia ${p}${D.variante === 'a' ? ' ampliada' : ''}`)));
  const caja = h('div');
  const pintaAnual = () => { const p = selP.value, a = D.props[p].anual; caja.innerHTML = '';
    caja.append(tabla([{ t: 'Serie' }, ...ANIOS.map(y => ({ t: String(y), n: 1 })), { t: 'Régimen', n: 1 }], SERIES.map(([k, n]) => [n, ...a[k].map(v => fmtSerie(k, v)), fmtSerie(k, regimen(a[k]))]), { caption: `Series anuales, estrategia ${p}${D.variante === 'a' ? ' ampliada' : ''}. USD constantes salvo indicación` })); };
  selP.addEventListener('change', pintaAnual); pintaAnual();
  ap(bloque('datos', 'Datos anuales', h('div', { class: 'filtro' }, selP,
    h('button', { class: 'btn sec', onclick: () => { const p = selP.value, a = D.props[p].anual; descargarCSV(`series anuales estrategia ${p}${D.variante === 'a' ? ' ampliada' : ''}.csv`, ['Serie', ...ANIOS], SERIES.map(([k, n]) => [n, ...a[k]])); } }, 'Descargar CSV')), caja));

  // mensual
  const selM = h('select', { 'aria-label': 'Estrategia de la caja mensual' }, PROPS.map(p => h('option', { value: p, selected: p === state.p || null }, `Estrategia ${p}${D.variante === 'a' ? ' ampliada' : ''}`)));
  const selA = h('select', { 'aria-label': 'Año' }, ANIOS.map(y => h('option', { value: y }, String(y))));
  const cajaM = h('div');
  const pintaM = () => { const p = selM.value, y = +selA.value, m = D.props[p].mensual, k0 = (y - 2027) * 12; cajaM.innerHTML = '';
    cajaM.append(tabla([{ t: 'Mes' }, { t: 'Flujo del mes', n: 1 }, { t: 'Aporte de la Orden', n: 1 }, { t: 'Saldo de caja', n: 1 }, { t: 'Reserva exigida', n: 1 }],
      MES3.map((n, i) => [n, usd(m.flujo[k0 + i]), usd(m.aporte[k0 + i]), usd(m.saldo[k0 + i]), usd(m.reserva[k0 + i])]), { caption: `Caja mensual de ${y}, estrategia ${p}${D.variante === 'a' ? ' ampliada' : ''}` })); };
  selM.addEventListener('change', pintaM); selA.addEventListener('change', pintaM); pintaM();
  ap(bloque('mensual', 'Caja mensual', P('El flujo del mes no incluye la transferencia de diciembre. El saldo de caja es el de cierre de cada mes. La suma de los doce meses de un año es el flujo anual de ese año. Las obras desde 2028 se pagan en la estación seca anterior al año en que empiezan a funcionar; las de 2027 se pagan durante 2027.'),
    h('div', { class: 'filtro' }, selM, selA,
      h('button', { class: 'btn sec', onclick: () => { const p = selM.value, m = D.props[p].mensual; descargarCSV(`caja mensual estrategia ${p}${D.variante === 'a' ? ' ampliada' : ''}.csv`, ['Mes', 'Flujo', 'Aporte', 'Saldo', 'Reserva'], m.flujo.map((v, i) => [mesTxt(i + 1), v, m.aporte[i], m.saldo[i], m.reserva[i]])); } }, 'Descargar los 300 meses')), cajaM));

  // descargas
  const des = h('div', {}, P('Cargando…'));
  ap(bloque('descargas', 'Descargas', des));
  try {
    const idx = await fetch(dato('./descargas/indice.json')).then(r => r.json()); des.innerHTML = '';
    des.append(tabla([{ t: 'Archivo' }, { t: 'Contenido' }, { t: 'Formato' }, { t: 'Tamaño', n: 1 }], idx.map(x => [h('a', { href: 'descargas/' + encodeURIComponent(x.archivo), download: '' }, x.t), x.d, x.formato, x.tamano]), { caption: 'Entregables del plan' }));
  } catch (e) { des.innerHTML = ''; des.append(P('No se pudo cargar la lista de descargas.')); }
  const marcas = SECC.map(([id]) => document.getElementById(id)).filter(Boolean);
  const io = new IntersectionObserver(es => { es.forEach(e => { if (e.isIntersecting) indice.querySelectorAll('a').forEach(a => a.classList.toggle('on', a.dataset.id === e.target.id)); }); }, { rootMargin: '-20% 0px -70% 0px' });
  marcas.forEach(m => io.observe(m));
  return () => io.disconnect();
}
