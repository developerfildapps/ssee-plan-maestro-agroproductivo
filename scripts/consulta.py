"""Texto de la consulta previa a Agrocalidad, con las escalas del plan. Uso: python3 scripts/consulta.py <salida.md>"""
import json, os, sys, math
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(RAIZ, 'public', 'data', 'proyecto.json')))
P = D['props']; t = D['avicola']['terr']; dist = t['distancias']
f = lambda v, d=0: f'{v:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
pol = {p: P[p]['actividades']['POC']['nivel_reg'] * 100 for p in 'ABC'}
m2 = {p: P[p]['actividades']['POC']['nivel_reg'] * D['avicola']['mod']['m2_lote'] for p in 'ABC'}
mad = {p: max(P[p]['madres']) for p in 'ABC'}
mC1 = max(P['C']['madres'][:13])
gal = P['A']['actividades']['GAP']['nivel_reg'] * 100
txt = f"""# Consulta previa a Agrocalidad sobre el sitio de granjas

Plan Maestro Agroproductivo. Seminario de Pedro Pablo Gómez, Orden de San Elías.

Texto para firmar. Los datos entre corchetes los completa la Orden. La consulta se envía después de que la Orden decida el sitio de granjas. Hoy ese sitio tiene bosque y no tiene autorización.

> [Lugar y fecha]
>
> Señores
> Agencia de Regulación y Control Fito y Zoosanitario (Agrocalidad)
> Dirección Distrital de Manabí
> Con copia a la Coordinación General de Sanidad Animal
>
> Asunto: consulta previa de factibilidad para un predio avícola de engorde con granja porcina, faenamiento y procesamiento del mismo propietario.
>
> [Nombre del representante], en representación de [razón social de la Orden de San Elías, RUC], propietaria del predio de {f(D['territorio']['total_ha'], 2)} ha ubicado en el sitio San Plácido, parroquia Pedro Pablo Gómez, cantón Jipijapa, solicita un pronunciamiento escrito antes de iniciar cualquier obra.
>
> Proyecto. Galpones abiertos de 12 × 90 m para pollos de engorde en el sitio sur-sudeste del predio, con centro aproximado en las coordenadas UTM 17S 550.745 E y 9.816.715 N. La Orden evalúa tres estrategias: unos {f(pol['A'])} pollitos por año en {f(m2['A'])} m² de galpón, o unos {f(pol['B'])} pollitos por año en {f(m2['B'])} m². Faenamiento avícola y sala de despiece y chacinados dentro del mismo predio. Granja porcina del mismo propietario, con hasta {f(mad['A'], 1)} o {f(mad['B'], 1)} madres según la escala desde 2037. En la tercera estrategia la granja porcina empieza en 2028 con hasta {f(mC1, 1)} madres, vende cerdos en pie hasta 2034 y llega a unas {f(mad['C'], 0)} madres desde 2040. El segundo sitio porcino queda junto a los galpones. Toda la producción es propia. La faena de cerdos se contrataría en un camal autorizado.
>
> Consultas.
>
> 1. Si los caseríos de Lepanto y San Plácido, a unos {f(dist['lepanto'])} m de los galpones, y el seminario de la propia Orden, a unos {f(dist['seminario'])} m, se consideran centros poblados para el numeral 13.1.1 del instructivo de la Resolución 0286.
> 2. Si la respuesta anterior es afirmativa, si el caso puede tratarse en la comisión técnica y jurídica del numeral 13.2.3 literal k, y qué barreras o medidas de bioseguridad se evaluarían.
> 3. Si la exención del numeral 13.1.3 de la Resolución 0286 alcanza a la granja porcina y a la sala de derivados del mismo propietario ubicadas dentro del mismo predio.
> 4. Si esa exención alcanza también al faenamiento avícola propio ubicado junto a los galpones, y qué separación física y operativa se entiende por funcionar de manera independiente.
> 5. Si el gallinero existente de {f(gal)} ponedoras para consumo del seminario, a unos {f(dist['seminario'])} m de los galpones, se registra dentro del mismo predio avícola o como otro predio sujeto al numeral 13.1.2.
> 6. Si los estanques de tilapia del mismo predio, a unos {f(dist['estanques'])} m, se consideran humedales o lagunas con aves silvestres para el numeral 13.1.4.
> 7. Si existen predios avícolas o porcinos registrados de terceros a menos de 3 km de las coordenadas indicadas.
> 8. Si la exención del numeral 6.1.3 de la Resolución 0287 alcanza a la granja porcina respecto de los galpones avícolas, del faenamiento, de la sala de derivados y de la planta de alimento del mismo propietario, y si alcanza a un segundo sitio porcino del mismo propietario dentro del predio.
> 9. Qué categoría de la Resolución 0287 corresponde a la granja porcina en cada escala: con la escala menor sería traspatio comercial entre 2037 y 2040 y comercial desde 2041; con la mayor, comercial desde 2039. En la tercera estrategia, con hasta {f(mC1, 1)} madres entre 2028 y 2039 y unas {f(mad['C'], 0)} desde 2040, qué categoría corresponde en cada período.
> 10. Si una ampliación posterior con un galpón o una sección adicional se rige por la separación de 20 m del numeral 13.2.3 literal j o por la del doble del ancho del numeral 14.3 literal d.
>
> Se adjuntan la escritura del predio, el croquis con la ubicación de los galpones y de las demás instalaciones, el plano de curvas de nivel y la descripción del programa de bioseguridad.
>
> [Firma, cargo, teléfono y correo]

Antes de enviar: confirmar el sitio de granjas, el permiso ambiental y la autorización de la Orden para intervenir el bosque. Si la Orden elige la estrategia C, la consulta se envía en 2027, antes de comprar la primera cerda. Las coordenadas y distancias son aproximadas y salen del diseño del sitio.
"""
open(sys.argv[1], 'w', encoding='utf-8').write(txt); print('escrito', sys.argv[1])
