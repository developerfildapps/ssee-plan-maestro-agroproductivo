# Plan Maestro Agroproductivo · versión 13.2, documento consolidado

Seminario de Pedro Pablo Gómez, Orden de San Elías. Sitio San Plácido, Jipijapa, Manabí. 11 de diciembre de 2026.

Las cifras son proyecciones del modelo del proyecto. No son resultados obtenidos. El ahorro alimentario es comida que la casa deja de comprar y nunca se cuenta como efectivo disponible. Este documento reemplaza las cifras de las cuatro implementaciones de las versiones 13 y 13.1 y las de la versión 13.2 publicada antes de la auditoría de cierre del 11 de diciembre de 2026. Las versiones anteriores se conservan.

## Resultado de la versión 13.2 después de la auditoría de cierre

La unidad avícola queda en tres galpones de 12 × 90 m divididos en nueve secciones, con 3.240 m² de crianza. El techo sale de la densidad por mes, el ciclo de 60 días y la mortalidad para 181.550 pollitos ingresados y 172.473 pollos faenados por año. El modelo de la versión 13 usaba 3.631 m². Los 3.710 m² que admite el sitio quedan como capacidad disponible.

El presupuesto de galpones de caña guadua con mano de obra de la Orden es una hipótesis: solo el cemento tiene precio publicado. La versión 13.1 aplicó ese ahorro a las cuatro implementaciones. La versión 13.2 lo corrige. Las implementaciones A, C y D usan el presupuesto de referencia de USD 70 por m² de obra relevado por la Orden y USD 30 por m² de equipo, sin cotización. La implementación B usa la guadua y queda condicionada a cotizaciones, cálculo estructural e inventario de caña.

| Implementación | Construcción avícola | Efectivo externo máximo | Mes del pico | Aporte en régimen | Flujo monetario | Cobertura del gasto | Año del 60 % | Plena producción | Puestos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A · Mínimo efectivo externo razonable | Construcción convencional contratada | USD 186.922 | marzo de 2034 | USD 396.794 | USD 362.439 | 80,2 % | 2036 | 2036 | 35,0 |
| B · Guadua y mano de obra propia | Estructura de caña guadua con mano de obra de la Orden | USD 217.755 | marzo de 2031 | USD 413.680 | USD 372.269 | 83,6 % | 2032 | 2035 | 35,1 |
| C · Implementación recomendada | Construcción convencional contratada | USD 343.072 | marzo de 2031 | USD 405.189 | USD 361.757 | 81,9 % | 2032 | 2034 | 35,2 |
| D · Sin límite de efectivo externo | Construcción convencional contratada | USD 687.366 | marzo de 2030 | USD 408.243 | USD 369.360 | 82,5 % | 2032 | 2034 | 35,6 |

Régimen: promedio de 2042 a 2051. Gasto anual de referencia: USD 495.000. El efectivo externo máximo es el mayor déficit de la caja mensual acumulada, con capital de trabajo. En 2027 la inversión sigue el plan trimestral y la primera venta es en agosto. Desde 2028 el modelo carga la inversión de cada año en el primer trimestre, por eso los picos caen en marzo. La obra avícola se paga por secciones enteras de 360 m².

Los topes nominales de las versiones anteriores ya no se usan como nombre. Cada implementación se nombra por el efectivo externo que el modelo mide.

## Auditoría de cierre

La auditoría revisó el proyecto, el modelo, los archivos, el proceso de datos, el código y la plataforma. Las cuatro implementaciones se volvieron a optimizar con los cerdos en ciclo completo y la unidad avícola de 3.240 m², y se volvieron a valuar con el calendario trimestral de 2027 y la obra avícola por secciones enteras.

| Implementación | Efectivo externo antes | Después | Aporte antes | Después | 60 % antes | Después |
| --- | --- | --- | --- | --- | --- | --- |
| A · Mínimo efectivo externo razonable | USD 148.973 | USD 186.922 | USD 395.423 | USD 396.794 | 2035 | 2036 |
| B · Guadua y mano de obra propia | USD 167.631 | USD 217.755 | USD 410.777 | USD 413.680 | 2034 | 2032 |
| C · Implementación recomendada | USD 276.424 | USD 343.072 | USD 405.187 | USD 405.189 | 2032 | 2032 |
| D · Sin límite de efectivo externo | USD 542.219 | USD 687.366 | USD 410.179 | USD 408.243 | 2032 | 2032 |

