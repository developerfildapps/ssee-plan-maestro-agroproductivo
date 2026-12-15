# Motor de cálculo del Plan Maestro Agroproductivo

Código Python que simula la explotación mes a mes entre 2027 y 2051 y calcula los indicadores de las estrategias A, B y C.

## Contenido

- `calculo/`: módulos del motor. `modelo.py` es la entrada principal. `motor.py`, `sistema.py` y las capas `capa_a` a `capa_j` simulan producción, trabajo, agua, tierra y caja. `regla.py` aplica la regla de crecimiento condicionado.
- `calculo/datos/`: planes de las estrategias y parámetros del diseño avícola.
- `reproducir.py`: recalcula efectivo externo, VAN monetario, transferencia de régimen y autoconsumo de A, B y C y los compara con `public/data/proyecto.json`.

## Uso

Requiere Python 3.11 o posterior y NumPy.

```
python3 modelo/reproducir.py
```

Un escenario adverso, por ejemplo B con 73 % del rendimiento de la guadua:

```
SSEE_SALIDA=escenario.jsonl python3 modelo/calculo/escenarios.py B rend_0,73
```

Cada corrida de escenario tarda unos 30 segundos. Los nombres de escenario son los de la página Riesgos de la plataforma.

## Alcance

El código está sin comentarios y con nombres de módulo genéricos. Las claves internas de algunas opciones de cálculo se conservan para que el motor reproduzca exactamente las cifras publicadas. Los datos de la plataforma se generan a partir de este motor; `reproducir.py` comprueba que coinciden.
