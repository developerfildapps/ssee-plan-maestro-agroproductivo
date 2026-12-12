"""Planilla SSEE modelo financiero v19.xlsx generada desde public/data/proyecto.json (versión 19, refinamiento económico del 12/12/2026;
copia de excel18.py con las hojas de la versión 19).

Los resultados del modelo Python entran como valores en azul. Las sumas, la caja, el aporte,
la cobertura, el efectivo externo máximo, el mes del pico y el VAN se calculan con fórmulas.
Uso: python3 excel19.py <proyecto.json> <salida.xlsx>
"""
import json
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as COL
from openpyxl.comments import Comment

D = json.load(open(sys.argv[1], encoding='utf-8'))
SAL = sys.argv[2]
IMPL = D['orden']
ANIOS = D['meta']['anios']
NA = len(ANIOS)

F = 'Arial'
AZUL = Font(name=F, size=10, color='0000FF')
NEGRO = Font(name=F, size=10)
NEGRITA = Font(name=F, size=10, bold=True)
VERDE = Font(name=F, size=10, color='008000')
TIT = Font(name=F, size=14, bold=True, color='1F3D2B')
SUB = Font(name=F, size=10, italic=True, color='555555')
CAB = Font(name=F, size=10, bold=True, color='FFFFFF')
FCAB = PatternFill('solid', fgColor='1F3D2B')
FAMA = PatternFill('solid', fgColor='FFFF00')
FGRIS = PatternFill('solid', fgColor='F2F2EE')
LINEA = Border(top=Side(style='thin', color='999999'))
USD = '#,##0;(#,##0);-'
PCT = '0.0%;(0.0%);-'
NUM = '#,##0.0;(#,##0.0);-'
ENT = '#,##0;(#,##0);-'

wb = Workbook()


def hoja(nombre, titulo, subtitulo=None):
    ws = wb.create_sheet(nombre)
    ws['A1'] = titulo
    ws['A1'].font = TIT
    if subtitulo:
        ws['A2'] = subtitulo
        ws['A2'].font = SUB
    ws.sheet_view.showGridLines = False
    return ws


def cabecera(ws, fila, textos, col=1):
    for k, t in enumerate(textos):
        c = ws.cell(fila, col + k, t)
        c.font = CAB
        c.fill = FCAB
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)


def val(ws, f, c, v, fmt=USD, font=AZUL):
    cell = ws.cell(f, c, v)
    cell.font = font
    if fmt and isinstance(v, (int, float)):
        cell.number_format = fmt
    return cell


def frm(ws, f, c, formula, fmt=USD, font=NEGRO):
    cell = ws.cell(f, c, formula)
    cell.font = font
    if fmt:
        cell.number_format = fmt
    return cell


def anchos(ws, w):
    for k, x in enumerate(w):
        ws.column_dimensions[COL(k + 1)].width = x


# ---------------------------------------------------------------- Leeme
ws = wb.active
ws.title = 'Leeme'
ws.sheet_view.showGridLines = False
ws['A1'] = 'SSEE modelo financiero v19'
ws['A1'].font = TIT
lineas = [
    'Plan Maestro Agroproductivo del Seminario de Pedro Pablo Gómez, Orden de San Elías. Versión 19 del 12 de diciembre de 2026: refinamiento económico de las tres propuestas con tope estricto de efectivo externo (USD 200.000, USD 300.000 y USD 400.000), galpón de caña guadua condicionado, fondo de reposición y política adaptativa de inversiones.',
    'Las cifras son proyecciones del modelo del proyecto. No son resultados obtenidos.',
    'El ahorro alimentario es comida que la casa deja de comprar. Figura aparte y nunca se suma a la caja.',
    'Fuente de los valores: modelo Python v19 (modelo/v13.py, modelo/sistema6.py, modelo/com18.py, modelo/run19.py, modelo/corridas/v19: ls19.py, metricas19.py, adapta19.py y refin19.py), exportado a public/data/proyecto.json.',
    '',
    'Colores',
    'Texto azul: valor ingresado. Son supuestos de la Orden o resultados de una corrida del modelo Python.',
    'Texto negro: fórmula de esta planilla.',
    'Texto verde: vínculo con otra hoja.',
    'Fondo amarillo: supuesto que la Orden puede cambiar en la hoja Supuestos.',
    '',
    'Hojas',
    'Propuestas v19: tope, cumplimiento, comparación de indicadores, valor de cada tramo de capital y caja mensual acumulada frente a cada tope.',
    'Robustez v19: plan fijo y política adaptativa de cada propuesta bajo cada cambio de precios, costos, rendimientos, mercado, agua, trabajo, permisos y demoras.',
    'Económico v19: VAN monetario y VAN económico recalculados con fórmulas desde las series anuales, con el jornal de la Orden y la tasa como supuestos editables.',
    'Comparación v18-v19: indicadores de cada propuesta en las dos versiones con su causa.',
    'Frontera v19 y Trabajo v19: puntos de la frontera entre cobertura y valor económico; jornales por actividad y escenarios de disponibilidad de la Orden.',
    'Actividades v18: aporte de cada actividad de la propuesta recomendada con su costo comercial asignado.',
    'Las hojas de corrección demográfica, destino y huerta conservan sus comparaciones históricas.',
    'Supuestos: gasto anual del seminario en régimen, tasa de descuento y presupuestos de construcción avícola.',
    'Demografía: seminaristas, padres, ingresos, egresos, población y gasto de cada año, con fórmulas a partir de los datos de la Orden.',
    'Corrección demográfica: indicadores antes de la corrección, con el cálculo A y con el cálculo B para las implementaciones.',
    'Destino de la producción: matriz física y conciliación económica por producto de cada implementación, parámetros de destino y ventas condicionadas.',
    'Huerta y frutales: matriz por especie de cada implementación con facturación, consumo valuado, margen y aporte por fórmula; parámetros comerciales por especie y sectores de la huerta.',
    'Suero: suero generado, usado y enviado a la compostera por año con fórmulas, ahorro neto en la ración porcina y comparación de raciones por categoría.',
    'Sistema comercial: modelo anterior y modelo comercial profesional, matriz de precios por canal, red de clientes, locales propios, logística, personal, estrategias y serie anual por propuesta.',
    'Resumen: las tres propuestas con efectivo externo máximo, aporte, cobertura y VAN.',
    'Cascada: del total de ventas al aporte económico en régimen (promedio de 2042 a 2051).',
    'Caja anual: caja monetaria por año de 2027 a 2046 para cada implementación.',
    'Flujo 25 años: aporte y caja de 2027 a 2051 con el VAN calculado.',
    'Caja mensual: 240 meses por componente, con el acumulado, el efectivo externo máximo y el mes del pico.',
    'Inversiones: partidas de inversión y capital de trabajo por año e implementación.',
    'Avícola: unidad de 3.240 m² con presupuesto convencional y con guadua.',
    'Variantes, Estrés, Incremental y Causal: corridas de control y análisis de diferencias.',
    'Caña guadua: cosecha, uso en obra y venta de la caña propia por propuesta.',
    'Plan 2027: tareas por trimestre de cada implementación y desembolsos de 2027.',
    'Fuentes y usos: caja inicial, cobros, aportes, gastos, inversión, capital de trabajo, reposiciones, retiros y caja final de cada año.',
    'Economía por actividad: facturación, costo directo, margen y consumo propio de régimen, conciliados con el aporte del modelo.',
    'Auditoría: indicadores antes y después de la auditoría de cierre y matriz de hallazgos.',
    'Validaciones, Inconsistencias y Cambios: registro.',
    '',
    'Cambiar los datos del seminario en Demografía o la tasa de descuento en Supuestos recalcula gastos, coberturas y VAN. Los años del 60 % y del 100 % del Resumen vienen del modelo.',
    'Cambiar una cifra de producción, precio o inversión requiere correr de nuevo el modelo Python. Esta planilla no reoptimiza el plan.',
]
for k, t in enumerate(lineas):
    c = ws.cell(3 + k, 1, t)
    c.font = NEGRITA if t in ('Colores', 'Hojas') else NEGRO
ws['A9'].font = AZUL
ws['A11'].font = VERDE
ws['A12'].fill = FAMA
ws.column_dimensions['A'].width = 130

# ---------------------------------------------------------------- Supuestos
ws = hoja('Supuestos', 'Supuestos', 'Valores que entran en las fórmulas de las demás hojas.')
cabecera(ws, 4, ['Supuesto', 'Valor', 'Unidad', 'Fuente'])
DM = D['demografia']; DP = DM['param']
DEM_R0 = 20                     # primera fila de la tabla anual de Demografía (año 2018)
DEM_A0 = DEM_R0 + 9             # fila de 2027
DEM_REG = (DEM_A0 + 15, DEM_A0 + 24)  # 2042 a 2051
DEMO = "'Demografía'"
filas = [
    ('Gasto anual del seminario en régimen', f'={DEMO}!B16', 'USD por año', 'Hoja Demografía: promedio de 2042 a 2051', USD),
    ('Tasa de descuento del VAN', D['meta']['descuento'], 'por año', 'Supuesto del proyecto desde la versión 10', PCT),
    ('Gasto anual con la capacidad máxima de 100 residentes', f'={DEMO}!B15', 'USD por año', 'Hoja Demografía. No es una meta', USD),
]
for k, (n, v, u, fu, fm) in enumerate(filas):
    ws.cell(5 + k, 1, n).font = NEGRO
    if isinstance(v, str):
        frm(ws, 5 + k, 2, v, fm, font=VERDE)
    else:
        c = val(ws, 5 + k, 2, v, fm)
        c.fill = FAMA
    ws.cell(5 + k, 3, u).font = NEGRO
    ws.cell(5 + k, 4, fu).font = NEGRO
GASTO = 'Supuestos!$B$5'
DESC = 'Supuestos!$B$6'
ws.cell(9, 1, 'Presupuesto de construcción avícola por m² de galpón').font = NEGRITA
cabecera(ws, 10, ['Método', 'Obra (USD/m²)', 'Equipo (USD/m²)', 'Jornales por m²', 'Certidumbre', 'Nota'])
for k, (m, x) in enumerate(D['metodos'].items()):
    ws.cell(11 + k, 1, x['n']).font = NEGRO
    val(ws, 11 + k, 2, x['obra_m2'], NUM)
    val(ws, 11 + k, 3, x['equipo_m2'], NUM)
    val(ws, 11 + k, 4, x['jor_m2'], '0.000')
    ws.cell(11 + k, 5, D['certidumbre'].get(x['cert'], x['cert'])).font = NEGRO
    ws.cell(11 + k, 6, x['nota']).font = NEGRO
anchos(ws, [52, 16, 16, 16, 30, 110])

# ---------------------------------------------------------------- Demografía
ws = hoja('Demografía', 'Evolución del seminario', 'Población y gasto de cada año con fórmulas. Los datos en azul con fondo amarillo se pueden cambiar.')
cabecera(ws, 4, ['Dato', 'Valor', 'Unidad', 'Fuente'])
_dat = [('Padres residentes', DP['padres'], 'personas', 'Hipótesis central del pedido de la Orden del 11/12/2026', ENT),
        ('Ingresos de seminaristas por año', DP['ingreso'], 'personas por año', 'Dato de la Orden del 11/12/2026', ENT),
        ('Años de formación', DP['duracion'], 'años', 'Dato de la Orden del 11/12/2026', ENT),
        ('Gasto por persona y por mes', DP['gasto_mes'], 'USD', 'Dato de la Orden', USD),
        ('Meses con gasto por año', DP['meses'], 'meses', 'Dato de la Orden: un mes de vacaciones con la casa vacía', ENT),
        ('Capacidad máxima de residentes', DP['tope'], 'personas', 'Dato de la Orden. Es un límite, no una meta', ENT),
        ('Mes de ingreso y egreso de las cohortes (1 = enero)', DP['mes_ingreso'], 'mes', 'Supuesto provisional: la Orden no informó la fecha', ENT),
        ('Mes de vacaciones (12 = diciembre)', DP['mes_vacaciones'], 'mes', 'Definición de la Orden del 8/12/2026. Las fórmulas lo suponen posterior al mes de ingreso', ENT)]
