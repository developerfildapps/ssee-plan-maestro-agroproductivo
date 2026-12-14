# -*- coding: utf-8 -*-
"""Sistema comercial profesional (corrección estructural del 11/12/2026).

Reemplaza la venta por pedidos individuales y el punto de venta por consumidores equivalentes.
La producción propia se coloca por cinco canales autorizados:
  MAY  mayoristas y distribuidores (entrega en su depósito o mercado)
  MIN  comercio minorista independiente (carnicerías, pollerías, tiendas, minimercados, verdulerías, mercados municipales)
  INS  institucional y gastronómico (restaurantes, hoteles, comedores, instituciones, comunidades religiosas)
  LOC  locales propios de venta directa, solo con productos propios
  ORI  grandes volúmenes en origen, con retiro del comprador en la finca

Cada año se resuelve un problema entero mixto que maximiza el excedente comercial con la producción fija:
precio neto por canal y localidad, incobrables, mermas y devoluciones, costo financiero del crédito,
rutas con camión propio o flete contratado, personal comercial, locales propios con su costo completo.
Las inversiones se anualizan dentro del año para decidir y se pagan completas en el año de compra.
Los locales abiertos no se cierran. Los vehículos comprados no se venden.
El consumidor equivalente se usa solo para dimensionar el mercado (consumo por persona por la población).
Todas las capacidades de canal son demanda estimada: no hay compradores identificados ni compromisos."""
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix

TASA = 0.10
def crf(n, r=TASA): return r / (1.0 - (1.0 + r) ** (-n))
SBU = 482.0                                                  # salario básico unificado 2026
def costo_anual(s): return 15.338 * s + SBU                  # 12 sueldos, décimo tercero, décimo cuarto, aporte patronal 11,15 %, fondos de reserva

CANALES = ['MAY', 'MIN', 'INS', 'LOC', 'ORI']
NOMBRE_CANAL = dict(MAY='Mayoristas y distribuidores', MIN='Comercio minorista independiente', INS='Institucional y gastronómico',
                    LOC='Locales propios', ORI='Gran volumen en origen')

# ---------------- localidades: población del Censo 2022 (INEC); km por camino estimados desde la finca (línea recta por 1,35, a validar)
LOCS = [
    dict(id='PPG', n='Pedro Pablo Gómez', pob=4067, area=4067, km=8, clase='pueblo', lat=None, lon=None, s_out=0.15,
         a=dict(MIN=0.30, INS=0.30, LOC=0.20, MAY=0.0), renta_m2=3.0, nota='Parroquia del seminario; mercado chico con presencia de la Orden'),
    dict(id='JIP', n='Jipijapa', pob=78117, area=44870 + (78117 - 44870)//2, km=48, clase='pueblo', lat=-1.3486, lon=-80.5786, s_out=0.15,
         a=dict(MIN=0.08, INS=0.08, LOC=0.04, MAY=0.04), renta_m2=6.0, nota='Cabecera cantonal; ciudad de 44.870 habitantes'),
    dict(id='PAJ', n='Paján', pob=41879, area=7686 + (41879 - 7686)//2, km=25, clase='pueblo', lat=-1.5531, lon=-80.4256, s_out=0.15,
         a=dict(MIN=0.08, INS=0.08, LOC=0.05, MAY=0.0), renta_m2=4.0, nota='Cantón vecino; ciudad de 7.686 habitantes'),
    dict(id='PLO', n='Puerto López', pob=25630, area=12598 + (25630 - 12598)//2, km=44, clase='pueblo', lat=-1.5597, lon=-80.8126, s_out=0.30,
         a=dict(MIN=0.06, INS=0.08, LOC=0.05, MAY=0.0), renta_m2=7.0, nota='Destino turístico con 83 establecimientos y 1.300 plazas hoteleras'),
    dict(id='POR', n='Portoviejo', pob=322925, area=322925, km=95, clase='ciudad', lat=-1.0562, lon=-80.4552, s_out=0.20,
         a=dict(MIN=0.015, INS=0.015, LOC=0.008, MAY=0.01), renta_m2=10.0, nota='Capital provincial; local céntrico de 198 m² a USD 2.000 por mes'),
    dict(id='MAN', n='Manta', pob=271145, area=271145, km=110, clase='ciudad', lat=-0.9677, lon=-80.7089, s_out=0.20,
         a=dict(MIN=0.015, INS=0.015, LOC=0.008, MAY=0.01), renta_m2=10.0, nota='Puerto y ciudad comercial; local céntrico a USD 6,6 por m²'),
    dict(id='GYE', n='Guayaquil', pob=2650288, area=2650288, km=135, clase='ciudad', lat=-2.1894, lon=-79.8891, s_out=0.20,
         a=dict(MIN=0.0, INS=0.0, LOC=0.0, MAY=0.005), renta_m2=None, nota='Solo mayoristas: distancia, precio más bajo y competencia de las integradoras'),
]
LID = [l['id'] for l in LOCS]; LX = {l['id']: l for l in LOCS}
TIENDA_LOC = [l['id'] for l in LOCS if l['a']['LOC'] > 0]
S_TRAD = 0.75          # parte de la compra de los hogares en tiendas, mercados, carnicerías y minimercados independientes (ENIGHUR 2024-2025: 42,9 % tiendas y 23,9 % mercados)

