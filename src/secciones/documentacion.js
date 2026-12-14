import { h, fmt, usd, seccion, nota, tabla, cert } from '../util.js';
import { IMPLS } from './comun.js';

export async function render(main, { D }) {
  main.append(h('div', { class: 'eyebrow' }, 'Documentación y fuentes'), h('h1', {}, 'De dónde sale cada número'));
  main.append(h('p', { class: 'lede' }, `Versión publicada: ${D.meta.version} del ${D.meta.fecha.split('-').reverse().join('/')}. Todas las cifras de la plataforma salen de un solo archivo de datos, generado por scripts a partir de las corridas del modelo.`));
  let lib = []; try { lib = await fetch('./descargas/indice.json').then(r => r.json()); } catch (e) { }
  main.append(seccion('Biblioteca', 'Archivos públicos de la versión vigente.', tabla(['Archivo', 'Contenido', 'Formato'], lib.map(f => [`<a href="descargas/${encodeURIComponent(f.archivo)}" download>${f.titulo}</a>`, f.desc, f.formato]))));
  main.append(seccion('Fuentes', null, tabla(['Fuente', 'Tipo', 'Fecha', 'Enlace o archivo'], D.fuentes.map(f => [f.t, f.tipo, f.fecha, f.url ? `<a href="${f.url}" target="_blank" rel="noopener">abrir</a>` : (f.archivo || 'sin enlace público')]))));
  main.append(seccion('Certidumbre de los datos', null, h('div', { class: 'fila' }, ...Object.entries(D.certidumbre).map(([k, v]) => h('span', {}, cert(k), ' ', v)))));
  main.append(seccion('Método', null, h('ul', {}, ...[
    'Un modelo de optimización entero mixto y una búsqueda local con reglas biológicas eligieron la escala y el año de cada actividad, obra e instalación entre 2027 y 2045 con restricciones de tierra, trabajo mensual, agua mensual, mercado, producción propia y efectivo.',
    'Las tres propuestas definitivas salen del laboratorio de optimización cerrado el 14/12/2026: siete trabajadores de la Orden, transformación contratada, calendario constructivo real, margen hídrico de 1,1 y caña curada a USD 7. La consolidación no cambió ninguna configuración: las midió de nuevo y verificó que reproducen la tabla aprobada.',
    'El efectivo externo son los aportes de la Orden que cubren el déficit de la caja mensual acumulada, con capital de trabajo y un mes de reserva de egresos operativos. Las transferencias siguen la política aprobada: reserva, fondo de reposición y déficits futuros antes de transferir. La cobertura institucional suma transferencia y autoconsumo y se divide por el gasto de USD 376.200.',
    'El VAN económico descuenta a 10 % en 25 años las transferencias, el autoconsumo y el valor residual menos los aportes, con el trabajo de la Orden valuado a USD 20 por jornal. El régimen es el promedio de 2042 a 2051.',
    'Las corridas controladas del comparador reemplazan un grupo de decisiones por vez. La descomposición contable separa la diferencia de caja en el mismo mes y el efecto del mes del máximo.',
    'El simulador hídrico reproduce las ecuaciones del modelo. El simulador económico usa relaciones lineales para un plan fijo y muestra su diferencia con la corrida del modelo. El simulador avícola es aritmético y advierte los límites técnicos.',
    'Las pruebas del modelo verifican producción 100 % propia, balance de agua cerrado, topes de diseño y coincidencia entre caja mensual y anual. Las pruebas de la plataforma verifican las identidades de fuentes y usos, la conciliación de la economía por actividad, el balance de los flujos físicos y que ninguna actividad descartada tenga escala.'].map(t => h('li', {}, t)))));
  main.append(seccion('Inventario de archivos', 'Estado de cada archivo del proyecto frente a la versión publicada.', tabla(['Archivo', 'Versión', 'Fecha', 'Estado', 'Vigente', 'Desactualizado', 'Depende de'], D.inventario.map(x => [x.arch, x.ver, x.fecha, x.estado, x.vig, x.desact, x.dep]))));
  // auditoría de cierre
  const AU = D.auditoria, sevs = ['Crítico', 'Alto', 'Medio', 'Bajo'];
  const IMPL4 = IMPLS;
  const ad = IMPL4.map(i => { const a = D.impl[i].antes, r = D.impl[i].antes_demo; return [`${i} · ${(D.impl[i].hist || D.impl[i]).nombre}`, usd(a.ext), usd(r.ext), usd(a.aporte), usd(r.aporte), String(a.a60), String(r.anio60 || 'no llega'), usd(a.van), usd(r.van)]; });
  main.append(seccion(`Auditoría de cierre del ${AU.fecha.split('-').reverse().join('/')}`, `${AU.hallazgos.length} hallazgos: ${sevs.map(s => `${AU.hallazgos.filter(x => x.sev === s).length} ${s.toLowerCase()}${AU.hallazgos.filter(x => x.sev === s).length === 1 ? '' : 's'}`).join(', ')}. Cada fila tiene causa, evidencia, corrección, prueba y estado.`,
    tabla(['Implementación', 'Efectivo externo antes', 'Después', 'Aporte antes', 'Después', '60 % antes', 'Después', 'Valor actual antes', 'Después'], ad, { num: [1, 2, 3, 4, 7, 8], caption: 'Indicadores antes y después de la auditoría' }),
    tabla(['Hallazgo', 'Gravedad', 'Sección', 'Problema', 'Causa raíz', 'Evidencia', 'Impacto', 'Corrección', 'Prueba', 'Estado'], AU.hallazgos.map(x => [x.id, x.sev, x.sec, x.prob, x.causa, x.evid, x.imp, x.corr, x.prueba, x.estado]), { cls: 'compacta' }),
    nota('Los indicadores de antes son los publicados en el commit ad271ed. Ese commit se conserva en la rama version-antes-auditoria del repositorio. Los de después son los del cierre de la auditoría, con el gasto fijo de USD 495.000. Esa versión se conserva en la rama version-antes-demografia, commit d57f9e1. Los valores vigentes, con la corrección demográfica, están en <a href="#/seminario">Evolución del seminario</a>.')));
  main.append(seccion('Inconsistencias encontradas', null, tabla(['Inconsistencia', 'Dónde', 'Tratamiento', 'Estado'], D.inconsistencias.map(x => [x.n, x.donde, x.corr, x.estado]))));
  main.append(seccion('Registro de cambios', null, tabla(['Versión', 'Fecha', 'Tema', 'Cambios'], D.cambios.map(c => [c.v, c.fecha, c.t, c.d]))));
  main.append(nota('Archivo histórico: la versión 19 se conserva en la rama version-antes-v30 del repositorio y el archivo del laboratorio en modelo/laboratorio. Las secciones Propuestas de la versión 19 y Refinamiento de la versión 19 muestran esas cifras sin cambios. No son vigentes.'));
  main.append(seccion('Privacidad', null, h('p', {}, 'La plataforma no publica credenciales, datos personales, comunicaciones internas ni documentos privados. Las fotos se publican sin metadatos. La hoja topográfica del IGM no se publica por ser material de terceros. Las coordenadas del predio y de sus instalaciones proyectadas se publican porque son la base del proyecto.')));
}
