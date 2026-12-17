"""Prueba las interacciones de la plataforma compilada: explorador de cadenas, matriz de escenarios, filtro de validaciones, modos del mapa y presentación.
Uso: python3 tests/navegador/interaccion.py [url base]. Termina con error si alguna interacción falla."""
import asyncio, sys
from playwright.async_api import async_playwright
import sys
B = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/'
async def main():
    ok=[]; errs=[]
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':900})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        # explorador
        await pg.goto(B+'#/produccion?p=A'); await pg.wait_for_timeout(3000)
        n=await pg.locator('.ex-grafo svg .nodo').count(); ok.append(('grafo guadua con nodos', n>5, n))
        await pg.locator('.ex-f', has_text='Avícola').click(); await pg.wait_for_timeout(2500)
        t=await pg.locator('#cadena-t').inner_text(); ok.append(('cambia a avícola', 'avícola' in t, t))
        url=pg.url; ok.append(('url con c=aves', 'c=aves' in url, url))
        n1=await pg.locator('.ex-grafo svg .nodo.infra').count()
        await pg.locator('.ex-ctl-obras button', has_text='Solo flujos').click(); await pg.wait_for_timeout(2500)
        n2=await pg.locator('.ex-grafo svg .nodo.infra').count(); ok.append(('solo flujos quita obras', n1>0 and n2==0, (n1,n2)))
        await pg.locator('.ex-grafo svg .nodo.producto').first.click(); await pg.wait_for_timeout(500)
        sel=await pg.locator('.ex-selbox').inner_text(); ok.append(('elegir nodo muestra relaciones', 'Entrega a' in sel or 'Recibe de' in sel, sel[:80]))
        foco=await pg.locator('.ex-grafo svg.foco').count(); ok.append(('resalta relaciones', foco==1, foco))
        await pg.select_option('#sel-cad', 'venta'); await pg.wait_for_timeout(800)
        rk=await pg.locator('.tabla.rk tbody tr').count(); ok.append(('comercialización lista productos', rk>5, rk))
        await pg.locator('.ex-f', has_text='Transformación').click(); await pg.wait_for_timeout(2500)
        n=await pg.locator('.ex-grafo svg .nodo.transf').count(); ok.append(('transformación con plantas', n>=3, n))
        # teclado en el grafo
        await pg.locator('.ex-grafo svg .nodo').first.focus(); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        ok.append(('elegir con teclado', await pg.locator('.ex-sel').count()==1, ''))
        # matriz de riesgos
        await pg.goto(B+'#/riesgos?p=A'); await pg.wait_for_timeout(1500)
        await pg.locator('.mz-c').nth(9).click(); await pg.wait_for_timeout(300)
        d=await pg.locator('.mz-det').inner_text(); ok.append(('detalle de escenario', 'Plan fijo' in d, d[:60]))
        # validaciones
        await pg.goto(B+'#/implementacion?p=A'); await pg.wait_for_timeout(1500)
        await pg.locator('.filtro .seg button', has_text='Etapa pecuaria').click(); await pg.wait_for_timeout(300)
        nv=await pg.locator('.val-lista .val').count(); ok.append(('filtro de validaciones', nv==4, nv))
        # atlas
        await pg.goto(B+'#/predio?p=B'); await pg.wait_for_timeout(2500)
        await pg.locator('.atlas-lado .seg button', has_text='Falta decidir').click(); await pg.wait_for_timeout(500)
        # el modo muestra el sitio de granjas, el segundo sitio de cerdos junto a los galpones, las distancias por olor y las referencias
        chk=await pg.evaluate("[...document.querySelectorAll('.capa input')].filter(i=>i.checked).map(i=>i.closest('.capa').querySelector(':scope > span:not(.mm)').firstChild.textContent)")
        ok.append(('modo falta decidir', sorted(chk)==sorted(['Sitio de granjas sur-sudeste, con bosque', 'Segundo sitio de cerdos, junto a los galpones', 'Distancias mínimas por olor', 'Seminario, obra de Lepanto, bomba y entrada']), chk))
        # el modo existe suma los cultivos marcados por la Orden y el camino en terraplén
        await pg.locator('.atlas-lado .seg button', has_text='Existe').click(); await pg.wait_for_timeout(500)
        chk=await pg.evaluate("[...document.querySelectorAll('.capa input')].filter(i=>i.checked).map(i=>i.closest('.capa').querySelector(':scope > span:not(.mm)').firstChild.textContent)")
        ok.append(('modo existe con marcas de la Orden', 'Cultivos y desmonte marcados por la Orden' in chk and 'Camino en terraplén y sus cruces con escurrimientos' in chk, chk))
        # la pendiente se dibuja debajo de los cauces
        z=await pg.evaluate("(() => { const p=document.querySelector('.leaflet-fondo-pane'), o=document.querySelector('.leaflet-overlay-pane'); return p && o ? [+getComputedStyle(p).zIndex, +getComputedStyle(o).zIndex] : null; })()")
        ok.append(('pendiente debajo de las capas de líneas', bool(z) and z[0] < z[1], z))
        # cambio de estrategia mantiene cadena
        await pg.goto(B+'#/produccion?p=A&c=cerdos'); await pg.wait_for_timeout(2500)
        await pg.locator('#selprop button[data-p="B"]').click(); await pg.wait_for_timeout(2500)
        t=await pg.locator('#cadena-t').inner_text(); ok.append(('estrategia B conserva cadena', 'porcina' in t, t))
        # teléfono: pasos
        pg2=await b.new_page(viewport={'width':390,'height':844}); await pg2.goto(B+'#/produccion?p=A&c=aves'); await pg2.wait_for_timeout(2000)
        ok.append(('teléfono muestra pasos', await pg2.locator('.pasos-cad').count()==1, ''))
        # fichas de actividad: sin cantidades negativas y con la función real del maíz
        await pg.goto(B+'#/actividad/MZB?p=A'); await pg.wait_for_timeout(1200)
        fi=await pg.locator('.ficha').inner_text(); ld=await pg.locator('.lede').inner_text()
        ok.append(('ficha de maíz sin negativos', '−' not in fi and 'balanceado' in ld, ld[:50]))
        ej=await pg.evaluate("[...document.querySelectorAll('#serie .g-eje text')].map(t=>t.textContent)"); ok.append(('eje de escala con decimales', len(set(ej)) > 6, ej[:6]))
        # presentación
        await pg.goto(B+'#/presentacion?p=A'); await pg.wait_for_timeout(1200)
        for _ in range(4): await pg.locator('.deck-ctl .btn', has_text='Siguiente').click(); await pg.wait_for_timeout(300)
        ng=await pg.locator('.slide.on .sl-g svg').count(); ok.append(('diapositiva 5 con gráfico', ng==1, ng))
        # presentación con la variante ampliada elegida: muestra la aprobada
        await pg.goto(B+'#/presentacion?p=A&var=ampliada'); await pg.wait_for_timeout(1200)
        t=await pg.evaluate("document.querySelector('main').textContent"); ok.append(('presentación aprobada sin cifras de las ampliadas', '92.475' not in t and '95.732' in t, ''))
        # comparador: entrada propia en la navegación, las seis por omisión, sin tocar los selectores superiores
        await pg.goto(B+'#/?p=A'); await pg.wait_for_timeout(1200)
        await pg.locator('nav a', has_text='Comparador').first.click(); await pg.wait_for_timeout(1500)
        ok.append(('comparador en la navegación principal', '#/comparador' in pg.url, pg.url))
        vis=await pg.evaluate("getComputedStyle(document.querySelector('#selprop')).display"); ok.append(('comparador sin selectores de exploración', vis=='none', vis))
        cols=await pg.locator('#tabla table').first.locator('thead tr.cmp-vh th').count(); ok.append(('matriz con las seis por omisión', cols==6, cols))
        fam=await pg.evaluate("[...document.querySelectorAll('#tabla table thead tr.cmp-fh th[scope=colgroup]')].map(t=>t.textContent)"); ok.append(('columnas agrupadas por familia', len(fam)==3, fam))
        t=await pg.inner_text('#respuestas'); ok.append(('respuesta de menor efectivo', 'A ampliada' in t and '92.475' in t, t[:80]))
        # vista por familia: original, ampliada y diferencia
        await pg.locator('#cmp-barra .cmp-pres button[data-k="B"]').click(); await pg.wait_for_timeout(600)
        cols=await pg.locator('#tabla table').first.locator('thead tr.cmp-vh th').count(); ok.append(('vista B original y ampliada', cols==2, cols))
        ok.append(('selección en la dirección', 'cmp=B-Ba' in pg.url, pg.url))
        await pg.locator('#tabla .seg button', has_text='Original frente a ampliada').click(); await pg.wait_for_timeout(600)
        cols=await pg.locator('#tabla table').first.locator('thead tr.cmp-vh th').count()
        dif=await pg.evaluate("[...document.querySelectorAll('#tabla table td.dif')].map(t=>t.textContent).join(' | ')")
        ok.append(('diferencias absoluta y porcentual', cols==3 and '%' in dif and 'USD' in dif, (cols, dif[:90])))
        # combinación personalizada con los botones de cada configuración
        await pg.locator('#cmp-barra .cmp-pres button[data-k="seis"]').click(); await pg.wait_for_timeout(500)
        await pg.locator('#tabla .seg button', has_text='Valores').click(); await pg.wait_for_timeout(400)
        await pg.locator('#cmp-barra .cmp-chips button[data-k="Ba"]').click(); await pg.wait_for_timeout(500)
        cols=await pg.locator('#tabla table').first.locator('thead tr.cmp-vh th').count(); ok.append(('quitar B ampliada', cols==5, cols))
        n=await pg.inner_text('#cmp-barra .cmp-n'); ok.append(('combinación personalizada', 'Personalizada' in n, n))
        # la selección se conserva al pasar a otras secciones
        await pg.locator('nav a', has_text='Riesgos').first.click(); await pg.wait_for_timeout(1500)
        cols=await pg.locator('#matriz-seis table').first.locator('thead tr.cmp-vh th').count(); ok.append(('riesgos sigue la selección', cols==5, cols))
        await pg.locator('nav a', has_text='Economía').first.click(); await pg.wait_for_timeout(1500)
        nl=await pg.locator('#evolucion figure svg path[stroke-dasharray]').count(); ok.append(('evolución con ampliadas punteadas', nl>=2, nl))
        await pg.locator('#evolucion .seg button', has_text='Ampliada menos original').click(); await pg.wait_for_timeout(600)
        tt=await pg.inner_text('#evolucion figure'); ok.append(('evolución en diferencias', 'ampliada menos original' in tt, tt[:80]))
        await pg.goto(B+'#/predio?p=A&cmp=A-Aa'); await pg.wait_for_timeout(2500)
        cols=await pg.locator('#uso-territorio table').first.locator('thead tr.cmp-vh th').count(); ok.append(('predio con A original y ampliada', cols==2, cols))
        await pg.goto(B+'#/implementacion?p=A'); await pg.wait_for_timeout(1500)
        await pg.locator('#cronogramas .cmp-pres button[data-k="seis"]').first.click(); await pg.wait_for_timeout(600)
        filas=await pg.locator('#cronogramas figure svg text', has_text='ampliada').count(); ok.append(('cronogramas de las seis', filas>=3, filas))
        # en Estrategias queda el resumen de las ampliadas con salida al comparador
        await pg.goto(B+'#/estrategias?p=A&var=original'); await pg.wait_for_timeout(1500)
        ok.append(('estrategias enlaza al comparador', await pg.locator('#originales-ampliadas a[href^="#/comparador"]').count()>=1, ''))
        # selector de variante en la cabecera
        await pg.locator('#selvar [data-v="a"]').click(); await pg.wait_for_timeout(1200)
        ok.append(('variante ampliada en la dirección', 'var=ampliada' in pg.url, pg.url))
        t=await pg.inner_text('#cifras'); ok.append(('tabla de control con las ampliadas', '92.475' in t, ''))
        # mapa: original y ampliada
        await pg.goto(B+'#/predio?p=C&var=original'); await pg.wait_for_timeout(2500)
        await pg.locator('.atlas-lado .seg button', has_text='Original y ampliada').click(); await pg.wait_for_timeout(800)
        on=await pg.evaluate("[...document.querySelectorAll('.atlas-lado input:checked')].map(i=>i.closest('label').innerText.split('\\n')[0])")
        ok.append(('mapa de C sin café técnico', any('bloque norte' in x for x in on) and not any('café' in x for x in on), on))
        await b.close()
    for x in ok: print('PASA' if x[1] else 'FALLA', x[0], x[2])
    print('errores', errs)
    return all(x[1] for x in ok) and not errs
sys.exit(0 if asyncio.run(main()) else 1)
