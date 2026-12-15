import os
import numpy as np
MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
LLU = np.array([183, 259, 304, 191, 121, 33, 12, 10, 12, 22, 16, 79.0])
ET0 = np.array([112, 104, 118, 111, 105, 93, 96, 102, 105, 108, 105, 112.0])
EF_RIEGO = 0.9
LLU_EF = 0.7
SIPA_TOM = 'SIPA, precio al productor de tomate riñón de invernadero: caja de unas 35 lb a USD 7,98 en diciembre de 2025'
ESP = dict(tomate=dict(n='Tomate riñón', g='huerta', dem=16.0, pa=1.0, pv=0.75, pprod=0.5, merma=0.1, acond=0.04, alm=0, f='Productor: ' + SIPA_TOM + '. Público: USD 0,30 a 0,65 la libra en mercados de Guayaquil (El Comercio). Venta al comercio: hipótesis entre ambos.', clase='Productor E; público E; comercio G', estac='Precio más alto de enero a mayo, cuando la costa cosecha menos'), pimiento=dict(n='Pimiento', g='huerta', dem=6.0, pa=1.1, pv=0.8, pprod=0.5, merma=0.08, acond=0.04, alm=0, f='Sin precio relevado. Hipótesis por comparación con el tomate.', clase='G', estac='Sube en la época de lluvias'), pepino=dict(n='Pepino', g='huerta', dem=8.0, pa=0.7, pv=0.5, pprod=0.3, merma=0.08, acond=0.03, alm=0, f='Sin precio relevado. Hipótesis.', clase='G', estac='Estable, con baja en la época seca por mayor oferta'), cebolla=dict(n='Cebolla colorada', g='huerta', dem=10.0, pa=1.1, pv=0.8, pprod=0.4, merma=0.05, acond=0.03, alm=3, f='Público: USD 0,50 la libra (Primicias, 2025). Productor: USD 18 el quintal en 2021 (El Comercio). Comercio: hipótesis.', clase='Público E; productor E; comercio G', estac='Muy variable por la cebolla importada del Perú'), zapallo=dict(n='Zapallo', g='huerta', dem=8.0, pa=0.6, pv=0.4, pprod=0.25, merma=0.04, acond=0.02, alm=3, f='Sin precio relevado. Hipótesis.', clase='G', estac='Más barato al final de las lluvias'), camote=dict(n='Camote', g='huerta', dem=7.0, pa=0.9, pv=0.6, pprod=0.3, merma=0.05, acond=0.02, alm=1, f='Público por comparación con la yuca: USD 0,45 la libra en la planilla de precios de la Orden. Productor por comparación con la yuca del SIPA (funda de 150 lb a USD 20,16).', clase='Comparable E; comercio G', estac='Estable'), berenjena=dict(n='Berenjena', g='huerta', dem=4.0, pa=1.0, pv=0.7, pprod=0.4, merma=0.08, acond=0.04, alm=0, f='Sin precio relevado. Hipótesis.', clase='G', estac='Estable'), acelga=dict(n='Acelga', g='huerta', dem=4.0, pa=1.5, pv=1.0, pprod=0.6, merma=0.15, acond=0.06, alm=0, f='Sin precio relevado. Hipótesis a partir del atado de hojas.', clase='G', estac='Más cara en las lluvias por daño de hojas'), lechuga=dict(n='Lechuga de hoja suelta para calor', g='huerta', dem=3.0, pa=1.5, pv=1.0, pprod=0.6, merma=0.15, acond=0.06, alm=0, f='Sin precio relevado. Hipótesis.', clase='G', estac='Solo se cultiva de junio a noviembre, la época más fresca'), cilantro=dict(n='Cilantro y culantro', g='huerta', dem=2.0, pa=2.0, pv=1.4, pprod=0.8, merma=0.15, acond=0.06, alm=0, f='Sin precio relevado. Hipótesis a partir del atado.', clase='G', estac='Estable'), aromaticas=dict(n='Hierbas aromáticas y ají', g='huerta', dem=1.5, pa=3.0, pv=2.0, pprod=1.0, merma=0.15, acond=0.08, alm=0, f='Albahaca, orégano, hierba luisa, cebollín y ají. Sin precio relevado. Hipótesis.', clase='G', estac='Estable'), naranja=dict(n='Naranja', g='fruta', dem=24.0, pa=0.45, pv=0.3, pprod=0.2, merma=0.08, acond=0.02, alm=1, f='Productor y mayorista: USD 4 el ciento en Chone (El Diario, mayo de 2026); de USD 2 a 7 el ciento según la calidad en el mercado mayorista de Portoviejo (julio de 2025). Un ciento pesa unos 20 kg. Precio al público y al comercio: hipótesis.', clase='Productor E; comercio G', estac='Cosecha principal de mayo a agosto, con precio bajo; naranja veranera de octubre a diciembre'), mandarina=dict(n='Mandarina', g='fruta', dem=6.0, pa=0.7, pv=0.5, pprod=0.42, merma=0.08, acond=0.02, alm=1, f='Mayorista: USD 5 a 5,50 el ciento en Chone (El Diario, mayo de 2026). Un ciento pesa unos 12 kg.', clase='Mayorista E; comercio G', estac='Cosecha de abril a agosto'), limon=dict(n='Limón sutil', g='fruta', dem=6.0, pa=1.2, pv=0.8, pprod=0.55, merma=0.08, acond=0.02, alm=0, f='SIPA, precio al productor de la malla de unas 80 lb: de USD 6,16 a 46,24 en 2025, USD 11,55 en diciembre de 2025. Promedio usado: USD 20 la malla.', clase='Productor E, muy variable; comercio G', estac='Escasez y precio alto de agosto a octubre'), aguacate=dict(n='Aguacate', g='fruta', dem=10.0, pa=2.0, pv=1.5, pprod=1.15, merma=0.1, acond=0.03, alm=0, f='SIPA, precio al productor del aguacate fuerte: gaveta de unas 44 lb de USD 18,25 a 39,88 en 2024 y 2025; USD 23 en diciembre de 2025.', clase='Productor E; comercio G', estac='Temporada de junio a octubre en la costa'), guanabana=dict(n='Guanábana', g='fruta', dem=4.0, pa=1.5, pv=1.1, pprod=0.8, merma=0.15, acond=0.04, alm=0, f='Sin precio relevado. Hipótesis.', clase='G', estac='Temporada de julio a octubre'), papaya=dict(n='Papaya', g='fruta', dem=12.0, pa=0.9, pv=0.6, pprod=0.5, merma=0.12, acond=0.03, alm=0, f='Productor: USD 0,50 a 0,94 por kg en Ecuador (Tridge, abril de 2025). Comercio: hipótesis.', clase='Productor F; comercio G', estac='Producción todo el año'), maracuya=dict(n='Maracuyá', g='fruta', dem=8.0, pa=1.0, pv=0.7, pprod=0.5, merma=0.06, acond=0.02, alm=1, f='SIPA, precio al productor: USD 0,50 a 0,51 por kg de diciembre de 2024 a diciembre de 2025.', clase='Productor E; comercio G', estac='Más producción en las lluvias'))
for k_, v_ in ESP.items():
    v_['q'] = round(v_['dem'] * 1000 * 0.1, 1)
