"""Mapa del predio en PDF a partir de las capas GeoJSON publicadas. Uso: python3 scripts/mapa.py <salida.pdf>"""
import json, os, sys, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Pg, Patch
from matplotlib.lines import Line2D
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = os.path.join(RAIZ, 'public', 'data', 'geo')
D = json.load(open(os.path.join(RAIZ, 'public', 'data', 'proyecto.json')))
lee = lambda n: json.load(open(os.path.join(G, n + '.geojson')))
GR = {'existente': ('Núcleo e instalaciones existentes', '#c2410c'), 'abierta': ('Tierra abierta: cultivos y frutales', '#d4b84a'), 'ladera': ('Laderas fuertes: guadua', '#9c7a3c'),
      'secundaria': ('Vegetación secundaria: café, cacao y reserva', '#86a95f'), 'anegable': ('Bajo anegable: guadua y tilapia', '#4f8fbf'), 'ribera': ('Riberas y fondos de valle', '#2a8a8f'),
      'bosque': ('Bosque del bloque sur: se conserva', '#2f5a33'), 'proteccion': ('Laderas muy fuertes: sin intervención', '#7a7a68')}
lim = lee('limite'); c0 = lim['features'][0]['geometry']['coordinates']; lat0 = sum(p[1] for p in c0) / len(c0); lon0 = sum(p[0] for p in c0) / len(c0)
kx = 111320 * math.cos(math.radians(lat0)); ky = 110574
xy = lambda p: ((p[0] - lon0) * kx, (p[1] - lat0) * ky)
def tercios(f):
    c = f['geometry']['coordinates'][0]; l = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    return [[l(c[0], c[1], k / 3), l(c[0], c[1], (k + 1) / 3), l(c[3], c[2], (k + 1) / 3), l(c[3], c[2], k / 3)] for k in range(3)]
SECC = lambda: [t for f in lee('galpones')['features'] if f['properties'].get('tipo') == 'galpon' for t in tercios(f)]
def anillos(g):
    t = g['type']; cs = g['coordinates']
    if t == 'Polygon': return [cs[0]]
    if t == 'MultiPolygon': return [p[0] for p in cs]
    if t == 'LineString': return [cs]
    if t == 'MultiLineString': return cs
    return []
fig, ax = plt.subplots(figsize=(8.27, 11.69)); fig.subplots_adjust(left=.05, right=.95, top=.93, bottom=.2)
ax.set_aspect('equal'); ax.axis('off')
for f in lee('unidades')['features']:
    col = GR[f['properties']['grupo']][1]
    for r in anillos(f['geometry']): ax.add_patch(Pg([xy(p) for p in r], closed=True, fc=col, ec='white', lw=.4, alpha=.85))
for f in lee('curvas')['features']:
    for r in anillos(f['geometry']): ax.plot(*zip(*[xy(p) for p in r]), color='#ffffff', lw=.25, alpha=.55)
for r in anillos(lim['features'][0]['geometry']): ax.plot(*zip(*[xy(p) for p in r]), color='#1f1f1f', lw=1.4)
for f in lee('sitio_sse')['features']:
    for r in anillos(f['geometry']): ax.add_patch(Pg([xy(p) for p in r], closed=True, fc='none', ec='#e0901f', lw=1.2, ls='--'))
m2 = {p: D['props'][p]['actividades']['POC']['nivel_reg'] * D['avicola']['mod']['m2_lote'] for p in 'ABC'}; nA = math.ceil(m2['A'] / 360 - 1e-6); nB = math.ceil(m2['B'] / 360 - 1e-6); nC = math.ceil(m2['C'] / 360 - 1e-6)
assert nC == nA <= nB, (nA, nB, nC)
for f in lee('cauces')['features']:
    for r in anillos(f['geometry']): ax.plot(*zip(*[xy(p) for p in r]), color='#2f7fb5', lw={'arroyo': 1.1, 'quebrada': .8}.get(f['properties']['clase'], .5), alpha=.9)