for k, (n, v, u, fu, fm) in enumerate(_dat):
    ws.cell(5 + k, 1, n).font = NEGRO
    val(ws, 5 + k, 2, v, fm).fill = FAMA
    ws.cell(5 + k, 3, u).font = NEGRO
    ws.cell(5 + k, 4, fu).font = NEGRO
_r1, _r2 = DEM_REG
_calc = [('Gasto por persona y por año', '=B8*B9', 'USD por año'),
         ('Gasto actual con la población de hoy', f'=(SUM(B{DEM_R0}:B{DEM_A0 - 1})+B5)*B13', 'USD por año'),
         ('Gasto con la capacidad máxima', '=B10*B13', 'USD por año'),
         ('Gasto de régimen, promedio de 2042 a 2051', f'=AVERAGE(I{_r1}:I{_r2})', 'USD por año'),
         ('Residentes en régimen', f'=AVERAGE(H{_r1}:H{_r2})', 'personas')]
for k, (n, f_, u) in enumerate(_calc):
    ws.cell(13 + k, 1, n).font = NEGRITA if k == 3 else NEGRO
    frm(ws, 13 + k, 2, f_, NUM if 'personas' in u else USD, font=NEGRITA if k == 3 else NEGRO)
    ws.cell(13 + k, 3, u).font = NEGRO
cabecera(ws, DEM_R0 - 1, ['Año', 'Ingresos', 'Egresos', 'Seminaristas al 1 de enero', 'Seminaristas después del ingreso', 'Seminaristas, promedio de los meses con gasto', 'Padres', 'Población', 'Gasto anual', 'Origen'])
_c0 = {c['ingreso']: c['personas'] for c in DM['central']['cohortes'] if c['ingreso'] < 2027}
for k in range(9):
    r = DEM_R0 + k; y = 2018 + k
    ws.cell(r, 1, str(y)).font = NEGRO
    val(ws, r, 2, _c0.get(y, 0), ENT).fill = FAMA
    ws.cell(r, 10, 'Seminaristas actuales: antigüedad supuesta, la Orden no la informó. Los 16 deben sumar la población de hoy').font = SUB
_n = len(DM['central']['anual']['gasto'])
for k in range(_n):
    r = DEM_A0 + k
    ws.cell(r, 1, str(2027 + k)).font = NEGRO
    frm(ws, r, 3, f'=IF(ROW()-{DEM_R0}+1-$B$7<1,0,INDEX($B${DEM_R0}:B{r - 1},ROW()-{DEM_R0}+1-$B$7))', ENT)
    frm(ws, r, 4, f'=SUM(B{DEM_R0}:B{DEM_A0 - 1})' if k == 0 else f'=E{r - 1}', NUM)
    frm(ws, r, 2, f'=MAX(0,MIN($B$6,$B$10-$B$5-(D{r}-C{r})))', ENT)
    frm(ws, r, 5, f'=D{r}-C{r}+B{r}', NUM)
    frm(ws, r, 6, f'=(($B$11-1)*D{r}+($B$9-($B$11-1))*E{r})/$B$9', NUM)
    frm(ws, r, 7, '=$B$5', ENT)
    frm(ws, r, 8, f'=F{r}+G{r}', NUM)
    frm(ws, r, 9, f'=H{r}*$B$8*$B$9', USD)
    ws.cell(r, 10, 'Régimen' if _r1 <= r <= _r2 else '').font = SUB
_rn = DEM_A0 + _n + 1
for k, s in enumerate(['Supuestos de la evolución'] + DM['supuestos']):
    ws.cell(_rn + k, 1, s).font = NEGRITA if k == 0 else NEGRO
anchos(ws, [52, 14, 12, 18, 20, 22, 10, 12, 14, 60])
ws.freeze_panes = ws.cell(DEM_R0, 2)
GASTO_Y = lambda t: f"{DEMO}!$I${DEM_A0 + t}"

# ---------------------------------------------------------------- Cascada
ws = hoja('Cascada', 'Cascada del régimen', 'Promedio de 2042 a 2051. Valores del modelo en azul; caja, aporte y cobertura con fórmulas.')
cabecera(ws, 4, ['Concepto'] + [f'{i} · {D["impl"][i]["corto"] if D["impl"][i].get("corto") else D["impl"][i]["nombre"]}' for i in IMPL])
conceptos = [('Ventas', 'ventas'), ('Costos operativos', 'costos'), ('Mano de obra contratada', 'mano_obra'), ('Estructura y coordinación', 'estructura'),
             ('Inversión', 'inversion'), ('Reposición de equipos', 'reposicion')]
for k, (n, key) in enumerate(conceptos):
    ws.cell(5 + k, 1, n).font = NEGRO
    for j, i in enumerate(IMPL):
        val(ws, 5 + k, 2 + j, D['impl'][i]['cascada'][key])
FCAJA, FEVI, FAP, FCOB, FCOBM = 11, 12, 13, 14, 15
ws.cell(FCAJA, 1, 'Flujo monetario de la unidad').font = NEGRITA
ws.cell(FEVI, 1, 'Ahorro alimentario (no es efectivo)').font = NEGRO
ws.cell(FAP, 1, 'Aporte económico').font = NEGRITA
ws.cell(FCOB, 1, 'Cobertura total del gasto').font = NEGRO
ws.cell(FCOBM, 1, 'Cobertura monetaria del gasto').font = NEGRO
for j, i in enumerate(IMPL):
    c = COL(2 + j)
    frm(ws, FCAJA, 2 + j, f'={c}5-SUM({c}6:{c}10)', font=NEGRITA).border = LINEA
    val(ws, FEVI, 2 + j, D['impl'][i]['cascada']['evitado'])
    frm(ws, FAP, 2 + j, f'={c}{FCAJA}+{c}{FEVI}', font=NEGRITA)
    frm(ws, FCOB, 2 + j, f'=IF({GASTO}=0,0,{c}{FAP}/{GASTO})', PCT)
    frm(ws, FCOBM, 2 + j, f'=IF({GASTO}=0,0,{c}{FCAJA}/{GASTO})', PCT)
ws.cell(17, 1, 'Control: aporte según el resumen del modelo').font = SUB
for j, i in enumerate(IMPL):
    val(ws, 17, 2 + j, D['impl'][i]['resumen']['aporte'])
ws.cell(18, 1, 'Diferencia (redondeo de la cascada)').font = SUB
for j, i in enumerate(IMPL):
    c = COL(2 + j)
    frm(ws, 18, 2 + j, f'={c}{FAP}-{c}17')
anchos(ws, [46, 24, 24, 24, 24])

# ---------------------------------------------------------------- Caja anual
ws = hoja('Caja anual', 'Caja monetaria anual por propuesta', 'Valores anuales del modelo; caja, aporte y acumulado con fórmulas.')
fila = 4
FILAS_ANUAL = {}
for i in IMPL:
    a = D['impl'][i]['anual']
    ws.cell(fila, 1, f'Propuesta {i} · {D["impl"][i]["nombre"]}').font = NEGRITA
    cabecera(ws, fila + 1, ['Concepto'] + [str(x) for x in ANIOS])
    filas = [('Ventas', 'ventas'), ('Costos operativos', 'costos'), ('Mano de obra contratada', 'mo_contratada'), ('Estructura', 'estructura'),
             ('Coordinación', 'coord'), ('Inversión y capital de trabajo', 'inversion'), ('Reposición de equipos', 'reposicion')]
    r0 = fila + 2
    for k, (n, key) in enumerate(filas):
        ws.cell(r0 + k, 1, n).font = NEGRO
        for t in range(NA):
            val(ws, r0 + k, 2 + t, a[key][t])
    rc = r0 + len(filas)
    ws.cell(rc, 1, 'Caja de la unidad').font = NEGRITA
    ws.cell(rc + 1, 1, 'Ahorro alimentario (no es efectivo)').font = NEGRO
    ws.cell(rc + 2, 1, 'Aporte económico').font = NEGRITA
    ws.cell(rc + 3, 1, 'Caja acumulada').font = NEGRO
    ws.cell(rc + 4, 1, 'Cobertura del gasto de cada año').font = NEGRO
    ws.cell(rc + 5, 1, 'Gasto restante por cubrir').font = NEGRO
    for t in range(NA):
        c = COL(2 + t)
        frm(ws, rc, 2 + t, f'={c}{r0}-SUM({c}{r0 + 1}:{c}{r0 + 6})', font=NEGRITA).border = LINEA
        val(ws, rc + 1, 2 + t, a['evitado'][t])
        frm(ws, rc + 2, 2 + t, f'={c}{rc}+{c}{rc + 1}', font=NEGRITA)
        frm(ws, rc + 3, 2 + t, f'={c}{rc}' if t == 0 else f'={COL(1 + t)}{rc + 3}+{c}{rc}')
        frm(ws, rc + 4, 2 + t, f'=IF({GASTO_Y(t)}=0,0,{c}{rc + 2}/{GASTO_Y(t)})', PCT)
        frm(ws, rc + 5, 2 + t, f'=MAX(0,{GASTO_Y(t)}-{c}{rc + 2})', USD)
    FILAS_ANUAL[i] = rc
    fila = rc + 7
ws.freeze_panes = 'B4'
anchos(ws, [38] + [12] * NA)

# ---------------------------------------------------------------- Flujo 25 años
ws = hoja('Flujo 25 años', 'Aporte y caja de 2027 a 2051', 'El VAN descuenta cada año desde 2027 con la tasa de la hoja Supuestos.')
anios25 = list(range(ANIOS[0], ANIOS[0] + 25))
cabecera(ws, 4, ['Serie'] + [str(x) for x in anios25] + ['VAN', 'VAN del modelo'])
VANF = {}
for k, i in enumerate(IMPL):
    for s, (n, key, keyv) in enumerate([('Aporte económico', 'ap', 'van'), ('Caja monetaria', 'cj', 'van_caja')]):
        r = 5 + 2 * k + s
        ws.cell(r, 1, f'{i} · {n}').font = NEGRO
        for t in range(25):
            val(ws, r, 2 + t, D['impl'][i][key][t])
        frm(ws, r, 27, f'=NPV({DESC},B{r}:{COL(26)}{r})', font=NEGRITA)
        val(ws, r, 28, D['impl'][i]['resumen'][keyv])
        if s == 0:
            VANF[i] = r
ws.freeze_panes = 'B5'
anchos(ws, [30] + [11] * 25 + [14, 16])

# ---------------------------------------------------------------- Caja mensual
ws = hoja('Caja mensual', 'Caja mensual por componente, enero de 2027 a diciembre de 2046',
          'Componentes del modelo en azul. Total, acumulado, efectivo externo máximo y mes del pico con fórmulas.')
comps = [('inversion_fija', 'Inversión fija'), ('capital_trabajo', 'Capital de trabajo'), ('reposicion', 'Reposición'), ('costos', 'Costos'),
         ('mano_obra_estructura', 'Mano de obra y estructura'), ('ventas', 'Ventas')]
