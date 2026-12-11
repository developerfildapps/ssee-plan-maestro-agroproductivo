import { h, fmt, seccion, nota, tabla, cert } from '../util.js';

export async function render(main, { D }) {
  main.append(h('div', { class: 'eyebrow' }, 'Documentación y fuentes'), h('h1', {}, 'De dónde sale cada número'));
  main.append(h('p', { class: 'lede' }, `Versión publicada: ${D.meta.version} del ${D.meta.fecha.split('-').reverse().join('/')}. Todas las cifras de la plataforma salen de un solo archivo de datos, generado por scripts a partir de las corridas del modelo.`));
  let lib = []; try { lib = await fetch('./descargas/indice.json').then(r => r.json()); } catch (e) { }
  main.append(seccion('Biblioteca', 'Archivos públicos de la versión vigente.', tabla(['Archivo', 'Contenido', 'Formato'], lib.map(f => [`<a href="descargas/${encodeURIComponent(f.archivo)}" download>${f.titulo}</a>`, f.desc, f.formato]))));
  main.append(seccion('Fuentes', null, tabla(['Fuente', 'Tipo', 'Fecha', 'Enlace o archivo'], D.fuentes.map(f => [f.t, f.tipo, f.fecha, f.url ? `<a href="${f.url}" target="_blank" rel="noopener">abrir</a>` : (f.archivo || '—')]))));
  main.append(seccion('Certidumbre de los datos', null, h('div', { class: 'fila' }, ...Object.entries(D.certidumbre).map(([k, v]) => h('span', {}, cert(k), ' ', v)))));
  main.append(seccion('Método', null, h('ul', {}, ...[
    'Un modelo de optimización entero mixto elige la escala y el año de cada actividad, obra e instalación entre 2027 y 2040 con restricciones de tierra, trabajo mensual, agua mensual, mercado, producción propia y efectivo.',
    'Cada implementación es un plan de ese modelo. La versión 13.2 valúa los mismos planes de la versión 13 con la unidad avícola dimensionada de nuevo y un método de construcción.',
    'El efectivo externo es el máximo déficit de la caja mensual acumulada, con capital de trabajo. El aporte de régimen es el promedio de 2042 a 2051.',
    'Las corridas controladas del comparador reemplazan un grupo de decisiones por vez. La descomposición contable separa la diferencia de caja en el mismo mes y el efecto del mes del máximo.',
    'El simulador hídrico reproduce las ecuaciones del modelo. El simulador económico usa relaciones exactas para un plan fijo. El simulador avícola es aritmético y advierte los límites técnicos.',
    'Las pruebas de regresión del modelo verifican producción 100 % propia, balance de agua cerrado y coincidencia entre caja mensual y anual.'].map(t => h('li', {}, t)))));
  main.append(seccion('Inventario de archivos', 'Estado de cada archivo del proyecto frente a la versión publicada.', tabla(['Archivo', 'Versión', 'Fecha', 'Estado', 'Vigente', 'Desactualizado', 'Depende de'], D.inventario.map(x => [x.arch, x.ver, x.fecha, x.estado, x.vig, x.desact, x.dep]))));
  main.append(seccion('Inconsistencias encontradas', null, tabla(['Inconsistencia', 'Dónde', 'Tratamiento', 'Estado'], D.inconsistencias.map(x => [x.n, x.donde, x.corr, x.estado]))));
  main.append(seccion('Registro de cambios', null, tabla(['Versión', 'Fecha', 'Tema', 'Cambios'], D.cambios.map(c => [c.v, c.fecha, c.t, c.d]))));
  main.append(nota('Archivo histórico: las versiones 1 a 13.1 se conservan fuera de esta plataforma pública. Sus cifras no son vigentes. Los controles históricos de la versión 13 figuran en el comparador.'));
  main.append(seccion('Privacidad', null, h('p', {}, 'La plataforma no publica credenciales, datos personales, comunicaciones internas ni documentos privados. Las fotos se publican sin metadatos. La hoja topográfica del IGM no se publica por ser material de terceros. Las coordenadas del predio y de sus instalaciones proyectadas se publican porque son la base del proyecto.')));
}
