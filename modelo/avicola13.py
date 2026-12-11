# -*- coding: utf-8 -*-
"""Unidad avícola de la versión 13: dimensionamiento técnico, constructivo, sanitario y territorial.
Salida: /home/claude/v13/avicola13.json. No toca las demás actividades del proyecto.
Clases de certeza: A medido/normativo, D técnico publicado, E estimación con dato parcial, G supuesto a cotizar o validar."""
import json, math, numpy as np

OUT = '/home/claude/v13/avicola13.json'
# ---------------------------------------------------------------- 1. base del modelo v13
POLLITOS = 181550.0          # pollitos INGRESADOS por año (POC 1.815,5 lotes de 100 ingresados)
MORT = 0.05; CANAL = 1.8; REND = 0.75; VIVO = CANAL/REND      # 2,40 kg vivo a faena
ALIM_LOTE = 434.0            # kg de alimento por 100 ingresados (presupuesto del modelo)
FAENADOS = POLLITOS*(1-MORT); KG_CANAL = FAENADOS*CANAL; KG_VIVO = FAENADOS*VIVO
ENG, LIMP, VAC = 42, 3, 15   # hipótesis inicial: ciclo de 60 días

# ---------------------------------------------------------------- 2. clima: ERA5 2021-2025 (Open-Meteo), celda a 604 m; sitio a ~380 m
ERA = {1: (26.0, 27.6, 18.9, 86), 2: (26.0, 27.3, 19.7, 89), 3: (26.3, 27.9, 19.8, 89), 4: (26.6, 27.9, 19.5, 87), 5: (25.5, 27.3, 18.9, 90), 6: (24.9, 27.0, 17.9, 89),
       7: (25.2, 27.5, 17.3, 88), 8: (25.2, 27.9, 16.8, 88), 9: (26.0, 29.0, 16.6, 86), 10: (26.0, 28.8, 17.0, 86), 11: (25.6, 28.5, 16.7, 87), 12: (26.0, 28.5, 17.7, 85)}
AJ = round((604-380)/100*0.6, 1)                              # gradiente 0,6 °C cada 100 m (clase E)
def clase_mes(m, extra=0.0):
    tx, p90, tn, hr = ERA[m]; tx += AJ+extra; tn += AJ+extra; p90 += AJ+extra
    if tx >= 29.0 or tn >= 22.0: return 18.0                  # banda Ross para las épocas más calurosas (16 a 18)
    if tn >= 20.5 or tx >= 28.0: return 20.0                  # noches cálidas y húmedas: piso de la banda 20 a 25
    if tn < 19.5 and tx < 27.0: return 24.0                   # meses frescos
    return 22.0
DENS = {esc: {m: clase_mes(m, ex) for m in range(1, 13)} for esc, ex in (('medio', 0.0), ('calido', 1.5))}
CLIMA = [dict(mes=m, tmax=round(ERA[m][0]+AJ, 1), tmax_p90=round(ERA[m][1]+AJ, 1), tmin=round(ERA[m][2]+AJ, 1), hr=ERA[m][3], d_medio=DENS['medio'][m], d_calido=DENS['calido'][m]) for m in range(1, 13)]
DIAS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
def mes_de(d):
    d = d % 365; m = 0
    while d >= DIAS[m]: d -= DIAS[m]; m += 1
    return m+1