ancho_bloque = len(comps) + 2
NM = len(D['impl'][IMPL[0]]['mensual']['total'])
R0 = 9
ws.cell(4, 1, 'Efectivo externo máximo').font = NEGRITA
ws.cell(5, 1, 'Mes del pico').font = NEGRITA
ws.cell(6, 1, 'Efectivo externo del modelo, sin redondeo mensual').font = SUB
EXTC, MESC = {}, {}
for k, i in enumerate(IMPL):
    c0 = 3 + k * ancho_bloque
    ws.cell(7, c0, f'Propuesta {i}').font = NEGRITA
    cabecera(ws, 8, [n for _, n in comps] + ['Total', 'Acumulado'], col=c0)
    m = D['impl'][i]['mensual']
    for t in range(NM):
        r = R0 + t
        for j, (key, _) in enumerate(comps):
            val(ws, r, c0 + j, round(m[key][t], 2))
        ct = c0 + len(comps)
        frm(ws, r, ct, f'=SUM({COL(c0)}{r}:{COL(ct - 1)}{r})')
        frm(ws, r, ct + 1, f'={COL(ct)}{r}' if t == 0 else f'={COL(ct + 1)}{r - 1}+{COL(ct)}{r}')
    ca = COL(c0 + len(comps) + 1)
    rng = f'{ca}{R0}:{ca}{R0 + NM - 1}'
    frm(ws, 4, c0, f'=-MIN(0,MIN({rng}))', font=NEGRITA)
    frm(ws, 5, c0, f'=MATCH(MIN({rng}),{rng},0)', ENT, font=NEGRITA)
    val(ws, 6, c0, D['impl'][i]['resumen']['ext'])
    EXTC[i] = f"'Caja mensual'!{COL(c0)}4"
    MESC[i] = f"'Caja mensual'!{COL(c0)}5"
ws.cell(8, 1, 'Mes').font = CAB
ws.cell(8, 1).fill = FCAB
ws.cell(8, 2, 'Año y mes').font = CAB
ws.cell(8, 2).fill = FCAB
MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
for t in range(NM):
    ws.cell(R0 + t, 1, t + 1).font = NEGRO
    ws.cell(R0 + t, 2, f'{MESES[t % 12]} {ANIOS[0] + t // 12}').font = NEGRO
ws.freeze_panes = 'C9'
anchos(ws, [34, 12] + [13] * (ancho_bloque * len(IMPL)))

# ---------------------------------------------------------------- Resumen
ws = hoja('Resumen', 'Las tres propuestas', 'Efectivo externo, aporte, cobertura y VAN vinculados con las hojas de cálculo.')
cabecera(ws, 4, ['Indicador'] + [f'Propuesta {i}' for i in IMPL] + ['Origen'])
indic = [
    ('Nombre', lambda i, c: D['impl'][i]['nombre'], None, 'texto'),
    ('Construcción avícola', lambda i, c: D['metodos'][D['impl'][i]['metodo']]['n'], None, 'texto'),
    ('Efectivo externo máximo', lambda i, c: D['impl'][i]['resumen']['ext'], USD, 'modelo'),
    ('Efectivo externo con la caja mensual redondeada', lambda i, c: '=' + EXTC[i], USD, 'Caja mensual'),
    ('Mes del pico (1 = enero de 2027)', lambda i, c: '=' + MESC[i], ENT, 'Caja mensual'),
    ('Aporte económico en régimen', lambda i, c: f'=Cascada!{c}{FAP}', USD, 'Cascada'),
    ('Flujo monetario en régimen', lambda i, c: f'=Cascada!{c}{FCAJA}', USD, 'Cascada'),
    ('Ahorro alimentario en régimen (no es efectivo)', lambda i, c: f'=Cascada!{c}{FEVI}', USD, 'Cascada'),
    ('Cobertura total del gasto', lambda i, c: f'=Cascada!{c}{FCOB}', PCT, 'Cascada'),
    ('Cobertura monetaria del gasto', lambda i, c: f'=Cascada!{c}{FCOBM}', PCT, 'Cascada'),
    ('VAN del aporte, 25 años', lambda i, c: f"='Flujo 25 años'!AA{VANF[i]}", USD, 'Flujo 25 años'),
    ('Año en que se alcanza el 60 % del gasto de ese año', lambda i, c: D['impl'][i]['resumen']['anio60'], '0', 'modelo'),
    ('Año en que se alcanza el 100 % del gasto de ese año', lambda i, c: D['impl'][i]['resumen']['anio100'] or 'no llega', '0', 'modelo'),
    ('Año de plena producción', lambda i, c: D['impl'][i]['resumen']['madura'], '0', 'modelo'),
    ('Puestos de trabajo remunerados equivalentes', lambda i, c: D['impl'][i]['resumen']['emp'], NUM, 'modelo'),
    ('Inversión acumulada a 10 años', lambda i, c: D['impl'][i]['resumen']['inv10'], USD, 'modelo'),
    ('Ventas en régimen', lambda i, c: f'=Cascada!{c}5', USD, 'Cascada'),
]
for k, (n, fn, fm, origen) in enumerate(indic):
    r = 5 + k
    ws.cell(r, 1, n).font = NEGRO
    for j, i in enumerate(IMPL):
        c = COL(2 + j)
        v = fn(i, c)
        if isinstance(v, str) and v.startswith('='):
            frm(ws, r, 2 + j, v, fm, font=VERDE)
        elif isinstance(v, str):
            ws.cell(r, 2 + j, v).font = NEGRO
            ws.cell(r, 2 + j).alignment = Alignment(wrap_text=True)
        else:
            val(ws, r, 2 + j, v, fm)
    ws.cell(r, 6, origen).font = SUB
ws.cell(23, 1, 'La caja mensual del modelo se guarda redondeada a dólares, con una diferencia de hasta USD 6 en el efectivo externo máximo.').font = SUB
ws.cell(22, 1, 'A y C usan el mismo método de construcción con distinto ritmo de financiación. B cambia el método: galpones de caña guadua con mano de obra de la Orden, condicionados a cotizaciones y cálculo estructural. D invierte sin límite de efectivo.').font = NEGRO
anchos(ws, [46, 26, 26, 26, 26, 16])
wb.move_sheet('Resumen', offset=-(len(wb.sheetnames) - 2))

# ---------------------------------------------------------------- Inversiones
ws = hoja('Inversiones', 'Partidas de inversión y capital de trabajo por año', 'Valores del modelo; totales con fórmulas.')
cabecera(ws, 4, ['Impl.', 'Código', 'Partida', 'Tipo', 'Grupo', 'Concepto'] + [str(x) for x in ANIOS] + ['Total'])
r = 5
for i in IMPL:
    for p in D['impl'][i]['partidas']:
        for concepto, key in (('Inversión', 'v'), ('Capital de trabajo', 'ct')):
            serie = p.get(key) or [0] * NA
            if not any(serie):
                continue
            for j, x in enumerate([i, p['k'], p['n'], p['tipo'], p.get('grupo', ''), concepto]):
                ws.cell(r, 1 + j, x).font = NEGRO
            for t in range(NA):
                val(ws, r, 7 + t, serie[t])
            frm(ws, r, 7 + NA, f'=SUM({COL(7)}{r}:{COL(6 + NA)}{r})', font=NEGRITA)
            r += 1
fin = r - 1
r += 1
ws.cell(r, 1, 'Totales por propuesta').font = NEGRITA
for k, i in enumerate(IMPL):
    ws.cell(r + 1 + k, 1, i).font = NEGRO
    for t in range(NA + 1):
        c = COL(7 + t)
        frm(ws, r + 1 + k, 7 + t, f'=SUMIF($A$5:$A${fin},$A{r + 1 + k},{c}$5:{c}${fin})')
ws.freeze_panes = 'G5'
anchos(ws, [6, 8, 44, 12, 18, 18] + [10] * NA + [12])

# ---------------------------------------------------------------- Avícola
ws = hoja('Avícola', 'Unidad avícola de 3.240 m²', 'Mismos pollitos y misma producción con construcción convencional y con caña guadua.')
comp = D['avicola']['comparacion']
cols = [('conv', '3.240 m², presupuesto vigente'), ('guad', '3.240 m², guadua y mano de obra propia')]
cabecera(ws, 4, ['Concepto'] + [n for _, n in cols] + ['Unidad'])
items = [('galpones', 'Galpones', ''), ('m2', 'Superficie de crianza', 'm²'), ('cubierta', 'Cubierta', 'm²'), ('plataforma', 'Plataforma', 'm²'),
         ('sim_media', 'Aves simultáneas, media', 'aves'), ('sim_max', 'Aves simultáneas, máximo', 'aves'), ('ciclos', 'Ciclos por año', ''),
         ('pollitos', 'Pollitos ingresados por año', 'pollitos'), ('faenados', 'Pollos faenados por año', 'pollos'), ('carne', 'Carne en canal', 'kg por año'),
         ('alimento', 'Alimento balanceado', 't por año'), ('agua', 'Agua', 'm³ por año'), ('energia', 'Energía', 'kWh por año'),
         ('obra', 'Obra de galpones', 'USD'), ('plataforma_usd', 'Plataforma', 'USD'), ('equipo', 'Equipo', 'USD'), ('sitio', 'Acondicionamiento del sitio', 'USD'),
         ('bodega', 'Bodega', 'USD'), ('ct', 'Capital de trabajo', 'USD'), ('jor_obra', 'Jornales de obra', 'jornales'), ('jor_oper', 'Jornales de operación por año', 'jornales')]
for k, (key, n, u) in enumerate(items):
    r = 5 + k
    ws.cell(r, 1, n).font = NEGRO
    for j, (cid, _) in enumerate(cols):
        v = comp[cid].get(key)
        if v is None:
            ws.cell(r, 2 + j, 'sin dato').font = SUB
        elif isinstance(v, str):
            ws.cell(r, 2 + j, v).font = NEGRO
        else:
            val(ws, r, 2 + j, v, ENT if abs(v) >= 100 else NUM)
    ws.cell(r, 2 + len(cols), u).font = NEGRO
rt = 5 + len(items)
ws.cell(rt, 1, 'Galpones, plataforma, equipo y capital de trabajo').font = NEGRITA
idx = {key: 5 + k for k, (key, _, _) in enumerate(items)}
for j in range(len(cols)):
    c = COL(2 + j)
    frm(ws, rt, 2 + j, f"={c}{idx['obra']}+{c}{idx['plataforma_usd']}+{c}{idx['equipo']}+{c}{idx['ct']}", font=NEGRITA).border = LINEA
ws.cell(rt + 1, 1, 'Control: inversión total según el diseño').font = SUB
for j, (cid, _) in enumerate(cols):
    val(ws, rt + 1, 2 + j, comp[cid]['inv_total'])
ws.cell(rt + 3, 1, 'El presupuesto de guadua es una hipótesis: solo el cemento tiene precio publicado. Las implementaciones A y C usan el presupuesto vigente.').font = NEGRO
anchos(ws, [40, 30, 36, 14])


# ---------------------------------------------------------------- tablas simples
def tabla(nombre, titulo, sub, columnas, filas_):
    ws = hoja(nombre, titulo, sub)
    cabecera(ws, 4, [c[0] for c in columnas])
    for k, f_ in enumerate(filas_):
        for j, (n, fn, fm) in enumerate(columnas):
            v = fn(f_, 5 + k)
            if isinstance(v, str) and v.startswith('='):
                frm(ws, 5 + k, 1 + j, v, fm)
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                val(ws, 5 + k, 1 + j, v, fm)
            else:
                ws.cell(5 + k, 1 + j, '' if v is None else v).font = NEGRO
                ws.cell(5 + k, 1 + j).alignment = Alignment(wrap_text=True, vertical='top')
    for j, (n, _, _) in enumerate(columnas):
        ws.column_dimensions[COL(1 + j)].width = 50 if j == 1 and nombre in ('Estrés', 'Variantes') else 16
    return ws