| Hallazgo | Gravedad | Problema | Corrección | Estado |
| --- | --- | --- | --- | --- |
| H01 | Crítico | El engorde con lechón comprado estaba habilitado con un tope de 600 lotes y la implementación D compraba lechones para 20 cerdos por año desde 2029. El engorde con lechón y balanceado comprados también estaba habilitado. | Tope cero para las dos actividades de engorde. La implementación D se volvió a optimizar y las cuatro se volvieron a valuar. | Corregido |
| H02 | Crítico | El corral de traspatio entregaba 100 cerdos terminados en 2027 aunque se construye en el segundo trimestre. La granja comercial daba su producción plena el primer año. Con esa carne la implementación C hacía 400 kg de chacinados en 2027. | Rampa 0 el primer año en el traspatio por gestación de 114 días, lactancia y unos 150 días de engorde. Rampa 0,4 en la granja comercial con cerdas compradas servidas. Rampa 0,5 en el primer año de la tilapia. | Corregido |
| H03 | Alto | La caja de 2027 cargaba toda la inversión de enero a marzo y las ventas desde abril. El plan de ejecución pone la primera sección de galpón entre el segundo y el tercer trimestre y la primera venta en agosto. | Calendario trimestral de 2027 en la caja, el Gantt, el plan de ejecución y los desembolsos, con una sola clasificación de partidas. Ventas desde agosto de 2027. | Corregido |
| H04 | Alto | El modelo pagaba la superficie de galpón por lote, 1,78 m² cada 100 pollitos. La obra se hace por secciones de 360 m²: en 2027 pagaba 178 m² de una sección de 360 m². | La obra, sus jornales, sus cañas y sus reposiciones se pagan por secciones enteras en la simulación, la caja mensual, las partidas y la economía por actividad. | Corregido. Los planes no se reoptimizaron con esta regla |
| H05 | Alto | En la primera reoptimización el optimizador agregó 219 lotes de pollos con balanceado comprado y llevó la unidad a 3.631 m², por encima de los 3.240 m² de diseño. | Tope cero para los pollos con balanceado comprado. Los tres galpones los ocupa el módulo con alimento propio. | Corregido |
| H06 | Medio | El redondeo a lote entero llevaba cuatro planes a 1.816 lotes, 50 pollitos por encima del diseño de 1.815,5 lotes. | Redondeo acotado al tope y planes corregidos a 1.815 lotes, 181.500 pollitos por año. | Corregido |
| H07 | Medio | La planta láctea se construye en el segundo semestre de 2027 y el queso se producía todo el año. | Medio año de producción en 2027 para las actividades que dependen de una obra del segundo semestre. | Corregido |
| H08 | Alto | La tabla «Con qué se financia cada año» calculaba lo pagado con la explotación con Math.max(0, inversión − aporte nuevo). En A 2027 mostraba inversión USD 101.178, efectivo externo nuevo USD 102.834, pagado con la explotación 0 y caja acumulada −83.327 sin explicar las diferencias de USD 1.656 y USD 19.507. | Fuentes y usos anual y mensual: caja inicial, cobros, aportes, gastos, inversión fija, capital de trabajo, reposiciones, transferencias al seminario y caja final. Los USD 1.656 eran el exceso de gastos sobre cobros hasta el mes del máximo déficit. Los USD 19.507 eran la caja que se recupera entre ese mes y diciembre. | Corregido |
| H09 | Alto | La ganancia por actividad tenía definiciones contradictorias: la nota decía que incluía el consumo propio y el código no lo sumaba. El régimen era solo el año 2046, el maíz propio se cobraba como costo y faltaban los imprevistos. | Facturación, costo directo con 5 % de imprevistos y maíz comprado asignado por uso, margen monetario, consumo propio valuado y transferencias internas. Régimen como promedio de 2042 a 2051. Conciliación con el aporte del modelo. | Corregido |
| H10 | Alto | El chorizo fresco tipo cuencano figuraba como «Chicharrón» y el maní en cáscara con el código «manic». El valor de lo procesado se repartía en partes iguales entre los destinos. | Nombres y unidades del catálogo de productos del modelo. Cadenas físicas con producido = transformado + obra + venta + consumo + sin destino. | Corregido |
| H11 | Medio | El explorador mostraba 34 actividades, incluidas las descartadas, con «sin escala», códigos internos y la economía de régimen junto a la escala de un año. | Solo las actividades de la implementación elegida, estado por año con fecha de inicio, vista de año o de régimen y antecedentes aparte. | Corregido |
| H12 | Medio | El conteo de vacas excluía las vacas de retención: C mostraba 20 vacas en lugar de 37. | Conteo con todas las actividades lecheras. | Corregido |
| H13 | Medio | El indicador de puestos pagados incluía la administración y el gráfico por año no la incluía. | Series de trabajo con producción y administración separadas y el mismo denominador de 250 jornales. | Corregido |
| H14 | Medio | Las obras figuraban como bloque de un año y la caja desembolsa en el primer trimestre. Los desembolsos de 2027 usaban una clasificación de partidas distinta de la caja. | Barras de obra en el trimestre del desembolso y una sola clasificación. | Corregido |
| H15 | Medio | Las tareas de 2027 eran las de C en las cuatro implementaciones. A no compra vacas en 2027 ni construye el corral de traspatio ese año. | Siembras, compras de animales, galpón y plantas salen del plan de 2027 de cada implementación. | Corregido |
| H16 | Medio | Textos que no coincidían con las corridas: «se compran lechones para engorde», presupuestos de USD 100 y USD 45 presentados como vigentes, «D suma un 2 %», «el calendario casi no cambia el efectivo», «diferencia menor de USD 30» y «pollo en USD 1,60». | Textos calculados con los datos o corregidos. El umbral del pollo para el 60 % es USD 1,54 la libra. | Corregido |
| H17 | Medio | «Pollos vendidos fuera del predio» usaba la implementación C fija y 1,8 kg por pollo. | Flujos de la implementación elegida y peso de canal del diseño. | Corregido |
| H18 | Bajo | Veinte lugares con «—» y códigos internos en el buscador y en las tarjetas de instalaciones. | Estados explícitos: no se construye, sin inversión, no corresponde, inicio previsto, no calculado. | Corregido |
| H19 | Bajo | La implementación A se llamaba «Mínimo efectivo externo». Con un tope de USD 75.000 el modelo necesita USD 177.561, USD 9.361 menos, y llega al 60 % tres años después. | Se llama «Mínimo efectivo externo razonable» y el comparador explica la alternativa. | Corregido |
| H20 | Medio | Las reglas de secciones enteras y de medio año de 2027 se aplican en la valuación de cada plan y no dentro del optimizador. | Ninguna en este cierre. | Pendiente |
| H22 | Medio | Al volver a optimizar, el chorizo fresco tipo cuencano salió de A, B y C, donde tenía 2 t por año. Los cerdos terminados de régimen bajan de 1.580 a 1.520 por año, dentro del piso de 97 % de la escala de referencia. | Se informa. Volver a incluirlo cuesta unos USD 2.855 por año de aporte. | Pendiente de decisión de la Orden |
| H23 | Medio | El simulador de precios multiplicaba la facturación total de cada producto y no movía el valor del consumo propio. La corrida de estrés del modelo baja solo el precio local y sí mueve el valor del consumo propio de los chacinados. En D la diferencia llegaba a USD 404 por año y la prueba aceptaba hasta USD 50. | El simulador separa venta local, venta a otros destinos y consumo propio. Con la definición del modelo la diferencia es de USD 0,01. La sección dice qué mueve cada cálculo. | Corregido |
| H21 | Medio | El jornal contratado es de USD 25 por día y la Orden había indicado USD 20. | Ninguna: el cambio de un supuesto de la Orden necesita su confirmación. | Pendiente de decisión de la Orden |

