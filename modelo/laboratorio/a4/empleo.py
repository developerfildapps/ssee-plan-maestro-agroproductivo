import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
for f in sys.argv[1:]:
    spec, pl, r = cargar(f); preparar(spec); m, d = medir_lab(pl); R = d['R']; reg = slice(15, 25)
    jo = float(np.mean(R['jor_hundidos'][reg])); jt = float(np.mean(R['jornales'][reg])); jc_com = float(np.mean(R['com_fte'][reg])) * 250; jc = float(np.mean(R['jor_contratados'][reg])); jc_prod = jc - jc_com
    va = float(np.mean((R['ventas'] + R['evitado'] - R['costos'] - R['estructura'] - R['coord'] - R['ctc'] - R['com_personal'] + R['com_personal'])[reg]))
    mo = float(np.mean(R['mo_contratada'][reg]))
    print(f.split('/')[-1], dict(jor_orden=round(jo), contrat_prod=round(jc_prod), contrat_com=round(jc_com), puestos_prod=round(jc_prod / 250, 1), puestos_com=round(jc_com / 250, 1),
          valor_por_jornal=round(va / jt, 1), aporte=round(m['aporte']), e20=round(m['e20']), jornales_tot=round(jt)))