tabla('Variantes', 'Variantes de construcción y de tope', 'Cada fila es una corrida del modelo v18. Cobertura con fórmula.',
      [('Corrida', lambda f, r: f['id'], None), ('Plan', lambda f, r: f.get('plan_desc') or f['plan'], None),
       ('Método', lambda f, r: D['metodos'].get(f['metodo'], {}).get('n', f['metodo']), None),
       ('Efectivo externo máximo', lambda f, r: f['ext'], USD), ('Mes del pico', lambda f, r: f['mes_ext'], ENT),
       ('Aporte', lambda f, r: f['aporte'], USD), ('Caja', lambda f, r: f['caja'], USD),
       ('Cobertura', lambda f, r: f'=IF({GASTO}=0,0,F{r}/{GASTO})', PCT), ('VAN', lambda f, r: f['van'], USD),
       ('Año 60 %', lambda f, r: f['anio60'], '0'), ('Plena producción', lambda f, r: f['madura'], '0')], D['variantes'])

tabla('Estrés', f'Pruebas de estrés sobre la propuesta {D["meta"]["recomendada"]}', 'Cada fila es una corrida con el cambio indicado.',
      [('Caso', lambda f, r: f['id'], None), ('Cambio', lambda f, r: f['cambio'], None),
       ('Efectivo externo máximo', lambda f, r: f['ext'], USD), ('Aporte', lambda f, r: f['aporte'], USD), ('Caja', lambda f, r: f['caja'], USD),
       ('Cobertura', lambda f, r: f'=IF({GASTO}=0,0,D{r}/{GASTO})', PCT), ('Año 60 %', lambda f, r: f['anio60'] or 'no llega', '0'),
       ('VAN', lambda f, r: f['van'], USD)], D['estres'])

tabla('Incremental', 'Economía incremental entre implementaciones', 'Qué agrega pasar de una implementación a otra.',
      [('De', lambda f, r: f['de'], None), ('A', lambda f, r: f['a'], None), ('Capital adicional', lambda f, r: f['capital'], USD),
       ('Aporte adicional en régimen', lambda f, r: f['aporte'], USD), ('VAN adicional', lambda f, r: f['van'], USD),
       ('Años que adelanta el 60 %', lambda f, r: f['adelanto60'], ENT), ('Recupero del capital adicional', lambda f, r: f.get('recupero_txt') or 'no se recupera en 20 años', None),
       ('VAN adicional por dólar de capital', lambda f, r: f'=IF(C{r}=0,0,E{r}/C{r})', '0.00')], D['incremental'])

ws = hoja('Causal', 'Qué grupo de decisiones explica la diferencia de efectivo', D['causal'].get('nota_swaps', ''))
r = 4
for par, sw in D['causal']['swaps'].items():
    ws.cell(r, 1, f'De {sw["base"]} a {sw["destino"]}').font = NEGRITA
    cabecera(ws, r + 1, ['Grupo de decisiones', 'Cambio de efectivo externo', 'Cambio de aporte', 'Cambio de VAN'])
    for k, e in enumerate(sw['efectos']):
        ws.cell(r + 2 + k, 1, e['nombre']).font = NEGRO
        val(ws, r + 2 + k, 2, e['ext'])
        val(ws, r + 2 + k, 3, e['aporte'])
        val(ws, r + 2 + k, 4, e['van'])
    ri = r + 2 + len(sw['efectos'])
    ws.cell(ri, 1, 'Suma de efectos individuales').font = NEGRO
    frm(ws, ri, 2, f'=SUM(B{r + 2}:B{ri - 1})')
    ws.cell(ri + 1, 1, 'Diferencia total medida').font = NEGRITA
    val(ws, ri + 1, 2, sw['total'])
    ws.cell(ri + 2, 1, 'Interacción entre grupos').font = NEGRO
    frm(ws, ri + 2, 2, f'=B{ri + 1}-B{ri}')
    r = ri + 5
anchos(ws, [44, 24, 18, 18])

ws = hoja('Caña guadua', 'Caña de la plantación propia: cosecha, obra y venta', 'Desde 2031 la caña de obra de los galpones de guadua sale de la cosecha y no se vende. El saldo con fórmula muestra que ninguna caña se cuenta dos veces; las diferencias de una caña son de redondeo.')
cabecera(ws, 4, ['Propuesta', 'Concepto'] + [str(x) for x in ANIOS])
r = 5
for i in IMPL:
    c = D['impl'][i]['canas']
    filas_c = [('Cosechada', c['cosecha']), ('Comprada para obra', c['compradas']), ('Usada en la obra de galpones', c['obra']),
               ('Vendida rolliza', c['vendidas_rollizas']), ('Vendida preservada', c['vendidas_preservadas'])]
    for k, (n, serie) in enumerate(filas_c):
        ws.cell(r + k, 1, i).font = NEGRO
        ws.cell(r + k, 2, n).font = NEGRO
        for tt in range(NA):
            val(ws, r + k, 3 + tt, serie[tt], ENT)
    ws.cell(r + 5, 1, i).font = NEGRITA
    ws.cell(r + 5, 2, 'Saldo sin destino').font = NEGRITA
    for tt in range(NA):
        cc = COL(3 + tt)
        frm(ws, r + 5, 3 + tt, f'={cc}{r}+{cc}{r + 1}-{cc}{r + 2}-{cc}{r + 3}-{cc}{r + 4}', ENT, font=NEGRITA).border = LINEA
    r += 8
ws.freeze_panes = 'C5'
anchos(ws, [16, 30] + [10] * NA)


ws = hoja('Plan 2027', 'Plan de ejecución 2027', 'Tareas por trimestre y desembolsos del modelo por propuesta.')
cabecera(ws, 4, ['Trimestre', 'Tipo', 'Tarea en C', 'Responsable', 'Estado', 'Condicionada por', 'Tarea en A', 'Tarea en B'])
for k, t in enumerate(D['ejecucion']):
    for j, key in enumerate(['t', 'tipo', 'n', 'resp', 'estado', 'cond']):
        ws.cell(5 + k, 1 + j, t.get(key, '')).font = NEGRO
    for j, i_ in enumerate(('A', 'B')):
        ws.cell(5 + k, 7 + j, (t['por_impl'][i_] or 'no corresponde') if t.get('por_impl') else t['n']).font = NEGRO
r = 7 + len(D['ejecucion'])
ws.cell(r, 1, 'Desembolsos de 2027 según el modelo').font = NEGRITA
periodos = list(next(iter(D['desembolsos27'].values())).keys())
cabecera(ws, r + 1, ['Propuesta'] + periodos + ['Total'])
for k, i in enumerate(IMPL):
    ws.cell(r + 2 + k, 1, i).font = NEGRO
    for j, p in enumerate(periodos):
        val(ws, r + 2 + k, 2 + j, D['desembolsos27'][i][p])
    frm(ws, r + 2 + k, 2 + len(periodos), f'=SUM(B{r + 2 + k}:{COL(1 + len(periodos))}{r + 2 + k})', font=NEGRITA)
anchos(ws, [14, 14, 80, 40, 28, 18])

# ---------------------------------------------------------------- auditoría de cierre: fuentes y usos
ws = hoja('Fuentes y usos', 'Fuentes y usos del dinero por año', 'Aportes justo a tiempo: la caja nunca queda negativa. Valores del modelo en azul; caja inicial y final con fórmulas. La columna de control compara con el modelo.')
fila = 4
for i in IMPL:
    A = D['impl'][i]['fuentes']['anual']
    ws.cell(fila, 1, f"{i} · {D['impl'][i]['nombre']}").font = NEGRITA
    cabecera(ws, fila + 1, ['Año', 'Caja inicial', 'Cobros de ventas', 'Aportes externos nuevos', 'Gastos operativos', 'Inversión fija', 'Capital de trabajo', 'Reposiciones', 'Retiro al seminario', 'Caja final', 'Caja final del modelo', 'Diferencia'])
    r0_ = fila + 2
    for y in range(NA):
        r_ = r0_ + y
        ws.cell(r_, 1, str(ANIOS[y])).font = NEGRO
        if y == 0: val(ws, r_, 2, 0)
        else: frm(ws, r_, 2, f'=J{r_ - 1}')
        for j, k in enumerate(['cobros', 'aporte', 'gastos', 'inv_fija', 'capital_trabajo', 'reposicion', 'retiro']):
            val(ws, r_, 3 + j, round(A[k][y], 2))
        frm(ws, r_, 10, f'=B{r_}+C{r_}+D{r_}-E{r_}-F{r_}-G{r_}-H{r_}-I{r_}', font=NEGRITA)
        val(ws, r_, 11, round(A['caja_final'][y], 2))
        frm(ws, r_, 12, f'=J{r_}-K{r_}')
    rt = r0_ + NA
    ws.cell(rt, 1, 'Total').font = NEGRITA
    for c in range(3, 10): frm(ws, rt, c, f'=SUM({COL(c)}{r0_}:{COL(c)}{rt - 1})', font=NEGRITA)
    ws.cell(rt + 1, 1, 'Efectivo externo máximo del modelo').font = NEGRO; val(ws, rt + 1, 4, round(D['impl'][i]['resumen']['ext'], 2))
    ws.cell(rt + 2, 1, 'Diferencia con la suma de aportes').font = NEGRO; frm(ws, rt + 2, 4, f'=D{rt}-D{rt + 1}')
    fila = rt + 4
anchos(ws, [34, 14, 16, 18, 16, 14, 16, 14, 18, 14, 18, 12])

# ---------------------------------------------------------------- auditoría de cierre: economía por actividad
ws = hoja('Economía por actividad', 'Economía por actividad en régimen, promedio de 2042 a 2051', 'Margen = facturación − costo directo. Los costos comunes se restan una sola vez. El consumo propio valuado no es dinero.')
fila = 4
for i in IMPL:
    im = D['impl'][i]; EA = im['econ_act']; C = im['conciliacion']; cas = im['cascada']
    ws.cell(fila, 1, f"{i} · {im['nombre']}").font = NEGRITA
    cabecera(ws, fila + 1, ['Actividad', 'Unidad física', 'Escala en régimen', 'Facturación', 'Costo directo', 'Margen monetario', 'Consumo propio valuado', 'Jornales'])
    r0_ = fila + 2; filas_ = sorted(EA.items(), key=lambda kv: -kv[1]['reg']['facturacion'])
    for k_, (a_, e) in enumerate(filas_):
        r_ = r0_ + k_; nom = next((x['n'] for x in D['actividades'] if x['a'] == a_), a_)
        ws.cell(r_, 1, nom).font = NEGRO; ws.cell(r_, 2, e['unidad_fisica']).font = NEGRO
        val(ws, r_, 3, round(e['reg']['fisico'], 2), '#,##0.0')
        val(ws, r_, 4, round(e['reg']['facturacion'], 2)); val(ws, r_, 5, round(e['reg']['costo_directo'], 2))
        frm(ws, r_, 6, f'=D{r_}-E{r_}'); val(ws, r_, 7, round(e['reg']['ahorro'], 2)); val(ws, r_, 8, round(e['reg']['jornales'], 1), '#,##0')
    rt = r0_ + len(filas_)
    ws.cell(rt, 1, 'Total de actividades').font = NEGRITA
    for c in (4, 5, 6, 7, 8): frm(ws, rt, c, f'=SUM({COL(c)}{r0_}:{COL(c)}{rt - 1})', font=NEGRITA)
    reg = lambda arr: sum(arr[15:25]) / 10.0
    pasos = [('Teca de lindero y otros ingresos', reg(C['teca']) + reg(C['otros_ventas'])), ('Crédito de nitrógeno y otros ajustes de costo', -reg(C['otros_costos'])),
             ('Mano de obra contratada', -cas['mano_obra']), ('Estructura y coordinación', -cas['estructura']), ('Inversiones', -cas['inversion']), ('Reposiciones', -cas['reposicion'])]
    for k_, (n_, v_) in enumerate(pasos):
        ws.cell(rt + 1 + k_, 1, n_).font = NEGRO; val(ws, rt + 1 + k_, 6, round(v_, 2))
    ra = rt + 1 + len(pasos)
    ws.cell(ra, 1, 'Aporte económico consolidado').font = NEGRITA
    frm(ws, ra, 6, f'=F{rt}+G{rt}+SUM(F{rt + 1}:F{ra - 1})', font=NEGRITA)
    ws.cell(ra + 1, 1, 'Aporte del modelo, para control').font = NEGRO; val(ws, ra + 1, 6, round(cas['aporte'], 2))
    ws.cell(ra + 2, 1, 'Diferencia').font = NEGRO; frm(ws, ra + 2, 6, f'=F{ra}-F{ra + 1}')
    fila = ra + 4