# ---------------- parámetros comerciales (fuente y certeza en FUENTES)
P = dict(
    merma=dict(MAY=0.005, MIN=0.02, INS=0.01, LOC=0.04, ORI=0.0),        # perecibles; los no perecibles llevan la cuarta parte
    incobrable=dict(MAY=0.005, MIN=0.01, INS=0.015, LOC=0.0, ORI=0.0),
    tarjeta=dict(LOC=0.003),
    dias=dict(MAY=15, MIN=7, INS=30, LOC=1, ORI=0),
    ticket=dict(MIN=dict(pueblo=120.0, ciudad=180.0), INS=dict(pueblo=150.0, ciudad=150.0), MAY=dict(pueblo=2500.0, ciudad=2500.0)),
    cli_vend=60.0, cli_adm=150.0, frec=2.0, stop_h=0.25, vel=45.0, carga_h=1.0, hrs_sem=49.5,
    cap_kg=2000.0, usd_km=0.35, flete_km=1.10, camion=46000.0, camion_vida=8, seguro=0.04,
    sal=dict(vendedor=550.0, chofer=600.0, ayudante=482.0, encargado=650.0, vend_local=550.0, responsable=1200.0, administrativo=550.0),
    local_m2=50.0, local_inv=16200.0, local_vida=10, local_serv=250.0*12, local_perm=400.0, local_vend_usd=150000.0, local_max=450000.0,
    notif=600.0, oficina=300.0, local_desde=1, max_locales=None, forzar=None, f_part=1.0, telefono=20.0*12,
    rampa=dict(MIN=[0.35, 0.65, 0.85, 1.0], INS=[0.35, 0.65, 0.85, 1.0], MAY=[0.6, 1.0], LOC=[0.6, 0.85, 1.0], ORI=[1.0]),
    stock_loc=4.0, stock_fin=2.0, costo_stock=0.7)
LOCAL_INV = [('Adecuación sanitaria del local: piso, paredes lavables, desagüe y electricidad', 4000.0, 'estimado'),
             ('Cámara frigorífica pequeña instalada', 6000.0, 'estimado: equipo de USD 2.000 a 3.000 en origen más importación e instalación'),
             ('Dos vitrinas refrigeradas', 2400.0, 'estimado del proyecto: USD 1.200 cada una'),
             ('Congelador horizontal', 800.0, 'estimado'), ('Dos balanzas', 500.0, 'estimado'),
             ('Mostrador, estanterías y mesa de corte', 1500.0, 'estimado'), ('Caja y facturación electrónica', 600.0, 'estimado'),
             ('Letrero', 400.0, 'estimado')]
assert abs(sum(v for _, v, _ in LOCAL_INV) - P['local_inv']) < 1e-6