## Cuánto aporta la Orden y cuándo

Los aportes entran justo cuando la caja se quedaría sin fondos, así la caja nunca es negativa. El retiro al seminario es lo que puede salir al cierre de cada año sin que después haga falta otro aporte.

| Año | Aporte A | Aporte B | Aporte C | Aporte D | Retiro A | Retiro B | Retiro C | Retiro D |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2027 | USD 118.060 | USD 140.594 | USD 190.637 | USD 190.815 | USD 0 | USD 0 | USD 0 | USD 0 |
| 2028 | USD 45.388 | USD 48.093 | USD 106.430 | USD 123.026 | USD 0 | USD 0 | USD 0 | USD 0 |
| 2029 | USD 0 | USD 8.962 | USD 19.030 | USD 206.205 | USD 0 | USD 0 | USD 0 | USD 0 |
| 2030 | USD 0 | USD 12.579 | USD 0 | USD 167.320 | USD 0 | USD 0 | USD 0 | USD 74.864 |
| 2031 | USD 0 | USD 7.529 | USD 26.977 | USD 0 | USD 0 | USD 113.697 | USD 103.420 | USD 225.124 |
| 2032 | USD 0 | USD 0 | USD 0 | USD 0 | USD 0 | USD 221.339 | USD 184.054 | USD 340.519 |
| 2033 | USD 17.513 | USD 0 | USD 0 | USD 0 | USD 0 | USD 181.463 | USD 161.783 | USD 251.417 |
| 2034 | USD 5.966 | USD 0 | USD 0 | USD 0 | USD 105.759 | USD 345.809 | USD 345.823 | USD 369.754 |
| 2035 | USD 0 | USD 0 | USD 0 | USD 0 | USD 237.772 | USD 388.895 | USD 250.065 | USD 398.228 |
| 2036 | USD 0 | USD 0 | USD 0 | USD 0 | USD 356.417 | USD 408.561 | USD 380.866 | USD 409.969 |
| 2037 | USD 0 | USD 0 | USD 0 | USD 0 | USD 380.547 | USD 403.113 | USD 389.576 | USD 403.339 |
| 2038 | USD 0 | USD 0 | USD 0 | USD 0 | USD 395.985 | USD 354.944 | USD 398.246 | USD 393.576 |

Fuentes y usos de la implementación recomendada. Cada fila cumple: caja inicial + cobros + aportes − gastos − inversión fija − capital de trabajo − reposiciones − retiro = caja final.

| Año | Caja inicial | Cobros | Aportes | Gastos | Inversión fija | Capital de trabajo | Reposiciones | Retiro | Caja final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2027 | USD 0 | USD 78.624 | USD 190.637 | USD 86.762 | USD 163.056 | USD 12.450 | USD 0 | USD 0 | USD 6.993 |
| 2028 | USD 6.993 | USD 303.900 | USD 106.430 | USD 216.810 | USD 117.945 | USD 15.570 | USD 0 | USD 0 | USD 66.998 |
| 2029 | USD 66.998 | USD 545.760 | USD 19.030 | USD 394.797 | USD 103.791 | USD 16.980 | USD 0 | USD 0 | USD 116.220 |
| 2030 | USD 116.220 | USD 818.184 | USD 0 | USD 650.654 | USD 122.454 | USD 23.070 | USD 0 | USD 0 | USD 138.226 |
| 2031 | USD 138.226 | USD 1.049.140 | USD 26.977 | USD 916.022 | USD 149.673 | USD 45.228 | USD 0 | USD 103.420 | USD 0 |
| 2032 | USD 0 | USD 1.187.344 | USD 0 | USD 885.013 | USD 22.644 | USD 1.911 | USD 0 | USD 184.054 | USD 93.722 |
| 2033 | USD 93.722 | USD 1.409.196 | USD 0 | USD 1.198.509 | USD 95.766 | USD 46.860 | USD 0 | USD 161.783 | USD 0 |
| 2034 | USD 0 | USD 1.572.040 | USD 0 | USD 1.210.779 | USD 588 | USD 3.240 | USD 720 | USD 345.823 | USD 10.890 |
| 2035 | USD 10.890 | USD 1.713.740 | USD 0 | USD 1.385.306 | USD 57.741 | USD 20.388 | USD 11.130 | USD 250.065 | USD 0 |
| 2036 | USD 0 | USD 1.801.896 | USD 0 | USD 1.410.845 | USD 4.164 | USD 5.865 | USD 156 | USD 380.866 | USD 0 |
| 2037 | USD 0 | USD 1.840.192 | USD 0 | USD 1.438.997 | USD 2.763 | USD 3.477 | USD 5.379 | USD 389.576 | USD 0 |
| 2038 | USD 0 | USD 1.845.408 | USD 0 | USD 1.439.329 | USD 399 | USD 9 | USD 7.425 | USD 398.246 | USD 0 |

