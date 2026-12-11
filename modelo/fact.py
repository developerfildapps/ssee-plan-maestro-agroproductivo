import sys, v81
from v81 import *
CAFE5 = {('CAF', 0): 0.5, ('CAF', 1): 0.5, ('CAF', 4): 1.5, ('CAF', 5): 1.5, ('CAF', 6): 1.0}
CAC0 = {('CAC', 1): 0.25, ('CAC', 2): 0.5, ('CAC', 3): 0.5, ('CAC', 4): 0.5}
T = dict(cafe5={**CAFE5, **CAC0}, cac25={**PISO, ('CAC', 5): 0.75}, cac325={**PISO, ('CAC', 5): 0.75, ('CAC', 6): 0.75}, cac3_tarde={**PISO, ('CAC', 8): 0.75, ('CAC', 9): 0.75})
escenario81('central', False)
for k in sys.argv[1:]:
    try:
        pl = optimizar(modelo81(T[k], tlim=25)); print(k, 'factible', flush=True)
    except Exception as ex: print(k, 'NO', str(ex)[:80], flush=True)