# ---------------------------------------------------------------- 3. rotación
def rotar(secciones, ciclo, desfases, dias_faena, esc='medio', objetivo=FAENADOS, eng=ENG):
    """secciones: m2 de cada una; desfases: día de ingreso del primer lote; devuelve el año central de tres."""
    H = 365*3; faena = np.zeros(H+60); aves = np.zeros(H+60); lotes = []
    for a, d0 in zip(secciones, desfases):
        t = d0 - ciclo*3
        while t < H:
            tf = t + eng
            if tf >= 0 and tf < H:
                fin = a*DENS[esc][mes_de(int(tf))]/VIVO; lotes.append((t, tf, a, fin))
            t += ciclo
    cap = sum(f for t, tf, a, f in lotes if 365 <= tf < 730)
    k = min(1.0, objetivo/cap)
    for t, tf, a, fin in lotes:
        fin *= k; ing = fin/(1-MORT)
        i0 = int(round(tf - dias_faena/2.0));
        for i in range(dias_faena):
            if 0 <= i0+i < len(faena): faena[i0+i] += fin/dias_faena
        for d in range(max(0, int(t)), min(len(aves), int(tf))): aves[d] += ing
    yr = slice(365, 730); f = faena[yr]; sem = f[:364].reshape(52, 7).sum(1); kgsem = sem*CANAL
    venta = kgsem.sum()/52.0; acum = np.cumsum(kgsem - venta)
    dfa = int((f > 0).sum()); nl = sum(1 for t, tf, a, fin in lotes if 365 <= tf < 730)
    lot = [fin*k for t, tf, a, fin in lotes if 365 <= tf < 730]
    return dict(capacidad_faenados=round(cap), uso=round(objetivo/cap, 3), faenados=round(f.sum()), ingresados=round(f.sum()/(1-MORT)), lotes=nl, lote_min=round(min(lot)), lote_max=round(max(lot)),
                aves_sim_max=round(aves[yr].max()), aves_sim_media=round(aves[yr].mean()), dias_faena=dfa, aves_dia_max=round(f.max()), aves_dia_media=round(f[f > 0].mean()),
                kg_sem_min=round(kgsem.min()), kg_sem_max=round(kgsem.max()), kg_sem_media=round(venta), sem_sin_faena=int((sem < 1).sum()),
                stock_venta_pareja_kg=round(acum.max()-acum.min()), dens_media=round(objetivo*VIVO/(sum(secciones)*365.0/ciclo), 1))

def config(n, largo, ciclo=60, dias=3, esc='medio', nombre='', galpones=None, eng=ENG):
    a = [12.0*largo]*n; des = [i*ciclo/float(n) for i in range(n)]
    r = rotar(a, ciclo, des, dias, esc, eng=eng); r.update(nombre=nombre, secciones=n, largo=largo, m2=round(sum(a)), ciclo=ciclo, galpones=galpones or n, esc=esc); return r

CONF = {}
for esc in ('medio', 'calido'):
    CONF[esc] = [
        config(3, 90, 60, 8, esc, 'Tres galpones de 12 × 90, un lote por galpón', 3),
        config(9, 30, 60, 3, esc, 'Tres galpones de 12 × 90 en nueve secciones de 12 × 30', 3),
        config(9, 30, 63, 3, esc, 'El mismo, con ciclo de 63 días e ingreso semanal', 3),
        config(6, 45, 60, 4, esc, 'Seis galpones de 12 × 45', 6),
        config(9, 30, 60, 3, esc, 'Nueve galpones separados de 12 × 30', 9),
        config(4, 68, 60, 6, esc, 'Cuatro galpones de 12 × 68', 4),
        config(10, 30, 60, 3, esc, 'Tres galpones más un módulo de 12 × 30 (diez secciones)', 4),
        config(10, 30, 63, 3, esc, 'Diez secciones con ciclo de 63 días', 4)]
# superficie mínima con densidad pareja y con densidad estacional
def m2_min(esc, ciclo=60):
    d = DENS[esc]; dm = sum(d[m]*DIAS[m-1] for m in d)/365.0
    return dict(d_media=round(dm, 2), m2_estacional=round(KG_VIVO/(dm*365.0/ciclo)), m2_pareja=round(KG_VIVO/(min(d.values())*365.0/ciclo)))
MINIMO = {e: {c: m2_min(e, c) for c in (60, 63)} for e in ('medio', 'calido')}