## Diferencias entre implementaciones

A y C usan el mismo método de construcción. C pone USD 156.151 más de efectivo externo, adelanta 4 años el 60 % del gasto y suma USD 263.488 de VAN. El capital adicional se recupera en agosto de 2032.

D pone USD 344.294 más que C y suma USD 57.319 de VAN. Alcanza el 60 % el mismo año que C.

B cambia el método de construcción. Frente a A pone USD 30.834 más y suma USD 485.658 de VAN. Frente a B, la recomendada pone USD 125.317 más y tiene USD 222.170 menos de VAN. Ese capital adicional no se recupera en 20 años.

El efecto de la guadua se aisló con el mismo tope de efectivo, cambiando un componente por vez.

| Tope | Paso | Efectivo externo máximo | Aporte | VAN | Año del 60 % |
| --- | --- | --- | --- | --- | --- |
| USD 100.000 | Construcción convencional (presupuesto de referencia) | USD 186.922 | USD 396.794 | USD 1.461.752 | 2036 |
| USD 100.000 | Misma obra con caña guadua y el equipo de referencia | USD 132.091 | USD 403.921 | USD 1.583.203 | 2036 |
| USD 100.000 | Equipo según el presupuesto desagregado | USD 115.696 | USD 407.855 | USD 1.636.194 | 2036 |
| USD 100.000 | Calendario reoptimizado para galpón barato | USD 146.802 | USD 410.057 | USD 1.852.147 | 2034 |
| USD 150.000 | Construcción convencional (presupuesto de referencia) | USD 228.102 | USD 399.084 | USD 1.620.748 | 2035 |
| USD 150.000 | Misma obra con caña guadua y el equipo de referencia | USD 176.430 | USD 405.319 | USD 1.745.696 | 2035 |
| USD 150.000 | Equipo según el presupuesto desagregado | USD 161.691 | USD 408.762 | USD 1.800.096 | 2035 |
| USD 150.000 | Calendario reoptimizado para galpón barato | USD 217.755 | USD 413.680 | USD 1.947.409 | 2032 |

Paso de C a A por grupo de decisiones, con el resto del plan fijo. La diferencia total es −USD 156.151. La suma de los efectos individuales da −USD 106.822 y el resto, −USD 49.328, es la interacción entre grupos.

| Grupo de decisiones | Cambio de efectivo externo | Cambio de aporte | Cambio de VAN |
| --- | --- | --- | --- |
| Pollos y venta por pedidos | −USD 36.023 | −USD 5.277 | −USD 149.912 |
| Cerdos y chacinados | −USD 59.827 | USD 0 | −USD 81.029 |
| Lechería y queso | −USD 15.266 | −USD 1.659 | −USD 48.201 |
| Guadua y preservado | USD 41.666 | USD 0 | USD 1.999 |
| Tilapia | USD 3.597 | USD 0 | −USD 45.916 |
| Obras de agua | −USD 33.400 | USD 670 | USD 6.114 |
| Cultivos, café, cacao, miel y huerta | −USD 7.569 | −USD 2.128 | −USD 5.835 |

Paso de C a D por grupo de decisiones, con el resto del plan fijo. La diferencia total es USD 344.294. La suma de los efectos individuales da USD 389.470 y el resto, −USD 45.176, es la interacción entre grupos.

| Grupo de decisiones | Cambio de efectivo externo | Cambio de aporte | Cambio de VAN |
| --- | --- | --- | --- |
| Pollos y venta por pedidos | USD 77.959 | USD 267 | −USD 5.089 |
| Cerdos y chacinados | USD 264.925 | USD 4.163 | −USD 21.068 |
| Lechería y queso | USD 2.544 | −USD 2.829 | −USD 12.565 |
| Guadua y preservado | USD 41.045 | USD 2.051 | USD 8.290 |
| Tilapia | USD 2.286 | USD 0 | USD 15.792 |
| Obras de agua | USD 0 | USD 0 | −USD 1.809 |
| Cultivos, café, cacao, miel y huerta | USD 711 | −USD 596 | USD 260 |

## Unidad avícola

| Concepto | Versión 13 | 3.240 m², presupuesto de referencia | 3.240 m², guadua |
| --- | --- | --- | --- |
| Superficie de crianza (m²) | 3.631 | 3.240 | 3.240 |
| Cubierta (m²) | sin dato | 4.350 | 4.350 |
| Aves simultáneas, media | 20.890 | 20.793 | 20.793 |
| Aves simultáneas, máximo | sin dato | 25.041 | 25.041 |
| Pollitos ingresados por año | 181.550 | 181.550 | 181.550 |
| Pollos faenados por año | 172.473 | 172.473 | 172.473 |
| Carne en canal (kg por año) | 310.450 | 310.450 | 310.450 |
| Alimento (t por año) | 788 | 788 | 788 |
| Agua (m³ por año) | 2.179 | 4.031 | 4.031 |
| Obra de galpones (USD) | 254.170 | 226.800 | 85.698 |
| Equipo (USD) | 108.930 | 97.200 | 23.439 |
| Capital de trabajo (USD) | 66.182 | 66.182 | 66.182 |
| Jornales de obra | 5.446 | 4.860 | 1.875 |