HUERTA = [k for k, v in ESP.items() if v['g'] == 'huerta']
FRUTA = [k for k, v in ESP.items() if v['g'] == 'fruta']
M2_HUERTA = 2300.0
SECT = [dict(id='S1a', n='Tomate de verano, pepino y abono verde', m2=200, ciclos=[dict(e='tomate', campo=[4, 5, 6, 7, 8], cos={6: 0.3, 7: 0.4, 8: 0.3}, rend=2.5, jor=0.045, ins=0.25, kc=0.85, siembra=3, trasplante=4), dict(e='pepino', campo=[9, 10, 11], cos={10: 0.5, 11: 0.5}, rend=2.5, jor=0.025, ins=0.15, kc=0.85, siembra=9), dict(e='caupi', campo=[12, 1, 2, 3], cos={}, rend=0.0, jor=0.006, ins=0.02, kc=0.0, riego=False, siembra=12)]), dict(id='S1b', n='La misma rotación dos meses después', m2=200, ciclos=[dict(e='tomate', campo=[6, 7, 8, 9, 10], cos={8: 0.3, 9: 0.4, 10: 0.3}, rend=2.5, jor=0.045, ins=0.25, kc=0.85, siembra=5, trasplante=6), dict(e='pepino', campo=[11, 12, 1], cos={12: 0.5, 1: 0.5}, rend=2.5, jor=0.025, ins=0.15, kc=0.85, siembra=11), dict(e='caupi', campo=[2, 3, 4, 5], cos={}, rend=0.0, jor=0.006, ins=0.02, kc=0.0, riego=False, siembra=2)]), dict(id='S2', n='Zapallo de lluvias y tomate tardío', m2=400, ciclos=[dict(e='zapallo', campo=[1, 2, 3, 4, 5], cos={4: 0.5, 5: 0.5}, rend=1.5, jor=0.015, ins=0.06, kc=0.8, siembra=1), dict(e='tomate', campo=[6, 7, 8, 9, 10, 11], cos={9: 0.3, 10: 0.4, 11: 0.3}, rend=2.5, jor=0.045, ins=0.25, kc=0.85, siembra=5, trasplante=6)]), dict(id='S3a', n='Tomate de lluvias y berenjena', m2=75, ciclos=[dict(e='tomate', campo=[2, 3, 4, 5], cos={4: 0.5, 5: 0.5}, rend=1.75, jor=0.045, ins=0.28, kc=0.85, siembra=1, trasplante=2), dict(e='berenjena', campo=[6, 7, 8, 9, 10, 11, 12], cos={8: 0.2, 9: 0.2, 10: 0.2, 11: 0.2, 12: 0.2}, rend=2.0, jor=0.03, ins=0.15, kc=0.85, siembra=5, trasplante=6)]), dict(id='S3b', n='La misma rotación un mes después', m2=75, ciclos=[dict(e='tomate', campo=[3, 4, 5, 6], cos={5: 0.5, 6: 0.5}, rend=1.75, jor=0.045, ins=0.28, kc=0.85, siembra=2, trasplante=3), dict(e='berenjena', campo=[7, 8, 9, 10, 11, 12, 1], cos={9: 0.2, 10: 0.2, 11: 0.2, 12: 0.2, 1: 0.2}, rend=2.0, jor=0.03, ins=0.15, kc=0.85, siembra=6, trasplante=7)]), dict(id='S4a', n='Camote de lluvias y pimiento', m2=200, ciclos=[dict(e='camote', campo=[1, 2, 3, 4, 5], cos={5: 1.0}, rend=1.2, jor=0.015, ins=0.05, kc=0.8, siembra=1), dict(e='pimiento', campo=[6, 7, 8, 9, 10, 11, 12], cos={8: 0.15, 9: 0.2, 10: 0.25, 11: 0.25, 12: 0.15}, rend=1.5, jor=0.035, ins=0.2, kc=0.85, siembra=5, trasplante=6)]), dict(id='S4b', n='Pimiento de lluvias y camote de verano', m2=200, ciclos=[dict(e='pimiento', campo=[1, 2, 3, 4, 5, 6, 7], cos={3: 0.15, 4: 0.2, 5: 0.25, 6: 0.25, 7: 0.15}, rend=1.3, jor=0.035, ins=0.22, kc=0.85, siembra=12, trasplante=1), dict(e='camote', campo=[8, 9, 10, 11], cos={11: 1.0}, rend=1.1, jor=0.015, ins=0.05, kc=0.8, siembra=8)]), dict(id='S5a', n='Cebolla colorada y abono verde', m2=270, ciclos=[dict(e='cebolla', campo=[6, 7, 8, 9, 10], cos={9: 0.5, 10: 0.5}, rend=1.5, jor=0.035, ins=0.15, kc=0.8, siembra=5, trasplante=6), dict(e='caupi', campo=[1, 2, 3, 4], cos={}, rend=0.0, jor=0.006, ins=0.02, kc=0.0, riego=False, siembra=1)]), dict(id='S5b', n='Pepino de lluvias y cebolla temprana', m2=200, ciclos=[dict(e='pepino', campo=[1, 2, 3], cos={2: 0.5, 3: 0.5}, rend=1.8, jor=0.025, ins=0.18, kc=0.85, siembra=1), dict(e='cebolla', campo=[5, 6, 7, 8, 9], cos={8: 0.5, 9: 0.5}, rend=1.5, jor=0.035, ins=0.15, kc=0.8, siembra=4, trasplante=5)]), dict(id='S6a', n='Acelga', m2=100, ciclos=[dict(e='acelga', campo=list(range(1, 13)), cos={m: 1 / 12 for m in range(1, 13)}, rend=3.0, jor=0.06, ins=0.1, kc=0.9, siembra=1)]), dict(id='S6b', n='Lechuga de calor en tres siembras', m2=60, ciclos=[dict(e='lechuga', campo=[6, 7, 8, 9, 10, 11], cos={7: 0.15, 8: 0.2, 9: 0.2, 10: 0.2, 11: 0.25}, rend=3.6, jor=0.075, ins=0.24, kc=0.9, siembra=6)]), dict(id='S6c', n='Cilantro y culantro en siembras sucesivas', m2=40, ciclos=[dict(e='cilantro', campo=list(range(1, 13)), cos={m: 1 / 12 for m in range(1, 13)}, rend=4.0, jor=0.09, ins=0.25, kc=0.9, siembra=1)]), dict(id='S7', n='Hierbas aromáticas y ají, perennes', m2=100, ciclos=[dict(e='aromaticas', campo=list(range(1, 13)), cos={m: 1 / 12 for m in range(1, 13)}, rend=1.0, jor=0.06, ins=0.05, kc=0.8, siembra=1)]), dict(id='S8', n='Semillero, compost, lavado y acopio', m2=180, ciclos=[], jor_fijo=60.0, ins_fijo=150.0)]
DENS = dict(tomate=('1,0 × 0,4 m con tutor', 2.5), pimiento=('0,8 × 0,4 m', 3.1), pepino=('1,0 × 0,5 m en espaldera', 2.0), cebolla=('0,25 × 0,10 m en camas', 32.0), zapallo=('2,5 × 1,0 m', 0.4), camote=('1,0 × 0,3 m en surco', 3.3), berenjena=('1,0 × 0,7 m', 1.4), acelga=('0,4 × 0,3 m', 8.3), lechuga=('0,3 × 0,3 m', 11.1), cilantro=('a chorrillo en hileras de 0,2 m', None), aromaticas=('0,5 × 0,5 m', 4.0), caupi=('0,5 × 0,1 m', 20.0))