FUENTES = [
    ('Población por cantón', 'Censo 2022, INEC: Portoviejo 322.925, Manta 271.145, Jipijapa 78.117, Paján 41.879, Puerto López 25.630', 'alta'),
    ('Lugar de compra de alimentos', 'ENIGHUR 2024-2025, INEC (mayo de 2026): 42,9 % tiendas de barrio y 23,9 % mercados; la mayoría al contado', 'alta'),
    ('Canal tradicional', 'NielsenIQ, febrero de 2025: 128.800 puntos de venta, una tienda cada 113 habitantes', 'media'),
    ('Consumo de pollo', 'CONAVE 2025: 28,21 kg por persona y año', 'alta'),
    ('Consumo de huevos', 'Gremio avícola 2025: 212 por persona; CONAVE 194 en 2025', 'media'),
    ('Consumo de cerdo', 'Aprobal, mayo de 2026: cerca de 13 kg por persona', 'media'),
    ('Consumo de queso', 'CIL: 1,7 kg por persona', 'media'),
    ('Pollo al público en la zona', 'Relevamiento de la Orden, 10/12/2026: USD 1,70 por libra', 'alta'),
    ('Pollo en mercados de Guayaquil y por mayor', 'Expreso, agosto de 2026: USD 1,40 por libra en mercados y USD 1,08 en negocios por mayor', 'media'),
    ('Huevos', 'Expreso, agosto de 2026: cubeta a USD 4,10 en mercados, 3,50 a 3,80 a panaderías por mayor y cerca de 3,40 en granja', 'media'),
    ('Cerdo', 'Relevamiento de la Orden: USD 2,00 a 2,50 por libra al público; El Diario 2025 (ASPE): en pie USD 0,98 por libra', 'media'),
    ('Queso, tilapia, chorizo', 'Relevamiento de la Orden, 10/12/2026: queso USD 3,00 por libra, tilapia USD 6,00 por kg, chorizo USD 5,00 por libra', 'alta'),
    ('Plazos de pago de supermercados', 'Manual de buenas prácticas comerciales: hasta USD 50.000 en 15 días (El Telégrafo)', 'media'),
    ('Puerto López', 'El Universo: 83 establecimientos registrados y 1.300 plazas hoteleras', 'media'),
    ('Alquiler de locales', 'Century 21, Portoviejo centro: 198 m² a USD 2.000 por mes; RE/MAX, Manta centro: 602 m² a USD 4.000', 'media'),
    ('Camión liviano', 'Patiotuerca: Hino Dutro City 514 0 km USD 33.999; Hino Dutro 816 USD 39.990; Chevrolet NPR USD 38.990', 'alta'),
    ('Merma en puntos de venta de pollo', 'ESPOL, tesis sobre una cadena minorista: de 6,1 % a 3,94 %', 'media'),
    ('Sueldos', 'Relevamiento de la Orden: vendedor USD 550 y administrador USD 1.500 por mes; salario básico 2026 USD 482', 'alta'),
]
HIPOTESIS = [
    ('Participación alcanzable por canal y localidad', 'Proporción del mercado que la Orden podría abastecer como proveedor nuevo. No surge de compradores identificados', 'baja'),
    ('Consumo fuera del hogar', '15 % en pueblos, 20 % en ciudades y 30 % en Puerto López', 'baja'),
    ('Kilómetros por camino', 'Línea recta desde la finca por 1,35; validar con recorrido real', 'media'),
    ('Área de compra', 'En Jipijapa, Paján y Puerto López, la ciudad más la mitad de la población rural del cantón; en Portoviejo, Manta y Guayaquil, el cantón', 'media'),
    ('Margen del comercio minorista', '23 % del precio al público en pollo y tilapia; 20 % en queso, miel y café; 25 % en chacinados y hortalizas', 'media'),
    ('Precio institucional', 'Punto medio entre el precio al comercio y el precio al público', 'baja'),
    ('Compra semanal por cliente', 'USD 120 en tiendas de pueblo, USD 180 en ciudad, USD 150 en restaurantes y USD 2.500 en mayoristas', 'baja'),
    ('Furgón isotérmico con equipo de frío', 'USD 12.000 sobre el chasis; el camión completo queda en USD 46.000', 'baja'),
    ('Flete contratado', 'USD 1,10 por km recorrido con chofer, solo para cargas a mayoristas', 'baja'),
    ('Costo por km del camión propio', 'USD 0,35: diésel a USD 2,80 por galón, mantenimiento y equipo de frío', 'media'),
    ('Rampa de clientes', 'Un canal nuevo en una localidad vende 35 %, 65 %, 85 % y 100 % de su capacidad en sus primeros cuatro años', 'baja'),
    ('Local propio', 'Local de 50 m², hasta USD 450.000 de venta por año, un vendedor cada USD 150.000', 'baja'),
    ('Primer local', 'Ningún local abre en 2027: el primer año se vende a comercios e instituciones y se prueban precios y rotación', 'decisión'),
]

# ---------------- matriz de precios por producto
def _f(x): return float(x) if x is not None else None
HUERTA = ('tomate', 'pimiento', 'pepino', 'cebolla', 'zapallo', 'camote', 'berenjena', 'acelga', 'lechuga', 'cilantro', 'aromaticas',
          'naranja', 'mandarina', 'limon', 'aguacate', 'guanabana', 'papaya', 'maracuya')
PERECIBLE = set(('pollo', 'cerdo', 'queso', 'tilapia', 'chp', 'chl', 'chc', 'chac') + HUERTA)
FAMILIA_ARCSA = dict(queso='Quesos', chp='Chacinados', chl='Chacinados', chc='Chacinados', chac='Chacinados', miel='Miel', mani='Maní y café procesados', cafe='Maní y café procesados')
KG = dict(huevo=1.9, mani=0.4536, queso=0.4536)
LB = 0.4535924

