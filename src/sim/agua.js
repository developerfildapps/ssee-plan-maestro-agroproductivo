// Balance mensual de agua del año de régimen: traducción directa de agua13() del modelo (v13.py).
// L: niveles finales por actividad; wat: obras presentes; P: parámetros exportados del modelo; o: cambios del usuario.
export function balanceAgua(L, wat, P, o = {}) {
  const f = { lluvia: 1, pozos: 1, infil: P.til_infiltracion, repo: P.til_reposicion, til: null, res: null, ...o };
  const LLU = P.LLU.map(x => x * f.lluvia), ET0 = P.ET0, SECO = P.SECO, orden = [11, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
  const dem = Array(12).fill(0), det = {};
  for (const [a, lv] of Object.entries(L)) {
    let ag = P.agua_act[a]; if (!ag) continue;
    if (a === 'TIL') ag = f.repo;
    const nivel = a === 'TIL' && f.til !== null ? f.til : lv;
    // huerta y frutales: perfil mensual por especie (11/12/2026), igual que agua13() del modelo
    const v = P.agua_mes && P.agua_mes[a] ? P.agua_mes[a].map(x => nivel * x) : SECO.map(s => nivel * ag * (P.riego.includes(a) ? s : 1)); v.forEach((x, m) => dem[m] += x); det[a] = v;
  }
  // consumo de la casa con los residentes de régimen; en el mes de vacaciones la casa está vacía
  const res = P.residentes ?? 100, mv = (P.mes_vacaciones ?? 0) - 1, com = P.agua_pp * res * 30;
  for (let m = 0; m < 12; m++) dem[m] += m === mv ? 0 : com;
  let of = SECO.map(s => P.pozo_m3h * P.pozo_horas * 30 * (s > 0 ? P.f_seco_pozo : 1) * f.pozos);
  for (const k of ['POZO2', 'POZO3']) if (wat[k]) of = of.map((x, m) => x + P.wat_m3mes[k] * (SECO[m] > 0 ? P.f_seco_pozo2 : 1) * f.pozos);
  if (wat.ALB) of = of.map((x, m) => x + P.wat_m3mes.ALB * (SECO[m] > 0 ? P.f_seco_alb : 1));
  const nres = f.res !== null ? f.res : ['RES1', 'RES2'].filter(k => wat[k]).length;
  const cap = nres * P.res_m3 + (wat.TEC ? P.techo_util : 0);
  const techo = LLU.map(l => wat.TEC ? l / 1000 * P.grj_m2 * 0.85 : 0);
  const areaRes = nres * P.res_m3 / 1.8, evap = ET0.map((e, m) => Math.max(e - LLU[m], 0) / 1000 * areaRes);
  let s = cap * 0.5; const nivel = Array(12).fill(0), falta = Array(12).fill(0);
  for (let vuelta = 0; vuelta < 3; vuelta++) for (const m of orden) {
    s = s + of[m] + techo[m] - dem[m] - evap[m];
    if (s < 0) { falta[m] = vuelta === 2 ? -s : 0; s = 0; }
    s = Math.min(s, cap); nivel[m] = s;
  }
  const ha = f.til !== null ? f.til : (L.TIL || 0); let h = P.til_prof; const serie = Array(12).fill(0);
  if (ha > 0) {
    const esc = LLU.map(l => l / 1000 * P.cuenca_ha * 1e4 * P.escorrentia / (ha * 1e4));
    for (let vuelta = 0; vuelta < 2; vuelta++) for (const m of orden) {
      h = Math.min(P.til_prof, h + LLU[m] / 1000 + esc[m] - ET0[m] / 1000 - f.infil * 30.4 / 1000 + (f.repo * SECO[m]) / 1e4); serie[m] = h;
    }
  }
  return { demanda: dem, oferta: of.map((x, m) => x + techo[m]), nivel, falta, capacidad: cap, faltante_anual: falta.reduce((a, b) => a + b, 0), estanque_nivel: serie, estanque_min: ha > 0 ? Math.min(...serie) : P.til_prof, por_actividad: det, comunidad: com };
}
// versión 30: los planes deciden 19 años (2027 a 2045); el nivel final es el del último año publicado, igual que agua13() del modelo
export const nivelesFinales = (D, i) => Object.fromEntries(Object.entries(D.impl[i].Ly).map(([a, v]) => [a, v[v.length - 1]]));
