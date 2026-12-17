"""Genera la planilla del Plan Maestro a partir de public/data/proyecto.json. Uso: python3 scripts/excel.py <salida.xlsx>"""
import json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.comments import Comment
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(RAIZ, 'public', 'data', 'proyecto.json')))
P = D['props']; AN = list(range(2027, 2052)); NY = 25
F = 'Arial'
fT = Font(name=F, size=14, bold=True, color='1F3D2B'); fH = Font(name=F, size=10, bold=True, color='FFFFFF'); fB = Font(name=F, size=10); fBold = Font(name=F, size=10, bold=True)
fIn = Font(name=F, size=10, color='0000FF'); fLink = Font(name=F, size=10, color='008000'); fNota = Font(name=F, size=9, italic=True, color='5A574E')
hdr = PatternFill('solid', fgColor='1F3D2B'); sub = PatternFill('solid', fgColor='EFE9DC'); amar = PatternFill('solid', fgColor='FFFF00'); gantt = PatternFill('solid', fgColor='5F6F2E'); gcond = PatternFill('solid', fgColor='A87F2A')
USD = '#,##0;(#,##0);-'; PCT = '0.0%;(0.0%);-'; NUM1 = '#,##0.0;(#,##0.0);-'
wb = Workbook()
def hoja(nombre, titulo, nota=None):
    ws = wb.create_sheet(nombre); ws['A1'] = titulo; ws['A1'].font = fT
    if nota: ws['A2'] = nota; ws['A2'].font = fNota
    ws.sheet_view.showGridLines = False; return ws
def cab(ws, fila, textos, col=1):
    for j, t in enumerate(textos):
        c = ws.cell(fila, col + j, t); c.font = fH; c.fill = hdr; c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center' if j else 'left')
def anchos(ws, a):
    for k, v in a.items(): ws.column_dimensions[k].width = v
def celda(ws, f, c, v, fmt=None, font=fB):
    x = ws.cell(f, c, v); x.font = font
    if fmt: x.number_format = fmt
    return x

# ---------------- Léame
ws = wb.active; ws.title = 'Léame'; ws.sheet_view.showGridLines = False
ws['A1'] = 'Plan Maestro Agroproductivo · Seminario de Pedro Pablo Gómez · Orden de San Elías'; ws['A1'].font = fT
txt = ['Planilla de cálculo del plan. Diciembre de 2026. USD constantes. Tasa de descuento editable en la hoja Supuestos.',
       'Las cifras son proyecciones del modelo del proyecto, no resultados obtenidos.', '',
       'Convención de colores: texto azul, dato del modelo o supuesto editable; texto negro, fórmula; texto verde, vínculo a otra hoja; fondo amarillo, supuesto principal.',
       'Las hojas Flujo A, Flujo B y Flujo C recalculan excedente, flujo, cobertura, VAN, beneficio institucional y TIR con fórmulas a partir de las series del modelo.',
       'La hoja Resumen compara esas fórmulas con los indicadores del modelo en la columna de control.', '',
       'Hojas:', 'Supuestos: tasa de descuento, jornal, presupuestos y gasto.', 'Resumen: indicadores de las tres estrategias y diferencias de A a B y de A a C.',
       'Flujo A, Flujo B, Flujo C: series anuales 2027-2051 con fórmulas.', 'Caja mensual: los 300 meses de cada estrategia.', 'Obras y calendario: obras, costos, condiciones y diagrama de Gantt.',
       'Actividades: fichas con parámetros y escala por estrategia.', 'Animales C: rodeo bovino, granja porcina y núcleo de aves de la estrategia C.', 'Productos 2051: balance físico de un año de régimen.', 'Escenarios: los 23 escenarios adversos.',
       'Guadua: sensibilidad de rendimiento y maduración.', 'Territorio y sensibilidades: hectáreas en uso, sensibilidades del maní, el café, el cacao y el jornal, y supuestos del bloque norte.', 'Validaciones: matriz por etapa.', 'Riesgos: matriz de riesgos y manejo.', 'Diccionario: definición y cálculo de cada indicador.',
       '', 'Plataforma: https://developerfildapps.github.io/ssee-plan-maestro-agroproductivo/']
for i, t in enumerate(txt, 3): ws.cell(i, 1, t).font = fB
ws.column_dimensions['A'].width = 130

# ---------------- Supuestos
ws = hoja('Supuestos', 'Supuestos editables', 'Cambiar la tasa recalcula VAN y beneficio institucional en las hojas de flujo. Los indicadores del modelo no cambian.')
cab(ws, 4, ['Supuesto', 'Valor', 'Unidad', 'Fuente'])
SUP = [('Tasa de descuento', D['meta']['tasa'], '% anual', 'Criterio del proyecto', PCT), ('Jornal contratado y valoración del trabajo de la Orden', D['meta']['jornal'], 'USD por jornal', 'Dato de la Orden', USD),
       ('Jornales de la Orden por año', D['meta']['jornales_orden'], 'jornales', 'Decisión de la Orden', USD), ('Presupuesto autorizado A', P['A']['tope'], 'USD', 'Estrategia A', USD),
       ('Presupuesto autorizado B', P['B']['tope'], 'USD', 'Estrategia B', USD), ('Presupuesto autorizado C', P['C']['tope'], 'USD', 'Estrategia C', USD),
       ('Tarifa de faena porcina (supuesto, no cotización)', D['meta']['camal']['tarifa'], 'USD por cerdo', 'Hipótesis del modelo; sensibilidad de USD 3 a USD 13,35', '0.00'),
       ('Precio de la caña preservada, central', D['guadua']['modelo']['precio'], 'USD por caña', 'Validación comercial informada por la Orden, sin contrato', '0.00')]