def matriz(PROD):
    """Devuelve {producto: {canal: {'pueblo': precio, 'ciudad': precio}}} en la unidad del modelo, con fuente y certeza."""
    M = {}
    def put(p, pub, mn, may=None, ori=None, ins=True, fuente='', cert='media'):
        pub = pub if isinstance(pub, tuple) else (pub, pub); mn = mn if isinstance(mn, tuple) else (mn, mn)
        d = {}
        if pub[0] is not None: d['LOC'] = dict(pueblo=pub[0], ciudad=pub[1])
        if mn[0] is not None: d['MIN'] = dict(pueblo=mn[0], ciudad=mn[1])
        if ins and pub[0] is not None and mn[0] is not None: d['INS'] = dict(pueblo=(pub[0]+mn[0])/2, ciudad=(pub[1]+mn[1])/2)
        if may is not None: d['MAY'] = dict(pueblo=may, ciudad=may)
        if ori is not None: d['ORI'] = dict(pueblo=ori, ciudad=ori)
        M[p] = dict(precios=d, fuente=fuente, cert=cert)
    lbkg = 1.0 / LB
    put('pollo', (1.70*lbkg, 1.40*lbkg), (1.70*lbkg*0.77, 1.40*lbkg*0.77), may=1.08*lbkg,
        fuente='Público USD 1,70 por libra (Orden) y 1,40 en ciudad (Expreso); comercio con 23 % de margen; mayorista USD 1,08 (Expreso)', cert='media')
    put('huevo', (3.90, 4.10), 3.65, may=3.40, ori=3.40, fuente='Cubeta: público 3,90 a 4,10; comercio y panaderías 3,65; granja 3,40 (Expreso)', cert='media')
    put('cerdo', 2.25*lbkg*0.85, PROD['cerdo']['s2'], may=0.98*lbkg/0.75,
        fuente='Cortes a USD 2,00-2,50 por libra con 85 % de rendimiento (Orden); canal a carnicería USD 1,33 por libra; en pie USD 0,98 por libra con 75 % de rendimiento', cert='media')
    put('queso', 3.00, 2.40, may=2.00, fuente='Público USD 3,00 por libra (Orden); comercio con 20 % de margen; mayorista USD 2,00', cert='media')
    put('tilapia', 6.00, 6.00*0.77, may=3.60, fuente='Público USD 6,00 por kg (Orden); comercio con 23 % de margen; mayorista USD 3,60', cert='baja')
    put('chp', (5.00*lbkg, 4.50*lbkg), (5.00*lbkg*0.75, 4.50*lbkg*0.75), may=5.00*lbkg*0.65,
        fuente='Chorizo USD 5,00 por libra (Orden) y 4,50 en ciudad; comercio con 25 % de margen; distribuidor 35 %', cert='baja')
    put('chl', PROD['chl']['s1'][1], PROD['chl']['s1'][1]*0.75, may=PROD['chl']['s1'][1]*0.65, fuente='Longaniza USD 2,50 por libra; comercio 25 %; distribuidor 35 %', cert='baja')
    put('chc', PROD['chc']['s1'][1], PROD['chc']['s1'][1]*0.75, may=PROD['chc']['s1'][1]*0.65, fuente='Chorizo fresco USD 2,25 por libra; comercio 25 %; distribuidor 35 %', cert='baja')
    if 'chac' in PROD: put('chac', PROD['chac']['s1'][1], PROD['chac']['s1'][1]*0.75, may=PROD['chac']['s1'][1]*0.65, fuente='Chacinados en mezcla', cert='baja')
    put('miel', PROD['miel']['s1'][1], PROD['miel']['s1'][1]*0.80, may=PROD['miel']['s2'], ori=PROD['miel']['s2'], fuente='Miel envasada USD 14,29 por kg; comercio 20 %; granel USD 4,00', cert='baja')
    put('cafe', PROD['cafe']['s1'][1], PROD['cafe']['s1'][1]*0.80, may=PROD['cafe']['s2'], ori=PROD['cafe']['s2'], fuente='Café al público USD 9,91 por kg; comercio 20 %; café oro a acopio USD 5,96', cert='media')
    put('mani', PROD['mani']['s1'][1], PROD['mani']['s1'][1]*0.80, fuente='Maní procesado USD 2,00 por libra; comercio 20 %', cert='baja')
    put('legum', PROD['legum']['pa'], PROD['legum']['s1'][1], fuente='Legumbres: público 1,72 y comercio 1,20 por kg; sin precio de acopio verificado', cert='baja')
    put('plat', PROD['plat']['pa'], PROD['plat']['s1'][1], fuente='Plátano y yuca: público 0,55 y comercio 0,30 por kg; sin precio de acopio verificado', cert='baja')
    for p in HUERTA:
        if p in PROD and PROD[p]['s1'][1] > 0:
            put(p, PROD[p]['pa'], PROD[p]['s1'][1], fuente='Precio de la especie en el modelo agrícola; sin mayoristas supuestos', cert='baja')
    for p, nota in (('cacao', 'Cacao seco a acopiador USD 130 por quintal'), ('ganado', 'Ganado de descarte en feria al valor del modelo'),
                    ('cana', 'Caña rolliza en finca USD 2,00'), ('canap', 'Caña preservada en finca USD 5,00 (la Orden relevó USD 7,00 al público)'),
                    ('lechon', 'Lechón destetado USD 55'), ('manic', 'Maní en cáscara USD 0,70 por libra')):
        if p in PROD and PROD[p].get('s2'): M[p] = dict(precios=dict(ORI=dict(pueblo=PROD[p]['s2'], ciudad=PROD[p]['s2'])), fuente=nota, cert='media')
    return M

def consumo_pc(PROD):
    """Consumo por persona y año en la unidad del modelo: dato publicado cuando existe; si no, el consumidor equivalente del modelo."""
    pc = {p: PROD[p].get('q', 0.0) / 1000.0 for p in PROD}
    pc.update(pollo=28.21, huevo=210.0/30.0, cerdo=13.0, queso=1.7/LB)
    return pc

# ---------------- capacidad por producto, canal y localidad
def capacidad(p, c, l, pc, edad):
    L = LX[l]; T = L['area'] * pc.get(p, 0.0)
    if c == 'ORI': return (P.get('cap_ori') or {}).get(p, np.inf)     # laboratorio: venta en origen limitada si no hay comprador acreditado
    a = L['a'].get(c, 0.0) * P.get('f_part', 1.0)
    if a <= 0 or T <= 0: return 0.0
    r = P['rampa'][c]; f = r[min(edad, len(r)-1)]
    if c == 'MIN': base = T * (1 - L['s_out']) * S_TRAD
    elif c == 'INS': base = T * L['s_out']
    elif c == 'LOC': base = T * (1 - L['s_out'])
    else: base = T
    return base * a * f