anchos(ws, [52, 30, 16, 16, 16, 18, 20, 12])

# ---------------------------------------------------------------- auditoría de cierre: hallazgos y antes y después
ws = hoja('Auditoría', 'Auditoría de cierre del 11/12/2026', 'Indicadores antes y después de la auditoría, con el gasto fijo de USD 495.000, y matriz de hallazgos. Los valores vigentes están en Resumen y en Corrección demográfica.')
cabecera(ws, 4, ['Propuesta', 'Efectivo externo antes', 'Después', 'Aporte antes', 'Después', 'Año del 60 % antes', 'Después', 'Valor actual antes', 'Después'])
for k, i in enumerate(IMPL):
    a_, r_ = D['impl'][i]['antes'], D['impl'][i]['antes_demo']
    ws.cell(5 + k, 1, f"{i} · {D['impl'][i]['nombre']}").font = NEGRO
    for j, v_ in enumerate([a_['ext'], r_['ext'], a_['aporte'], r_['aporte']]): val(ws, 5 + k, 2 + j, round(v_))
    val(ws, 5 + k, 6, a_['a60'], '0'); val(ws, 5 + k, 7, r_['anio60'], '0'); val(ws, 5 + k, 8, round(a_['van'])); val(ws, 5 + k, 9, round(r_['van']))
r = 11
cabecera(ws, r, ['Hallazgo', 'Gravedad', 'Sección', 'Problema', 'Causa raíz', 'Evidencia', 'Impacto', 'Corrección', 'Prueba', 'Estado'])
for k, x in enumerate(D['auditoria']['hallazgos']):
    for j, key in enumerate(['id', 'sev', 'sec', 'prob', 'causa', 'evid', 'imp', 'corr', 'prueba', 'estado']):
        c_ = ws.cell(r + 1 + k, 1 + j, x[key]); c_.font = NEGRO; c_.alignment = Alignment(wrap_text=True, vertical='top')
anchos(ws, [34, 18, 22, 50, 40, 36, 36, 50, 30, 22])

ws = hoja('Corrección demográfica', 'Corrección demográfica del 11/12/2026', 'Antes: gasto fijo de USD 495.000. Cálculo A: mismos flujos productivos con el gasto nuevo. Cálculo B: suma los efectos directos de la nueva población. Valores de régimen, promedio de 2042 a 2051.')
_ind = [('Gasto de comparación', 'gasto', USD), ('Facturación', 'ventas', USD), ('Flujo monetario', 'caja', USD), ('Ahorro alimentario (no es efectivo)', 'evitado', USD),
        ('Aporte económico', 'aporte', USD), ('Cobertura económica', 'cobertura', PCT), ('Cobertura monetaria', 'cobertura_caja', PCT), ('Efectivo transferible 2027 a 2046', 'retiros_20', USD),
        ('Primer año con efectivo transferible', 'primer_retiro', '0'), ('Efectivo externo necesario', 'ext', USD), ('Puestos remunerados equivalentes', 'emp', NUM), ('Valor actual neto', 'van', USD),
        ('Año del primer aporte positivo', 'primer_aporte', '0'), ('Año del 60 % del gasto', 'anio60', '0'), ('Año del 100 % del gasto', 'anio100', '0')]
fila = 4
for i in IMPL:
    ws.cell(fila, 1, f"Propuesta {i} · {D['impl'][i]['nombre']}").font = NEGRITA
    cabecera(ws, fila + 1, ['Indicador', 'Antes', 'Cálculo A', 'Cálculo B', 'Diferencia B − antes'])
    for k, (n, key, fm) in enumerate(_ind):
        r = fila + 2 + k
        ws.cell(r, 1, n).font = NEGRO
        for j, src in enumerate([D['impl'][i]['antes_demo'], D['impl'][i]['calculo_a'], D['impl'][i]['resumen']]):
            v_ = src.get(key)
            if v_ is None: ws.cell(r, 2 + j, 'no llega').font = NEGRO
            else: val(ws, r, 2 + j, v_, fm)
        if fm != '0': frm(ws, r, 5, f'=IF(AND(ISNUMBER(D{r}),ISNUMBER(B{r})),D{r}-B{r},"")', fm)
    fila += len(_ind) + 4
anchos(ws, [42, 16, 16, 16, 20])

ws = hoja('Destino de la producción', 'Destino de toda la producción', 'Promedio de 2042 a 2046. Sin destino = producción + entradas − (casa + transformación + uso interno + venta + merma + existencias), con fórmula. Aporte = facturación + consumo valuado − costos, con fórmula.')
NOMP = lambda p: 'Maíz' if p == 'maiz' else D['productos'].get(p, {}).get('n', p)
UNIP = lambda p: 'kg' if p == 'maiz' else D['productos'].get(p, {}).get('u_txt', '')
reg5 = lambda v: sum(v[15:20]) / 5.0
fila = 4
for i in IMPL:
    MX = D['impl'][i]['matriz']; prods = [p for p in MX['fis'] if max(MX['fis'][p]['produccion']) > 0.5]
    prods.sort(key=lambda p: -reg5(MX['eco'][p]['aporte']))
    ws.cell(fila, 1, f"Propuesta {i} · {D['impl'][i]['nombre']}").font = NEGRITA
    cabecera(ws, fila + 1, ['Producto', 'Unidad', 'Producción', 'Entradas', 'Casa', 'Transformación', 'Uso interno', 'Venta', 'Merma', 'Existencias', 'Sin destino'])
    for k_, p in enumerate(prods):
        r = fila + 2 + k_; f = MX['fis'][p]
        ws.cell(r, 1, NOMP(p)).font = NEGRO; ws.cell(r, 2, UNIP(p)).font = NEGRO
        for j, key in enumerate(['produccion', 'entradas', 'autoconsumo', 'transformacion', 'uso_interno', 'venta', 'merma', 'existencias']):
            val(ws, r, 3 + j, round(reg5(f[key]), 1), NUM)
        frm(ws, r, 11, f'=C{r}+D{r}-SUM(E{r}:J{r})', NUM)
    fila = fila + 3 + len(prods)
    cabecera(ws, fila, ['Producto', '', 'Facturación', 'Consumo valuado', 'Costos directos', 'Margen monetario', 'Aporte económico'])
    r0e = fila + 1
    for k_, p in enumerate(prods):
        r = r0e + k_; e = MX['eco'][p]
        ws.cell(r, 1, NOMP(p)).font = NEGRO
        val(ws, r, 3, round(reg5(e['facturacion'])), USD); val(ws, r, 4, round(reg5(e['ahorro'])), USD); val(ws, r, 5, round(reg5(e['costos'])), USD)
        frm(ws, r, 6, f'=C{r}-E{r}', USD); frm(ws, r, 7, f'=C{r}+D{r}-E{r}', USD)
    r = r0e + len(prods); C_ = MX['comunes']
    comunes = [('Teca de lindero', reg5(C_['teca']), 0), ('Canales comerciales', 0, reg5(C_['canales']) + reg5(C_['otras_actividades'])), ('Nitrógeno del estiércol', 0, reg5(C_['credito_N'])),
               ('Mano de obra contratada', 0, reg5(C_['mano_obra'])), ('Estructura y coordinación', 0, reg5(C_['estructura'])), ('Inversión y reposición', 0, reg5(C_['inversion']))]
    for k_, (n_, fac_, cos_) in enumerate(comunes):
        rr = r + k_; ws.cell(rr, 1, n_).font = SUB
        val(ws, rr, 3, round(fac_), USD); val(ws, rr, 4, 0, USD); val(ws, rr, 5, round(cos_), USD)
        frm(ws, rr, 6, f'=C{rr}-E{rr}', USD); frm(ws, rr, 7, f'=C{rr}+D{rr}-E{rr}', USD)
    rt = r + len(comunes)
    ws.cell(rt, 1, 'Aporte del período').font = NEGRITA
    frm(ws, rt, 7, f'=SUM(G{r0e}:G{rt - 1})', USD, font=NEGRITA).border = LINEA
    ws.cell(rt + 1, 1, 'Aporte del modelo, promedio de 2042 a 2046').font = SUB
    val(ws, rt + 1, 7, round(reg5(D['impl'][i]['anual']['aporte'])), USD)
    ws.cell(rt + 2, 1, 'Diferencia por redondeo').font = SUB
    frm(ws, rt + 2, 7, f'=G{rt}-G{rt + 1}', USD)
    fila = rt + 5
ws.cell(fila, 1, 'Parámetros de destino').font = NEGRITA
cabecera(ws, fila + 1, ['Parámetro', 'Valor', 'Unidad', 'Clase', 'Origen'])
for k_, x in enumerate(D['destinos']['param']):
    r = fila + 2 + k_; ws.cell(r, 1, x['n']).font = NEGRO
    if x['v'] is None: ws.cell(r, 2, 'ver origen').font = NEGRO
    else: val(ws, r, 2, x['v'], '0.00').fill = FAMA
    for j, key in enumerate(['u', 'clase', 'f']): ws.cell(r, 3 + j, x[key]).font = NEGRO
fila = fila + 3 + len(D['destinos']['param'])
ws.cell(fila, 1, 'Ventas condicionadas a conseguir compradores, suma de 2027 a 2046').font = NEGRITA
cabecera(ws, fila + 1, ['Propuesta', '', 'Pollo mayorista', 'Legumbres', 'Maní en cáscara', 'Total'])
for k_, i in enumerate(IMPL):
    r = fila + 2 + k_; c_ = D['impl'][i]['condicionado']['total']; ws.cell(r, 1, f"{i} · {D['impl'][i]['nombre']}").font = NEGRO
    for j, key in enumerate(['pollo_mayorista', 'legumbres', 'mani_cascara']): val(ws, r, 3 + j, c_[key], USD)
    frm(ws, r, 6, f'=SUM(C{r}:E{r})', USD)
anchos(ws, [44, 14, 14, 14, 14, 16, 14, 14, 12, 12, 12])

