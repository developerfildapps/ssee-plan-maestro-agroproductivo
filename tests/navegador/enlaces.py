"""Prueba los enlaces de la plataforma compilada.
1. Enlaces de la publicación con seis configuraciones: cada uno termina en una dirección limpia y muestra lo que nombra.
2. Rutas de publicaciones anteriores: llegan a la página y al bloque que nombran.
3. Cada enlace interno, en las tres estrategias, y cada destino del buscador: la ruta existe, el ancla existe y queda en la dirección.
Uso: python3 tests/navegador/enlaces.py [url base]. Termina con error si algún enlace falla."""
import json, os, re, sys
from urllib.parse import parse_qs
from playwright.sync_api import sync_playwright

B = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/'
RAIZ = os.path.join(os.path.dirname(__file__), '..', '..')
D = json.load(open(os.path.join(RAIZ, 'public', 'data', 'proyecto.json')))
SRC = open(os.path.join(RAIZ, 'src', 'main.js')).read()

# dirección de antes, dirección limpia, estrategias elegidas en el comparador, ancla que tiene que existir
VIEJOS = [
    ('#/comparador?p=A&cmp=A-Aa', '#/comparador?p=A', 'ABC', None),
    ('#/comparador?p=B&var=ampliada&cmp=Aa-Ba-Ca', '#/comparador?p=B', 'ABC', None),
    ('#/comparador?p=A&cmp=Aa-Ca', '#/comparador?p=A&cmp=A-C', 'AC', None),
    ('#/comparador?p=A&cmp=A-B-Ba', '#/comparador?p=A&cmp=A-B', 'AB', None),
    ('#/comparador?cmp=Aa-Ba', '#/comparador?p=A&cmp=A-B', 'AB', None),
    ('#/comparador?p=A&cmp=xyz', '#/comparador?p=A', 'ABC', None),
    ('#/comparador?p=A&cmp=A-B-C', '#/comparador?p=A', 'ABC', None),
    ('#/comparador?p=A&cmp=C', '#/comparador?p=A&cmp=C', 'C', None),
    ('#/comparador?p=A&v=ampliadas', '#/comparador?p=A&v=caracteristicas', 'ABC', 'caracteristicas'),
    ('#/comparar?p=A&cmp=A-Aa', '#/comparador?p=A', 'ABC', None),
    ('#/economia?p=A&var=ampliada&v=caja-ampliada', '#/economia?p=A&v=capital', None, 'capital'),
    ('#/estrategias?p=C&v=alternativas', '#/estrategias?p=C', None, None),
    ('#/estrategias?p=A&v=alt-C_sin_rodeo', '#/estrategias?p=A', None, None),
    ('#/estrategias?p=A&var=ampliada&v=originales-ampliadas', '#/estrategias?p=A', None, None),
    ('#/produccion?p=A&var=ampliada&v=cambios-ampliada', '#/produccion?p=A&v=comparar-produccion', None, 'comparar-produccion'),
    ('#/riesgos?p=B&v=matriz-seis', '#/riesgos?p=B&v=matriz', None, 'matriz'),
    ('#/actividad/MZB?p=C', '#/actividad/MZS?p=C', None, None),
    ('#/actividad/RCO?p=A', '#/actividad/DES?p=A', None, None),
    ('#/actividad/RMZ?p=A&var=original', '#/actividad/MZS?p=A', None, None),
    ('#/implementacion?p=A&var=ampliada&v=val-21', '#/implementacion?p=A&v=val-20', None, 'val-20'),
    ('#/implementacion?p=C&var=ampliada&v=val-20', '#/implementacion?p=A&v=val-19', None, 'val-19'),
    ('#/implementacion?p=A&v=val-13', '#/implementacion?p=C&v=val-13', None, 'val-13'),
    ('#/implementacion?p=B&v=val-19', '#/implementacion?p=B&v=val-19', None, 'val-19'),
    ('#/predio?p=A&v=inexistente', '#/predio?p=A', None, None),
    ('#/presentacion?p=A&var=original', '#/presentacion?p=A', None, None),
]
RUTAS = ['', 'comparador', 'proyecto', 'predio', 'produccion', 'estrategias', 'economia', 'riesgos', 'implementacion', 'verificar', 'presentacion', 'guadua'] + ['actividad/' + a for a in D['actividades_def']]