for i, (n, v, u, fu, fm) in enumerate(SUP, 5):
    celda(ws, i, 1, n); x = celda(ws, i, 2, v, fm, fIn); celda(ws, i, 3, u); celda(ws, i, 4, fu)
    if i in (5, 11, 12): x.fill = amar
r0 = 5 + len(SUP) + 1
celda(ws, r0, 1, 'Supuestos del caso central', font=fBold); cab(ws, r0 + 1, ['Supuesto', 'Valor', 'Certidumbre', 'Fuente'])
for i, x in enumerate(D['parametros'], r0 + 2):
    celda(ws, i, 1, x['n']); celda(ws, i, 2, x['v'], font=fIn); celda(ws, i, 3, D['certidumbre'].get(x['cert'], x['cert'])); celda(ws, i, 4, x['fuente'])
anchos(ws, {'A': 52, 'B': 46, 'C': 30, 'D': 60})
TASA = "Supuestos!$B$5"

# ---------------- Flujos
SER = [('ventas', 'Facturación'), ('costos', 'Costos directos'), ('mano_obra', 'Mano de obra contratada'), ('estructura', 'Estructura y coordinación'), ('camal', 'Faena porcina contratada'),
       ('EXC', 'Excedente operativo'), ('reposicion', 'Reposición'), ('capital_trabajo', 'Capital de trabajo'), ('inversion', 'Inversión pagada en el año'), ('FLU', 'Flujo monetario de la explotación'), ('MES', 'Suma de los doce meses de la caja mensual'), ('DIFM', 'Diferencia con el flujo anual'),
       ('aporte_externo', 'Aporte de la Orden'), ('ACU', 'Aporte acumulado de la Orden'), ('transferencia', 'Transferencia al seminario'), ('autoconsumo', 'Autoconsumo'), ('gasto', 'Gasto del seminario'),
       ('COB', 'Cobertura del gasto'), ('INST', 'Transferencia + autoconsumo − aporte'), ('DF', 'Factor de descuento'), ('reserva', 'Reserva operativa'), ('fondo_reposicion', 'Fondo de reposición'),
       ('saldo', 'Saldo de caja al cierre'), ('empleo', 'Puestos contratados'), ('jornales_orden', 'Jornales de la Orden'), ('cana_cosecha', 'Cañas cosechadas'), ('cana_obra', 'Cañas usadas en obras propias'),
       ('inversion_puesta_en_marcha', 'Inversión por año de puesta en marcha (presupuesto, no es caja)')]
FILA = {k: 5 + i for i, (k, _) in enumerate(SER)}
c0 = 3; cR = c0 + NY; cT = cR + 1
for p in 'ABC':
    ws = hoja('Flujo ' + p, f'Flujo anual, estrategia {p} · {P[p]["nombre"]}', 'USD constantes, por año calendario. La inversión cuenta en el año en que se paga; la fila final la muestra por año de puesta en marcha como presupuesto. Azul: serie del modelo. Negro: fórmula.' + (' C incluye la cría bovina del lote anexado de 11 ha.' if p == 'C' else ''))
    cab(ws, 4, ['Concepto', 'Unidad'] + [str(a) for a in AN] + ['Régimen 2042-2051', 'Total 2027-2051'])
    a = P[p]['anual']
    for k, n in SER:
        f = FILA[k]; celda(ws, f, 1, n, font=fBold if k in ('EXC', 'FLU', 'COB', 'INST') else fB)
        celda(ws, f, 2, '%' if k == 'COB' else 'puestos' if k == 'empleo' else 'jornales' if k == 'jornales_orden' else 'cañas' if k.startswith('cana') else 'factor' if k == 'DF' else 'USD')
        for j in range(NY):
            c = c0 + j; L = CL(c); R = lambda kk: f'{L}{FILA[kk]}'
            if k == 'EXC': v, fm, ft = f'={R("ventas")}-{R("costos")}-{R("mano_obra")}-{R("estructura")}-{R("camal")}', USD, fB
            elif k == 'FLU': v, fm, ft = f'={R("EXC")}-{R("reposicion")}-{R("capital_trabajo")}-{R("inversion")}', USD, fB
            elif k == 'ACU': v, fm, ft = (f'={R("aporte_externo")}' if j == 0 else f'={CL(c - 1)}{f}+{R("aporte_externo")}'), USD, fB
            elif k == 'COB': v, fm, ft = f'=IF({R("gasto")}=0,0,({R("transferencia")}+{R("autoconsumo")})/{R("gasto")})', PCT, fB
            elif k == 'INST': v, fm, ft = f'={R("transferencia")}+{R("autoconsumo")}-{R("aporte_externo")}', USD, fB
            elif k == 'DF': v, fm, ft = f'=1/(1+{TASA})^{j + 1}', '0.0000', fB
            elif k == 'MES': v, fm, ft = f"=SUMIF('Caja mensual'!$B$5:$B$304,{AN[j]},'Caja mensual'!${CL(3 + 4 * 'ABC'.index(p))}$5:${CL(3 + 4 * 'ABC'.index(p))}$304)", USD, fLink
            elif k == 'DIFM': v, fm, ft = f'={R("FLU")}-{R("MES")}', USD, fB
            else: v, fm, ft = float(a[k][j]), (NUM1 if k == 'empleo' else USD), fIn
            celda(ws, f, c, v, fm, ft)
        Lr0, Lr1, Lt0, Lt1 = CL(c0 + 15), CL(c0 + 24), CL(c0), CL(c0 + 24)
        if k not in ('DF', 'ACU', 'MES', 'DIFM'):
            celda(ws, f, cR, f'=AVERAGE({Lr0}{f}:{Lr1}{f})', PCT if k == 'COB' else (NUM1 if k == 'empleo' else USD))
            if k not in ('COB', 'empleo', 'reserva', 'fondo_reposicion', 'saldo'): celda(ws, f, cT, f'=SUM({Lt0}{f}:{Lt1}{f})', USD)
    fi = max(FILA.values()) + 2; rg = lambda k: f'{CL(c0)}{FILA[k]}:{CL(c0 + 24)}{FILA[k]}'
    IND = [('ext', 'Efectivo externo (suma de aportes)', f'=SUM({rg("aporte_externo")})', USD), ('sin', 'Capital sin comprometer', f'=Supuestos!$B${8 + "ABC".index(p)}-B{fi + 1}', USD),
           ('vancj', 'VAN monetario de la explotación', f'=SUMPRODUCT({rg("FLU")},{rg("DF")})', USD), ('bind', 'Beneficio institucional neto descontado', f'=SUMPRODUCT({rg("INST")},{rg("DF")})', USD),
           ('treg', 'Transferencia anual en régimen', f'={CL(cR)}{FILA["transferencia"]}', USD), ('evit', 'Autoconsumo anual en régimen', f'={CL(cR)}{FILA["autoconsumo"]}', USD),
           ('cobT', 'Cobertura del gasto en régimen', f'={CL(cR)}{FILA["COB"]}', PCT),
           ('cob41', 'Cobertura acumulada 2027-2041', f'=(SUM({CL(c0)}{FILA["transferencia"]}:{CL(c0 + 14)}{FILA["transferencia"]})+SUM({CL(c0)}{FILA["autoconsumo"]}:{CL(c0 + 14)}{FILA["autoconsumo"]}))/SUM({CL(c0)}{FILA["gasto"]}:{CL(c0 + 14)}{FILA["gasto"]})', PCT),
           ('cob51', 'Cobertura acumulada 2027-2051', f'=(SUM({rg("transferencia")})+SUM({rg("autoconsumo")}))/SUM({rg("gasto")})', PCT),
           ('tir_inst', 'TIR institucional con autoconsumo', f'=IRR({rg("INST")})', PCT)]
    celda(ws, fi, 1, 'Indicadores calculados con fórmulas', font=fBold); celda(ws, fi, 3, 'Modelo', font=fBold); celda(ws, fi, 4, 'Diferencia', font=fBold)
    MOD = dict(P[p]['ind']); MOD['sin'] = MOD['sin_comprometer']
    for i, (k, n, fo, fm) in enumerate(IND, fi + 1):
        celda(ws, i, 1, n); celda(ws, i, 2, fo, fm); celda(ws, i, 3, float(MOD[k]), fm, fIn); celda(ws, i, 4, f'=B{i}-C{i}', fm if fm == USD else '0.000%')
    celda(ws, fi + len(IND) + 1, 1, 'La TIR monetaria institucional usa transferencia − aporte. La diferencia debe ser cero salvo redondeo; cambiar la tasa cambia VAN y beneficio, no la columna Modelo.', font=fNota)
    ws.freeze_panes = 'C5'; anchos(ws, {'A': 40, 'B': 16}); [anchos(ws, {CL(c): 11}) for c in range(c0, cT + 1)]

