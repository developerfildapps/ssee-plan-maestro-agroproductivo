"""Compara la planilla publicada con los datos de la plataforma. Requiere la planilla recalculada (valores en caché)."""
import json, os, sys
from openpyxl import load_workbook
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(R, 'public', 'data', 'proyecto.json')))
wb = load_workbook(os.path.join(R, 'public', 'descargas', 'Plan Maestro Agroproductivo modelo financiero.xlsx'), data_only=True)
n = fallas = 0
def ok(c, m):
    global n, fallas
    n += 1
    if not c: fallas += 1; print('FALLA', m)
ws = wb['Resumen']; K = {'Efectivo externo necesario': 'ext', 'Capital sin comprometer': 'sin_comprometer', 'VAN monetario de la explotación': 'vancj', 'VAN económico': 'e20',
     'Beneficio institucional neto descontado': 'bind', 'Transferencia anual en régimen': 'treg', 'Cobertura del gasto en régimen': 'cobT', 'Cobertura acumulada 2027-2041': 'cob41',
     'TIR monetaria institucional': 'tir_mon', 'TIR institucional con autoconsumo': 'tir_inst', 'Empleo contratado (puestos)': 'emp'}
for r in range(5, 30):
    k = K.get(ws.cell(r, 1).value)
    if not k: continue
    for j, p in enumerate('ABC', 2):
        v = ws.cell(r, j).value; ok(isinstance(v, (int, float)) and abs(v - D['props'][p]['ind'][k]) < 1e-6 * max(1, abs(v)), f'Resumen {k} {p}: {v}')
for p in 'ABC':
    ws = wb['Flujo ' + p]
    for r in range(1, ws.max_row + 1):
        d = ws.cell(r, 4).value
        if ws.cell(r, 3).font and isinstance(d, (int, float)) and isinstance(ws.cell(r, 2).value, (int, float)) and isinstance(ws.cell(r, 3).value, (int, float)):
            ok(abs(d) < 1e-6 * max(1, abs(ws.cell(r, 3).value)), f'Flujo {p} fila {r} {ws.cell(r, 1).value}: diferencia {d}')
for p in 'ABC':
    ws = wb['Flujo ' + p]; fm = next(r for r in range(1, ws.max_row + 1) if ws.cell(r, 1).value == 'Diferencia con el flujo anual')
    for j in range(25): v = ws.cell(fm, 3 + j).value; ok(isinstance(v, (int, float)) and abs(v) < 0.01, f'Flujo {p} {2027 + j}: el flujo anual difiere de la suma de sus meses en {v}')
RS = D['escenarios']['resumen']
ws = wb['Escenarios']; ok([ws.cell(ws.max_row, c).value for c in (9, 15, 21, 27)] == [RS[v]['cumplen_todos'] for v in ('A', 'B', 'C', 'A200')], 'conteo de escenarios')
print(f'{n - fallas} de {n} controles de la planilla pasan'); sys.exit(1 if fallas else 0)