for f in lee('caminos')['features']:
    if f['geometry']['type'] == 'LineString': ax.plot(*zip(*[xy(p) for p in f['geometry']['coordinates']]), color='#3a3a3a', lw=1.1)
for f in lee('santuario')['features']:
    if f['geometry']['type'] == 'Polygon':
        for r in anillos(f['geometry']): ax.add_patch(Pg([xy(p) for p in r], closed=True, fc='white', ec='#1a1f24', lw=.9, ls='--', alpha=.8))
for f in lee('sitio_cerdos')['features']:
    if f['properties'].get('tipo') == 'zona':
        for r in anillos(f['geometry']): ax.add_patch(Pg([xy(p) for p in r], closed=True, fc='#f0b429', ec='#8a5a00', lw=1.4, ls='--', alpha=.7))
for n, r in enumerate(SECC(), 1):
    col = '#7c2d12' if n <= nA else '#ea580c' if n <= nB else '#fde3c8'; ax.add_patch(Pg([xy(p) for p in r], closed=True, fc=col, ec='#5a1d0a', lw=.4))
for f in lee('zonas')['features']:
    for r in anillos(f['geometry']): ax.plot(*zip(*[xy(p) for p in r]), color='#6b4f12' if f['properties']['tipo'] == 'busqueda' else '#9d6ac8', lw=.8, ls=(0, (1, 2)) if f['properties']['tipo'] == 'busqueda' else (0, (5, 4)))
# bloque norte en rotación (6,0 ha en las tres estrategias) y zona del café con manejo técnico (A y B); la parcela exacta se marca en el terreno
for f in lee('zonas_plan')['features']:
    norte = f['properties']['id'] == 'norte_rotacion'
    for r in anillos(f['geometry']): ax.add_patch(Pg([xy(p) for p in r], closed=True, fc='none', ec='#1f3d2b' if norte else '#5b3a1a', lw=1.1, ls=(0, (3, 2)), hatch='////' if norte else '\\\\'))
for f in lee('teca')['features']:
    for r in anillos(f['geometry']): ax.plot(*zip(*[xy(p) for p in r]), color='#e9c46a', lw=2, ls=(0, (4, 3)))
for f in lee('puntos')['features']:
    if f['properties']['tipo'] != 'referencia' or f['properties']['nombre'].startswith('Casa parroquial'): continue
    x, y = xy(f['geometry']['coordinates']); ax.plot(x, y, 'o', ms=5, mfc='white', mec='black', mew=1)
    ax.annotate(f['properties']['nombre'], (x, y), xytext=(6, 4), textcoords='offset points', fontsize=7, color='#111', bbox=dict(boxstyle='round,pad=.15', fc='white', ec='none', alpha=.8))
ax.autoscale_view(); x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
ax.plot([x0 + 20, x0 + 520], [y0 + 30, y0 + 30], color='black', lw=2); ax.text(x0 + 270, y0 + 55, '500 m', ha='center', fontsize=8)
ax.annotate('N', xy=(x1 - 60, y1 - 40), xytext=(x1 - 60, y1 - 160), ha='center', fontsize=11, fontweight='bold', arrowprops=dict(arrowstyle='-|>', color='black', lw=1.5))
# recuadro de detalle del sitio de granjas
ss = [xy(p) for n_ in ('sitio_sse', 'sitio_cerdos') for f in lee(n_)['features'] for r in anillos(f['geometry']) for p in r]
bx0, bx1 = min(p[0] for p in ss) - 60, max(p[0] for p in ss) + 60; by0, by1 = min(p[1] for p in ss) - 60, max(p[1] for p in ss) + 60
a2 = fig.add_axes([.64, .23, .3, .22]); a2.set_aspect('equal'); a2.set_xticks([]); a2.set_yticks([])
for f in lee('unidades')['features']:
    for r in anillos(f['geometry']): a2.add_patch(Pg([xy(p) for p in r], closed=True, fc=GR[f['properties']['grupo']][1], ec='white', lw=.3, alpha=.85))