# ---------------------------------------------------------------- huerta y frutales por especie (11/12/2026)
AG = D['agro']; E = AG['especies']; MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
# ---------------------------------------------------------------- sistema comercial (11/12/2026)
CM = D['comercial']; CNOM = {c['id']: c['n'] for c in CM['canales']}; LNOM = {l['id']: l['n'] for l in CM['localidades']}; LNOM['FIN'] = 'Finca'
ws = hoja('Sistema comercial', 'Sistema comercial profesional', 'Sin venta por pedidos individuales. Valores del modelo en azul; diferencias, márgenes, equilibrios y totales con fórmulas. Las capacidades de canal son demanda estimada.')
f = 4
ws.cell(f, 1, 'Modelo anterior (venta por pedidos) y modelo comercial profesional').font = NEGRITA; f += 1
for i in IMPL:
    ws.cell(f, 1, f'Propuesta {i} · {D["impl"][i]["nombre"]}').font = NEGRITA; f += 1
    cabecera(ws, f, ['Indicador', 'Modelo anterior', 'Modelo comercial profesional', 'Diferencia', 'Causa']); f += 1
    for r in D['impl'][i]['antes_comercial']:
        fm_ = {'usd': USD, 'usd2': '#,##0.00', 'pct': PCT, 'n1': NUM, 'anio': '0'}[r['tipo']]
        ws.cell(f, 1, r['n'])
        val(ws, f, 2, r['antes'] if r['antes'] is not None else 'no llega', fm_); val(ws, f, 3, r['despues'] if r['despues'] is not None else 'no llega', fm_)
        if r['tipo'] != 'anio' and r['antes'] is not None and r['despues'] is not None: frm(ws, f, 4, f'=C{f}-B{f}', fm_)
        ws.cell(f, 5, r['causa']).alignment = Alignment(wrap_text=True); f += 1
    f += 1
ws.cell(f, 1, 'Matriz de precios por canal: USD por unidad, precio de pueblo (Pedro Pablo Gómez, Jipijapa, Paján y Puerto López)').font = NEGRITA; f += 1
ORDC = ['MAY', 'MIN', 'INS', 'LOC', 'ORI']
cabecera(ws, f, ['Producto', 'Unidad'] + [CNOM[c] for c in ORDC] + [f'Costo comercial {c}' for c in ORDC[:4]] + [f'Margen neto {c}' for c in ORDC[:4]] + ['Certeza', 'Origen del dato']); f += 1
for r in CM['matriz']:
    ws.cell(f, 1, r['n']); ws.cell(f, 2, r['u'])
    for k, c in enumerate(ORDC):
        if c in r['precios']: val(ws, f, 3 + k, r['precios'][c]['pueblo'], '#,##0.00')
    for k, c in enumerate(ORDC[:4]):
        if c in r['costo']:
            val(ws, f, 8 + k, r['costo'][c], '#,##0.00')
            frm(ws, f, 12 + k, f'={COL(3 + k)}{f}-{COL(8 + k)}{f}', '#,##0.00')
    ws.cell(f, 16, r['cert']); ws.cell(f, 17, r['fuente']); f += 1
f += 1
for i in IMPL:
    ws.cell(f, 1, f'Red comercial de la implementación {i}, promedio de 2042 a 2046').font = NEGRITA; f += 1
    cabecera(ws, f, ['Canal', 'Localidad', 'Clientes', 'Ventas por año', 'Costo comercial', 'Margen comercial', 'Plazo de pago, días', 'Productos principales']); f += 1
    f0 = f
    for r in CM['impl'][i]['red']:
        ws.cell(f, 1, CNOM[r['canal']]); ws.cell(f, 2, LNOM[r['loc']]); val(ws, f, 3, r['clientes'], NUM); val(ws, f, 4, r['ing']); val(ws, f, 5, r['costo'])
        frm(ws, f, 6, f'=D{f}-E{f}'); val(ws, f, 7, r['plazo'], ENT); ws.cell(f, 8, ', '.join(p[0] for p in r['productos'])); f += 1
    ws.cell(f, 1, 'Total').font = NEGRITA
    for c_ in (3, 4, 5, 6): frm(ws, f, c_, f'=SUM({COL(c_)}{f0}:{COL(c_)}{f - 1})', NUM if c_ == 3 else USD, NEGRITA)
    f += 2
ws.cell(f, 1, 'Locales propios: evaluación con la implementación C').font = NEGRITA; f += 1
cabecera(ws, f, ['Localidad', 'Alquiler por año', 'Adecuación y equipos', 'Personal mínimo por año', 'Costo fijo por año', 'Margen adicional sobre la venta', 'Venta de equilibrio', 'Capacidad', 'Venta proyectada', 'Decisión']); f += 1
for e in CM['locales_eval']:
    ws.cell(f, 1, e['n']); val(ws, f, 2, e['renta']); val(ws, f, 3, e['adecuacion']); val(ws, f, 4, e['personal_min']); val(ws, f, 5, e['fijo']); val(ws, f, 6, e['tasa'], PCT)
    frm(ws, f, 7, f'=IFERROR(E{f}/F{f},0)'); val(ws, f, 8, e['capacidad']); val(ws, f, 9, e['ventas']); ws.cell(f, 10, e['decision']); f += 1
f += 1
ws.cell(f, 1, 'Estrategias con la producción de la implementación C').font = NEGRITA; f += 1
cabecera(ws, f, ['Estrategia', 'Aporte por año', 'VAN a 10 %', 'Efectivo externo', 'Sin vender en régimen, USD por año', 'Locales']); f += 1
for e in CM['estrategias'] + CM['locales_comp']:
    ws.cell(f, 1, e['n']); val(ws, f, 2, e['aporte']); val(ws, f, 3, e['van']); val(ws, f, 4, e['ext']); val(ws, f, 5, e.get('sin_vender_usd', 0))
    ws.cell(f, 6, ', '.join(f'{LNOM[x[0]]} {x[1]}' for x in e['locales']) or 'ninguno'); f += 1
f += 1
for i in IMPL:
    ws.cell(f, 1, f'Serie anual de la implementación {i}').font = NEGRITA; f += 1
    cabecera(ws, f, ['Año'] + [CNOM[c] for c in ORDC] + ['Ventas totales', 'Costo comercial', 'Cuentas por cobrar', 'Stock', 'Aumento del capital de trabajo', 'Locales', 'Camiones', 'Clientes', 'Puestos comerciales']); f += 1
    for a in CM['impl'][i]['serie']:
        val(ws, f, 1, a['anio'], '0', NEGRO)
        for k, c in enumerate(ORDC): val(ws, f, 2 + k, a['canal'].get(c, 0))
        frm(ws, f, 7, f'=SUM(B{f}:F{f})'); val(ws, f, 8, a['costo_total']); val(ws, f, 9, a['cxc']); val(ws, f, 10, a['stock']); val(ws, f, 11, a['ctc'])
        val(ws, f, 12, len(a['locales']), ENT); val(ws, f, 13, a['camiones'], ENT); val(ws, f, 14, a['clientes'], ENT); val(ws, f, 15, a['fte'], NUM); f += 1
    f += 1
ws.cell(f, 1, 'Fuentes').font = NEGRITA; f += 1
for r in CM['fuentes']: ws.cell(f, 1, r[0]); ws.cell(f, 2, r[1]); ws.cell(f, 3, r[2]); f += 1
f += 1; ws.cell(f, 1, 'Hipótesis').font = NEGRITA; f += 1
for r in CM['hipotesis']: ws.cell(f, 1, r[0]); ws.cell(f, 2, r[1]); ws.cell(f, 3, r[2]); f += 1
anchos(ws, [44, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 14, 60])

ws = hoja('Huerta y frutales', 'Huerta y frutales por especie', 'Régimen, promedio de 2042 a 2046. Cantidades del modelo en azul; facturación, consumo valuado, margen y aporte con fórmulas a partir de los precios de la tabla de parámetros.')
ws.cell(4, 1, 'Parámetros comerciales por especie').font = NEGRITA
cabecera(ws, 5, ['Especie', 'Grupo', 'Demanda de la casa, kg por persona y año', 'Compra evitada, USD/kg', 'Venta al comercio, USD/kg', 'Productor, USD/kg', 'Merma comercial', 'Acondicionamiento, USD/kg', 'Conservación, meses', 'Clase de certeza', 'Fuente'])
FILA_P = {}
for k_, (e, v) in enumerate(E.items()):
    r = 6 + k_; FILA_P[e] = r
    ws.cell(r, 1, v['n']).font = NEGRO; ws.cell(r, 2, 'huerta' if v['g'] == 'huerta' else 'frutales').font = NEGRO
    val(ws, r, 3, v['dem'], '0.0').fill = FAMA
    for j, key in enumerate(['pa', 'pv', 'pprod']): val(ws, r, 4 + j, v[key], '0.00').fill = FAMA
    val(ws, r, 7, v['merma'], PCT); val(ws, r, 8, v['acond'], '0.00'); val(ws, r, 9, v['alm'], ENT)
    ws.cell(r, 10, v['clase']).font = NEGRO; ws.cell(r, 11, v['f']).font = NEGRO
fila = 7 + len(E)
for i in IMPL:
    s = D['impl'][i]['agro']['especies']; fru = D['impl'][i]['agro']['fru_ha'][15]
    ws.cell(fila, 1, f"Propuesta {i} · {D['impl'][i]['nombre']} · frutales {fru:.2f} ha en régimen".replace('.', ',')).font = NEGRITA
    cabecera(ws, fila + 1, ['Especie', 'Producción, kg', 'Casa, kg', 'Venta, kg', 'Merma, kg', 'Compostera, kg', 'Costos', 'Facturación', 'Consumo valuado', 'Margen', 'Aporte', 'Control: facturación del modelo', 'Precio neto promedio por canal, USD/kg'])
    r0 = fila + 2
    for k_, e in enumerate(E):
        r = r0 + k_; x = s.get(e, {}); f_ = D['impl'][i]['matriz']['fis'].get(e)
        ws.cell(r, 1, E[e]['n']).font = NEGRO
        for j, key in enumerate(['prod', 'casa', 'venta', 'merma']): val(ws, r, 2 + j, x.get(key, 0), ENT)
        val(ws, r, 6, sum(f_['uso_interno'][15:20]) / 5 if f_ else 0, ENT); val(ws, r, 7, x.get('costos', 0), USD)
        pr = FILA_P[e]
        vk_ = x.get('venta', 0); val(ws, r, 13, (x.get('fact', 0) / vk_) if vk_ > 1e-9 else 0, '0.0000')   # mezcla de comercio, institucional y local propio del modelo
        frm(ws, r, 8, f"=D{r}*M{r}"); frm(ws, r, 9, f"=C{r}*'Huerta y frutales'!$D${pr}")
        frm(ws, r, 10, f'=H{r}-G{r}'); frm(ws, r, 11, f'=J{r}+I{r}'); val(ws, r, 12, x.get('fact', 0), USD)
    r = r0 + len(E); ws.cell(r, 1, 'Total').font = NEGRITA
    for c in range(2, 13): frm(ws, r, c, f'=SUM({COL(c)}{r0}:{COL(c)}{r - 1})', ENT if c < 7 else USD, NEGRITA)
    fila = r + 2
ws.cell(fila, 1, 'Sectores de la huerta: cultivo de cada mes (los meses de cosecha van en mayúsculas)').font = NEGRITA
cabecera(ws, fila + 1, ['Sector', 'm²'] + MESES)
for k_, sct in enumerate(AG['huerta']['sectores']):
    r = fila + 2 + k_; ws.cell(r, 1, f"{sct['id']} · {sct['n']}").font = NEGRO; val(ws, r, 2, sct['m2'], ENT)
    for m in range(1, 13):
        c_ = next((c for c in sct['ciclos'] if m in c['campo']), None)
        if c_: ws.cell(r, 2 + m, (c_['n'].upper() if m in c_['cosecha'] else c_['n'].lower())[:14]).font = NEGRO
