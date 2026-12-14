"""Coincidencia entre el modelo publicado (public/data/proyecto.json) y la planilla Excel descargable.
Uso: python3 tests/planillas.py  (la planilla debe estar recalculada)."""
import json, sys, pathlib
from openpyxl import load_workbook
R = pathlib.Path(__file__).resolve().parents[1]
D = json.load(open(R / 'public' / 'data' / 'proyecto.json', encoding='utf-8'))
import os
wb = load_workbook(os.environ.get('SSEE_XLSX') or (R / 'public' / 'descargas' / 'SSEE modelo financiero v30.xlsx'), data_only=True)
ok = True
def control(c, t):
    global ok; print('OK  ' if c else 'FALLA', t); ok = ok and c
ws = wb['Resumen']
fil = {ws.cell(r, 1).value: r for r in range(5, 30) if ws.cell(r, 1).value}
for j, i in enumerate(D['orden']):
    r = D['impl'][i]['resumen']
    control(abs(ws.cell(fil['Aporte económico en régimen'], 2 + j).value - r['aporte']) < 5, f"Excel {i}: aporte en régimen igual al publicado ({round(r['aporte'])})")
    control(abs(ws.cell(fil['Efectivo externo máximo'], 2 + j).value - r['ext']) < 1, f"Excel {i}: efectivo externo igual al publicado ({round(r['ext'])})")
    control(ws.cell(fil['Año en que se alcanza el 60 % del gasto de ese año'], 2 + j).value == r['anio60'], f"Excel {i}: año del 60 % igual al publicado")
control(abs(wb['Demografía']['B16'].value - D['meta']['gasto']) < 0.5, 'Excel: gasto de régimen de la hoja Demografía igual al publicado')
ws = wb['Destino de la producción']
sin, dif = [], []
for r in range(1, ws.max_row + 1):
    if ws.cell(r, 12).value is not None and isinstance(ws.cell(r, 12).value, (int, float)) and ws.cell(r, 3).data_type == 'n':   # versión 30: la columna 11 es el sobrante con destino explícito
        sin.append(abs(ws.cell(r, 12).value))
    if ws.cell(r, 1).value == 'Diferencia por redondeo': dif.append(abs(ws.cell(r, 7).value))
control(len(sin) > 40 and max(sin) < 1, f'Excel: ningún producto sin destino en la hoja de destinos ({len(sin)} filas, máximo {max(sin):.2f})')
control(len(dif) == len(D['orden']) and max(dif) < 20, f'Excel: la conciliación por producto reproduce el aporte de cada implementación (diferencia máxima USD {max(dif):.0f} por redondeo a dólares)')
# huerta, frutales y suero (11/12/2026): las fórmulas de la planilla reproducen la facturación y el suero del modelo
ws = wb['Huerta y frutales']
df = [abs(ws.cell(r, 8).value - ws.cell(r, 12).value) for r in range(1, ws.max_row + 1)
      if isinstance(ws.cell(r, 8).value, (int, float)) and isinstance(ws.cell(r, 12).value, (int, float)) and ws.cell(r, 1).value != 'Total']
control(len(df) == len(D['orden']) * len(D['agro']['especies']) and max(df) < 1, f'Excel: la facturación por especie con fórmula coincide con el modelo ({len(df)} filas, diferencia máxima USD {max(df):.2f})')
ws = wb['Suero']
dg = [abs(ws.cell(r, 4).value - ws.cell(r, 17).value) for r in range(1, ws.max_row + 1)
      if isinstance(ws.cell(r, 4).value, (int, float)) and isinstance(ws.cell(r, 17).value, (int, float)) and ws.cell(r, 1).value != 'Total']
neg = [ws.cell(r, 8).value for r in range(1, ws.max_row + 1) if isinstance(ws.cell(r, 8).value, (int, float)) and ws.cell(r, 1).value != 'Total' and isinstance(ws.cell(r, 17).value, (int, float))]
control(len(dg) == len(D['orden']) * len(D['meta']['anios']) and max(dg) < 1 and min(neg) > -1, f'Excel: suero generado = leche − queso y el suero usado no supera el disponible en las implementaciones publicadas ({len(dg)} años)')
# sistema comercial (11/12/2026): la hoja reproduce la plataforma
ws = wb['Sistema comercial']
val = lambda r, c: ws.cell(r, c).value
filas = {(val(r, 1), k): r for k in range(1) for r in range(1, ws.max_row + 1)}
ap = [r for r in range(1, ws.max_row + 1) if val(r, 1) == 'Aporte anual al seminario']
control(len(ap) == len(D['orden']) and all(abs(val(r, 3) - next(f['despues'] for f in D['impl'][i]['antes_comercial'] if f['n'] == 'Aporte anual al seminario')) < 1 and abs(val(r, 4) - (val(r, 3) - val(r, 2))) < 1 for r, i in zip(ap, D['orden'])),
        'Excel: el aporte antes y después del sistema comercial coincide con la plataforma y su diferencia sale por fórmula')