El ciclo es de 60 días: 42 de crianza, 3 de retiro y 15 de limpieza y vacío sanitario. La densidad cambia por mes según la temperatura, entre 18 y 24 pollos por m², con la guía Ross 2025 para clima cálido. El agua avícola incluye bebida, lavado, faena y personal: 0,185 m³ por lote y por mes.

El sitio sur-sudeste ocupa 0,68 ha de bosque y unos 0,3 ha de camino. Necesita autorización de desmonte. Los galpones quedan a 583 m del seminario y a 723 m del punto de referencia de Lepanto usado para la distancia de olor.

## Normativa de Agrocalidad

El numeral 13.1.3 de la Resolución 0286 pide 3 km entre una granja avícola y una granja porcina comercial, con excepción para las granjas porcícolas del mismo propietario con bioseguridad y operación independiente. El numeral 6.1.3 de la Resolución 0287 exime de los 3 km a las granjas porcinas de ciclo completo con faenamiento propio y a las granjas avícolas del mismo propietario, con bioseguridad y sin contaminación cruzada. No nombra otras granjas porcinas del mismo propietario. La aplicación a este predio se consulta formalmente antes de construir. El texto de la consulta está en el anexo.

| Numeral | Requisito | Excepción |
| --- | --- | --- |
| 13.1.1 | 3 km en línea recta a centros poblados; más de 200 m de vías troncales, más de 50 m de caminos vecinales secundarios y 30 m de caminos de tercer orden. | Sin excepción escrita |
| 13.1.2 | 3 km a otros predios avícolas, del mismo o de distinto propietario. | Sin excepción |
| 13.1.3 | 3 km a criaderos de aves de exhibición, centros de concentración de aves vivas, faenamiento o derivados avícolas, plantas de abono avícola y granjas porcinas comerciales e industriales. | Exentas las plantas de incubación, los centros de derivados avícolas y las granjas porcícolas de la misma empresa o propietario, con bioseguridad y operación independiente |
| 13.1.4 | 3 km a basureros, rellenos sanitarios, humedales y lagunas con aves silvestres o migratorias. | Sin excepción escrita |
| 13.2.3 j | 20 m entre galpón y galpón. |  |
| 13.2.3 k | Casos especiales a una comisión técnica jurídica. |  |
| 14.3 d | En una repotenciación, el galpón nuevo queda a dos veces su ancho de los demás. |  |
| 6.1.1 | 3 km en línea recta, sin barreras, a otras granjas porcinas, granjas avícolas, centros poblados urbanos, plantas de alimento, camales, concentraciones de animales y rellenos. |  |
| 6.1.2 | Con menos de 3 km se analizan barreras naturales, zona, fuentes de agua, vías y bioseguridad. |  |
| 6.1.3 | Exentas las granjas de ciclo completo con faenamiento o procesamiento propios y las granjas avícolas comerciales o industriales de la misma empresa o propietario. | Con bioseguridad y sin contaminación cruzada. No nombra otras granjas porcinas del mismo propietario |
| 6.1.4 | La ampliación en el mismo sitio autorizado se comunica por escrito a la Agencia. |  |

## Pruebas de estrés sobre la implementación recomendada

| Cambio | Efectivo externo máximo | Aporte | Cobertura | Año del 60 % |
| --- | --- | --- | --- | --- |
| Precios de carnes, queso, tilapia y huevo 5 % más altos | USD 291.619 | USD 495.753 | 100,2 % | 2032 |
| Precios 5 % más bajos | USD 439.779 | USD 314.624 | 63,6 % | 2034 |
| Precios 10 % más bajos | USD 536.486 | USD 224.060 | 45,3 % | no llega |
| Precios 15 % más bajos | USD 682.992 | USD 133.496 | 27,0 % | no llega |
| Costos de granja, alimento y maíz 10 % más altos | USD 465.160 | USD 294.355 | 59,5 % | 2034 |
| Compra por consumidor 25 % más baja | USD 925.461 | USD 55.008 | 11,1 % | no llega |
| Sin comprador de caña curada | USD 343.072 | USD 350.881 | 70,9 % | 2034 |
| Todo el trabajo de la Orden pagado a USD 25 | USD 903.801 | USD 248.939 | 50,3 % | no llega |
| Pozos y albarrada al 60 % y estanques con más reposición | USD 347.066 | USD 405.189 | 81,9 % | 2032 |
| Precios de referencia de carnicería de ciudad | USD 1.795.594 | USD 1.600 | 0,3 % | no llega |

## Plan de ejecución 2027