def aplica(v, p): return (v['alcance'] != 'C' or p == 'C') and (not v.get('familias') or p in v['familias'])
def busqueda():
    cuerpo = SRC[SRC.index('function indice'):SRC.index('function buscador')]
    lit = re.findall(r"\['[^']*', '[^']*', '([^']*)', '[^']*'\]", cuerpo)
    out = [('#/' + r + ('&' if '?' in r else '?') + 'p=A') for r in lit]
    out += [f'#/verificar?p=A&v=g-{g["k"]}' for g in D['glosario']] + [f'#/riesgos?p=A&v=esc-{e["k"]}' for e in D['escenarios']['lista']]
    out += [f'#/implementacion?p={next(p for p in "ABC" if aplica(v, p))}&v=val-{v["n"]}' for v in D['validaciones']]
    return out
def alias():
    cuerpo = SRC[SRC.index('const ALIAS'):SRC.index('};', SRC.index('const ALIAS'))]
    return re.findall(r"(\w+): '([^']*)'", cuerpo)
def destino(pg, hr, ruta=None):
    r, _, q = hr[2:].partition('?'); qs = parse_qs(q); r = r if ruta is None else ruta
    pg.goto(B + hr); pg.wait_for_timeout(450)
    fin = '#' + pg.url.split('#', 1)[1]; rf, _, qf = fin[2:].partition('?'); qsf = parse_qs(qf)
    mal = []
    if rf != r: mal.append('ruta ' + rf)
    if 'v' in qs:
        if qsf.get('v') != qs['v']: mal.append('ancla fuera de la dirección')
        elif not pg.evaluate('id => !!document.getElementById(id)', qs['v'][0]): mal.append('ancla sin elemento')
    if 'p' in qs and qsf.get('p') != qs['p']: mal.append('estrategia ' + str(qsf.get('p')))
    if pg.locator('h1', has_text='no encontrada').count(): mal.append('página no encontrada')
    return fin, mal

def main():
    fallas, errores = [], []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        def pagina():
            ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); pg.on('pageerror', lambda e: errores.append(str(e))); return ctx, pg
        # 1. enlaces de la publicación con seis configuraciones, cada uno en un navegador sin selección guardada
        for ini, fin, sel, ancla in VIEJOS:
            ctx, pg = pagina(); pg.goto(B + ini); pg.wait_for_timeout(1500)
            url = '#' + pg.url.split('#', 1)[1]; mal = [] if url == fin else [f'termina en {url}']
            if sel:
                el = ''.join(sorted(pg.eval_on_selector_all('.cmp-chips button[aria-pressed="true"]', 'es => es.map(e => e.dataset.k || e.textContent.trim()[0])')))
                if el != sel: mal.append(f'compara {el}')
            if ancla and not pg.evaluate('id => !!document.getElementById(id)', ancla): mal.append(f'sin {ancla}')
            if mal: fallas.append((ini, mal))
            ctx.close()
        # claves que guardaba la publicación anterior
        ctx, pg = pagina(); pg.goto(B); pg.evaluate("localStorage.setItem('ssee-cmp','A-Aa'); localStorage.setItem('ssee-var','a')")
        pg.reload(); pg.wait_for_timeout(1200)
        if pg.evaluate("[localStorage.getItem('ssee-cmp'), localStorage.getItem('ssee-var')]") != [None, None]: fallas.append(('claves ssee-cmp y ssee-var', ['siguen guardadas']))
        ctx.close()
        # 2. rutas de publicaciones anteriores
        ctx, pg = pagina()
        for viejo, nuevo in alias():
            r, _, q = nuevo.partition('?')
            esperado = '#/' + r + '?p=A' + ('&' + q if q else '')
            fin, mal = destino(pg, f'#/{viejo}?p=A', ruta=r)
            if fin != esperado: mal.append(f'termina en {fin}, se esperaba {esperado}')
            if q and not mal and not pg.evaluate('id => !!document.getElementById(id)', parse_qs(q)['v'][0]): mal.append('ancla sin elemento')
            if mal: fallas.append((viejo, mal))
        # 3. enlaces internos en las tres estrategias y destinos del buscador
        hrefs = set()
        for p in 'ABC':
            for r in RUTAS:
                pg.goto(f'{B}#/{r}?p={p}'); pg.wait_for_timeout(500)
                hrefs.update(pg.eval_on_selector_all('a[href^="#/"]', 'es => es.map(e => e.getAttribute("href"))'))
        bq = busqueda()
        for hr in sorted(hrefs) + bq:
            fin, mal = destino(pg, hr)
            if mal: fallas.append((hr, mal))
        ctx.close(); b.close()
    print(f'Enlaces viejos: {len(VIEJOS)} más las claves guardadas. Rutas anteriores: {len(alias())}. Enlaces internos distintos: {len(hrefs)}. Destinos del buscador: {len(bq)}.')
    for f in fallas: print('FALLA', f)
    print('errores de la página', errores[:5])
    print('FALLAS', len(fallas))
    return 1 if fallas or errores else 0

sys.exit(main())
