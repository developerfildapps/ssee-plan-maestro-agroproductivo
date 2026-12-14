# Seguridad hídrica de un plan: márgenes de año seco por año, composición de la demanda y de la oferta en el peor año,
# y efecto de exigir un margen o de una oferta menor (obras adelantadas o agregadas por la reparación y su costo).
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
f = sys.argv[1]; out = sys.argv[2]; spec, pl0, r = cargar(f); preparar(spec); nd = len(pl0['b']['GUR'])
def medir(pl):
    m, d = medir_lab(pl); bio19.ND = nd
    return m, d
def margenes(pl, d):
    dem = np.array(d['R']['agua_dem'][:25]); ds = disp_seca(pl, 25); return dem, ds, ds - dem
G0 = {k: G[k] for k in ('f_seco_pozo', 'f_seco_pozo2', 'f_seco_alb', 'pozo2_m3d', 'pozo_m3h')}
m, d = medir(pl0); dem, ds, mg = margenes(pl0, d); L = d['L']; pers = S.personas()
y = int(np.argmin(mg / np.maximum(dem, 1)))
grp = {}
for a in L:
    if a in A and A[a].get('agua', 0) > 0:
        v = L[a][y] * A[a]['agua']
        if v > 0.5: grp[a] = round(float(v))
que = d.get('d14', {}).get('que_agua') if isinstance(d.get('d14'), dict) else None
ofe = dict(pozo_actual_seco=round(G['pozo_m3h'] * G['pozo_horas'] * 30 * G['f_seco_pozo']), consumo_comunidad=round(G['agua_pp'] * pers[y] * 30),
           neto_comunidad=round(S.agua_prod(pers[y], True)[0]), obras={k: round(WAT[k]['m3mes'] * (G['f_seco_alb'] if k == 'ALB' else G['f_seco_pozo2'])) for k, yk in pl0['wat'].items() if yk is not None and yk <= y})
o = dict(plan=f.split('/')[-1], ext=round(m['ext']), e20=round(m['e20']), margen_min=round(float(mg.min())), anio_min=2027 + y, dem_peor=round(float(dem[y])), oferta_peor=round(float(ds[y])),
         margen_pct=[round(float(x / max(dd, 1)), 3) for x, dd in zip(mg, dem)][:16], anios_ajustados=[2027 + i for i in range(25) if mg[i] < 0.05 * dem[i]], demanda_peor=dict(sorted(grp.items(), key=lambda t: -t[1])[:8]), oferta=ofe,
         obras={k: (2027 + v if v is not None else None) for k, v in pl0['wat'].items()})
# exigir margen de 10 % y 20 %; oferta de pozos y obras 20 % menor; albarrada a la mitad
for tag, fdem, cambios in (('margen10', 1.10, {}), ('margen20', 1.20, {}), ('pozos80', 1.0, dict(f_seco_pozo=G0['f_seco_pozo'] * 0.8, f_seco_pozo2=G0['f_seco_pozo2'] * 0.8)),
                           ('alb50', 1.0, dict(f_seco_alb=G0['f_seco_alb'] * 0.5)), ('pozos80_alb50', 1.0, dict(f_seco_pozo=G0['f_seco_pozo'] * 0.8, f_seco_pozo2=G0['f_seco_pozo2'] * 0.8, f_seco_alb=G0['f_seco_alb'] * 0.5))):
    for k, v in G0.items(): G[k] = v
    for k, v in cambios.items(): G[k] = v
    pl = copy.deepcopy(pl0); m1, d1 = medir(pl); dem1 = np.array(d1['R']['agua_dem'][:25]); ds1 = disp_seca(pl, 25); falta = float(max(0.0, (dem1 * fdem - ds1).max()))
    h = repara_agua_seca(pl, dem1 * fdem); m2, d2 = medir(pl); ds2 = disp_seca(pl, 25)
    o[tag] = dict(falta_antes=round(falta), anio_falta=(2027 + int(np.argmax(dem1 * fdem - ds1))) if falta > 0 else None, obras=h, ext=round(m2['ext']), e20=round(m2['e20']), vancj=round(m2['van_cj']),
                  aporte=round(m2['aporte']), sin_cubrir=round(float(max(0.0, (dem1 * fdem - ds2).max()))))
for k, v in G0.items(): G[k] = v
print(json.dumps(o)); open(out, 'a').write(json.dumps(o) + '\n')
