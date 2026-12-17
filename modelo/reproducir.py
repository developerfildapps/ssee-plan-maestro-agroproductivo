"""Reproduce los indicadores de las estrategias A, B y C y de sus variantes ampliadas con el motor de cálculo y los compara con los datos publicados.
C se arma con su configuración de granjas, núcleo de aves y cría bovina (config_c.py) antes de pasar por el mismo motor.
Las ampliadas activan ampliacion.py solo durante su cálculo; las originales se calculan antes y sin el módulo.
Uso: python3 reproducir.py [ruta a proyecto.json]"""
import os, sys, json
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, 'calculo'))
import modelo as M
np = M.np
publicado = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, '..', 'public', 'data', 'proyecto.json')
D = json.load(open(publicado)) if os.path.exists(publicado) else None
fallas = 0
publicado_a = os.path.join(os.path.dirname(publicado), 'ampliadas.json')
DA = json.load(open(publicado_a)) if os.path.exists(publicado_a) else None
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
    if pid == 'C':
        import config_c
        o = config_c.evalua()
    else:
        o = M.evalua(pid)
    compara(pid, mide(o), D['props'][pid]['ind'] if D else None)
import ampliacion
for pid in 'ABC':
    compara(pid + ' ampliada', mide(ampliacion.evalua(pid)), DA['props'][pid]['ind'] if DA else None)
print('Resultado:', 'coincide con lo publicado' if D and not fallas else ('sin datos publicados para comparar' if not D else f'{fallas} diferencias'))
sys.exit(1 if fallas else 0)