r = fila + 2 + len(AG['huerta']['sectores']); ws.cell(r, 1, 'Superficie física').font = NEGRITA; frm(ws, r, 2, f'=SUM(B{fila + 2}:B{r - 1})', ENT, NEGRITA)
ws.cell(r + 1, 1, f"Superficie sembrada acumulada en el año, con el abono verde: {AG['huerta']['sembrada_m2']:,.0f} m²".replace(',', '.')).font = NEGRO
anchos(ws, [44, 14, 14, 14, 14, 14, 14, 14, 14, 14, 60, 16, 12, 12])

# ---------------------------------------------------------------- suero en la ración porcina (11/12/2026)
SU_ = D['suero']
ws = hoja('Suero', 'Suero de la quesería en la ración porcina', 'Suero generado = leche procesada − queso; pérdida de manejo del 2 %. El ahorro es menor costo de la ración: transferencia interna, no facturación. Valores del modelo en azul; balances y ahorro neto con fórmulas.')
ws.cell(4, 1, 'Jornal, USD').font = NEGRO; val(ws, 4, 2, D['impl']['C']['suero']['param']['jornal'], USD).fill = FAMA
ws.cell(5, 1, 'Pérdida de manejo').font = NEGRO; val(ws, 5, 2, SU_['log']['perdida'], PCT).fill = FAMA
fila = 7
for i in IMPL:
    S = D['impl'][i]['suero']
    ws.cell(fila, 1, f"Propuesta {i} · {D['impl'][i]['nombre']}").font = NEGRITA
    cabecera(ws, fila + 1, ['Año', 'Leche procesada, L', 'Queso, kg', 'Suero generado, L', 'Pérdida, L', 'Disponible, L', 'En la ración, L', 'A la compostera, L', 'Maíz sustituido, kg', 'Soya y otros, USD',
                            'Ahorro bruto', 'Manejo', 'Jornales', 'Jornales, USD', 'Equipo', 'Ahorro neto', 'Control: generado del modelo'])
    r0 = fila + 2
    for y in range(NA):
        r = r0 + y; ws.cell(r, 1, str(ANIOS[y])).font = NEGRO
        val(ws, r, 2, S['leche'][y], ENT); val(ws, r, 3, S['queso_kg'][y], ENT)
        frm(ws, r, 4, f'=B{r}-C{r}', ENT); frm(ws, r, 5, f'=D{r}*$B$5', ENT); frm(ws, r, 6, f'=D{r}-E{r}', ENT)
        val(ws, r, 7, S['usado'][y], ENT); frm(ws, r, 8, f'=F{r}-G{r}', ENT); val(ws, r, 9, S['dmaiz'][y], ENT); val(ws, r, 10, S['dresto'][y], USD)
        val(ws, r, 11, S['ahorro'][y], USD); val(ws, r, 12, S['costo'][y], USD); val(ws, r, 13, S['jornales'][y], NUM); frm(ws, r, 14, f'=M{r}*$B$4', USD)
        val(ws, r, 15, S['inversion'][y], USD); frm(ws, r, 16, f'=K{r}-L{r}-N{r}-O{r}', USD); val(ws, r, 17, S['generado'][y], ENT)
    r = r0 + NA; ws.cell(r, 1, 'Total').font = NEGRITA
    for c in range(2, 18): frm(ws, r, c, f'=SUM({COL(c)}{r0}:{COL(c)}{r - 1})', USD if c in (10, 11, 12, 14, 15, 16) else ENT, NEGRITA)
    fila = r + 2
ws.cell(fila, 1, 'Ración media por animal y día en 2040, implementación C').font = NEGRITA
fila += 1
for c, cc in D['impl']['C']['suero']['comparacion'].items():
    rr = cc['anios'][13]; cat = next(x for x in SU_['cat'] if x['k'] == c)
    ws.cell(fila, 1, cat['n']).font = NEGRITA
    cabecera(ws, fila + 1, ['Indicador', 'Dieta actual', 'Dieta con suero', 'Diferencia'])
    filas = [('Maíz, kg', rr['base']['maiz'], rr['suero']['maiz'], '0.000'), ('Soya, kg', rr['base']['soya'], rr['suero']['soya'], '0.000'),
             ('Otros ingredientes, kg', sum(rr['base'][z] for z in ('polvillo', 'aceite', 'nucleo', 'carbonato')), sum(rr['suero'][z] for z in ('polvillo', 'aceite', 'nucleo', 'carbonato')), '0.000'),
             ('Suero líquido, L', 0, rr['W'], '0.00'), ('Materia seca total, kg', rr['ms0'], rr['ms1'], '0.000'), ('Energía metabolizable, kcal', rr['em0'], rr['em1'], ENT),
             ('Proteína bruta, g', rr['pb0'] * 10, rr['pb1'] * 10, ENT), ('Lisina digestible, g', rr['lys0'] * 10, rr['lys1'] * 10, '0.0'), ('Costo diario por animal, USD', rr['costo0'], rr['costo1'], '0.000')]
    for k_, (n, a_, b_, f_) in enumerate(filas):
        r = fila + 2 + k_; ws.cell(r, 1, n).font = NEGRO; val(ws, r, 2, a_, f_); val(ws, r, 3, b_, f_); frm(ws, r, 4, f'=C{r}-B{r}', f_)
    r = fila + 2 + len(filas); ws.cell(r, 1, 'Animales-día en el año').font = NEGRO; val(ws, r, 2, rr['dias'], ENT)
    ws.cell(r + 1, 1, 'Ahorro anual de la categoría, USD').font = NEGRO; frm(ws, r + 1, 4, f'=-D{r - 1}*B{r}', USD)
    fila = r + 3
ws.cell(fila, 1, 'Composición del suero líquido').font = NEGRITA
cabecera(ws, fila + 1, ['Componente', 'Valor', 'Fuente'])
for k_, x in enumerate(SU_['comp']):
    r = fila + 2 + k_
    for j, key in enumerate(['n', 'v', 'f']): ws.cell(r, 1 + j, x[key]).font = NEGRO
anchos(ws, [44, 16, 14, 16, 12, 14, 14, 16, 16, 14, 14, 12, 12, 14, 12, 14, 18])

tabla('Validaciones', 'Validaciones pendientes', 'Cada validación condiciona una parte del plan.',
      [('Código', lambda f, r: f['id'], None), ('Validación', lambda f, r: f['n'], None), ('Qué se mide', lambda f, r: f['que'], None),
       ('Motivo', lambda f, r: f['porque'], None), ('Responsable', lambda f, r: f['quien'], None), ('Plazo', lambda f, r: f['cuando'], None),
       ('Condiciona', lambda f, r: f['condiciona'], None), ('Si es desfavorable', lambda f, r: f['desfavorable'], None)], D['validaciones'])
tabla('Inconsistencias', 'Inconsistencias encontradas en la auditoría', '',
      [('Inconsistencia', lambda f, r: f['n'], None), ('Dónde estaba', lambda f, r: f['donde'], None), ('Corrección', lambda f, r: f['corr'], None),
       ('Estado', lambda f, r: f['estado'], None)], D['inconsistencias'])
tabla('Cambios', 'Registro de versiones', '',
      [('Versión', lambda f, r: f['v'], None), ('Fecha', lambda f, r: f['fecha'], None), ('Título', lambda f, r: f['t'], None),
       ('Descripción', lambda f, r: f['d'], None)], D['cambios'])
for n in ('Validaciones', 'Inconsistencias', 'Cambios'):
    for c in 'BCDEFGH':
        wb[n].column_dimensions[c].width = 36

# ------------------------------------------------------------------ versión 18: propuestas con tope estricto de efectivo externo
RO = D['reopt']; REC = RO['recomendada']
ws = hoja('Propuestas v19', 'Tres propuestas con tope estricto de efectivo externo', 'Valores del modelo en azul. Holgura, cumplimiento, diferencias y valor por dólar con fórmulas.')
cabecera(ws, 4, ['Indicador'] + [f'Propuesta {i}' for i in IMPL])
ws.cell(5, 1, 'Tope de efectivo externo').font = NEGRO
for k, i in enumerate(IMPL): val(ws, 5, 2 + k, RO['tope'][i], USD, AZUL).fill = FAMA
fila = 6; POS = {}
for f in RO['comparacion']:
    ws.cell(fila, 1, f['n']).font = NEGRO; POS[f['k']] = fila
    for k, i in enumerate(IMPL):
        v = f['v'][i]; fm = dict(usd=USD, pct=PCT, anio='0', n1=NUM, n0=ENT).get(f['t'])
        val(ws, fila, 2 + k, v if v is not None else 'no llega', fm, AZUL)
    fila += 1
ws.cell(fila, 1, 'Holgura bajo el tope').font = NEGRITA
for k, i in enumerate(IMPL): c = COL(2 + k); frm(ws, fila, 2 + k, f'={c}5-{c}{POS["ext"]}', USD, NEGRITA)
fila += 1; ws.cell(fila, 1, 'Cumple el tope (máximo déficit y suma de inyecciones)').font = NEGRITA
for k, i in enumerate(IMPL): c = COL(2 + k); frm(ws, fila, 2 + k, f'=IF(AND({c}{POS["ext"]}<={c}5,{c}{POS["aportes_externos"]}<={c}5),"sí","no")', None, NEGRITA)
fila += 2
ws.cell(fila, 1, 'Valor de cada tramo de capital').font = NEGRITA; fila += 1
cabecera(ws, fila, ['Tramo', 'Efectivo externo adicional', 'Aporte de régimen adicional', 'VAN de la explotación adicional', 'Valor actual del aporte adicional', 'VA del aporte por dólar'])
for x, y in (('A', 'B'), ('B', 'C'), ('A', 'C')):
    fila += 1; cx, cy = COL(2 + IMPL.index(x)), COL(2 + IMPL.index(y))
    ws.cell(fila, 1, f'{x} → {y}').font = NEGRO
    frm(ws, fila, 2, f'={cy}{POS["ext"]}-{cx}{POS["ext"]}'); frm(ws, fila, 3, f'={cy}{POS["aporte"]}-{cx}{POS["aporte"]}')
    frm(ws, fila, 4, f'={cy}{POS["van_explotacion"]}-{cx}{POS["van_explotacion"]}'); frm(ws, fila, 5, f'={cy}{POS["van_aporte"]}-{cx}{POS["van_aporte"]}')
    frm(ws, fila, 6, f'=IF(B{fila}>1000,E{fila}/B{fila},"—")', '0.00')
fila += 2
ws.cell(fila, 1, f'Caja mensual acumulada de 2027 a 2038 (USD)').font = NEGRITA; fila += 1
cabecera(ws, fila, ['Mes'] + [f'Propuesta {i}' for i in IMPL] + [f'Tope {i} (negativo)' for i in IMPL]); f0 = fila + 1
for m in range(len(RO['series']['A']['acum_mes'])):
    fila += 1; ws.cell(fila, 1, f'{["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"][m % 12]} {2027 + m // 12}').font = NEGRO
    for k, i in enumerate(IMPL):
        val(ws, fila, 2 + k, RO['series'][i]['acum_mes'][m], USD, AZUL)
        frm(ws, fila, 2 + len(IMPL) + k, f'=-{COL(2 + k)}$5', USD)
fila += 1; ws.cell(fila, 1, 'Mínimo (control)').font = NEGRITA
for k, i in enumerate(IMPL): frm(ws, fila, 2 + k, f'=MIN({COL(2 + k)}{f0}:{COL(2 + k)}{fila - 1})', USD, NEGRITA)
anchos(ws, [52, 18, 18, 18, 18, 18, 18])

