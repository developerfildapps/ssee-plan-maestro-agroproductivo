# Motor de cálculo del Plan Maestro Agroproductivo

Código Python que simula la explotación mes a mes entre 2027 y 2051 y calcula los indicadores de las estrategias A, B y C.

## Contenido

- `calculo/`: módulos del motor. `modelo.py` es la entrada principal. `motor.py`, `sistema.py` y las capas `capa_a` a `capa_j` simulan producción, trabajo, agua, tierra y caja. `regla.py` aplica la regla de crecimiento condicionado de A y B.
- `calculo/config_c.py`: configuración de la estrategia C y su regla de decisión. Arma el plan de C con `granjas.py`. Ese módulo lleva al motor la granja porcina con reproducción propia (`porcinos.py`), el núcleo de aves (`aves_nucleo.py`) y la cría bovina del lote anexado (`cria_bovina.py`). Los parámetros de esos módulos están en `param_granjas.py`. Las raciones base de los cerdos salen de `racion_cerdos.py`. `CAL_OBRAS` y `CAL_PASTURA` fijan los meses de pago de las obras del lote anexado; la incubadora, el freezer y la cerda se pagan en el mes que les asigna la simulación. La regla de C se aplica a fines de 2027 y solo conoce el régimen tributario.
- `calculo/datos/`: planes de las estrategias y parámetros del diseño avícola.
- `reproducir.py`: recalcula efectivo externo, VAN monetario, VAN económico, transferencia de régimen y autoconsumo de A, B y C y los compara con `public/data/proyecto.json`. El VAN monetario descuenta la caja de cada año calendario. Esa caja es la suma de sus doce meses.

## Uso

Requiere Python 3.11 o posterior y NumPy.

```
python3 modelo/reproducir.py
```

Un escenario adverso, por ejemplo B con 73 % del rendimiento de la guadua:

```
SSEE_SALIDA=escenario.jsonl python3 modelo/calculo/escenarios.py B rend_0,73
```

El mismo escenario para C usa su propia regla de decisión y su presupuesto de USD 200.000:

```
SSEE_SALIDA=escenario.jsonl python3 modelo/calculo/escenarios.py C rend_0,73
```

Un caso de precio de la caña, por ejemplo A con la caña a USD 5:

```
SSEE_SALIDA=precio.jsonl python3 modelo/calculo/escenarios.py A precio_cana_5
```

Cada cálculo de escenario de A o B tarda unos 30 segundos. Los de C tardan menos de un minuto: su regla compara la ejecución en fecha con postergaciones de uno a seis años, con la información de fines de 2027, y su resultado solo cambia con el régimen tributario. Los nombres de escenario son los de la página Riesgos de la plataforma. Los casos de precio son `precio_cana_6`, `precio_cana_5`, `precio_cana_5_prudente` y `precio_cana_5_rend_0,8`.

La cría bovina de C promedia 200 simulaciones del rodeo, animal por animal, con nacimientos, sexo, concepción y muertes al azar. La semilla es fija y el resultado se repite igual en cada ejecución.

## Rotación del maní de A y C

`calculo/rotacion.py` agrega a A y C un bloque de 2,75 ha de vegetación secundaria del norte con menos de 15° que alterna cada año con el maní de la ladera abierta desde 2028. En A la hoja de la rotación es una cobertura de leguminosa (`RCO`) y en C es maíz para las granjas (`RMZ`). El maní conserva su superficie anual de 2,75 ha, su producción y su destino. `modelo.py` importa el módulo al final: `M.carga` y `M.evalua` calculan A y C con la rotación. B no tiene maní en la ladera y no cambia.

## Variantes ampliadas

`calculo/ampliacion.py` define las actividades que agregan las ampliadas (maní y maíz en la rotación del bloque norte, descanso con abono verde y café con manejo técnico) y aplica sobre el plan aprobado los planes guardados en `calculo/datos/ampliadas.json`. El módulo solo actúa dentro de `ampliacion.activa(pid)` o de `ampliacion.evalua(pid)`. Fuera de ese contexto el motor calcula las originales sin cambios.

```
python3 -c "import sys; sys.path.insert(0, 'modelo/calculo'); import ampliacion; print(ampliacion.evalua('A')['bind'])"
```

Los escenarios de una ampliada se corren con el mismo motor dentro del contexto: `with ampliacion.activa('A'): escenarios.corre('A', 'rend_0,73')`. `reproducir.py` compara las seis configuraciones con los datos publicados.

## Alcance

El código está sin comentarios y con nombres de módulo genéricos. Las claves internas de algunas opciones de cálculo se conservan para que el motor reproduzca exactamente las cifras publicadas. Los datos de la plataforma se generan a partir de este motor; `reproducir.py` comprueba que coinciden.