# ---------------------------------------------------------------- 4. presupuesto desagregado de un galpón de 12 × 90 (1.080 m2)
L_, W_ = 90.0, 12.0; M2G = L_*W_; PORT = int(L_/3)+1; ALERO = 1.2; FALD = (W_/2+ALERO)/math.cos(math.atan(0.27))     # faldón con 27 % de pendiente
TECHO = 2*FALD*L_*1.08
CANAS = dict(columnas=PORT*2, pares=PORT*2, correas=int(round(14*L_/6.0)), soleras_cumbrera=int(round(3*2*L_/6.0)), riostras_tirantes=PORT*2, divisiones_puertas=24)
NCAN = sum(CANAS.values())
P_CEM = 8.95                 # saco de 50 kg, lista publicada (agosto de 2026); el resto son supuestos a cotizar en Jipijapa
MAT = [  # rubro, cantidad, unidad, precio unitario, clase
    ('Preservado de caña propia con bórax y ácido bórico, y pileta forrada', NCAN, 'caña', 0.75, 'G'),
    ('Pernos, varilla roscada, zunchos y mortero de nudos', PORT, 'pórtico', 31.0, 'G'),
    ('Dados de hormigón con anclaje de varilla (3 por pórtico)', PORT*3, 'dado', 6.4, 'E'),
    ('Piso de hormigón de 6 cm hecho en obra', M2G, 'm2', 4.40, 'E'),
    ('Cubierta de galvalume de 0,30 mm con aleros de 1,2 m', round(TECHO), 'm2', 5.50, 'G'),
    ('Cumbrera ventilada, tornillos y capuchones', round(TECHO), 'm2', 1.00, 'G'),
    ('Murete de bloque de 40 cm y mortero', 2*(L_+W_), 'm', 3.00, 'G'),
    ('Malla galvanizada en laterales y culatas', round(2*L_*2.2+90), 'm2', 1.60, 'G'),
    ('Cortinas de lona con malacate manual', round(2*L_*2.3), 'm2', 2.05, 'G'),
    ('Dos divisiones de sección y seis puertas con pediluvio', 1, 'global', 640.0, 'G'),
    ('Cunetas revestidas y drenaje de coronación', 2*(L_+W_), 'm', 4.00, 'G'),
    ('Canaletas y bajantes hacia la cisterna', 2*L_, 'm', 6.00, 'G'),
    ('Instalación eléctrica, tomas de ventiladores y luces', 1, 'global', 1000.0, 'G'),
    ('Protección de la caña y herramienta menor', 1, 'global', 550.0, 'G'),
    ('Maestro guaduero contratado, 60 días', 60, 'día', 40.0, 'G')]
EQ = [
    ('Bebederos de campana (8 por 1.000 aves)', 90, 'u', 9.0, 'G'), ('Comederos de tolva (70 aves por tolva)', 160, 'u', 7.0, 'G'),
    ('Bandejas de recepción (1 por 100 pollitos)', 112, 'u', 2.5, 'G'), ('Criadoras a gas con cilindros y reguladores', 12, 'u', 62.0, 'G'),
    ('Círculos de crianza y cortinas internas', 1, 'global', 150.0, 'G'), ('Tanque elevado, tubería, filtro y dosificador', 1, 'global', 450.0, 'G'),
    ('Ventiladores de circulación de 36 pulgadas (3 por sección)', 9, 'u', 230.0, 'G'), ('Termohigrómetros con registro y balanzas', 1, 'global', 200.0, 'G'),
    ('Bomba de fumigar, carretillas y cajas de pesaje', 1, 'global', 430.0, 'G'), ('Jaulas de traslado a faena', 30, 'u', 18.0, 'G')]
JOR = [
    ('Corte, acarreo y preservado de la caña', NCAN*0.08), ('Replanteo, dados y anclajes', PORT*3*0.4), ('Armado y montaje de pórticos', PORT*4.0), ('Correas, soleras y riostras', 60.0),
    ('Cubierta', TECHO/40.0), ('Piso de hormigón', M2G*0.06*2.0), ('Murete, malla y cortinas', 50.0), ('Drenajes y canaletas', 30.0), ('Divisiones, puertas, agua y electricidad', 40.0), ('Limpieza y remates', 20.0)]
