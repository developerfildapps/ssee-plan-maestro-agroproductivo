import sys, json, copy; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
f, e = sys.argv[1], json.loads(sys.argv[2])
spec, pl0 = L.setup(f, e); _, o0 = L.ev(pl0); K=('ext','e20','vancj','aporte','cob','vaT','emp_com','emp_prod','sost')
print('base', {k:o0[k] for k in K}, flush=True)
def swap(pl, de, a, ha, y0=None):
    pl = copy.deepcopy(pl); b = pl['b']; y1 = next(i for i,x in enumerate(b[de]) if x > 1e-9)
    q = min(ha, b[de][y1]); b[de][y1] -= q; b[a][y1 if y0 is None else y0] += q; return pl
for nom, fn in (('FRU+0.25<-MNI', lambda p: swap(p,'MNI','FRU',0.25)), ('FRU+0.5<-MNI', lambda p: swap(p,'MNI','FRU',0.5)), ('PLA+0.25<-MNI', lambda p: swap(p,'MNI','PLA',0.25)),
                ('PLA+0.5<-MNI', lambda p: swap(p,'MNI','PLA',0.5)), ('FRU+0.25,PLA+0.25<-MNI', lambda p: swap(swap(p,'MNI','FRU',0.25),'MNI','PLA',0.25))):
    p, o = L.ev(fn(pl0)); print(nom, {k:o[k] for k in K}, o['fallas'][:2], flush=True)
com18.P18['camion_libre'] = True
try: C17._MEMO.clear()
except Exception: pass
p, o = L.ev(pl0); print('camion_libre', {k:o[k] for k in K}, o['fallas'][:2], flush=True)
