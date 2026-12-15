"""Imprime la presentación ejecutiva de la plataforma en PDF. Uso: python3 scripts/presentacion_pdf.py <url base> <salida.pdf>"""
import sys, asyncio
from playwright.async_api import async_playwright
async def main(base, salida):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(base + '#/presentacion?imprimir=1'); await pg.wait_for_timeout(2500)
        await pg.emulate_media(media='print'); await pg.wait_for_timeout(500)
        await pg.pdf(path=salida, width='338.67mm', height='190.5mm', print_background=True, margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'})
        await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2])); print('escrito', sys.argv[2])