for f in lee('sitio_sse')['features']:
    for r in anillos(f['geometry']): a2.add_patch(Pg([xy(p) for p in r], closed=True, fc='none', ec='#e0901f', lw=1.2, ls='--'))
for n, r in enumerate(SECC(), 1):
    col = '#7c2d12' if n <= nA else '#ea580c' if n <= nB else '#fde3c8'; a2.add_patch(Pg([xy(p) for p in r], closed=True, fc=col, ec='#5a1d0a', lw=.5))
for f in lee('sitio_cerdos')['features']:
    if f['properties'].get('tipo') == 'zona':
        for r in anillos(f['geometry']): a2.add_patch(Pg([xy(p) for p in r], closed=True, fc='#f0b429', ec='#8a5a00', lw=1.4, ls='--', alpha=.7))
a2.set_xlim(bx0, bx1); a2.set_ylim(by0, by1); a2.set_title('Sitio de granjas, detalle', fontsize=8)
fig.suptitle('Plan Maestro Agroproductivo · Mapa del predio', fontsize=14, fontweight='bold', color='#1f3d2b', y=.975)
fig.text(.5, .945, f'Seminario de Pedro Pablo Gómez · {D["territorio"]["total_ha"]:.2f} ha'.replace('.', ','), ha='center', fontsize=9.5, color='#444')
ley = [Patch(fc=c, ec='white', label=t) for t, c in GR.values()] + [
    Patch(fc='#7c2d12', label=f'Galpones: secciones de A y de C ({nA} de 12 × 30 m, proyectadas)'), Patch(fc='#ea580c', label=f'Galpones: sección adicional de B (hasta {nB})'),
    Patch(fc='#fde3c8', label='Secciones del diseño del sitio que no se construyen'), Line2D([], [], color='#e0901f', ls='--', label='Sitio de granjas sur-sudeste: tiene bosque, pendiente de decisión'),
    Patch(fc='#f0b429', ec='#b07c0c', alpha=.45, label='Segundo sitio de cerdos, junto a los galpones: dentro del bosque, a confirmar'),
    Patch(fc='none', ec='#1f3d2b', ls='--', hatch='////', label='Bloque norte en rotación de maní: 6,0 ha en las tres estrategias'),
    Patch(fc='none', ec='#5b3a1a', ls='--', hatch='\\\\', label='Zona del café con manejo técnico: 2 ha en A y 1 ha en B'),
    Line2D([], [], color='#9d6ac8', ls='--', label='450 m del seminario y de Lepanto'), Line2D([], [], color='#e9c46a', lw=2, ls='--', label='Teca en el lindero (proyectada)'),
    Line2D([], [], color='#2f7fb5', lw=1, label='Arroyos, quebradas y escurrimientos'), Line2D([], [], color='#3a3a3a', lw=1.1, label='Camino de la entrada, sobre terraplén'),
    Patch(fc='white', ec='#1a1f24', ls='--', label='Santuario a San José (proyecto, ubicación aproximada)'),
    Line2D([], [], marker='o', color='none', mfc='white', mec='black', label='Instalaciones y referencias existentes')]
fig.legend(handles=ley, loc='lower center', ncol=2, fontsize=7.2, frameon=False, bbox_to_anchor=(.5, .045))
fig.text(.05, .02, 'Sin ubicación definida, no se dibujan: reservorios, albarrada y camino al sitio de granjas. Relieve del bloque sur estimado.\n'
         'El lote anexado de 11 ha que usa la estrategia C no tiene relevamiento ni geometría: no se dibuja.\n'
         'Fuentes: levantamiento topográfico de 2025, lectura de imágenes Sentinel-2 y modelo del proyecto.', fontsize=6.8, color='#444')
fig.savefig(sys.argv[1]); fig.savefig(sys.argv[1].replace('.pdf', '.png'), dpi=160); print('escrito', sys.argv[1])
