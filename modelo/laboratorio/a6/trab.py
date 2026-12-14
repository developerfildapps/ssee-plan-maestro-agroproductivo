# Disponibilidad laboral de la Orden: mide un plan con distintas personas permanentes equivalentes. Uso: trab.py plan salida [esp]
import sys, json, copy, os; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19'); sys.path.insert(0, '/home/claude/lab/a6')
from motor import *
import bio19, pol
f = sys.argv[1]; out = sys.argv[2]; esp = len(sys.argv) > 3 and sys.argv[3] == 'esp'
spec, pl, r = cargar(f); preparar(spec); G['cal_real'] = True; nd = len(pl['b']['GUR']); bio19.ND = nd
PROG = [7, 7, 7, 10, 13, 16, 19, 22, 25]
ESC = [('7', [7]), ('10', [10]), ('15', [15]), ('18', [18]), ('20', [20]), ('22', [22]), ('25', [25]), ('progresiva', PROG)]
for tag, oy in ESC:
    G['orden_y'] = oy; G['esp_contr'] = esp
    m, d = medir_lab(pl); R = d['R']; reg = slice(15, 25)
    ext_r = pol.iny_res(pl, d, 1, S, G, caja_mensual)
    hp = R['h_pico']; hm = R['jor_contratados'] / 12.0
    o = dict(plan=f.split('/')[-1], esc=tag, esp=esp, ext=round(m['ext']), ext_res=round(ext_r), e20=round(m['e20']), e25=round(m['e25']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 4), sost=m['sost60'],
             pagos_prod=round(float(np.mean(R['jor_contratados'][reg] - R['com_fte'][reg] * 250)) / 250, 1), pagos_com=round(float(np.mean(R['com_fte'][reg])), 1),
             orden=round(float(np.mean(R['jor_hundidos'][reg])) / 250, 1), h_pico_max=round(float(hp[:25].max())), anio_hpico=2027 + int(np.argmax(hp[:25])),
             meses_sobre200=int(sum((d['jm'][y] - np.minimum(d['jm'][y], 1e9)).sum() * 0 for y in range(1))) , esp_jor=round(float(np.mean(R['jor_esp'][reg]))))
    # meses con más de 200 jornales contratados
    cnt = 0
    for y in range(25):
        tot = np.array(d['jm'][y]); py_ = oy[min(y, len(oy) - 1)] * G['jor_anio'] / 12.0
        gen = np.maximum(0.0, tot - (np.array(R['jor_esp'][y]) / 12.0 if esp else 0.0))
        h = tot - np.minimum(gen, py_); cnt += int((h > 200 + 1e-6).sum())
    o['meses_sobre200'] = cnt
    print(json.dumps(o), flush=True); open(out, 'a').write(json.dumps(o) + '\n')
