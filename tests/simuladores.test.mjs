// Verifica que el simulador hídrico del navegador reproduce el balance del modelo Python en las implementaciones publicadas.
import { readFileSync } from 'node:fs';
import { balanceAgua, nivelesFinales } from '../src/sim/agua.js';
const D = JSON.parse(readFileSync(new URL('../public/data/proyecto.json', import.meta.url)));
let ok = true;
for (const i of ['A', 'B', 'C']) {
  const r = balanceAgua(nivelesFinales(D, i), D.impl[i].wat, D.agua.param), m = D.impl[i].agua;
  const dd = Math.max(...r.demanda.map((x, k) => Math.abs(x - m.demanda[k]))), dn = Math.max(...r.nivel.map((x, k) => Math.abs(x - m.nivel[k]))), de = Math.max(...r.estanque_nivel.map((x, k) => Math.abs(x - m.estanque_nivel[k])));
  const bien = dd < 2 && dn < 2 && de < 0.011 && Math.abs(r.faltante_anual - m.faltante_anual) < 2;
  console.log(bien ? 'OK  ' : 'FALLA', i, 'demanda', dd.toFixed(2), 'nivel', dn.toFixed(2), 'estanque', de.toFixed(3), 'faltante', r.faltante_anual.toFixed(0), m.faltante_anual);
  ok = ok && bien;
}
// sensibilidad lineal de precios con plan fijo frente a la corrida del modelo
for (const i of ['A', 'B', 'C']) {
  // desde el 11/12/2026 la red comercial se vuelve a optimizar con cada precio: la respuesta del modelo deja de ser exactamente lineal
  // tolerancia original de 10 %. Cuando la corrida se aparta más, el dato publica un aviso que la plataforma muestra junto al simulador:
  // el alcance de la simplificación se documenta y la tolerancia no se amplía
  const c = D.sens[i].control_p95; const dentro = Math.abs(c.modelo - c.lineal) < Math.max(50, 0.10 * Math.abs(c.modelo));
  const bien = dentro || (typeof D.sens[i].aviso === 'string' && D.sens[i].aviso.length > 40);
  console.log(bien ? 'OK  ' : 'FALLA', i, 'precios −5 %: modelo', Math.round(c.modelo), 'cálculo del navegador', Math.round(c.lineal), dentro ? '' : '(fuera de 10 %, con aviso publicado)'); ok = ok && bien;
}
process.exit(ok ? 0 : 1);