class Estado:
    def __init__(s):
        s.abiertos = {}            # localidad -> año de apertura
        s.camiones = []            # año de compra de cada camión
        s.primer = {}              # (canal, localidad) -> primer año de venta
        s.notif = set()            # familias con notificación sanitaria
        s.cxc = 0.0; s.stock = 0.0
        s.vol = {}                 # v18: (canal, localidad) -> venta anualizada del año anterior a comercios e instituciones (continuidad de clientes)

def edad(st, c, l, y):
    y0 = st.primer.get((c, l)); return 0 if y0 is None else y - y0

def cap_total(st, PROD, M, pc, p, y):
    """Lo máximo que la red comercial podría colocar de un producto en el año (sirve para dimensionar lo que se procesa)."""
    if p not in M: return 0.0
    tot = 0.0
    for c in M[p]['precios']:
        if c == 'ORI': return (P.get('cap_ori') or {}).get(p, np.inf)
        for l in LID: tot += capacidad(p, c, l, pc, edad(st, c, l, y))
    return tot

# ---------------- problema del año
import copy as _copy
_MEMO = {}
def _clave_estado(st):
    return (tuple(sorted(st.abiertos.items())), tuple(st.camiones), tuple(sorted(st.primer.items())), tuple(sorted(st.notif)), round(st.cxc, 2), round(st.stock, 2),
            tuple(sorted((k, round(v, 1)) for k, v in getattr(st, 'vol', {}).items())))
def resolver(y, disp, st, PROD, M, pc, fy=1.0, tlim=20):
    k = (y, round(fy, 4), tuple(sorted((p, round(v, 3)) for p, v in disp.items())), _clave_estado(st), id(M), id(pc), P.get('max_locales'), tuple(P.get('forzar') or ()), P.get('f_part', 1.0), repr(P.get('estructura')), repr(P.get('cap_ori')))
    if k in _MEMO:
        o, st1 = _MEMO[k]
        st.__dict__.update(_copy.deepcopy(st1.__dict__)); return _copy.deepcopy(o)
    SF_ = (P.get('estructura') or {}).get('srv_fijo')
    if SF_ is not None:                                      # v18: el desarrollo de clientes empieza el año en que la localidad entra a la red
        for l_, y0_ in SF_.items():
            if y >= y0_:
                for c_ in ('MIN', 'INS'): st.primer.setdefault((c_, l_), y0_)
        for l_ in LID: st.primer.setdefault(('MAY', l_), 0)
    # 1) decisión con el mercado maduro: qué canales y localidades forman la red y qué locales abren este año
    dec = _resolver(y, disp, st, PROD, M, pc, fy, tlim, madura=True, mutar=False)
    for (p_, c_, l_) in dec['x']:
        if c_ != 'ORI' and (c_, l_) not in st.primer: st.primer[(c_, l_)] = y        # el desarrollo de clientes empieza cuando la red los incluye
    # 2) operación del año con la rampa real de clientes y los locales decididos
    o = _resolver(y, disp, st, PROD, M, pc, fy, tlim, abrir=dec['abrir'])
    o['red'] = sorted(set((c_, l_) for (_, c_, l_) in dec['x'] if c_ != 'ORI'))
    if len(_MEMO) > 4000: _MEMO.clear()
    _MEMO[k] = (_copy.deepcopy(o), _copy.deepcopy(st)); return o