def tareas(c):
    campo = c['campo']
    cos = sorted(c['cos'])
    cont = len(campo) == 12
    s0 = c.get('siembra') or campo[0]
    tr = c.get('trasplante')
    prev = lambda m: 12 if m == 1 else m - 1
    t = dict(preparacion=[] if cont else [prev(tr or s0)], siembra=[s0] if not cont else [1, 4, 7, 10], trasplante=[tr] if tr else [], fertilizacion=sorted({tr or s0} | ({campo[len(campo) // 3], campo[2 * len(campo) // 3]} if len(campo) >= 3 else set())) if not cont else [1, 3, 5, 7, 9, 11], riego=[m for m in campo if c.get('riego', True) and c.get('kc', 0.8) * ET0[m - 1] - LLU_EF * LLU[m - 1] > 0], fitosanitario=list(campo) if c['e'] != 'caupi' else [], cosecha=cos, rotacion=[] if cont else [campo[-1] % 12 + 1])
    if c['e'] == 'caupi':
        t.update(fertilizacion=[], cosecha=[], incorporacion=[campo[-1]])
    return t
NO_ELEGIDAS = [('Yuca', 'Ya está en la actividad independiente de plátano y yuca.'), ('Fréjol', 'El fréjol seco ya está intercalado en el maíz. En la huerta el caupí queda como abono verde de lluvias.'), ('Sandía y melón', 'Ocupan de 2 a 4 m² por planta y su precio en Manabí cambia mucho de un mes a otro: no entran en 0,23 ha.'), ('Rábano', 'Consumo muy bajo en la casa.'), ('Zanahoria', 'Necesita clima más fresco que el del predio.')]

def _cos12(c):
    v = np.zeros(12)
    for m, f in c.items():
        v[m - 1] += f
    return v

def huerta():
    m2 = sum((s['m2'] for s in SECT))
    assert abs(m2 - M2_HUERTA) < 1e-06, m2
    prod = {e: 0.0 for e in HUERTA}
    cos = {e: np.zeros(12) for e in HUERTA}
    jor = np.zeros(12)
    ins = 0.0
    agua = np.zeros(12)
    sembrada = 0.0
    filas = []
    for s in SECT:
        for c in s['ciclos']:
            kg = s['m2'] * c['rend']
            sembrada += s['m2']
            if c['e'] in prod:
                prod[c['e']] += kg
                cos[c['e']] += kg * _cos12(c['cos'])
            jt = c['jor'] * s['m2']
            campo = c['campo']
            jm = np.zeros(12)
            jm[campo[0] - 1] += 0.25 * jt
            for m in campo:
                jm[m - 1] += (0.35 if c['cos'] else 0.75) * jt / len(campo)
            if c['cos']:
                jm += 0.4 * jt * _cos12(c['cos'])
            jor += jm
            ins += c['ins'] * s['m2']
            if c.get('riego', True):
                for m in campo:
                    agua[m - 1] += max(0.0, c['kc'] * ET0[m - 1] - LLU_EF * LLU[m - 1]) / EF_RIEGO * s['m2'] / 1000.0
            filas.append(dict(sector=s['id'], sector_n=s['n'], m2=s['m2'], especie=c['e'], campo=campo, cosecha=c['cos'], kg=kg, jornales=jt, insumos=c['ins'] * s['m2'], rend=c['rend'], siembra=c.get('siembra'), trasplante=c.get('trasplante'), riego=c.get('riego', True)))
        if s.get('jor_fijo'):
            jor += s['jor_fijo'] / 12.0
            ins += s['ins_fijo']
    ha = M2_HUERTA / 10000.0
    perf = {e: cos[e] / prod[e] if prod[e] > 0 else np.ones(12) / 12 for e in HUERTA}
    return dict(out={e: prod[e] / ha for e in HUERTA}, cosecha=perf, jor=jor.sum() / ha, mes=jor / jor.sum(), cost=ins / ha, agua_mes=agua / ha, agua=float(agua[5:11].max() / ha), sembrada_m2=sembrada, filas=filas, m2=m2, kg=prod, jornales=float(jor.sum()), insumos=ins, agua_m3=agua)
FRU = dict(naranja=dict(share=0.25, marco='6 × 6 m', dens=278, kg_arbol=40, curva=[0, 0, 0, 0.15, 0.35, 0.55, 0.75, 0.9, 1], costo=300, jor=40, agua=100, planta=2.5, cos={5: 0.15, 6: 0.2, 7: 0.2, 8: 0.15, 9: 0.05, 10: 0.08, 11: 0.1, 12: 0.07}, edad_prod=3, vida=25), mandarina=dict(share=0.1, marco='6 × 6 m', dens=278, kg_arbol=30, curva=[0, 0, 0, 0.2, 0.4, 0.6, 0.8, 1], costo=300, jor=40, agua=100, planta=2.5, cos={4: 0.1, 5: 0.3, 6: 0.3, 7: 0.2, 8: 0.1}, edad_prod=3, vida=25), limon=dict(share=0.15, marco='5 × 5 m', dens=400, kg_arbol=20, curva=[0, 0, 0.15, 0.4, 0.7, 0.9, 1], costo=320, jor=45, agua=100, planta=2.5, cos={1: 0.12, 2: 0.12, 3: 0.12, 4: 0.11, 5: 0.09, 6: 0.06, 7: 0.05, 8: 0.05, 9: 0.05, 10: 0.06, 11: 0.08, 12: 0.09}, edad_prod=2, vida=20), aguacate=dict(share=0.2, marco='8 × 8 m', dens=156, kg_arbol=50, curva=[0, 0, 0, 0.1, 0.25, 0.45, 0.65, 0.85, 1], costo=300, jor=35, agua=100, planta=5.0, cos={5: 0.05, 6: 0.15, 7: 0.25, 8: 0.25, 9: 0.2, 10: 0.1}, edad_prod=3, vida=30), guanabana=dict(share=0.1, marco='6 × 6 m', dens=278, kg_arbol=12, curva=[0, 0, 0.1, 0.3, 0.6, 0.85, 1], costo=300, jor=45, agua=100, planta=4.0, cos={6: 0.1, 7: 0.2, 8: 0.3, 9: 0.25, 10: 0.15}, edad_prod=2, vida=20), papaya=dict(share=0.1, marco='2,5 × 2,5 m', dens=1600, pico=25.0, sub=[0.15, 1.0, 0.6], costo=1200, jor=150, agua=700, planta=0.3, cos={m: 1 / 12 for m in range(1, 13)}, edad_prod=0, vida=3), maracuya=dict(share=0.1, marco='espaldera de 2,5 × 3 m', dens=1333, pico=12.0, sub=[0.35, 1.0, 0.7], costo=1000, jor=160, agua=600, planta=0.5, cos={1: 0.1, 2: 0.1, 3: 0.1, 4: 0.1, 5: 0.08, 6: 0.06, 7: 0.06, 8: 0.08, 9: 0.08, 10: 0.08, 11: 0.08, 12: 0.08}, edad_prod=0, vida=3, espaldera=3000.0))

def tareas_fru(e):
    f = FRU[e]
    cos = sorted(f['cos'])
    seco = [6, 7, 8, 9, 10, 11]
    ult = max(cos, key=lambda m: (m - cos[0]) % 12) if len(cos) < 12 else 12
    return dict(plantacion=[1, 2], fertilizacion=[1, 3] if len(cos) < 12 else [1, 4, 7, 10], riego=seco, poda=[] if len(cos) == 12 else [ult % 12 + 1], fitosanitario=list(range(1, 13)), cosecha=cos)
NO_ELEGIDAS_F = [('Mango', 'Cosecha de noviembre a enero: coincide con diciembre, cuando la casa está vacía, y con el precio más bajo del año. El árbol ocupa 100 m² y tarda cuatro años en producir.'), ('Toronja', 'Consumo bajo en la casa; la naranja y la mandarina cubren los cítricos de jugo.')]
INVENTARIO = dict(aguacate=dict(n=0, edad=None, estado='sin inventario'), naranja=dict(n=0, edad=None, estado='sin inventario'), limon=dict(n=0, edad=None, estado='sin inventario'))

def _curva(e):
    f = FRU[e]
    if 'sub' in f:
        sub = f['sub']
        mean = float(np.mean(sub))
        c = [sum(sub[:min(a, 2) + 1]) / 3.0 / mean for a in range(3)] + [1.0]
        return (c, f['pico'] * 1000.0 * mean)
    return (list(f['curva']), f['dens'] * f['kg_arbol'])

def frutales():
    tot = sum((f['share'] for f in FRU.values()))
    assert abs(tot - 1.0) < 1e-09
    out = {}
    ramp = {}
    cos = {}
    cost = 0.0
    jor = 0.0
    agua_seco = 0.0
    inv = 0.0
    invj = 0.0
    filas = []
    for e, f in FRU.items():
        c, kgha = _curva(e)
        out[e] = f['share'] * kgha
        ramp[e] = c
        cos[e] = _cos12(f['cos'])
        cost += f['share'] * f['costo']
        jor += f['share'] * f['jor']
        agua_seco += f['share'] * f['agua']
        plantas = f['share'] * f['dens']
        if 'sub' in f:
            ip = plantas * (f['planta'] + 0.2) + f['share'] * f.get('espaldera', 0.0)
            ij = plantas * 0.02 + f['share'] * (15.0 if f.get('espaldera') else 0.0)
        else:
            ip = plantas * (f['planta'] + 1.0)
            ij = plantas * 0.25
        inv += ip
        invj += ij
        filas.append(dict(especie=e, share=f['share'], marco=f['marco'], dens=f['dens'], plantas_ha=plantas, kg_ha=kgha, kg_ha_mezcla=out[e], curva=c, costo=f['costo'], jor=f['jor'], agua=f['agua'], inv_ha=ip, invj_ha=ij, edad_prod=f['edad_prod'], vida=f['vida'], kg_arbol=f.get('kg_arbol'), pico=f.get('pico'), sub=f.get('sub')))
    inv += 400.0
    mes = np.zeros(12)
    for e, f in FRU.items():
        mes += f['share'] * f['jor'] * (0.6 / 12 + 0.4 * cos[e])
    mes = mes / mes.sum()
    seco = np.array([0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0.0])
    return dict(out=out, ramp=ramp, cosecha=cos, cost=cost, jor=jor, mes=mes, agua=agua_seco, agua_mes=agua_seco * seco, inv=inv * 1.05, invj=invj, filas=filas)

def aplicar(A, PROD, G, S6):
    h = huerta()
    fr = frutales()
    for e in ESP:
        v = ESP[e]
        c = h['cosecha'][e] if v['g'] == 'huerta' else fr['cosecha'][e]
        PROD[e] = dict(n=v['n'], u='kg', dem=v['dem'], pa=v['pa'], s1=(0, v['pv']), s2=None, q=v['q'], cosecha=np.array(c), alm=v['alm'], grupo=v['g'])
    for p in ('hort', 'fruta'):
        PROD.pop(p, None)
    S6.PK[:] = list(PROD)
    A['HUE'].update(n='Huerta con riego en sectores rotados', out=dict(h['out']), cost=h['cost'], jor=h['jor'], agua=h['agua'])
    A['HUE']['mes'] = h['mes']
    A['HUE']['agua_mes'] = h['agua_mes']
    A['FRU'].update(n='Frutales: naranja, mandarina, limón, aguacate, guanábana, papaya y maracuyá', out=dict(fr['out']), cost=fr['cost'], jor=fr['jor'], agua=fr['agua'], inv=fr['inv'], invj=fr['invj'])
    A['FRU']['mes'] = fr['mes']
    A['FRU']['agua_mes'] = fr['agua_mes']
    A['FRU']['ramp_out'] = dict(fr['ramp'])
    A['FRU']['ramp'] = [1.0]
    ins = {e: 0.0 for e in HUERTA}
    for f in h['filas']:
        if f['especie'] in ins:
            ins[f['especie']] += f['insumos']
    fijo = sum((s.get('ins_fijo', 0.0) for s in SECT))
    kgt = sum(h['kg'].values())
    pc_h = {e: ins[e] + fijo * h['kg'][e] / kgt for e in HUERTA}
    pc_f = {e: FRU[e]['share'] * FRU[e]['costo'] for e in FRUTA}
    G['agricola'] = dict(vac=G['demo']['mes_vacaciones'] if G.get('demo') else 12, perdida_alm=0.05, peso_costo=dict(HUE=pc_h, FRU=pc_f))
    return (h, fr)

def mensual(P, pr, pe_y, vac=12, perdida=0.05):
    cos = np.asarray(pr['cosecha']) * P
    pres = np.array([0.0 if m == vac - 1 else 1.0 for m in range(12)])
    dem = pr['dem'] * pe_y / pres.sum() * pres
    falta = dem.copy()
    auto = np.zeros(12)
    per = np.zeros(12)
    venta = np.zeros(12)
    k = int(pr.get('alm', 0))
    for m in range(12):
        disp = cos[m]
        for j_ in range(m, m + k + 1):
            j = j_ % 12
            if disp <= 1e-12:
                break
            if falta[j] <= 1e-12:
                continue
            f = (1.0 - perdida) ** (j_ - m)
            usa = min(disp, falta[j] / f)
            auto[j] += usa * f
            per[j] += usa * (1 - f)
            falta[j] -= usa * f
            disp -= usa
        venta[m] = disp
    return (auto, per, venta, dem)