| Trimestre | Tarea en la recomendada | Diferencia en A | Responsable | Condición |
| --- | --- | --- | --- | --- |
| T1 | Consulta formal a Agrocalidad sobre el sitio avícola y el segundo sitio porcino |  | Padre administrador con veterinario autorizado | V4 |
| T1 | Trámite de autorización del desmonte del sitio avícola y del camino |  | Padre administrador | V7 |
| T1 | Levantamiento del sitio sur-sudeste con nivel y GPS y registradores de temperatura |  | Encargado de granja con topógrafo | V6 |
| T1 | Inventario del guadual existente cerca de Lepanto |  | Encargado de granja | V8 |
| T1 | Cotización de galpones, molino, faena, sala y planta láctea |  | Padre administrador | V5 |
| T1 | Siembra de 1,9 ha de maíz, 0,25 ha de arroz, 0,4 ha de legumbres, 0,5 ha de plátano, 0,15 ha de huerta, 0,5 ha de café y 0,45 ha de frutales | Siembra de 2,65 ha de maíz, 0,4 ha de legumbres, 0,5 ha de plátano, 0,15 ha de huerta, 0,5 ha de café, 0,5 ha de frutales y 1 ha de maní de invierno | Encargado de cultivos |  |
| T1 | Plantación de 3 ha de guadua en riberas con chusquines del predio |  | Cuadrilla de la Orden |  |
| T1 | Compra de 20 vientres lecheros, 10 colmenas y 100 gallinas para el gallinero existente. Incorporación de 2 vaquillonas preñadas de la Orden al rodeo | Compra de 10 colmenas y 100 gallinas para el gallinero existente. Incorporación de 1 vaquillona preñada de la Orden al rodeo | Encargado de ganadería |  |
| T1 | Oficio por la granja porcina comercial y trámite de agua |  | Padre administrador |  |
| T2 | Camino al sitio de granjas y terraza del galpón 1 |  | Contratista de máquina con la cuadrilla | V4 |
| T2 | Acometidas de agua y luz, cerco y filtro sanitario del sitio |  | Cuadrilla de la Orden | V4 |
| T2 | Bodega, silos y planta de alimento |  | Contratista con la cuadrilla |  |
| T2 | Primera sección de galpón de 12 × 30 m y corral de traspatio de hasta 10 madres, entre el segundo y el tercer trimestre | Primera sección de galpón de 12 × 30 m, entre el segundo y el tercer trimestre | Cuadrilla de la Orden | V4 |
| T2 | Prueba de infiltración del bajo |  | Encargado de granja | V2 |
| T3 | Primer lote de pollitos y faena básica con frío chico |  | Encargado de granja | V4 |
| T3 | Venta por pedidos en Pedro Pablo Gómez y Paján |  | Responsable de ventas | V1 |
| T3 | Prueba de bombeo de 8 horas |  | Contratista de perforación | V3 |
| T3 | Obra de planta láctea | Obra de tostadora de maní | Contratista |  |
| T4 | Registro de ventas, recompra y precio de los primeros lotes |  | Responsable de ventas | V1 |
| T4 | Revisión de la Orden con ventas reales antes del segundo bloque de galpones (enero de 2028) |  | Superior con dos padres |  |

| Implementación | T1 | T2 | S2 |
| --- | --- | --- | --- |
| A | USD 16.771 | USD 67.374 | USD 20.740 |
| B | USD 47.877 | USD 55.437 | USD 32.940 |
| C | USD 47.845 | USD 82.782 | USD 44.878 |
| D | USD 47.915 | USD 82.782 | USD 44.878 |

## Validaciones pendientes

| Código | Validación | Qué se mide | Plazo | Responsable | Condiciona | Si el resultado es desfavorable |
| --- | --- | --- | --- | --- | --- | --- |
| V1 | Ventas reales con los primeros lotes propios | Precio cobrado, recompra y volumen por consumidor en Pedro Pablo Gómez, Jipijapa y Paján | agosto de 2027 a enero de 2028 | Responsable de ventas designado por la Orden | Segundo bloque de galpones y nivel B de destinos | Se frena la ampliación avícola y el plan queda en la escala vendida |
| V2 | Infiltración del bajo | Pérdida de agua de un pozo de prueba en el bajo durante una semana de seca | junio de 2027 | Encargado de granja | Estanques de tilapia | Revestimiento o menos superficie de estanques |
| V3 | Caudal de los pozos | Prueba de bombeo de 8 horas en la seca | septiembre de 2027 | Contratista de perforación con el encargado | Pozos 2 y 3, cacao con riego y crecimiento de las granjas | Más reservorio o menos superficie regada |
| V4 | Respuesta de Agrocalidad | Consulta formal sobre distancias del sitio avícola y del segundo sitio porcino | enero a junio de 2027 | Padre administrador con veterinario autorizado | Toda la obra avícola y la granja porcina comercial | Traslado del diseño a otro sitio con los mismos módulos |
| V5 | Presupuesto de galpones | Cotización de cubierta, malla, cortinas, equipo y estructura de caña | enero a marzo de 2027 | Padre administrador | Elección entre construcción convencional y caña guadua | Se mantiene el presupuesto convencional de referencia |
| V6 | Verificación territorial y térmica del diseño avícola | Levantamiento del sitio con nivel y GPS y registro de temperatura y humedad | enero de 2027 en adelante | Encargado de granja con un topógrafo | Replanteo de galpones y densidad de cada mes | Décima sección o menor densidad |
| V7 | Autorización del desmonte | Permiso para el desmonte de hasta 0,7 ha de bosque en el sitio avícola y del camino | primer semestre de 2027 | Padre administrador | Terrazas y camino del sitio avícola | Búsqueda de otro sitio sin bosque |
| V8 | Inventario del guadual existente | Cañas maduras aprovechables del guadual cercano a Lepanto | enero de 2027 | Encargado de granja | Galpones de caña antes de 2031 | Compra de caña o construcción convencional |

## Inconsistencias corregidas en la auditoría