IMPREV = 0.15
def total(lst): return sum(q*p for _, q, _, p, _ in lst)
OBRA = total(MAT)*(1+IMPREV); EQUIPO = total(EQ)*(1+IMPREV); JORN = sum(j for _, j in JOR)*1.10          # 10 % de dirección de obra de la Orden
PRES = dict(m2=M2G, canas=NCAN, canas_det=CANAS, techo_m2=round(TECHO), materiales=[dict(rubro=r, cant=round(q, 1), u=u, pu=p, total=round(q*p), clase=c) for r, q, u, p, c in MAT],
            equipo=[dict(rubro=r, cant=q, u=u, pu=p, total=round(q*p), clase=c) for r, q, u, p, c in EQ], jornales=[dict(tarea=t, jor=round(j)) for t, j in JOR],
            imprevistos=IMPREV, obra=round(OBRA), equipo_total=round(EQUIPO), jornales_total=round(JORN), obra_m2=round(OBRA/M2G, 2), equipo_m2=round(EQUIPO/M2G, 2), jor_m2=round(JORN/M2G, 3),
            efectivo_m2=round((OBRA+EQUIPO)/M2G, 2), economico_m2=round((OBRA+EQUIPO+JORN*25.0)/M2G, 2), solo_obra_economico_m2=round((OBRA+JORN*25.0)/M2G, 2),
            cana_comprada_extra_m2=round(NCAN*3.5*(1+IMPREV)/M2G, 2), sens_mas25_m2=round((OBRA*1.25+EQUIPO)/M2G, 2))
# costo por edificio adicional (culatas, puertas y perímetro) para comparar cantidades de galpones
EXTRA_EDIF = round((2*W_*2.6*1.6 + 2*W_*3.0 + 2*W_*4.0 + 2*150 + 4*31.0)*(1+IMPREV))

# ---------------------------------------------------------------- 5. dimensionamiento conjunto
ALIM_T = POLLITOS/100*ALIM_LOTE/1000.0
AGUA = dict(bebida=ALIM_T*2.2, lavado=365/60.0*3240*6/1000.0, faena=FAENADOS*12/1000.0, personal_pediluvios=0.3*365)
AGUA['total'] = sum(AGUA.values())
def kwh():
    lot = 365/60.0*9
    return dict(ventiladores=lot*3*0.37*10*21, luces=lot*8*0.010*6*42, bombeo=AGUA['total']*9.81*60/3600/0.5, molino=ALIM_T*12.0, faena=2*1.1*5*164+800, frio=KG_CANAL*3.3*36/3600/2.0+8*365+KG_CANAL*0.15*0.08)
ENE = kwh(); ENE['total'] = sum(ENE.values())
R = CONF['medio'][1]
CONJ = dict(
    alimento=dict(t_anio=round(ALIM_T), t_semana=round(ALIM_T/52, 1), t_dia_pico=round(R['aves_sim_max']*0.19/1000, 1), horas_molino_semana=round(ALIM_T/52/1.5, 1),
                  maiz_t=round(POLLITOS/100*233.8/1000), bodega_t=round(ALIM_T/52*2), silos='dos silos metálicos de 10 t para maíz', bodega_m2=80),
    agua={k: round(v) for k, v in AGUA.items()}, agua_m3_dia=round(AGUA['total']/365, 1), agua_dia_pico=round(R['aves_sim_max']*0.19*2.6/1000 + R['aves_dia_max']*12/1000 + 1.5, 1),
    agua_lote_mes=round(AGUA['total']/(POLLITOS/100)/12, 3), agua_lote_mes_v13=0.1, techo_captacion_m2=round(TECHO*3),
    energia={k: round(v) for k, v in ENE.items()}, kw_pico=28, energia_usd=round(ENE['total']*0.10),
    faena=dict(aves_dia_media=R['aves_dia_media'], aves_dia_max=R['aves_dia_max'], dias_anio=R['dias_faena'], aves_hora=round(R['aves_dia_max']/5.0), puestos=round(R['aves_dia_max']/85.0),
               agua_dia_m3=round(R['aves_dia_max']*12/1000, 1), efluente='trampa de sólidos y grasas, biodigestor y humedal', subproductos_t=round(FAENADOS*VIVO*0.25/1000)),
    frio=dict(enfriado_kg_dia=round(R['aves_dia_max']*CANAL), camara_fresco_kg=round(R['aves_dia_max']*CANAL*2), congelado_kg=round(R['kg_sem_media']), camara_m3=round((R['aves_dia_max']*CANAL*2+R['kg_sem_media'])/300.0),
              hielo_kg_dia=round(R['aves_dia_max']*CANAL*0.5)),
    distribucion=dict(kg_semana=R['kg_sem_media'], viajes_semana=math.ceil(R['kg_sem_media']/1500.0), consumidores=round(KG_CANAL/30.0)),
    cama=dict(m3_anio=round(365/60.0*3240*0.08), gallinaza_t=round(FAENADOS*1.3/1000)),
    costo_varios_100=dict(sanidad=9.0, cama=4.5, gas=3.0, energia=round(ENE['total']*0.10/(POLLITOS/100), 2), desinfeccion=1.5))