nm = [r for r in range(1, ws.max_row + 1) if val(r, 1) in {f['n'] for f in D['comercial']['matriz']} and isinstance(val(r, 16), str)]
control(len(nm) == len(D['comercial']['matriz']), f"Excel: la matriz de precios tiene los {len(D['comercial']['matriz'])} productos de la plataforma")
tot = [r for r in range(1, ws.max_row + 1) if val(r, 1) == 'Total' and isinstance(val(r, 4), (int, float))]
control(len(tot) >= len(D['orden']) and all(abs(val(r, 4) - sum(x['ing'] for x in D['comercial']['impl'][i]['red'])) < 2 for r, i in zip(tot, D['orden'])), 'Excel: las ventas de la red comercial suman lo publicado en cada implementación')
# versión 19: la hoja Económico recalcula con fórmulas el VAN monetario y el económico del modelo
ws = wb['Económico v19']
ctl = [r for r in range(1, ws.max_row + 1) if ws.cell(r, 1).value == 'Control: VAN económico del modelo a USD 25']
vec = [r for r in range(1, ws.max_row + 1) if ws.cell(r, 1).value == 'VAN económico con el jornal de la Orden']
vmo = [r for r in range(1, ws.max_row + 1) if ws.cell(r, 1).value == 'VAN monetario de la explotación']
control(len(ctl) == len(D['orden']) and all(abs(ws.cell(a, 2).value - ws.cell(b, 2).value) < 25 for a, b in zip(vec, ctl)), 'Excel: el VAN económico con fórmulas coincide con el del modelo en las tres propuestas')
control(all(abs(ws.cell(r, 2).value - D['refin']['auditoria_van'][i]['v19']['van_explotacion']) < 25 for r, i in zip(vmo, D['orden'])), 'Excel: el VAN monetario con fórmulas coincide con el publicado')

# versión 30 (14/12/2026): proyecto definitivo. La planilla reproduce la tabla aprobada y el VAN económico con sus fórmulas
F = D['definitivo']
ws = wb['Definitivo']; fd = {ws.cell(r, 1).value: r for r in range(5, 40) if ws.cell(r, 1).value}
for j, i in enumerate(['A', 'B', 'C']):
    m = F['props'][i]['m']
    control(ws.cell(fd['Efectivo externo con un mes de reserva'], 2 + j).value == m['ext'] and ws.cell(fd['VAN económico (Orden a USD 20, 10 %, 25 años)'], 2 + j).value == m['e20'], f"Excel {i}: efectivo externo y VAN económico de la tabla aprobada")
    control(abs(ws.cell(fd['Cobertura institucional'], 2 + j).value - m['cobT']) < 0.0006 and abs(ws.cell(fd['Empleo remunerado'], 2 + j).value - m['emp']) < 0.051, f"Excel {i}: cobertura institucional y empleo por fórmula iguales a los publicados")
    control(ws.cell(fd['Presupuesto sin comprometer'], 2 + j).value >= 0, f"Excel {i}: el efectivo externo no supera el presupuesto")
ws = wb['VAN económico']
control(all(abs(ws.cell(37, 2 + j).value - F['props'][i]['m']['e20']) < 1 for j, i in enumerate(['A', 'B', 'C'])), 'Excel: el VAN económico con fórmulas reproduce el publicado con el jornal de la Orden en USD 20')
ws = wb['Transferencias']; reg = [r for r in range(1, ws.max_row + 1) if ws.cell(r, 1).value == 'Régimen 2042 a 2051']
control(len(reg) == 3 and all(abs(ws.cell(r, 4).value - F['props'][i]['m']['treg']) < 1 and abs(ws.cell(r, 5).value - F['props'][i]['m']['evit']) < 1 for r, i in zip(reg, ['A', 'B', 'C'])), 'Excel: las transferencias y el autoconsumo de régimen por fórmula son los publicados')
ws = wb['Robustez v30']; esc = {ws.cell(r, 1).value: r for r in range(5, ws.max_row + 1)}
control(all(ws.cell(esc[e['n']], 3).value == F['robustez']['filas']['A'][e['id']]['ext'] for e in F['robustez']['escenarios']), 'Excel: los 27 escenarios de A coinciden con la plataforma')
print('RESULTADO', 'OK' if ok else 'FALLA'); sys.exit(0 if ok else 1)
