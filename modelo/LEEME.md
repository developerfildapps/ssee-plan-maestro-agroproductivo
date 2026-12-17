# Motor de cálculo del Plan Maestro Agroproductivo

Código Python que simula la explotación mes a mes entre 2027 y 2051 y calcula los indicadores de las estrategias A, B y C.

## Contenido

- `calculo/`: módulos del motor. `modelo.py` es el núcleo del cálculo y `plan_definitivo.py` es la entrada de las tres estrategias. `motor.py`, `sistema.py` y las capas `capa_a` a `capa_j` simulan producción, trabajo, agua, tierra y caja. `regla.py` aplica la regla de crecimiento condicionado de A y B.
- `calculo/config_c.py`: configuración de la estrategia C y su regla de decisión. Arma el plan de C con `granjas.py`. Ese módulo lleva al motor la granja porcina con reproducción propia (`porcinos.py`), el núcleo de aves (`aves_nucleo.py`) y la cría bovina del lote anexado (`cria_bovina.py`). Los parámetros de esos módulos están en `param_granjas.py`. Las raciones base de los cerdos salen de `racion_cerdos.py`. `CAL_OBRAS` y `CAL_PASTURA` fijan los meses de pago de las obras del lote anexado; la incubadora, el freezer y la cerda se pagan en el mes que les asigna la simulación. La regla de C se aplica a fines de 2027 y solo conoce el régimen tributario.
- `calculo/datos/`: planes base de las estrategias, niveles del plan definitivo y parámetros del diseño avícola.
- `reproducir.py`: recalcula efectivo externo, VAN monetario, VAN económico, transferencia de régimen y autoconsumo de A, B y C con su plan definitivo y los compara con `public/data/proyecto.json`. El VAN monetario descuenta la caja de cada año calendario. Esa caja es la suma de sus doce meses.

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

## Plan definitivo de cada estrategia

El plan de cada estrategia se arma en capas dentro de `modelo.carga`. La primera es el plan base de `calculo/datos`. La segunda es `calculo/rotacion.py`, que deja preparada la rotación del maní de la ladera. La tercera es `calculo/plan_definitivo.py`, con los niveles por año de `calculo/datos/plan_definitivo.json`:

- arroz de invierno en 1 ha completa del borde del bajo;
- 6,0 ha de la vegetación secundaria del bloque norte con menos de 15° de pendiente, en rotación anual de maní y descanso con abono verde (A y B) o de maní y maíz para las granjas (C);
- café con manejo técnico bajo sombra: 2 ha desde 2033 en A y 1 ha desde 2032 en B.

`plan_definitivo.evalua(pid)` calcula una estrategia y `plan_definitivo.activa(pid)` aplica su plan a varias corridas del motor:

```
python3 -c "import sys; sys.path.insert(0, 'modelo/calculo'); import plan_definitivo as PD; print(PD.evalua('A')['bind'])"
```

Los escenarios de la línea de comandos usan el plan definitivo de la estrategia pedida. Desde Python: `with plan_definitivo.activa('A'): escenarios.corre('A', 'rend_0,73')`.

## Alcance

El código está sin comentarios y con nombres de módulo genéricos. Las claves internas de algunas opciones de cálculo se conservan para que el motor reproduzca exactamente las cifras publicadas. Los datos de la plataforma se generan a partir de este motor; `reproducir.py` comprueba que coinciden.