# mano de obra permanente: se conserva el coeficiente del modelo (3 jornales por 100 pollitos, granja y faena)
MO = dict(jornales_modelo=round(POLLITOS/100*3), crianza=4*365, faena=round(FAENADOS/70.0), limpieza=round(365/60.0*9*6), alimento=round(ALIM_T*0.5), compost_mantenimiento=260)
MO['suma_tareas'] = sum(v for k, v in MO.items() if k != 'jornales_modelo')

# ---------------------------------------------------------------- 6. encaje territorial sobre la grilla de 5 m
def encaje():
    D = np.load('/home/claude/rev1/layers.npz', allow_pickle=True); E, N = D['E'], D['N']; inL = D['inL']; z1 = D['z']
    S = np.load('/home/claude/v6/viento/sur.npz'); zs = S['zs']; A25 = np.load('/home/claude/v6/viento/site_sur25.npy'); A20 = np.load('/home/claude/v6/viento/site_sur20.npy')
    z = np.where(np.isfinite(zs), zs, z1)
    def samp(arr, x, y, fill=0):
        i = np.rint((x-E[0])/5.0).astype(int); j = np.rint((y-N[0])/5.0).astype(int); ok = (i >= 0) & (i < len(E)) & (j >= 0) & (j < len(N))
        out = np.full(x.shape, fill, dtype=float); out[ok] = arr[j[ok], i[ok]]; return out
    def rect(cx, cy, L, W, az):                               # az: grados desde el norte del eje largo
        a = math.radians(az); ux, uy = math.sin(a), math.cos(a); vx, vy = uy, -ux
        u = np.arange(-L/2+1.25, L/2, 2.5); v = np.arange(-W/2+1.25, W/2, 2.5); U, V = np.meshgrid(u, v)
        return cx+U*ux+V*vx, cy+U*uy+V*vy
    def esquinas(cx, cy, L, W, az):
        a = math.radians(az); ux, uy = math.sin(a), math.cos(a); vx, vy = uy, -ux
        return [[round(cx+s*L/2*ux+t*W/2*vx, 1), round(cy+s*L/2*uy+t*W/2*vy, 1)] for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def eval_(cx, cy, L, az, W=12.0):
        x, y = rect(cx, cy, L, W+4.0, az)                     # plataforma: galpón más 2 m de vereda por lado
        f25 = samp(A25, x, y).mean(); f20 = samp(A20, x, y).mean(); fin = samp(inL, x, y).mean(); zz = samp(z, x, y, np.nan)
        if not np.isfinite(zz).all(): return None
        z0 = np.median(zz); corte = float(np.clip(zz-z0, 0, None).sum()*6.25); return dict(cx=cx, cy=cy, L=L, az=az, f25=round(float(f25), 3), f20=round(float(f20), 3), dentro=round(float(fin), 3),
                                                                                     cota=round(float(z0), 1), desnivel=round(float(zz.max()-zz.min()), 1), corte_m3=round(corte))
    jj, ii = np.where(A25); x0, x1, y0, y1 = E[ii.min()], E[ii.max()], N[jj.min()], N[jj.max()]; cxm, cym = (x0+x1)/2, (y0+y1)/2
    def mejor(largos, az, sep=20.0):
        a = math.radians(az); ux, uy = math.sin(a), math.cos(a); vx, vy = uy, -ux; best = None
        for v0 in np.arange(-70, 10, 2.5):
            tot = [];
            for k, L in enumerate(largos):
                v = v0 + k*(12.0+sep); cand = None
                for u in np.arange(-70, 72.5, 2.5):
                    e = eval_(cxm+u*ux+v*vx, cym+u*uy+v*vy, L, az)
                    if e is None or e['dentro'] < 0.999: continue
                    if cand is None or (e['f25'], -e['corte_m3']) > (cand['f25'], -cand['corte_m3']): cand = e
                if cand is None: tot = None; break
                tot.append(cand)
            if tot is None: continue
            sc = (round(min(t['f25'] for t in tot), 2), sum(t['f25']*t['L'] for t in tot), -sum(t['corte_m3'] for t in tot))
            if best is None or sc > best[0]: best = (sc, tot)
        return best
    res = {}
    for nombre, largos in (('3x90', (90, 90, 90)), ('72_99_99', (72, 99, 99)), ('3x90_sep24', (90, 90, 90))):
        tops = []
        for az in (-20, -15, -10, -5, 0, 5, 10, 15, 20, 90):
            for perm in ((largos,) if len(set(largos)) == 1 else (largos, largos[::-1], (largos[1], largos[0], largos[2]))):
                b = mejor(perm, az, 24.0 if nombre.endswith('24') else 20.0)
                if b: tops.append((b[0], az, b[1]))
        tops.sort(key=lambda t: t[0], reverse=True); ns = [t for t in tops if t[1] != 90]; ew = [t for t in tops if t[1] == 90]
        sc, az, tot = ns[0]
        res[nombre] = dict(az=az, galpones=[dict(t, esquinas=esquinas(t['cx'], t['cy'], t['L'], 12.0, az)) for t in tot], f25_min=min(t['f25'] for t in tot),
                           m2_en25=round(sum(t['f25']*t['L']*12 for t in tot)), corte_m3=sum(t['corte_m3'] for t in tot),
                           este_oeste=(dict(f25_min=min(t['f25'] for t in ew[0][2]), desnivel=max(t['desnivel'] for t in ew[0][2]), corte_m3=sum(t['corte_m3'] for t in ew[0][2])) if ew else None))
    # ampliaciones: módulos de 12 × 30 adicionales con 20 m libres respecto de los galpones del diseño elegido
    base = res['3x90'] if res['3x90']['f25_min'] >= 0.98 else res['72_99_99']
    def lejos(e, otros, az):
        for o in otros:
            a = math.radians(az); ux, uy = math.sin(a), math.cos(a); vx, vy = uy, -ux
            du = (e['cx']-o['cx'])*ux+(e['cy']-o['cy'])*uy; dv = (e['cx']-o['cx'])*vx+(e['cy']-o['cy'])*vy
            gu = abs(du)-(e['L']+o['L'])/2.0; gv = abs(dv)-12.0
            if max(gu, gv) < 20.0 and not (abs(dv) < 1.0 and gu >= -0.1): return False      # se admite la prolongación en línea del mismo galpón
        return True
    amp = []
    a_ = math.radians(base['az']); ux, uy = math.sin(a_), math.cos(a_)
    for gi, g in enumerate(base['galpones']):                 # prolongación en línea de cada galpón con un módulo de 12 × 30
        for s_, lado in ((1, 'norte'), (-1, 'sur')):
            e = eval_(g['cx']+s_*(g['L']/2+15.0)*ux, g['cy']+s_*(g['L']/2+15.0)*uy, 30.0, base['az'])
            if e is None: amp.append(dict(galpon=gi+1, lado=lado, cabe=False, motivo='fuera del relevamiento')); continue
            e.update(galpon=gi+1, lado=lado, cabe=bool(e['dentro'] >= 0.999 and e['f25'] >= 0.9), esquinas=esquinas(e['cx'], e['cy'], 30.0, 12.0, base['az']))
            e['motivo'] = '' if e['cabe'] else ('sale del lindero' if e['dentro'] < 0.999 else 'pendiente mayor de 25 %% en %d %% de la plataforma' % round((1-e['f25'])*100)); amp.append(e)
    res['ampliaciones'] = amp; res['elegido'] = '72_99_99' if base is res['72_99_99'] else '3x90'
    res['sitio'] = dict(ha25=round(A25.sum()*25/1e4, 2), ha20=round(A20.sum()*25/1e4, 2), este=[float(x0), float(x1)], norte=[float(y0), float(y1)])
    sem = (550384.0, 9817168.0); lep = (550225.0, 9817210.0); est = (550126.0, 9817202.0)
    c = (np.mean([g['cx'] for g in base['galpones']]), np.mean([g['cy'] for g in base['galpones']]))
    res['distancias'] = dict(seminario=round(math.hypot(c[0]-sem[0], c[1]-sem[1])), lepanto=round(math.hypot(c[0]-lep[0], c[1]-lep[1])), estanques=round(math.hypot(c[0]-est[0], c[1]-est[1])))
    return res
TERR = encaje()

# ---------------------------------------------------------------- 7. parámetros para el modelo financiero
M2_TOTAL = 3240.0; LOTES = POLLITOS/100.0
MOD = dict(m2_lote=round(M2_TOTAL/LOTES, 4), obra_m2=PRES['obra_m2'], equipo_m2=PRES['equipo_m2'], jor_m2=PRES['jor_m2'], agua_lote_mes=CONJ['agua_lote_mes'], sit=12000.0, bod=6200.0, ub_poc=round(LOTES, 4))
SIT = [('Acometida eléctrica de 600 m', 5400), ('Conducción de agua, bomba y dos tanques de 5.000 L', 2040), ('Cerco perimetral de 420 m', 2500), ('Filtro sanitario con vestuario y arco de desinfección', 1800), ('Señalización y registros', 260)]
BOD = [('Bodega de 80 m2 con estructura de caña', 2600), ('Dos silos metálicos de 10 t', 3600)]
json.dump(dict(base=dict(pollitos=POLLITOS, faenados=FAENADOS, kg_canal=KG_CANAL, kg_vivo=KG_VIVO, vivo=VIVO, mort=MORT, lotes=LOTES, ajuste_altura=AJ), clima=CLIMA, dens=DENS, minimo=MINIMO, conf=CONF,
               pres=PRES, extra_edificio=EXTRA_EDIF, conj=CONJ, mo=MO, terr=TERR, mod=MOD, sit=SIT, bod=BOD), open(OUT, 'w'), ensure_ascii=False, indent=1, default=float)
if __name__ == '__main__':
    print('BASE ingresados', POLLITOS, 'faenados', FAENADOS, 'kg canal', KG_CANAL, 'vivo', VIVO)
    print('DENS medio', DENS['medio'], '\nDENS calido', DENS['calido']); print('MINIMO', MINIMO)
    for esc in CONF:
        print('---', esc)
        for c in CONF[esc]: print(' ', c['nombre'][:52].ljust(52), c['m2'], 'cap', c['capacidad_faenados'], 'uso', c['uso'], 'lotes', c['lotes'], 'sim', c['aves_sim_max'], 'faena d', c['dias_faena'], 'max/d', c['aves_dia_max'], 'kg/sem', c['kg_sem_min'], c['kg_sem_max'], 'sin', c['sem_sin_faena'], 'stock', c['stock_venta_pareja_kg'])
    print('PRES', {k: PRES[k] for k in ('canas', 'techo_m2', 'obra', 'equipo_total', 'jornales_total', 'obra_m2', 'equipo_m2', 'jor_m2', 'efectivo_m2', 'economico_m2', 'solo_obra_economico_m2', 'cana_comprada_extra_m2', 'sens_mas25_m2')}, 'extra edif', EXTRA_EDIF)
    print('CONJ', json.dumps(CONJ, ensure_ascii=False)); print('MO', MO); print('MOD', MOD)
    for k in ('3x90', '72_99_99', '3x90_sep24'):
        t = TERR[k]; print('TERR', k, 'az', t['az'], 'f25min', t['f25_min'], 'm2 en25', t['m2_en25'], 'corte', t['corte_m3'], [(g['L'], g['f25'], g['f20'], g['cota'], g['desnivel'], round(g['cx']), round(g['cy'])) for g in t['galpones']], 'EO', t['este_oeste'])
    print('AMP', [(a['galpon'], a['lado'], a['cabe'], a.get('f25'), a['motivo']) for a in TERR['ampliaciones']], TERR['elegido'], TERR['sitio'], TERR['distancias'])