# ---------------- Resumen
ws = hoja('Resumen', 'Indicadores de las tres estrategias', 'Caso central. Régimen: promedio 2042-2051. Las celdas verdes vienen de las hojas de flujo.')
cab(ws, 4, ['Indicador'] + [f'{p} · {P[p]["nombre"]}' for p in 'ABC'])
FIL = [('Presupuesto autorizado', 'tope', USD), ('Efectivo externo necesario', 'ext', USD), ('Capital sin comprometer', 'sin_comprometer', USD), ('VAN monetario de la explotación', 'vancj', USD),
       ('VAN económico', 'e20', USD), ('Beneficio institucional neto descontado', 'bind', USD), ('Transferencia anual en régimen', 'treg', USD), ('Autoconsumo anual en régimen', 'evit', USD),
       ('Cobertura del gasto en régimen', 'cobT', PCT), ('Cobertura acumulada 2027-2041', 'cob41', PCT), ('Cobertura acumulada 2027-2051', 'cob51', PCT), ('Transferencias acumuladas 2027-2041', 'T41', USD),
       ('Transferencias acumuladas 2027-2051', 'T51', USD), ('Autoconsumo acumulado 2027-2051', 'ev51', USD), ('Primera transferencia', 'prim', '0'), ('Transferencias sostenidas desde', 'prims', '0'),
       ('Maduración', 'madur', '0'), ('TIR monetaria institucional', 'tir_mon', PCT), ('TIR institucional con autoconsumo', 'tir_inst', PCT), ('TIR de la explotación', 'tir_explotacion', PCT), ('Empleo contratado (puestos)', 'emp', NUM1)]
VINC = {'ext': 0, 'sin_comprometer': 1, 'vancj': 2, 'bind': 3, 'treg': 4, 'evit': 5, 'cobT': 6, 'cob41': 7, 'cob51': 8}
fi = max(FILA.values()) + 2
for i, (n, k, fm) in enumerate(FIL, 5):
    celda(ws, i, 1, n)
    for j, p in enumerate('ABC', 2):
        if k == 'tope': celda(ws, i, j, f'=Supuestos!B{8 + j - 2}', fm, fLink)
        elif k in VINC: celda(ws, i, j, f"='Flujo {p}'!B{fi + 1 + VINC[k]}", fm, fLink)
        else: celda(ws, i, j, float(P[p]['ind'][k]) if k not in ('prim', 'prims', 'madur') else int(P[p]['ind'][k]), fm, fIn)
