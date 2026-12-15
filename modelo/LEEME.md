# Motor de cálculo del Plan Maestro Agroproductivo

Código Python que simula la explotación mes a mes entre 2027 y 2051 y calcula los indicadores de las estrategias A, B y C.

## Contenido

- `calculo/`: módulos del motor. `modelo.py` es la entrada principal. `motor.py`, `sistema.py` y las capas `capa_a` a `capa_j` simulan producción, trabajo, agua, tierra y caja. `regla.py` aplica la regla de crecimiento condicionado.
- `calculo/datos/`: planes de las estrategias y parámetros del diseño avícola.
- `reproducir.py`: recalcula efectivo externo, VAN monetario, VAN económico, transferencia de régimen y autoconsumo de A, B y C y los compara con `public/data/proyecto.json`. El VAN monetario descuenta la caja de cada año calendario, que es la suma de sus doce meses.

## Uso

Requiere Python 3.11 o posterior y NumPy.

```
python3 modelo/reproducir.py
```

Un escenario adverso, por ejemplo B con 73 % del rendimiento de la guadua:

```
SSEE_SALIDA=escenario.jsonl python3 modelo/calculo/escenarios.py B rend_0,73
```

Un caso de precio de la caña, por ejemplo A con la caña a USD 5:

```
SSEE_SALIDA=precio.jsonl python3 modelo/calculo/escenarios.py A precio_cana_5
```

Cada corrida de escenario tarda unos 30 segundos. Los nombres de escenario son los de la página Riesgos de la plataforma. Los casos de precio son `precio_cana_6`, `precio_cana_5`, `precio_cana_5_prudente` y `precio_cana_5_rend_0,8`.

## Alcance

El código está sin comentarios y con nombres de módulo genéricos. Las claves internas de algunas opciones de cálculo se conservan para que el motor reproduzca exactamente las cifras publicadas. Los datos de la plataforma se generan a partir de este motor; `reproducir.py` comprueba que coinciden.