| Inconsistencia | Dónde estaba | Corrección | Estado |
| --- | --- | --- | --- |
| Ahorro de la guadua cargado como confirmado | Presentación, planilla en línea, documento y Excel de la versión 13.1 | Las cuatro implementaciones usan el presupuesto de referencia y la guadua queda como implementación B condicionada | corregida |
| Agua avícola sin la faena | Modelo v13: 0,10 m³ por lote y mes | 0,185 m³ por lote y mes con bebida, lavado, faena y personal | corregida |
| Techo avícola de 3.710 m² tomado como necesidad | Documento v13, mapa y modelo | 3.240 m² dimensionados por densidad, ciclo y mortalidad; los 3.710 m² quedan como capacidad del sitio | corregida |
| Topes nominales presentados como efectivo usado | Presentación v13: «tope de USD 100.000» con USD 134.781 medidos | Las implementaciones se nombran por su efectivo externo medido | corregida |
| Dos puntos distintos para Lepanto | Distancia por olor (550225 E, 9817210 N) y punto «Lepanto» del levantamiento (550169 E, 9817403 N) | Se informan las dos distancias: 723 m y 902 m | sin resolver: confirmar con la Orden qué punto es Lepanto |
| Sitio avícola dentro del bosque | Principio de preservar el bosque (v5.1) y sitio sur-sudeste (v8 en adelante) | Se muestra como condición: autorización del desmonte de unas 0,7 ha y del camino | condicionada |
| Textos de uso de la capa v5.1 | Mapa: el bajo figura «sin intervención» y la versión 13 pone estanques de tilapia | La plataforma muestra el uso de la versión 13.2 por clase de tierra sobre los mismos polígonos | corregida en la plataforma |
| Título de la planilla en línea | «Inversión por etapas · Versión 7» contiene hojas de las versiones 12, 13 y 13.2 | Se documenta; el título no se cambió para no romper enlaces | documentada |
| Caña propia contada como material de obra y como venta | Corridas con galpones de guadua (implementación B y variantes) de la versión 13.2 inicial | Desde 2031 la caña de cada sección nueva y de cada reposición sale de la cosecha propia y se descuenta de la venta, primero la rolliza y después la preservada; el faltante se compra a USD 3,50. Se volvieron a correr las 16 corridas con guadua | corregida |
| Inversión de cada año cargada en el primer trimestre | Caja mensual del modelo | Se informa en la plataforma; el efectivo externo real puede ser algo menor si la obra se escalona dentro del año | documentada |
| Implementación mínima por encima de su tope | Tope nominal de USD 100.000 | El plan mide USD 186.922 con la unidad avícola de 3.240 m², el sitio de USD 12.000, la bodega con silos y el segundo reservorio adelantado por el agua de faena | documentada |

## Limitaciones

### Del modelo y los datos

- El presupuesto de los galpones de caña guadua es una hipótesis. Solo el cemento tiene precio publicado. Por eso la implementación B queda condicionada a cotizaciones, al cálculo estructural y al inventario de caña, y las otras tres usan el presupuesto de referencia de USD 70 por m² de obra relevado por la Orden y USD 30 por m² de equipo, sin cotización.
- La consulta a Agrocalidad sobre los numerales 13.1.3 de la Resolución 0286 y 6.1.3 de la Resolución 0287 no se envió. El texto está en la sección Diseño avícola y en las descargas.
- El sitio avícola del sur-sudeste ocupa 0,68 ha de bosque y unos 0,3 ha de camino. Necesita autorización de desmonte antes de cualquier obra.
- El relieve del bloque norte sale del levantamiento. El del bloque sur es una estimación a partir de FinnApp y la vista 3D lo marca con otra clase de certidumbre.
- El segundo sitio de cerdos es una zona de búsqueda de 700 m de radio. No es una ubicación.
- Lepanto tiene dos puntos de referencia en los archivos del proyecto, a 723 m y a 902 m de los galpones. Falta confirmar cuál corresponde a las viviendas.
- El modelo decide por año. En 2027 la inversión sigue el plan trimestral y la primera venta es en agosto. Desde 2028 carga la inversión de cada año en el primer trimestre: por eso el pico de efectivo cae en marzo.\n- Las reglas de obra avícola por secciones enteras y de medio año de queso en 2027 se aplican al valuar cada plan. El optimizador eligió los planes sin esas reglas: un plan óptimo con ellas puede ser algo distinto.\n- La granja porcina comercial rinde 40 % el primer año: supone cerdas compradas servidas. El traspatio no produce el año de su construcción.\n- Los costos de operación de cada módulo se cargan completos desde el primer año.\n- El jornal contratado es de USD 25 por día. La Orden había indicado USD 20 y falta su confirmación.
- La caña propia que va a la obra de los galpones de guadua se descuenta de la venta desde 2031. Cuando sale de la caña ya preservada, el preservado queda pagado dos veces: en la planta y en el presupuesto del galpón. Son unos USD 1.300 en 20 años en la implementación B, a favor de la prudencia.
- Las cañas de obra de 2027 a 2030 salen del guadual existente, que no está inventariado. El modelo no carga su compra.
- Los precios de venta y la demanda son supuestos del plan hasta la validación V1 con los primeros lotes.

### De la plataforma

- Las imágenes satelitales y el mapa de calles dependen de los servicios de Esri y OpenStreetMap. Sin conexión, el mapa muestra solo las capas del proyecto.
- El avance marcado en el plan de ejecución 2027 se guarda solo en el navegador de cada dispositivo.
- Los simuladores del navegador recalculan con el plan fijo de cada implementación. Un cambio de precios no reoptimiza el plan. Para eso hay que correr el modelo de nuevo.