i += 2; celda(ws, i, 1, 'De A a B', font=fBold); cab(ws, i + 1, ['Diferencia', 'Valor'])
BA = D['comparacion']['BA']
for r, (n, fo, fm) in enumerate([('Efectivo externo adicional', '=C6-B6', USD), ('Transferencia anual adicional en régimen', '=C11-B11', USD), ('Puestos adicionales', '=C25-B25', NUM1),
                                 ('Cobertura de régimen, puntos', '=(C13-B13)*100', NUM1), ('Beneficio institucional neto descontado', '=C10-B10', USD), ('VAN económico', '=C9-B9', USD),
                                 ('VAN monetario', '=C8-B8', USD), ('Rentabilidad incremental, en dinero (modelo)', float(BA['tir_mon']), PCT), ('Rentabilidad incremental, con autoconsumo (modelo)', float(BA['tir_inst']), PCT),
                                 ('Hectáreas en uso, diferencia', float(D['territorio']['uso']['B']['usada'] - D['territorio']['uso']['A']['usada']), '0.00'),
                                 ('Escenarios adversos superados, de 23', f"{D['escenarios']['resumen']['A']['cumplen_todos']} → {D['escenarios']['resumen']['B']['cumplen_todos']}", None)], i + 2):
    celda(ws, r, 1, n); celda(ws, r, 2, fo, fm, fIn if isinstance(fo, float) else fB)
i = r + 2; celda(ws, i, 1, 'De A a C', font=fBold); cab(ws, i + 1, ['Diferencia', 'Valor'])
for r, (n, fo, fm) in enumerate([('Efectivo externo adicional', '=D6-B6', USD), ('Transferencia anual en régimen', '=D11-B11', USD), ('Puestos adicionales', '=D25-B25', NUM1),
                                 ('Cobertura de régimen, puntos', '=(D13-B13)*100', NUM1), ('Cobertura acumulada 2027-2041, puntos', '=(D14-B14)*100', NUM1), ('Beneficio institucional neto descontado', '=D10-B10', USD), ('VAN económico', '=D9-B9', USD),
                                 ('VAN monetario', '=D8-B8', USD), ('Rentabilidad incremental', 'no se puede calcular: en el horizonte, el ingreso adicional de la Orden no devuelve su aporte adicional', None),
                                 ('Hectáreas en uso, diferencia', float(D['territorio']['uso']['C']['usada'] - D['territorio']['uso']['A']['usada']), '0.00'),
                                 ('Escenarios adversos superados, de 23', f"{D['escenarios']['resumen']['A']['cumplen_todos']} → {D['escenarios']['resumen']['C']['cumplen_todos']}", None)], i + 2):
    celda(ws, r, 1, n); celda(ws, r, 2, fo, fm, fB)
anchos(ws, {'A': 46, 'B': 26, 'C': 26, 'D': 26})
wb.move_sheet('Resumen', offset=-(len(wb.sheetnames) - 2))

