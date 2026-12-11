// Controles de consistencia de public/data/proyecto.json. Corren en cada compilación de GitHub Actions.
import { readFileSync } from 'node:fs';
const D = JSON.parse(readFileSync(new URL('../public/data/proyecto.json', import.meta.url)));
let ok = true;
const control = (bien, txt) => { console.log(bien ? 'OK  ' : 'FALLA', txt); ok = ok && bien; };

control(['A', 'B', 'C', 'D'].every(i => D.impl[i]), 'existen las cuatro implementaciones');
for (const i of ['A', 'B', 'C', 'D']) {
  const im = D.impl[i], r = im.resumen, m = im.mensual;
  // la caja mensual sumada reproduce el efectivo externo máximo
  let acc = 0, min = 0, mesMin = -1;
  m.total.forEach((v, k) => { acc += v; if (acc < min) { min = acc; mesMin = k; } });
  // la réplica mensual por componentes redondea cada mes; se admite una diferencia de 0,005 % del pico
  control(Math.abs(-min - r.ext) < Math.max(2, r.ext * 5e-5), `${i}: efectivo externo máximo desde la caja mensual ${Math.round(-min)} ≈ ${Math.round(r.ext)}`);
  control(mesMin + 1 === r.mes_ext, `${i}: mes del pico ${mesMin + 1} = ${r.mes_ext}`);
  // los componentes mensuales suman el total
  const comp = ['inversion_fija', 'capital_trabajo', 'reposicion', 'costos', 'mano_obra_estructura', 'ventas'];
  const dif = Math.max(...m.total.map((t, k) => Math.abs(comp.reduce((s, c) => s + m[c][k], 0) - t)));
  control(dif < 2, `${i}: los componentes mensuales suman el total (diferencia máxima ${dif.toFixed(2)})`);
  control(Math.abs(m.acumulado[m.acumulado.length - 1] - m.total.reduce((s, v) => s + v, 0)) < 2, `${i}: el acumulado cierra con la suma mensual`);
  // la cascada del régimen cierra
  const c = im.cascada;
  const caja = c.ventas - c.costos - c.mano_obra - c.estructura - c.inversion - c.reposicion;
  control(Math.abs(caja - c.caja) < 5 && Math.abs(c.caja + c.evitado - c.aporte) < 5, `${i}: la cascada del régimen cierra (caja ${Math.round(caja)}, aporte ${Math.round(c.aporte)})`);
  control(Math.abs(c.aporte - r.aporte) < 5, `${i}: cascada y resumen dan el mismo aporte`);
  control(r.cobertura > 0 && r.cobertura < 1.5 && Math.abs(r.aporte / D.meta.gasto - r.cobertura) < 0.001, `${i}: cobertura del gasto ${(r.cobertura * 100).toFixed(1)} %`);
  // el ahorro alimentario no entra en la caja
  control(r.caja <= r.aporte && Math.abs(r.aporte - r.caja - r.evitado) < 5, `${i}: el ahorro alimentario queda fuera de la caja`);
  control(Array.isArray(D.gantt[i]) && D.gantt[i].length > 10, `${i}: el cronograma tiene ${D.gantt[i]?.length} filas`);
}
// caña guadua: la caña que va a la obra no se vende (versión 13.2)
for (const i of ['A', 'B', 'C', 'D']) {
  const c = D.impl[i].canas, guadua = D.impl[i].metodo !== 'conv';
  const exceso = c.cosecha.map((x, y) => c.vendidas_rollizas[y] + c.vendidas_preservadas[y] + c.obra[y] - c.compradas[y] - x);
  control(Math.max(...exceso) <= 2, `${i}: ninguna caña se usa en obra y se vende a la vez (exceso máximo ${Math.max(...exceso)})`);
  if (guadua) control(c.obra.slice(4).some(x => x > 0) && c.obra.slice(0, 4).every(x => x === 0), `${i}: la obra de guadua usa caña propia desde ${c.desde} (${c.obra.reduce((s, x) => s + x, 0)} cañas)`);
  else control(c.obra.every(x => x === 0), `${i}: la construcción convencional no usa caña propia`);
}
const enC = D.actividades.filter(a => a.en_recomendada).length;
control(enC === 31, `actividades de la recomendada: ${enC}`);
control(D.actividades.every(a => a.a && a.n && a.por_impl), 'cada actividad tiene código, nombre y datos por implementación');
// privacidad: sin correos, teléfonos ni claves en los datos publicados
const txt = readFileSync(new URL('../public/data/proyecto.json', import.meta.url), 'utf8') + readFileSync(new URL('../public/data/fotos.json', import.meta.url), 'utf8');
control(!/[\w.+-]+@[\w-]+\.(com|ec|org|net)\b/.test(txt), 'sin direcciones de correo en los datos');
control(!/(?:\+593|\b09\d{8}\b)/.test(txt), 'sin números de teléfono en los datos');
control(!/(ghp_|github_pat_|AKIA|AIza|sk-[A-Za-z0-9]{20})/.test(txt), 'sin claves ni tokens en los datos');
process.exit(ok ? 0 : 1);
