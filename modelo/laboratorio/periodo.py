import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
f = sys.argv[1]
spec, pl, r = cargar(f); preparar(spec)
m, d = medir_lab(pl); R = d['R']
ec = np.array(R['aporte'][:25]) - 25*np.array(R['jor_hundidos'][:25])
inv = np.array(R['inversion'][:25]) + np.array(R['reposicion'][:25])
op = ec + inv
for nm, sl in (('2027-2031', slice(0, 5)), ('2032-2036', slice(5, 10)), ('2037-2041', slice(10, 15)), ('2042-2051', slice(15, 25))):
    print(nm, 'VP flujo económico', round(float((ec*DF25)[sl].sum())), ' VP inversión+reposición', round(-float((inv*DF25)[sl].sum())), ' VP operativo económico', round(float((op*DF25)[sl].sum())))
print('flujo económico anual', [round(x/1000, 1) for x in ec])
print('operativo económico anual', [round(x/1000, 1) for x in op])
pat = R['patrimonio'][24]; print('patrimonio contable 2051 (inversiones netas de depreciación + madera)', round(pat), 'VP', round(pat*DF25[-1]))
