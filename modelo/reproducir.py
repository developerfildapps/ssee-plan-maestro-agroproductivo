"""Reproduce los indicadores de las estrategias A, B y C con el motor de cálculo y los compara con los datos publicados.
Cada estrategia se calcula con su plan definitivo (plan_definitivo.py). C se arma además con su configuración de granjas,
núcleo de aves y cría bovina (config_c.py) antes de pasar por el mismo motor.
Uso: python3 reproducir.py [ruta a proyecto.json]"""
import os, sys, json
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, 'calculo'))
import modelo as M
import plan_definitivo as PD
np = M.np
publicado = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, '..', 'public', 'data', 'proyecto.json')
D = json.load(open(publicado)) if os.path.exists(publicado) else None
fallas = 0
def mide(o):
    R, T, inj, ev = o['_R'], o['_T'], o['_inj'], o['_ev']
    caja = np.array(o['_F'], float)
    return dict(ext=float(inj.sum()), vancj=float((caja * M.DF).sum()), e20=float(o['e20']), treg=float(T[15:25].mean()), evit=float(ev[15:25].mean()))
def compara(nombre, calc, ref):
    global fallas
    linea = [f'{nombre}:'] + [f'{k} {v:,.0f}'.replace(',', '.') for k, v in calc.items()]
    if ref:
        for k, v in calc.items():
            if abs(ref[k] - v) > 0.5: fallas += 1; linea.append(f'DIFIERE {k} publicado {ref[k]:,.0f}'.replace(',', '.'))
    print('  '.join(linea))
for pid in 'ABC':
    compara(pid, mide(PD.evalua(pid)), D['props'][pid]['ind'] if D else None)
print('Resultado:', 'coincide con lo publicado' if D and not fallas else ('sin datos publicados para comparar' if not D else f'{fallas} diferencias'))
sys.exit(1 if fallas else 0)
