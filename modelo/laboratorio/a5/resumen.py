# Resumen central de una solución: indicadores, VAN a 20 y 25, empleo por tipo (asignación proporcional de los jornales contratados productivos).
import sys, json, os; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
f = sys.argv[1]; spec, pl, r = cargar(f); _es = json.loads(os.environ.get('ESTRES', '{}')); spec = dict(spec, **_es.get('spec', {})); preparar(spec, _es.get('st')); m, d = medir_lab(pl); R = d['R']; L = d['L']; reg = slice(15, 25); nd = len(pl['b']['GUR']); bio19.ND = nd
IND = {'QUE', 'CHP', 'CHL', 'CHC', 'CHA', 'MAN', 'PRE'}
jo = float(np.mean(R['jor_hundidos'][reg])); jt = float(np.mean(R['jornales'][reg])); jcom = float(np.mean(R['com_fte'][reg])) * 250; jc = float(np.mean(R['jor_contratados'][reg])); jprod = jc - jcom
ja = float(np.mean([sum(L[a][y] * A[a]['jor'] for a in L if a in A and a not in IND) for y in range(15, 25)]))
ji = float(np.mean([sum(L[a][y] * A[a]['jor'] for a in L if a in A and a in IND) for y in range(15, 25)]))
fa_ = ja / max(ja + ji, 1e-9)
va = float(np.mean((R['ventas'] + R['evitado'] - R['costos'] - R['estructura'] - R['coord'] - R['ctc'])[reg]))
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(plan=f.split('/')[-1], estres=_es, ext=round(m['ext']), e20=round(m['e20']), e25=round(m.get('e25', 0)), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 4), sost=m['sost60'],
         orden_pers=round(jo / 250, 1), pagos_agro=round(jprod * fa_ / 250, 2), pagos_agroind=round(jprod * (1 - fa_) / 250, 2), pagos_com=round(jcom / 250, 1), valor_jornal=round(va / jt, 1), fallas=fa)
print(json.dumps(o)); open(os.environ.get('RESOUT', '/home/claude/lab/a5/resumen.jsonl'), 'a').write(json.dumps(o) + '\n')