def _resolver(y, disp, st, PROD, M, pc, fy=1.0, tlim=20, madura=False, mutar=True, abrir=()):
    """disp: {producto: unidades disponibles para la venta}. Devuelve la asignación y todas las partidas comerciales del año."""
    prods = [p for p in disp if disp[p] > 1e-6 and p in M]
    V = []; lb = []; ub = []; integ = []; cobj = []; names = {}
    def var(name, lo=0.0, hi=np.inf, integer=False, c=0.0):
        names[name] = len(V); V.append(name); lb.append(lo); ub.append(hi); integ.append(1 if integer else 0); cobj.append(c); return names[name]
    rows = []; rlo = []; rhi = []
    def con(terms, lo=-np.inf, hi=np.inf): rows.append(terms); rlo.append(lo); rhi.append(hi)
    pr = lambda p, c, l: M[p]['precios'][c][LX[l]['clase']] if l != 'FIN' else M[p]['precios'][c]['pueblo']
    mer = lambda p, c: P['merma'][c] * (1.0 if p in PERECIBLE else 0.25)
    kg = lambda p: KG.get(p, 1.0)
    X = {}
    for p in prods:
        for c in M[p]['precios']:
            locs = ['FIN'] if c == 'ORI' else LID
            for l in locs:
                SF_ = (P.get('estructura') or {}).get('srv_fijo')
                if SF_ is not None and c in ('MIN', 'INS', 'LOC') and (l not in SF_ or y < SF_[l]): continue    # v18: localidades atendidas fijas
                cap = min(disp[p], (P.get('cap_ori') or {}).get(p, np.inf)) if c == 'ORI' else capacidad(p, c, l, pc, 99 if madura else edad(st, c, l, y))
                if cap <= 1e-9: continue
                prc = pr(p, c, l)
                neto = prc * (1 - P['incobrable'][c] - P['tarjeta'].get(c, 0.0)) - prc * P['dias'][c] / 365.0 * TASA
                X[(p, c, l)] = var(f'x|{p}|{c}|{l}', 0.0, cap, c=neto)
    # v18: continuidad de clientes. Un comercio o una institución que ya compra no se abandona al año siguiente: la venta a cada canal y
    # localidad no baja de la del año anterior, salvo que falte producto (la pérdida se penaliza peso por peso)
    if P.get('estructura') is not None:
        for (c_, l_), v_ in getattr(st, 'vol', {}).items():
            t_ = [(X[k], pr(*k)) for k in X if k[1] == c_ and k[2] == l_]
            if not t_ or v_ <= 1.0: continue
            SL_ = var(f'perdida|{c_}|{l_}', 0.0, np.inf, c=-P.get('penal_perdida', 1.0))
            con(t_ + [(SL_, 1.0)], lo=v_ * fy)
    # disponibilidad (lo que sale incluye la merma)
    for p in prods:
        t = [(X[k], 1.0/(1.0 - mer(p, k[1]))) for k in X if k[0] == p]
        if t: con(t, hi=disp[p])
    # locales
    OPEN = {}; VLOC = {}
    for l in TIENDA_LOC:
        L = LX[l]; ya = l in st.abiertos
        fijo = fy * (costo_anual(P['sal']['encargado']) + L['renta_m2'] * P['local_m2'] * 12 + P['local_serv'] + P['local_perm']) + (0.0 if ya else crf(P['local_vida']) * P['local_inv'])
        ES = P.get('estructura')
        if ES is not None:                                   # v18: los locales y su año de apertura vienen de la optimización integrada
            on = 1.0 if (l in ES['locales'] and y >= ES['locales'][l]) else 0.0
            OPEN[l] = var(f'open|{l}', on, on, integer=True, c=-fijo)
        else:
            OPEN[l] = var(f'open|{l}', 1.0 if (ya or l in abrir or (l in (P.get('forzar') or ()) and y >= P['local_desde'])) else 0.0, 1.0 if y >= P['local_desde'] else 0.0, integer=True, c=-fijo)
        VLOC[l] = var(f'vloc|{l}', 0.0, 6.0, integer=True, c=-fy * costo_anual(P['sal']['vend_local']))
        tl = [(X[k], pr(*k)) for k in X if k[1] == 'LOC' and k[2] == l]
        con(tl + [(OPEN[l], -P['local_max'])], hi=0.0)
        con(tl + [(VLOC[l], -P['local_vend_usd'])], hi=0.0)
        con([(VLOC[l], 1.0), (OPEN[l], -1.0)], lo=0.0)
        for k in X:
            if k[1] == 'LOC' and k[2] == l: con([(X[k], 1.0), (OPEN[l], -ub[X[k]])], hi=0.0)
    if P.get('max_locales') is not None and OPEN: con([(OPEN[l], 1.0) for l in OPEN], hi=float(P['max_locales']))
    # localidades atendidas, viajes, clientes
    SRV = {}; SB = {}; TR = {}; FT = {}; tiempo = []; clientes_vi = []; clientes_all = []
    for l in LID:
        km = LX[l]['km']; clase = LX[l]['clase']
        ks = [k for k in X if k[2] == l]
        if not ks: continue
        SRV[l] = var(f'srv|{l}', 0, 1, integer=True); SB[l] = var(f'sb|{l}', 0, 1, integer=True)
        TR[l] = var(f'tr|{l}', 0.0, np.inf, c=-fy * 52 * 2 * km * P['usd_km'])
        FT[l] = var(f'ft|{l}', 0.0, np.inf, c=-fy * 52 * 2 * km * P['flete_km'])
        con([(X[k], kg(k[0])) for k in ks] + [(SRV[l], -1e7)], hi=0.0)
        kb = [k for k in ks if k[1] in ('MIN', 'INS', 'LOC')]
        if kb: con([(X[k], kg(k[0])) for k in kb] + [(SB[l], -1e7)], hi=0.0)
        if not (P.get('estructura') is not None and P['estructura'].get('flete_todos')):     # sin flete para todos, el comercio y los locales van en camión propio
            con([(X[k], kg(k[0]) / (1 - mer(k[0], k[1])) / 52.0) for k in kb] + [(TR[l], -P['cap_kg'])], hi=0.0)
        con([(X[k], kg(k[0]) / (1 - mer(k[0], k[1])) / 52.0) for k in ks] + [(TR[l], -P['cap_kg']), (FT[l], -P['cap_kg'])], hi=0.0)
        ES = P.get('estructura')
        SF_ = (ES or {}).get('srv_fijo')
        if ES is not None and ES.get('flete_todos'):        # v18: el flete contratado puede atender cualquier canal
            frq_ = P['frec'] if (SF_ is None or LX[l]['clase'] == 'pueblo') else 1.0
            if SF_ is not None and l in SF_ and y >= SF_[l]:  # localidad atendida fija: la frecuencia se paga aunque la venta sea chica
                con([(TR[l], 1.0), (FT[l], 1.0)], lo=frq_)
            else: con([(TR[l], 1.0), (FT[l], 1.0), (SB[l], -frq_)], lo=0.0)
        else: con([(TR[l], 1.0), (SB[l], -P['frec'])], lo=0.0)
        if not (SF_ is not None and l not in SF_):          # sin frecuencia fija, las cargas completas a mayoristas no obligan a un viaje semanal
            con([(TR[l], 1.0), (FT[l], 1.0), (SRV[l], -1.0)], lo=0.0)
        tiempo.append((TR[l], P['carga_h'] + 2 * km / P['vel'] + (ES.get('horas_paradas', 1.5) if (ES is not None and ES.get('flete_todos')) else 0.0)))
        for k in ks:
            c = k[1]
            pt = not (ES is not None and ES.get('flete_todos'))   # v18: con flete para todos, las paradas van en las horas por viaje propio
            if c in ('MIN', 'INS'):
                w = pr(*k) / (52.0 * P['ticket'][c][clase])
                if pt: tiempo.append((X[k], P['frec'] * P['stop_h'] * w))
                clientes_vi.append((X[k], w)); clientes_all.append((X[k], w))
            elif c == 'MAY':
                w = pr(*k) / (52.0 * P['ticket']['MAY'][clase]); clientes_all.append((X[k], w))
                if pt: tiempo.append((X[k], P['stop_h'] * w))
        if l in OPEN and not (ES is not None and ES.get('flete_todos')): tiempo.append((OPEN[l], P['frec'] * P['stop_h']))
    # camiones y personal
    tripul = costo_anual(P['sal']['chofer']) + costo_anual(P['sal']['ayudante'])
    ES = P.get('estructura')
    if ES is not None:                                       # v18: camiones comprados según la optimización integrada
        nvf = float(sum(1 for y0 in ES['camiones'] if y0 <= y))
        NV = var('camiones', nvf, nvf, integer=True, c=-fy * (tripul + P['seguro'] * P['camion']))
    else:
        NV = var('camiones', float(len(st.camiones)), 20.0, integer=True, c=-fy * (tripul + P['seguro'] * P['camion']) - crf(P['camion_vida']) * P['camion'])
    # los camiones ya comprados no vuelven a cargar la cuota de inversión: se corrige con una constante
    con(tiempo + [(NV, -P['hrs_sem'])], hi=0.0)
    VEN = var('vendedores', 0.0, 50.0, integer=True, c=-fy * (costo_anual(P['sal']['vendedor']) + P['telefono']))
    con(clientes_vi + [(VEN, -P['cli_vend'])], hi=0.0)
    ADM = var('administrativos', 0.0, 20.0, integer=True, c=-fy * costo_anual(P['sal']['administrativo']))
    con(clientes_all + [(ADM, -P['cli_adm'])], hi=0.0)
    RES = var('responsable', 0.0, 1.0, integer=True, c=-fy * (costo_anual(P['sal']['responsable']) + P['telefono'] + P['oficina']))
    if ES is not None and ES.get('umbral_responsable') is not None:   # v18: responsable comercial cuando la venta profesional pasa el umbral
        con([(X[k], pr(*k)) for k in X if k[1] != 'ORI'] + [(RES, -1e8)], hi=ES['umbral_responsable'])
    else:
        for l in SRV: con([(RES, 1.0), (SRV[l], -1.0)], lo=0.0)
        for l in OPEN: con([(RES, 1.0), (OPEN[l], -1.0)], lo=0.0)
    # solución
    n = len(V); c = -np.array(cobj)
    ri, ci, vv = [], [], []
    for i, r in enumerate(rows):
        for j, a in r: ri.append(i); ci.append(j); vv.append(a)
    A_ = coo_matrix((vv, (ri, ci)), shape=(len(rows), n)).tocsr()
    res = milp(c, constraints=LinearConstraint(A_, np.array(rlo), np.array(rhi)), integrality=np.array(integ), bounds=Bounds(np.array(lb), np.array(ub)),
               options=dict(time_limit=tlim, mip_rel_gap=1e-4, disp=False))
    if res.x is None: raise RuntimeError(f'comercial {y}: {res.message}')
    s = res.x
    g = lambda name: float(s[names[name]]) if name in names else 0.0
    if not mutar:
        return dict(x={k: float(s[j]) for k, j in X.items() if s[j] > 1e-6}, abrir=[l for l in OPEN if g(f'open|{l}') > 0.5])
    # ---------------- partidas del año
    out = dict(x={}, ing={}, ing_canal={c: 0.0 for c in CANALES}, ing_loc={}, merma={}, sin_vender={}, clientes={}, viajes={}, km=0.0)
    cxc = 0.0; incob = 0.0; tarj = 0.0; stock = 0.0
    for k, j in X.items():
        q = float(s[j])
        if q < 1e-6: continue
        p, c, l = k; prc = pr(p, c, l)
        out['x'][k] = q; v = q * prc
        out['ing'][p] = out['ing'].get(p, 0.0) + v; out['ing_canal'][c] += v; out['ing_loc'][l] = out['ing_loc'].get(l, 0.0) + v
        out['merma'][p] = out['merma'].get(p, 0.0) + q * mer(p, c) / (1 - mer(p, c))
        cxc += v * P['dias'][c] / 365.0; incob += v * P['incobrable'][c]; tarj += v * P['tarjeta'].get(c, 0.0)
        if c == 'LOC': stock += v * P['stock_loc'] / 365.0 * P['costo_stock']
        if p in PERECIBLE and c != 'ORI': stock += v * P['stock_fin'] / 365.0 * P['costo_stock']
        if c in ('MIN', 'INS', 'MAY'): out['clientes'][(c, l)] = out['clientes'].get((c, l), 0.0) + v / (52.0 * P['ticket'][c][LX[l]['clase']])
        if (c, l) not in st.primer: st.primer[(c, l)] = y
    for p in prods: out['sin_vender'][p] = max(0.0, disp[p] - sum(q / (1 - mer(p, k[1])) for k, q in out['x'].items() if k[0] == p))
    if P.get('estructura') is not None:
        vv_ = {}
        for (p_, c_, l_), q_ in out['x'].items():
            if c_ in ('MIN', 'INS'): vv_[(c_, l_)] = vv_.get((c_, l_), 0.0) + q_ * pr(p_, c_, l_) / max(fy, 1e-9)
        st.vol = {k: v for k, v in vv_.items() if v > 1.0}
        out['perdida'] = {f'{c_}|{l_}': g(f'perdida|{c_}|{l_}') for (c_, l_) in getattr(st, 'vol', {}) if g(f'perdida|{c_}|{l_}') > 1.0}
    nv = int(round(g('camiones'))); nuevos = nv - len(st.camiones)
    inv = dict(camiones=0.0, locales=0.0, notificaciones=0.0); repo = dict(camiones=0.0, locales=0.0)
    for _ in range(max(0, nuevos)): st.camiones.append(y); inv['camiones'] += P['camion']
    for y0 in st.camiones:
        if y > y0 and (y - y0) % P['camion_vida'] == 0: repo['camiones'] += P['camion']
    locales_n = 0; fijo_loc = 0.0; vloc_n = 0
    for l in TIENDA_LOC:
        if g(f'open|{l}') > 0.5:
            locales_n += 1
            if l not in st.abiertos: st.abiertos[l] = y; inv['locales'] += P['local_inv']
            elif (y - st.abiertos[l]) % P['local_vida'] == 0: repo['locales'] += P['local_inv'] - 4000.0
            L = LX[l]; fijo_loc += fy * (L['renta_m2'] * P['local_m2'] * 12 + P['local_serv'] + P['local_perm'])
            vloc_n += int(round(g(f'vloc|{l}')))
    for p in out['ing']:
        fam = FAMILIA_ARCSA.get(p)
        if fam and fam not in st.notif and any(k[0] == p and k[1] != 'ORI' for k in out['x']): st.notif.add(fam); inv['notificaciones'] += P['notif']
    pers = dict(responsable=int(round(g('responsable'))), vendedores=int(round(g('vendedores'))), administrativos=int(round(g('administrativos'))),
                choferes=nv, ayudantes=nv, encargados=locales_n, vendedores_local=vloc_n)
    sal = dict(responsable=P['sal']['responsable'], vendedores=P['sal']['vendedor'], administrativos=P['sal']['administrativo'], choferes=P['sal']['chofer'],
               ayudantes=P['sal']['ayudante'], encargados=P['sal']['encargado'], vendedores_local=P['sal']['vend_local'])
    c_pers = {k: fy * n_ * costo_anual(sal[k]) for k, n_ in pers.items()}
    km_own = sum(g(f'tr|{l}') * 52 * 2 * LX[l]['km'] for l in TR); km_ft = sum(g(f'ft|{l}') * 52 * 2 * LX[l]['km'] for l in FT)
    for l in TR: out['viajes'][l] = (g(f'tr|{l}'), g(f'ft|{l}'))
    costos = dict(combustible_mant=fy * km_own * P['usd_km'], flete=fy * km_ft * P['flete_km'], seguro_camion=fy * nv * P['seguro'] * P['camion'],
                  locales=fijo_loc, incobrables=incob, tarjeta=tarj, telefono_oficina=fy * ((pers['vendedores'] + pers['responsable']) * P['telefono'] + (P['oficina'] if pers['responsable'] else 0.0)))
    out.update(costos=costos, personal=pers, costo_personal=c_pers, fte=float(sum(pers.values())), inversion=inv, reposicion=repo,
               cxc=cxc, stock=stock, d_cxc=cxc - st.cxc, d_stock=stock - st.stock, km_propio=km_own, km_flete=km_ft,
               locales=sorted(st.abiertos), camiones=nv, objetivo=float(-res.fun), estado=res.message)
    st.cxc = cxc; st.stock = stock
    return out