ws = hoja('Robustez v19', f'Escenarios adversos de las tres propuestas', 'Plan fijo y política adaptativa. Valores del modelo en azul; cumplimiento del tope con fórmulas.')
cabecera(ws, 4, ['Propuesta', 'Escenario', 'Efectivo externo', 'Tope', 'Dentro del tope', 'Aporte', 'Ganancia monetaria', 'VAN explotación', 'Año 60 %', 'Adaptativa: efectivo', 'Adaptativa: dentro del tope', 'Adaptativa: aporte', 'Años congelados'])
fila = 4
for i in IMPL:
    for f in RO['robustez'][i]:
        fila += 1; ws.cell(fila, 1, i).font = NEGRO; ws.cell(fila, 2, f['n']).font = NEGRO
        val(ws, fila, 3, f['ext']); val(ws, fila, 4, RO['tope'][i]); frm(ws, fila, 5, f'=IF(C{fila}<=D{fila},"sí","no")', None)
        val(ws, fila, 6, f['aporte']); val(ws, fila, 7, f['caja']); val(ws, fila, 8, f['van_explotacion']); val(ws, fila, 9, f['anio60'] or 'no llega', '0')
        ad = f.get('adapt')
        if ad:
            val(ws, fila, 10, ad['ext']); frm(ws, fila, 11, f'=IF(J{fila}<=D{fila},"sí","no")', None); val(ws, fila, 12, ad['aporte']); ws.cell(fila, 13, ', '.join(str(x) for x in ad['congelamientos']) or 'ninguno').font = NEGRO
anchos(ws, [12, 60, 16, 14, 12, 16, 16, 16, 12, 16, 12, 16, 22])

ws = hoja('Actividades v19', f'Aporte de cada actividad, propuesta {REC}', 'Régimen 2042 a 2051. Aporte neto = aporte de la actividad menos su costo comercial asignado (fórmula).')
cabecera(ws, 4, ['Actividad', 'Inversión 20 años', 'Capital de trabajo', 'Facturación', 'Ahorro', 'Costo directo', 'Aporte antes de comercial', 'Costo comercial', 'Aporte neto', 'Inicio', 'Plena', 'Jornales', 'ha', 'Insumos externos', 'Riesgo comercial'])
fila = 4
for a in RO['actividades'][REC]:
    fila += 1; ws.cell(fila, 1, a['g']).font = NEGRO
    for j, k in enumerate(('inversion', 'capital_trabajo', 'facturacion', 'ahorro', 'costo_directo')): val(ws, fila, 2 + j, a[k])
    val(ws, fila, 7, (a['aporte'] or 0) + (a['costo_comercial'] or 0)); val(ws, fila, 8, a['costo_comercial']); frm(ws, fila, 9, f'=G{fila}-H{fila}')
    val(ws, fila, 10, a['inicio'], '0'); val(ws, fila, 11, a['pleno'], '0'); val(ws, fila, 12, a['jornales'], ENT); val(ws, fila, 13, a['ha'], NUM)
    ws.cell(fila, 14, a['dependencia']).font = NEGRO; ws.cell(fila, 15, a['riesgo']).font = NEGRO
fila += 1; ws.cell(fila, 1, 'Total').font = NEGRITA
for j in range(2, 10): frm(ws, fila, j, f'=SUM({COL(j)}5:{COL(j)}{fila - 1})', USD, NEGRITA)
anchos(ws, [22, 14, 14, 14, 12, 14, 16, 14, 14, 8, 8, 10, 8, 50, 12])

# ------------------------------------------------------------------ versión 19: VAN económico con fórmulas
F19 = D['refin']
ws = hoja('Económico v19', 'VAN monetario y VAN económico con fórmulas', 'Series anuales del modelo en azul. El jornal de la Orden y la tasa son supuestos editables (fondo amarillo).')
ws.cell(4, 1, 'Jornal de la Orden (USD)').font = NEGRITA; val(ws, 4, 2, 25.0, '0.00', AZUL).fill = FAMA
ws.cell(5, 1, 'Jornal de referencia de la Orden (USD)').font = NEGRITA; val(ws, 5, 2, 20.0, '0.00', AZUL).fill = FAMA
ws.cell(6, 1, 'Tasa de descuento').font = NEGRITA; val(ws, 6, 2, 0.10, PCT, AZUL).fill = FAMA
fila = 8
for i in IMPL:
    A_ = F19['auditoria_van'][i]['v19']['serie']; n = len(A_['caja'])
    ws.cell(fila, 1, f'Propuesta {i}').font = NEGRITA; fila += 1
    cabecera(ws, fila, ['Concepto'] + [str(2027 + k) for k in range(n)]); fila += 1
    r_caja, r_ev, r_jor = fila, fila + 1, fila + 2
    for lab, ser, fr_ in (('Caja de la explotación', A_['caja'], r_caja), ('Ahorro alimentario', A_['evitado'], r_ev), ('Jornales de la Orden', A_['jor_orden'], r_jor)):
        ws.cell(fr_, 1, lab).font = NEGRO
        for k, v in enumerate(ser): val(ws, fr_, 2 + k, v, ENT if 'Jornales' in lab else USD, AZUL)
    r_e25, r_e20 = fila + 3, fila + 4
    ws.cell(r_e25, 1, 'Flujo económico con el jornal de la Orden').font = NEGRO; ws.cell(r_e20, 1, 'Flujo económico con el jornal de referencia').font = NEGRO
    for k in range(n):
        c = COL(2 + k)
        frm(ws, r_e25, 2 + k, f'={c}{r_caja}+{c}{r_ev}-$B$4*{c}{r_jor}'); frm(ws, r_e20, 2 + k, f'={c}{r_caja}+{c}{r_ev}-$B$5*{c}{r_jor}')
    last = COL(1 + n); rr = fila + 6
    ws.cell(rr, 1, 'VAN monetario de la explotación').font = NEGRITA; frm(ws, rr, 2, f'=NPV($B$6,B{r_caja}:{last}{r_caja})', USD, NEGRITA)
    ws.cell(rr + 1, 1, 'VAN económico con el jornal de la Orden').font = NEGRITA; frm(ws, rr + 1, 2, f'=NPV($B$6,B{r_e25}:{last}{r_e25})', USD, NEGRITA)
    ws.cell(rr + 2, 1, 'VAN económico con el jornal de referencia').font = NEGRITA; frm(ws, rr + 2, 2, f'=NPV($B$6,B{r_e20}:{last}{r_e20})', USD, NEGRITA)
    reg0 = COL(2 + 15)
    ws.cell(rr + 3, 1, 'Valor residual del flujo económico (perpetuidad del promedio 2042-2051)').font = NEGRO
    frm(ws, rr + 3, 2, f'=AVERAGE({reg0}{r_e25}:{last}{r_e25})/$B$6/(1+$B$6)^{n}', USD)
    ws.cell(rr + 4, 1, 'VAN económico con valor residual').font = NEGRITA; frm(ws, rr + 4, 2, f'=B{rr + 1}+B{rr + 3}', USD, NEGRITA)
    ws.cell(rr + 5, 1, 'Control: VAN económico del modelo a USD 25').font = NEGRO; val(ws, rr + 5, 2, F19['auditoria_van'][i]['v19']['van_econ_25'], USD, AZUL)
    fila = rr + 7
anchos(ws, [58] + [11] * 25)

ws = hoja('Comparación v18-v19', 'Versión 18 frente a versión 19', 'Valores del modelo en azul; diferencia con fórmula.')
cabecera(ws, 4, ['Propuesta', 'Indicador', 'Versión 18', 'Versión 19', 'Diferencia', 'Causa'])
fila = 4
for i in IMPL:
    for f in F19['comparacion'][i]:
        fila += 1; ws.cell(fila, 1, i).font = NEGRO; ws.cell(fila, 2, f['n']).font = NEGRO
        fm = dict(usd=USD, pct=PCT, anio='0', n1=NUM, n0=ENT).get(f['t'])
        val(ws, fila, 3, f['v18'] if f['v18'] is not None else 'no aplica', fm, AZUL); val(ws, fila, 4, f['v19'] if f['v19'] is not None else 'no aplica', fm, AZUL)
        if f['t'] != 'anio' and f['v18'] is not None and f['v19'] is not None: frm(ws, fila, 5, f'=D{fila}-C{fila}', fm)
        ws.cell(fila, 6, f['causa']).font = NEGRO; ws.cell(fila, 6).alignment = Alignment(wrap_text=True, vertical='top')
anchos(ws, [10, 52, 16, 16, 16, 80])

ws = hoja('Frontera v19', 'Frontera entre cobertura y valor económico', 'Cada punto: una estructura o una corrida del modelo. Valores del modelo en azul.')
cabecera(ws, 4, ['Tope', 'Punto', 'Cobertura', 'VAN económico USD 25', 'VAN económico USD 20', 'VAN monetario', 'Efectivo externo', 'Jornales de la Orden', 'Eficiente a USD 25', 'Eficiente a USD 20'])
fila = 4
FRX = F19['frontera']
for p in FRX['propuestas'] + FRX['optimizador'] + FRX['estructura']:
    fila += 1; ws.cell(fila, 1, p['cap']).font = NEGRO; ws.cell(fila, 2, p.get('n') or ('Sin ' + ', '.join(p['quitados']) if p['quitados'] else 'Estructura completa')).font = NEGRO
    val(ws, fila, 3, p['cob'], PCT); val(ws, fila, 4, p['van_econ_25']); val(ws, fila, 5, p['van_econ_20']); val(ws, fila, 6, p['van_expl']); val(ws, fila, 7, p['ext']); val(ws, fila, 8, p['jor_orden'], ENT)
    ws.cell(fila, 9, 'sí' if p['ef25'] else 'no').font = NEGRO; ws.cell(fila, 10, 'sí' if p['ef20'] else 'no').font = NEGRO
anchos(ws, [8, 60, 12, 16, 16, 16, 16, 14, 12, 12])

ws = hoja('Trabajo v19', 'Jornales por actividad y disponibilidad de la Orden', 'Régimen 2042 a 2051. Margen económico con fórmula: aporte menos jornales por el jornal de la Orden (hoja Económico v19).')
fila = 4
for i in IMPL:
    T = F19['trabajo'][i]
    ws.cell(fila, 1, f'Propuesta {i}').font = NEGRITA; fila += 1
    cabecera(ws, fila, ['Actividad', 'Jornales de régimen', 'Aporte de régimen', 'Aporte por jornal', 'Margen económico'])
    f0 = fila + 1
    for a in T['actividades']:
        fila += 1; ws.cell(fila, 1, a['n']).font = NEGRO; val(ws, fila, 2, a['jor'], ENT); val(ws, fila, 3, a['aporte'])
        frm(ws, fila, 4, f'=IF(B{fila}>0,C{fila}/B{fila},"—")', '#,##0.0'); frm(ws, fila, 5, f"=C{fila}-'Económico v19'!$B$4*B{fila}")
    fila += 1; ws.cell(fila, 1, 'Total').font = NEGRITA
    for j in (2, 3, 5): frm(ws, fila, j, f'=SUM({COL(j)}{f0}:{COL(j)}{fila - 1})', ENT if j == 2 else USD, NEGRITA)
    fila += 2
    cabecera(ws, fila, ['Disponibilidad de la Orden', 'Jornales de la Orden', 'Empleo pagado', 'Aporte', 'Cobertura', 'Efectivo externo'])
    for e in T['escenarios']:
        fila += 1; ws.cell(fila, 1, e['n']).font = NEGRO; val(ws, fila, 2, e['jor_orden'], ENT); val(ws, fila, 3, e['emp'], NUM); val(ws, fila, 4, e['aporte']); val(ws, fila, 5, e['cobertura'], PCT); val(ws, fila, 6, e['ext'])
    fila += 3
anchos(ws, [44, 16, 16, 16, 16, 16])

wb.save(SAL)
print('guardado', SAL)