# ---------------- Caja mensual
ws = hoja('Caja mensual', 'Caja mensual de las tres estrategias, 2027-2051', 'El flujo del mes no incluye la transferencia de diciembre. Saldo al cierre de cada mes. La suma de los doce meses de cada año es el flujo anual de las hojas Flujo A, B y C.')
cab(ws, 4, ['Mes', 'Año'] + [f'{p} · {t}' for p in 'ABC' for t in ('Flujo', 'Aporte', 'Saldo', 'Reserva')])
for m in range(300):
    f = 5 + m; celda(ws, f, 1, m % 12 + 1, '0'); celda(ws, f, 2, 2027 + m // 12, '0')
    for j, p in enumerate('ABC'):
        M = P[p]['mensual']
        for q, k in enumerate(('flujo', 'aporte', 'saldo', 'reserva')): celda(ws, f, 3 + 4 * j + q, float(M[k][m]), USD, fIn)
f = 305; celda(ws, f, 1, 'Total', font=fBold)
for c in range(3, 15, 4): celda(ws, f, c, f'=SUM({CL(c)}5:{CL(c)}304)', USD); celda(ws, f, c + 1, f'=SUM({CL(c + 1)}5:{CL(c + 1)}304)', USD)
ws.freeze_panes = 'C5'; anchos(ws, {'A': 7, 'B': 7}); [anchos(ws, {CL(c): 12}) for c in range(3, 15)]

# ---------------- Obras y calendario
ws = hoja('Obras y calendario', 'Obras, inversiones y calendario por estrategia', 'Verde: incluida. Ocre: condicionada a la regla de crecimiento, a la validación de la guadua o a la verificación de la ubicación.')
f = 4
for p in 'ABC':
    celda(ws, f, 1, f'Estrategia {p}', font=fBold); f += 1
    cab(ws, f, ['Obra o actividad', 'Puesta en marcha', 'Costo (USD)', 'Condición', 'Pago'] + [str(a) for a in AN]); f += 1
    for o in sorted(P[p]['obras'], key=lambda o: o['anio']):
        celda(ws, f, 1, o['n']); celda(ws, f, 2, o['anio'], '0'); celda(ws, f, 3, o['costo'] if o['costo'] else 'en costos comerciales', USD, fIn); celda(ws, f, 4, o['condicion'] or 'Sin condición'); celda(ws, f, 5, o.get('pago') or 'sin dato')
        ws.cell(f, 6 + o['anio'] - 2027).fill = gcond if o['condicion'] else gantt; f += 1
    celda(ws, f, 1, 'Total de obras', font=fBold); celda(ws, f, 3, f'=SUM(C{f - len(P[p]["obras"])}:C{f - 1})', USD); f += 1
    for k, x in sorted(P[p]['actividades'].items(), key=lambda kv: kv[1]['inicio']):
        if x['nivel_reg'] <= 1e-6: continue
        cond = k in ('POC', 'CEC', 'CEK', 'CHP', 'CRP')
        celda(ws, f, 1, 'Actividad: ' + D['actividades_def'][k]['n']); celda(ws, f, 2, x['inicio'], '0'); celda(ws, f, 4, ('Regla de decisión de fines de 2027' if p == 'C' else 'Regla de crecimiento condicionado de 2036') if cond else 'Incluida')
        for y in range(x['inicio'], 2052): ws.cell(f, 6 + y - 2027).fill = gcond if cond else gantt
        f += 1
    f += 2
# pagos mensuales de las obras propias de C
celda(ws, f, 1, 'Estrategia C: pagos mes por mes de las obras del lote anexado, la incubadora y el freezer', font=fBold); f += 1
cab(ws, f, ['Obra', 'Mes de pago', 'Pago (USD)', 'Fase', 'En uso desde']); f += 1
f0 = f
for mes, txt, o, fz in sorted(((x['mes'], x['mes_txt'], o, x) for o in P['C']['obras'] if o.get('fases') for x in o['fases']), key=lambda z: z[0]):
    celda(ws, f, 1, o['n']); celda(ws, f, 2, txt); celda(ws, f, 3, fz['monto'], USD, fIn); celda(ws, f, 4, fz['fase']); celda(ws, f, 5, o.get('puesta_en_marcha') or str(o['anio'])); f += 1
celda(ws, f, 1, 'Total', font=fBold); celda(ws, f, 3, f'=SUM(C{f0}:C{f - 1})', USD); f += 1
celda(ws, f, 1, 'Cada monto se reparte en partes iguales entre sus meses de pago. La subdivisión en potreros se paga en 2034 y se pone en marcha en 2035.', font=fNota); f += 2
anchos(ws, {'A': 62, 'B': 10, 'C': 14, 'D': 50, 'E': 26}); [anchos(ws, {CL(c): 5.5}) for c in range(6, 31)]; ws.freeze_panes = 'F4'

# ---------------- Actividades
ws = hoja('Actividades', 'Fichas de actividades', 'Parámetros por unidad del modelo y escala en régimen de cada estrategia.')
cab(ws, 4, ['Código', 'Actividad', 'Grupo', 'Unidad', 'Ubicación', 'Inversión por unidad', 'Costo por unidad y año', 'Jornales por unidad', 'Agua (m³ por mes)', 'Escala A', 'Inicio A', 'Escala B', 'Inicio B', 'Escala C', 'Inicio C'])
for i, (k, a) in enumerate(sorted(D['actividades_def'].items(), key=lambda kv: kv[1]['grupo']), 5):
    xs = [P[p]['actividades'].get(k) for p in 'ABC']
    vals = [k, a['n'], a['grupo'], a['u'], a['ubicacion'] or '', a['inv'], a['costo'], a['jor'], a['agua']] + [v for x in xs for v in (x['nivel_reg'] if x else 0, x['inicio'] if x and x['nivel_reg'] > 0 else '')]
    for j, v in enumerate(vals, 1): celda(ws, i, j, v, (USD if j in (6, 7) else NUM1 if j in (8, 9, 10, 12, 14) else '0' if j in (11, 13, 15) else None), fIn if j >= 6 else fB)
celda(ws, i + 2, 1, 'En las actividades propias de C (cerdos con reproducción propia, aves de doble propósito y cría bovina) inversión, costo y jornales por unidad son promedios de régimen.', font=fNota)
anchos(ws, {'A': 8, 'B': 52, 'C': 16, 'D': 22, 'E': 46, 'F': 12, 'G': 12, 'H': 11, 'I': 11, 'J': 11, 'K': 9, 'L': 11, 'M': 9, 'N': 11, 'O': 9})

# ---------------- Animales de C
ws = hoja('Animales C', 'Rodeo bovino, granja porcina y núcleo de aves de la estrategia C', 'Cabezas: promedios del modelo al cierre de cada año. Carne vacuna en kilos aprovechables. El lote anexado de 11 ha no tiene relevamiento.')
RO = P['C']['rodeo']; CG = P['C']['granjas']
cab(ws, 4, ['Año', 'Bovinos al inicio', 'Vacas', 'Nacimientos', 'Muertes', 'Retenidas', 'Faenados para la casa', 'Vendidos', 'Bovinos al cierre', 'Carga (UA)', 'Capacidad del lote (UA)', 'Carne vacuna propia (kg)', 'Consumo de la casa (kg)', 'Parte propia',
            'Madres porcinas', 'Destetados', 'Cerdos terminados', 'Cerdo vendido en pie (kg)', 'Cerdo en canal (kg)', 'Gallinas', 'Huevos para la casa (cubetas)'])
for j, t in enumerate(RO['tabla']):
    r = 5 + j
    vals = [(t['anio'], '0'), (t['stock_inicial'], NUM1), (t['vacas'], NUM1), (t['nacimientos'], NUM1), (t['muertes'], NUM1), (t['retenidas'], NUM1), (t['casa'], NUM1), (t['vendidos'], NUM1), (t['stock_final'], NUM1),
            (t['uba'], NUM1), (t['capacidad'], NUM1), (RO['carne_kg'][j], USD), (RO['demanda_kg'][j], USD), (f'=IF(M{r}=0,0,L{r}/M{r})', PCT),
            (CG['cerdos']['madres'][j], NUM1), (CG['cerdos']['destetados'][j], USD), (CG['cerdos']['faenados'][j], USD), (CG['cerdos']['kg_pie'][j], USD), (CG['cerdos']['kg_canal'][j], USD), (CG['aves']['gallinas'][j], NUM1), (CG['aves']['huevos_mesa_cubetas'][j], USD)]
    for c, (v, fm) in enumerate(vals, 1): celda(ws, r, c, float(v) if isinstance(v, (int, float)) and c > 1 else v, fm, fB if isinstance(v, str) else fIn)
r = 5 + len(RO['tabla']) + 1
celda(ws, r, 1, 'Carne vacuna propia, 2037-2051', font=fBold); celda(ws, r, 12, f'=SUM(L15:L29)/SUM(M15:M29)', PCT); celda(ws, r, 13, float(RO['auto_37_51']), PCT, fIn); celda(ws, r, 14, 'modelo', font=fNota)
anchos(ws, {'A': 8}); [anchos(ws, {CL(c): 13}) for c in range(2, 22)]; ws.freeze_panes = 'B5'

# ---------------- Productos 2051
ws = hoja('Productos 2051', 'Destino de la producción en 2051, un año de régimen', 'Producción neta: el cerdo, el maní en cáscara y la caña rolliza se muestran netos de lo que pasa a chorizo, maní tostado y caña preservada.')
f = 4
for p in 'ABC':
    celda(ws, f, 1, f'Estrategia {p}', font=fBold); f += 1
    cab(ws, f, ['Producto', 'Unidad', 'Producción neta', 'Comedor', 'Venta', 'Uso interno o sin destino', 'Merma', 'Control', 'Facturación (USD)']); f += 1; f0 = f
    for k, v in P[p]['productos'].items():
        if v['produccion'][24] < 0.5: continue
        d = D['productos_def'].get(k, {'n': k, 'u': ''})
        celda(ws, f, 1, d['n']); celda(ws, f, 2, d.get('u_txt') or d['u'])
        for j, kk in enumerate(('produccion', 'autoconsumo', 'venta'), 3): celda(ws, f, j, float(v[kk][24]), USD, fIn)
        celda(ws, f, 6, float(v['uso_interno'][24] + v['sobrante'][24]), USD, fIn); celda(ws, f, 7, float(v['residuo'][24]), USD, fIn)
        celda(ws, f, 8, f'=C{f}-D{f}-E{f}-F{f}-G{f}', USD); celda(ws, f, 9, float(v['ingreso'][24]), USD, fIn); f += 1
    celda(ws, f, 1, 'Total facturado', font=fBold); celda(ws, f, 9, f'=SUM(I{f0}:I{f - 1})', USD); f += 3
anchos(ws, {'A': 36, 'B': 24, 'C': 14, 'D': 12, 'E': 12, 'F': 14, 'G': 10, 'H': 10, 'I': 16})

# ---------------- Escenarios
ws = hoja('Escenarios', 'Los 23 escenarios adversos', 'Plan adaptativo: en A y B la regla de crecimiento decide antes de julio de 2036 con lo observable a esa fecha; en C decide a fines de 2027 y solo conoce el régimen tributario y las validaciones de 2027. Los escenarios no son probabilidades.')
VAR = [('A', 'A'), ('B', 'B'), ('C', 'C'), ('A200', 'A con USD 200.000')]
cab(ws, 4, ['Escenario', 'Grupo', 'Observable antes de 2036'] + [f'{n} · {t}' for _, n in VAR for t in ('Decisión de la regla', 'Efectivo externo', 'VAN económico', 'Transferencia de régimen', 'Cobertura', 'Cumple todo')])
E = D['escenarios']; fl = [{'k': 'central', 'nombre': 'Caso central', 'grupo_n': '', 'observable': True}] + E['lista']
for i, e in enumerate(fl, 5):
    celda(ws, i, 1, e['nombre']); celda(ws, i, 2, e['grupo_n']); celda(ws, i, 3, 'sí' if e['observable'] else 'no')
    for j, (k, _) in enumerate(VAR):
        x = E['resultados'][k][e['k']]; ad = x['adaptativa']; c = 4 + 6 * j
        celda(ws, i, c, x['decision'].split(':')[0]); celda(ws, i, c + 1, ad['ext'], USD, fIn); celda(ws, i, c + 2, ad['e20'], USD, fIn); celda(ws, i, c + 3, ad['treg'], USD, fIn); celda(ws, i, c + 4, ad['cobT'], PCT, fIn)
        celda(ws, i, c + 5, 'sí' if all(x['criterios'].values()) else 'no')
f = 5 + len(fl) + 1; celda(ws, f, 1, 'Escenarios que cumplen todos los criterios', font=fBold)
for j, (k, _) in enumerate(VAR): celda(ws, f, 4 + 6 * j + 5, f'=COUNTIF({CL(4 + 6 * j + 5)}6:{CL(4 + 6 * j + 5)}{4 + len(fl)},"sí")', '0')
anchos(ws, {'A': 46, 'B': 18, 'C': 12}); [anchos(ws, {CL(c): 13}) for c in range(4, 28)]; ws.freeze_panes = 'D5'

# ---------------- Guadua
ws = hoja('Guadua', 'Sensibilidad de la guadua con el plan fijo', f'Precio central USD {D["guadua"]["modelo"]["precio"]:.0f} por caña preservada. {D["guadua"]["precio"]["comprador"]}.')
cab(ws, 4, ['Estrategia', 'Rendimiento', 'Maduración', 'Efectivo externo', 'VAN económico', 'Transferencia de régimen', 'Cobertura de régimen', 'Primera transferencia', 'Supera el presupuesto'])
for i, g in enumerate(D['guadua']['grilla'], 5):
    celda(ws, i, 1, g['propuesta']); celda(ws, i, 2, g['rendimiento'], '0%', fIn); celda(ws, i, 3, {'modelo': 'central', 'prudente': 'prudente', 'tardia': 'tardía'}[g['curva']])
    celda(ws, i, 4, g['ext'], USD, fIn); celda(ws, i, 5, g['e20'], USD, fIn); celda(ws, i, 6, g['treg'], USD, fIn); celda(ws, i, 7, g['cobT'], PCT, fIn); celda(ws, i, 8, g['prim'], '0', fIn)
    celda(ws, i, 9, f'=IF(D{i}>Supuestos!B{8 + "ABC".index(g["propuesta"])},"sí","no")')
f = 5 + len(D['guadua']['grilla']) + 2
celda(ws, f, 1, 'Precio de la caña preservada: solo cambia el precio (las dos últimas filas combinan USD 5 con la curva prudente o con 80 % del rendimiento)', font=fBold); f += 1
cab(ws, f, ['Estrategia', 'Escenario', 'Decisión de la regla', 'Efectivo externo', 'En presupuesto', 'VAN monetario', 'VAN económico', 'Beneficio institucional', 'Transferencia de régimen', 'Cobertura de régimen', 'Puestos', 'Maduración', 'Plan fijo: efectivo externo', 'Plan fijo: VAN económico']); f += 1
PC = D['guadua']['precios']; NV = dict(A='A', B='B', C='C', A200='A con USD 200.000')
for v in ('A', 'B', 'C', 'A200'):
    for e in PC['escenarios']:
        x = next(r for r in PC['filas'] if r['variante'] == v and r['escenario'] == e['k']); a = x['adaptativa']; fj = x['fijo']
        for j, (val, fm) in enumerate([(NV[v], None), (e['nombre'], None), (x['decision'], None), (a['ext'], USD), ('sí' if x['criterios']['presupuesto'] else 'no', None), (a['vancj'], USD), (a['e20'], USD), (a['bind'], USD),
                                       (a['treg'], USD), (a['cobT'], PCT), (a['emp'], NUM1), (a['madur'] or 'sin maduración', '0'), (fj['ext'], USD), (fj['e20'], USD)], 1):
            celda(ws, f, j, val, fm, fIn if fm else fB)
        f += 1
anchos(ws, {'A': 18, 'B': 30, 'C': 34, 'D': 16, 'E': 14, 'F': 16, 'G': 16, 'H': 16, 'I': 16, 'J': 12, 'K': 10, 'L': 12, 'M': 16, 'N': 16})

# ---------------- Territorio y sensibilidades
ws = hoja('Territorio y sensib.', 'Territorio, sensibilidades y supuestos del bloque norte', 'Hectáreas en régimen dentro del lindero medido. Sensibilidades con el plan fijo, fuera de los 23 escenarios.')
U = D['territorio']['uso']; CN = D['territorio']['categorias']
cab(ws, 4, ['Hectáreas en uso en régimen', 'A', 'B', 'C'])
r = 5
for c in CN:
    celda(ws, r, 1, CN[c]); [celda(ws, r, j, float(U[p]['categorias'][c]), '0.00', fIn) for j, p in enumerate('ABC', 2)]; r += 1
celda(ws, r, 1, 'En uso dentro del lindero', font=fBold); [celda(ws, r, j, f'=SUM({CL(j)}5:{CL(j)}{r - 1})', '0.00', fB) for j in range(2, 5)]; r += 2
SV = D['sensibilidades']
cab(ws, r, ['Caso: beneficio institucional, plan fijo', 'A', 'B', 'C', 'Qué cambia']); r += 1
for x in [{'k': 'central', 'n': 'Caso central', 'que': '', 'aplica': 'ABC'}] + SV['lista']:
    celda(ws, r, 1, x['n']); celda(ws, r, 5, x['que'])
    for j, p in enumerate('ABC', 2): celda(ws, r, j, float(SV['valores'][p][x['k']]['bind']), USD, fIn) if p in x['aplica'] else celda(ws, r, j, 'no aplica')
    r += 1
r += 1; cab(ws, r, ['Supuesto', 'Valor', 'Estado', 'Respaldo']); r += 1
for x in D['supuestos']:
    for j, v in enumerate([x['n'], x['v'], 'Confirmado' if x['estado'] == 'confirmado' else 'Pendiente de validación', x['fuente']], 1): c = celda(ws, r, j, v); c.alignment = Alignment(wrap_text=True, vertical='top')
    r += 1
anchos(ws, {'A': 44, 'B': 40, 'C': 22, 'D': 40, 'E': 50})

# ---------------- Validaciones
ws = hoja('Validaciones', 'Matriz de validaciones', 'El agua está comprobada y no figura como validación.')
cab(ws, 4, ['N.º', 'Tema', 'Alcance', 'Etapa', 'Año', 'Qué', 'Por qué', 'Cómo', 'Quién', 'Cuándo', 'Inversión condicionada', 'Si el resultado es desfavorable'])
for i, v in enumerate(D['validaciones'], 5):
    for j, k in enumerate(['n', 'tema', 'alcance', 'etapa', 'anio', 'que', 'porque', 'como', 'quien', 'cuando', 'inversion', 'desfavorable'], 1):
        c = celda(ws, i, j, ('General' if v[k] == 'general' else 'Solo C' if v[k] == 'C' else 'A y B' if v[k] == 'AB' else 'De etapa') if k == 'alcance' else v[k]); c.alignment = Alignment(wrap_text=True, vertical='top')
anchos(ws, {'A': 5, 'B': 30, 'C': 10, 'D': 26, 'E': 7, 'F': 40, 'G': 40, 'H': 36, 'I': 26, 'J': 28, 'K': 30, 'L': 40})

# ---------------- Riesgos
ws = hoja('Riesgos', 'Matriz de riesgos', 'Riesgos principales, escenarios que los representan y manejo previsto.')
cab(ws, 4, ['Riesgo', 'Descripción', 'Escenarios relacionados', 'Manejo', 'Validación'])
def _pres(k, nm):
    res = D['escenarios']['resultados'][k]; f = [e for e in D['escenarios']['lista'] if not res[e['k']]['criterios']['presupuesto']]
    if not f: return f'{nm} queda dentro de su presupuesto en los 23 escenarios.'
    return f'{nm} queda dentro de su presupuesto en {23 - len(f)} de los 23 escenarios; ' + '; '.join(f"con {e['nombre'].lower()} necesita USD {format(round(res[e['k']]['adaptativa']['ext']), ',').replace(',', '.')}, USD {format(round(res[e['k']]['adaptativa']['ext'] - 200000), ',').replace(',', '.')} por encima" for e in f) + '.'
PRES_TXT = _pres('A200', 'A con USD 200.000') + ' ' + _pres('C', 'C')
RI = [('Guadua', 'Rendimiento, unidad comercial, precio de USD 7 y comprador sin probar.', 'Maduración lenta; 80 % y 73 % del rendimiento; doble de jornales', 'Validaciones antes de ampliar la plantación y antes de la planta de preservado.', '2, 3, 4, 5'),
      *([('Caña barata con C', 'Con la caña a USD 5 y maduración prudente o 80 % del rendimiento, C necesita hasta USD ' + format(round(max(x['adaptativa']['ext'] for x in D['guadua']['precios']['filas'] if x['variante'] == 'C')), ',').replace(',', '.') + ' de efectivo externo, más que su presupuesto. C decide a fines de 2027, antes de conocer esos precios.', 'Caña a USD 5 con maduración prudente; caña a USD 5 con 80 % del rendimiento', 'Validar unidad comercial, precio, comprador y rendimiento de la caña antes de la planta de preservado.', '2, 4, 5')] if any(x['variante'] == 'C' and x['adaptativa']['ext'] > P['C']['tope'] + 0.5 for x in D['guadua']['precios']['filas']) else []),
      ('Mercado de carnes', 'Participación, precio del pollo y compradores de chorizo, no observables antes de 2036.', 'Participación 70 % y 85 %; tiendas al 80 %; pollo 90 % y 95 %; sin mayoristas de chorizo', 'Regla de crecimiento condicionado en 2036 para A y B. C decide en 2027, antes de observar el mercado.', '10'),
      ('Venta de cerdo en pie', 'C vende cerdos en pie de 2029 a 2034 sin compradores confirmados ni precios cotizados.', 'No modelado como escenario', 'Validar compradores y precio antes de la primera cerda.', '11'),
      ('Cría bovina en el lote anexado', 'Lote sin relevamiento; jornales del rodeo y consumo de carne sin registrar.', 'No modelado como escenario', 'Relevamiento en el primer semestre de 2027, antes de las obras de 2028; registros antes de la decisión de fines de 2031 sobre las pasturas.', '13, 14, 15, 16'),
      ('Bloque norte, maní y café técnico', 'Estado del bloque norte, comprador del maní adicional y rendimiento del café con manejo técnico sin validar. Tendal, bodega y pilado del grano sin presupuestar.', 'Sensibilidades del maní, del maíz del norte y del café técnico (hoja Territorio y sensib.)', 'Recorrido con GPS en 2027, venta de prueba del maní y parcela de prueba de café en 2030.', '17, 18, 19, 20'),
      ('Régimen tributario', 'El caso central no incluye impuesto a la renta.', 'Impuesto a la renta de 25 % (condicional)', 'Dictamen tributario antes de la primera venta.', '1'),
      ('Faena porcina', 'Tarifa de USD 8 por cerdo supuesta, sin cotización.', 'Faena a USD 13,35 por cerdo', 'Cotización con el camal antes de la etapa pecuaria.', '9'),
      ('Sitio de granjas y bosque', 'El sitio sur-sudeste tiene bosque, sin autorización de la Orden ni permiso ambiental.', 'No modelado como escenario', 'Decisión de la Orden antes de la primera obra de granjas: fines de 2027 con C, antes de 2036 con A o B.', '7'),
      ('Permisos sanitarios', 'Exenciones de distancia de Agrocalidad sin confirmar por escrito.', 'No modelado como escenario', 'Consulta a Agrocalidad con la ubicación definida.', '8'),
      ('Costos e inversiones', 'Inversiones, costos, maíz y costos fijos mayores.', 'Inversiones 110 % y 120 %; costos 110 %; maíz 120 %; costo fijo de USD 2.000 y USD 5.000', PRES_TXT, '—'),
      ('Choques imprevistos', 'Pérdida de un mes de pollo, seis meses sin vender cerdo o un año sin tilapia.', 'Tres choques en 2040', 'Reserva operativa y fondo de reposición.', '—')]
for i, r in enumerate(RI, 5):
    for j, v in enumerate(r, 1): c = celda(ws, i, j, v); c.alignment = Alignment(wrap_text=True, vertical='top')
anchos(ws, {'A': 24, 'B': 50, 'C': 50, 'D': 50, 'E': 12})

# ---------------- Diccionario
ws = hoja('Diccionario', 'Diccionario de indicadores')
cab(ws, 4, ['Indicador', 'Definición', 'Cálculo', 'Unidad', 'Período'])
for i, g in enumerate(D['glosario'], 5):
    for j, k in enumerate(['n', 'd', 'f', 'u', 'per'], 1): c = celda(ws, i, j, g[k]); c.alignment = Alignment(wrap_text=True, vertical='top')
anchos(ws, {'A': 32, 'B': 70, 'C': 50, 'D': 14, 'E': 20})
wb.calculation.fullCalcOnLoad = True
wb.save(sys.argv[1]); print('escrito', sys.argv[1], wb.sheetnames)
