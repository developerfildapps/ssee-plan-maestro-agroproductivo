import asyncio, re
from playwright.async_api import async_playwright
BASE = 'http://localhost:8765/ssee-plan-maestro-agroproductivo/index.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await (await b.new_context(viewport={'width': 1440, 'height': 900})).new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        ok = True
        def chk(c, t):
            nonlocal ok; print('OK  ' if c else 'FALLA', t); ok = ok and c
        for sec in ['inicio', 'comparador', 'seminario', 'economia', 'inversiones', 'avicola', 'agua', 'trabajo', 'cronograma', 'mapa', 'actividades', 'riesgos', 'ejecucion', 'sistema', 'destino', 'huerta', 'suero', 'comercializacion', 'infraestructura']:
            await pg.goto(f'{BASE}#/{sec}?i=C&y=2030', wait_until='networkidle'); await pg.wait_for_timeout(600)
            t0 = await pg.inner_text('main')
            await pg.click('#sel-impl button[data-i="A"]'); await pg.wait_for_timeout(900)
            t1 = await pg.inner_text('main'); on = await pg.get_attribute('#sel-impl button[data-i="A"]', 'aria-checked')
            chk(on == 'true' and 'i=A' in pg.url, f'{sec}: el selector pasa a A ({pg.url.split("?")[1][:12]})')
            if sec in ('avicola', 'riesgos', 'infraestructura'):
                await pg.click('#sel-impl button[data-i="B"]'); await pg.wait_for_timeout(900); t1 = await pg.inner_text('main')
                chk(t0 != t1 or sec in ('riesgos', 'infraestructura'), f'{sec}: el contenido cambia de C a B (riesgos e infraestructura muestran las cuatro a la vez)')
            else:
                chk(t0 != t1 or sec in ('mapa', 'actividades', 'sistema'), f'{sec}: el contenido cambia con la implementación')
            await pg.select_option('#sel-anio', '2035'); await pg.wait_for_timeout(700)
            chk('y=2035' in pg.url and (await pg.input_value('#sel-anio')) == '2035', f'{sec}: el año pasa a 2035')
        # inicio muestra la facturación de A
        await pg.goto(f'{BASE}#/inicio?i=C&y=2030', wait_until='networkidle'); await pg.wait_for_timeout(500)
        await pg.click('#sel-impl button[data-i="B"]'); await pg.wait_for_timeout(700)
        # el valor esperado sale del archivo de datos publicado, no de una cifra escrita en la prueba
        import json as _j; import pathlib as _p; _D = _j.load(open(_p.Path(__file__).resolve().parents[2] / 'public' / 'data' / 'proyecto.json'))
        esperado = f"{round(_D['impl']['B']['resumen']['ventas']):,}".replace(',', '.')
        k = await pg.inner_text('.kpi-v >> nth=0'); chk(esperado in k, f'inicio con B muestra la facturación de B: {k} (datos: USD {esperado})')
        # evolución del seminario: el selector de año cambia el gasto y la cobertura
        _G = _D['demografia']['central']['anual']['gasto']; _cob = _D['impl']['C']['cobertura_anual']['economica']
        for _y in (2027, 2034):
            await pg.goto(f'{BASE}#/seminario?i=C&y={_y}', wait_until='networkidle'); await pg.wait_for_timeout(700)
            kv = await pg.locator('.kpi').all_inner_texts()
            gtxt = 'USD ' + f"{round(_G[_y - 2027]):,}".replace(',', '.'); ctxt = f"{_cob[_y - 2027] * 100:.1f}".replace('.', ',') + ' %'
            chk(any(gtxt in x and f'Gasto institucional de {_y}' in x for x in kv) and any(ctxt in x for x in kv), f'seminario {_y}: gasto {gtxt} y cobertura {ctxt} de los datos')
        # destino de la producción: el producto elegido, la implementación y el año cambian los valores, y nada queda sin destino
        _mil = lambda v: f"{int(v + 0.5) if v >= 0 else -int(-v + 0.5):,}".replace(',', '.')   # redondeo a la mitad hacia arriba, como toLocaleString
        for _i, _y, _p in (('C', 2030, 'leche'), ('C', 2030, 'pollo'), ('A', 2036, 'legum'), ('B', 2027, 'leche')):
            await pg.goto(f'{BASE}#/destino?i={_i}&y={_y}', wait_until='networkidle'); await pg.wait_for_timeout(700)
            await pg.select_option('main select[aria-label="Producto"]', _p); await pg.wait_for_timeout(700)
            _f = _D['impl'][_i]['matriz']['fis'][_p]; _k = _y - 2027
            kv = await pg.locator('main .kpi').all_inner_texts()
            chk(any(_mil(_f['produccion'][_k]) in x and f'Producción de {_y}' in x for x in kv) and any(_mil(_f['venta'][_k]) in x and 'Venta' in x for x in kv),
                f'destino {_i} {_y} {_p}: producción {_mil(_f["produccion"][_k])} y venta {_mil(_f["venta"][_k])} de los datos')
            ult = await pg.locator('main table >> nth=0').locator('tbody tr td:last-child').all_inner_texts()
            chk(len(ult) > 5 and all(x.strip() in ('0', '0,0', '-0', '-0,0') for x in ult), f'destino {_i} {_y}: la columna sin destino de la matriz física vale cero en {len(ult)} productos')
        # huerta y frutales: la especie elegida muestra la producción, el consumo y la venta del modelo para la implementación y el año
        for _i, _y, _e in (('C', 2040, 'naranja'), ('A', 2030, 'tomate'), ('B', 2045, 'maracuya')):
            await pg.goto(f'{BASE}#/huerta?i={_i}&y={_y}', wait_until='networkidle'); await pg.wait_for_timeout(700)
            await pg.select_option('main select[aria-label="Especie"]', _e); await pg.wait_for_timeout(800)
            _f = _D['impl'][_i]['matriz']['fis'][_e]; _k = _y - 2027
            kv = await pg.locator('main .kpi').all_inner_texts()
            chk(any(_mil(_f['produccion'][_k]) in x and f'Producción de {_y}' in x for x in kv) and any(_mil(_f['autoconsumo'][_k]) in x and 'Consumo de la casa' in x for x in kv),
                f'huerta {_i} {_y} {_e}: producción {_mil(_f["produccion"][_k])} y casa {_mil(_f["autoconsumo"][_k])} de los datos')
        # suero: los litros del año y la categoría elegida salen de los datos
        for _i, _y in (('C', 2040), ('A', 2030), ('B', 2034)):
            await pg.goto(f'{BASE}#/suero?i={_i}&y={_y}', wait_until='networkidle'); await pg.wait_for_timeout(800)
            _s = _D['impl'][_i]['suero']; _k = _y - 2027
            kv = await pg.locator('main .kpi').all_inner_texts()
            chk(any(_mil(_s['usado'][_k]) + ' L' in x and 'Suero en la ración' in x for x in kv) and any(_mil(_s['generado'][_k]) + ' L' in x and 'Suero generado' in x for x in kv),
                f'suero {_i} {_y}: {_mil(_s["generado"][_k])} L generados y {_mil(_s["usado"][_k])} L en la ración, de los datos')
        await pg.select_option('main select[aria-label="Categoría"]', 'terminacion'); await pg.wait_for_timeout(700)
        _r = _D['impl']['B']['suero']['comparacion']['terminacion']['anios'][2034 - 2027]
        tx = await pg.inner_text('main'); chk(f"{_r['em0']:,}".replace(',', '.') in tx, f"suero: la categoría terminación muestra su energía de {_r['em0']} kcal")
        # la opción sin tope no está en el selector y una dirección con i=D no la muestra
        await pg.goto(f'{BASE}#/comparador?i=D&y=2030&c=ABCD&r=D', wait_until='networkidle'); await pg.wait_for_timeout(800)
        botones = await pg.locator('#sel-impl button').all_inner_texts(); tx = await pg.inner_text('main')
        chk(len(botones) == 3 and 'i=D' not in pg.url and 'Sin tope' not in tx and 'sin límite de efectivo' not in tx.lower(), f'sin la opción sin tope: {len(botones)} implementaciones en el selector y {pg.url.split("?")[1][:16]}')
        # presentación con teclado
        await pg.goto(f'{BASE}#/presentacion?i=C&y=2030', wait_until='networkidle'); await pg.wait_for_timeout(600)
        a = await pg.inner_text('main'); await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(500); bb = await pg.inner_text('main')
        chk(a != bb, 'presentación: la flecha derecha cambia de diapositiva')
        # ejecución: progreso local
        await pg.goto(f'{BASE}#/ejecucion?i=C&y=2030', wait_until='networkidle'); await pg.wait_for_timeout(600)
        cb = pg.locator('main input[type=checkbox]').first
        if await cb.count():
            await cb.check(); await pg.reload(wait_until='networkidle'); await pg.wait_for_timeout(600)
            chk(await pg.locator('main input[type=checkbox]').first.is_checked(), 'ejecución: el avance marcado queda guardado en el navegador')
        chk(not errs, f'sin errores de página {errs[:3]}')
        await b.close(); print('RESULTADO', 'OK' if ok else 'FALLA')
asyncio.run(main())