## Archivos del proyecto

| Archivo | Versión | Estado | Desactualizado |
| --- | --- | --- | --- |
| Plan maestro agroproductivo · versión 13, de cierre (documento) | 13 | histórico en parte | 3.710 m² de techo avícola, costo de galpón y cifras de las cuatro implementaciones |
| Unidad avícola optimizada · versión 13.1 (documento) | 13.1 | vigente con corrección | Aplicaba el ahorro de la guadua a las cuatro implementaciones |
| SSEE modelo financiero v13.xlsx | 13 | histórico | Unidad avícola de 3.631 m² y agua avícola sin faena |
| SSEE modelo financiero v13_1 avicola.xlsx | 13.1 | histórico | Cuatro implementaciones con galpón de caña |
| SSEE modelo financiero v13_2.xlsx | 13.2 | vigente |  |
| Planilla en línea «Inversión por etapas · Versión 7» | 7 a 13.2 | vigente en la hoja Versión 13.2 | El título dice versión 7; las hojas Versión 12, Versión 13 y Avícola v13.1 son históricas |
| Presentación «Plan Maestro Agroproductivo» | 13.2 | vigente | Anexo de la primera versión |
| Mapa de la finca (artefacto) | 13.1 | vigente en geometría | Capa de uso v5.1 con textos de la versión 5.1 |
| Código del modelo (SSEE modelo v13 codigo.zip y v13_1) | 13.1 | vigente con fijo132.py |  |
| Fotos de campo (Fotos2.zip, Fotos3.zip e imágenes del 7/12) |  | vigente |  |
| relevamiento_gps_2026-12-07.csv |  | vigente |  |
| TOPOGRAFIA_GREGORIO.dwg, TOPOGRAFIA_XAVERIANUM.dwg, curvas.dwg, imagen.dwg | 2025 | vigente |  |
| SSEE.kml |  | vigente |  |
| Planilla OSE Precios |  | vigente |  |
| Hoja topográfica del IGM (imagen) |  | no se publica | Material de terceros sin derechos de publicación |

## Anexo: consulta a Agrocalidad

Texto para firmar. Los datos entre corchetes los completa la Orden.

> [Lugar y fecha]
>
> Señores
> Agencia de Regulación y Control Fito y Zoosanitario (Agrocalidad)
> Dirección Distrital de Manabí
> Con copia a la Coordinación General de Sanidad Animal
>
> Asunto: consulta previa de factibilidad para un predio avícola de engorde con granja porcina, faenamiento y procesamiento del mismo propietario.
>
> [Nombre del representante], en representación de [razón social de la Orden de San Elías, RUC], propietaria del predio de 107 ha ubicado en el sitio San Plácido, parroquia Pedro Pablo Gómez, cantón Jipijapa, solicita un pronunciamiento escrito antes de iniciar cualquier obra.
>
> Proyecto. Tres galpones abiertos de 12 × 90 m para pollos de engorde, con centro en las coordenadas UTM 17S 550.751 E y 9.816.714 N. Capacidad máxima simultánea de 25.000 aves y 181.550 pollitos ingresados por año, en nueve secciones con vacío sanitario de 15 días. Faenamiento avícola y sala de procesamiento dentro del mismo predio. Granja porcina comercial del mismo propietario en otro sitio del predio, a 700 m o más de los galpones. Toda la producción es propia.
>
> Consultas.
>
> 1. Si los caseríos de Lepanto y San Plácido, a unos 720 m de los galpones, y el seminario de la propia Orden, a unos 580 m, se consideran centros poblados para el numeral 13.1.1 del instructivo de la Resolución 0286.
> 2. Si la respuesta anterior es afirmativa, si el caso puede tratarse en la comisión técnica y jurídica del numeral 13.2.3 literal k, y qué barreras o medidas de bioseguridad se evaluarían.
> 3. Si la exención del numeral 13.1.3 de la Resolución 0286 alcanza a la granja porcina comercial y a la sala de derivados del mismo propietario ubicadas dentro del mismo predio.
> 4. Si esa exención alcanza también al faenamiento avícola propio ubicado junto a los galpones, y qué separación física y operativa se entiende por funcionar de manera independiente.
> 5. Si el gallinero de 300 ponedoras para consumo del seminario, a unos 580 m, se registra dentro del mismo predio avícola o como otro predio sujeto al numeral 13.1.2.
> 6. Si los estanques de tilapia y las albarradas del mismo predio, a unos 790 m, se consideran humedales o lagunas con aves silvestres para el numeral 13.1.4.
> 7. Si existen predios avícolas o porcinos registrados de terceros a menos de 3 km de las coordenadas indicadas.
> 8. Si la exención del numeral 6.1.3 de la Resolución 0287 alcanza a la granja porcina comercial respecto de los galpones avícolas, del faenamiento, de la sala de derivados y de la planta de alimento del mismo propietario, y respecto de los cerdos de traspatio comercial del mismo predio.
> 9. Si una ampliación posterior con un galpón o una sección adicional se rige por la separación de 20 m del numeral 13.2.3 literal j o por la del doble del ancho del numeral 14.3 literal d.
> 10. Qué categoría corresponde al predio según la capacidad máxima simultánea y si cambia algún requisito entre granja mediana y granja grande.
>
> Se adjuntan la escritura del predio, el croquis con la ubicación de los galpones y de las demás instalaciones, el plano de curvas de nivel y la descripción del programa de bioseguridad.
>
> [Firma, cargo, teléfono y correo]
