# Margen hídrico (año esperado y año seco) y exposición comercial (caña y canales) de una solución.
import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
f = sys.argv[1]; spec, pl, r = cargar(f); preparar(spec); d = simular(pl, detalle=True); R = d['R']; ny = 25
dem = np.array(R['agua_dem'][:ny]); disp = np.array(R['agua_disp'][:ny]); ds = disp_seca(pl, ny)
reg = slice(15, 25); ve = np.array(R['ventas'][:ny])
cana = np.array(d['ing'].get('canap', np.zeros(ny))[:ny]) if 'canap' in d['ing'] else np.zeros(ny)
o = dict(plan=f.split('/')[-1], margen_esperado_min=round(float((disp - dem).min())), margen_seco_min=round(float((np.array(ds[:ny]) - dem).min())),
         dem_reg=round(float(dem[reg].mean())), caña_en_ventas=round(float(cana[reg].sum() / ve[reg].sum()), 3), ventas_reg=round(float(ve[reg].mean())))
print(json.dumps(o)); open('/home/claude/lab/a5/agua_exp.jsonl', 'a').write(json.dumps(o) + '\n')
