import { h, fmt, usd, seccion, nota, tabla, cert } from '../util.js';

export async function render(main, { D }) {
  main.append(h('div', { class: 'eyebrow' }, 'Documentación y fuentes'), h('h1', {}, 'De dónde sale cada número'));
  main.append(h('p', { class: 'lede' }, `Versión publicada: ${D.meta.version} del ${D.meta.fecha.split('-').reverse().join('/')}. Todas las cifras de la plataforma salen de un solo archivo de datos, generado por scripts a partir de las corridas del modelo.`));
  let lib = []; try { lib = await fetch('./descargas/indice.json').then(r => r.json()); } catch (e) { }
  main.append(seccion('Biblioteca', 'Archivos públicos de la versión vigente.', tabla(['Archivo', 'Contenido', 'Formato'], lib.map(f => [`<a href="descargas/${encodeURIComponent(f.archivo)}" download>${f.titulo}</a>`, f.desc, f.formato]))));
  main.append(seccion('Fuentes', null, tabla(['Fuente', 'Tipo', 'Fecha', 'Enlace o archivo'], D.fuentes.map(f => [f.t, f.tipo, f.fecha, f.url ? `<a href="${f.url}" target="_blank" rel="noopener">abrir</a>` : (f.archivo || 'sin enlace público')]))));
  main.append(seccion('Certidumbre de los datos', null, h('div', { class: 'fila' }, ...Object.entries(D.certidumbre).map(([k, v]) => h('span', {}, cert(k), ' ', v)))));
  main.append(seccion('Método', null, h('ul', {}, ...[
    'Un modelo de optimización entero mixto elige la escala y el año de cada actividad, obra e instalación entre 2027 y 2040 con restricciones de tierra, trabajo mensual, agua mensual, mercado, producción propia y efectivo.',
    'Cada implementación es un plan de ese modelo, optimizado de nuevo en la auditoría de cierre con la unidad avícola de 3.240 m² y los cerdos en ciclo completo, y valuado con el método de construcción de sus galpones.',
    'El efectivo externo es el máximo déficit de la caja mensual acumulada, con capital de trabajo. El aporte de régimen es el promedio de 2042 a 2051.',
    'Las corridas controladas del comparador reemplazan un grupo de decisiones por vez. La descomposición contable separa la diferencia de caja en el mismo mes y el efecto del mes del máximo.',
    'El simulador hídrico reproduce las ecuaciones del modelo. El simulador económico usa relaciones lineales para un plan fijo y muestra su diferencia con la corrida del modelo. El simulador avícola es aritmético y advierte los límites técnicos.',
    'Las pruebas del modelo verifican producción 100 % propia, balance de agua cerrado, topes de diseño y coincidencia entre caja mensual y anual. Las pruebas de la plataforma verifican las identidades de fuentes y usos, la conciliación de la economía por actividad, el balance de los flujos físicos y que ninguna actividad descartada tenga escala.'].map(t => h('li', {}, t)))));
  main.append(seccion('Inventario de archivos', 'Estado de cada archivo del proyecto frente a la versión publicada.', tabla(['Archivo', 'Versión', 'Fecha', 'Estado', 'Vigente', 'Desactualizado', 'Depende de'], D.inventario.map(x => [x.arch, x.ver, x.fecha, x.estado, x.vig, x.desact, x.dep]))));
  // auditoría de cierre
  const AU = D.auditoria, sevs = ['Crítico', 'Alto', 'Medio', 'Bajo'];
  const IMPL4 = ['A', 'B', 'C', 'D'];
  const ad = IMPL4.map(i => { const a = D.impl[i].antes, r = D.impl[i].antes_demo; return [`${i} · ${D.impl[i].nombre}`, usd(a.ext), usd(r.ext), usd(a.aporte), usd(r.aporte), String(a.a60), String(r.anio60 || 'no llega'), usd(a.van), usd(r.van)]; });
  main.append(seccion(`Auditoría de cierre del ${AU.fecha.split('-').reverse().join('/')}`, `${AU.hallazgos.length} hallazgos: ${sevs.map(s => `${AU.hallazgos.filter(x => x.sev === s).length} ${s.toLowerCase()}${AU.hallazgos.filter(x => x.sev === s).length === 1 ? '' : 's'}`).join(', ')}. Cada fila tiene causa, evidencia, corrección, prueba y estado.`,
    tabla(['Implementación', 'Efectivo externo antes', 'Después', 'Aporte antes', 'Después', '60 % antes', 'Después', 'Valor actual antes', 'Después'], ad, { num: [1, 2, 3, 4, 7, 8], caption: 'Indicadores antes y después de la auditoría' }),
    tabla(['Hallazgo', 'Gravedad', 'Sección', 'Problema', 'Causa raíz', 'Evidencia', 'Impacto', 'Corrección', 'Prueba', 'Estado'], AU.hallazgos.map(x => [x.id, x.sev, x.sec, x.prob, x.causa, x.evid, x.imp, x.corr, x.prueba, x.estado]), { cls: 'compacta' }),
    nota('Los indicadores de antes son los publicados en el commit ad271ed, que se conserva en la rama version-antes-auditoria del repositorio. Los de después son los del cierre de la auditoría, con el gasto fijo de USD 495.000. Esa versión se conserva en la rama version-antes-demografia, commit d57f9e1. Los valores vigentes, con la corrección demográfica, están en <a href="#/seminario">Evolución del seminario</a>.')));
  main.append(seccion('Inconsistencias encontradas', null, tabla(['Inconsistencia', 'Dónde', 'Tratamiento', 'Estado'], D.inconsistencias.map(x => [x.n, x.donde, x.corr, x.estado]))));
  main.append(seccion('Registro de cambios', null, tabla(['Versión', 'Fecha', 'Tema', 'Cambios'], D.cambios.map(c => [c.v, c.fecha, c.t, c.d]))));
  main.append(nota('Archivo histórico: las versiones 1 a 13.1 se conservan fuera de esta plataforma pública. Sus cifras no son vigentes. Los controles históricos de la versión 13 figuran en el comparador.'));
  main.append(seccion('Privacidad', null, h('p', {}, 'La plataforma no publica credenciales, datos personales, comunicaciones internas ni documentos privados. Las fotos se publican sin metadatos. La hoja topográfica del IGM no se publica por ser material de terceros. Las coordenadas del predio y de sus instalaciones proyectadas se publican porque son la base del proyecto.')));
}
