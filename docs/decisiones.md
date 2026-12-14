# Matriz de decisiones de modelado (historial)

> Registro histórico de decisiones de modelado de las versiones anteriores. Varias filas ya no rigen: el jornal es de USD 20, ninguna propuesta tiene lechería ni quesería y el agua del pozo actual está comprobada. Los supuestos vigentes están en la plataforma, en «Metodología, indicadores y fuentes».

Auditoría de cierre del 11 de diciembre de 2026. Cuando dos instrucciones de la Orden se contradicen, rige la más reciente.

## Versión 30 del 14 de diciembre de 2026

| Decisión | Cómo la aplica el modelo |
|---|---|
| Cierre del laboratorio y proyecto definitivo | Tres configuraciones fijas: A30 con hasta USD 100.000, B30 cobertura con hasta USD 200.000 y cobertura máxima con hasta USD 300.000. No se reoptimizan |
| Siete trabajadores de la Orden | Tope mensual de jornales de la Orden de siete personas a tiempo completo en todas las propuestas |
| Jornal contratado de USD 20 y trabajo de la Orden valuado a USD 20 | El VAN económico resta los jornales de la Orden a USD 20. Se publican sensibilidades a USD 25, 27 y 32 |
| Transformación con personal especializado contratado | El personal especializado de las plantas de transformación se paga como costo de la explotación y no consume jornales de la Orden |
| Reserva operativa de un mes y fondo de reposición | El efectivo externo incluye la reserva. Las transferencias salen cada diciembre después de la reserva, el fondo y los déficits por venir |
| Caña curada a USD 7, caso conservador a USD 5, comprador potencial | El caso central usa USD 7. Las condiciones de expansión exigen carta de intención y contrato |
| No se reabren costos laborales, disponibilidad de trabajadores, territorio ni actividades nuevas | Las oportunidades se documentan sin sumarse a las proyecciones |
| Alternativas documentadas sin cambiar la selección | C29 temprana, C29 cobertura y A30 con respaldo financiero figuran con ventajas y desventajas |
| Agua comprobada por la Orden (14/12/2026) | Sin prueba de bombeo ni aforo del arroyo como condición. Los pozos nuevos dependen solo de la licencia de agua. El balance conserva como margen el 70 % del caudal en la seca y el arroyo en cero |
| Versión 19 como historial | Rama `version-antes-v30`, descargas en `modelo/archivo/descargas/` y láminas en `modelo/historial/presentacion_v19/`, fuera de la plataforma publicada |

## Versión 19 del 12 de diciembre de 2026

| Decisión | Cómo la aplica el modelo |
|---|---|
| Valoración del trabajo de la Orden | El VAN económico resta los jornales de la Orden a USD 25 y a USD 20. Se publican los dos |
| Galpón de caña guadua condicionado | Desde 2028 guadua con caña comprada hasta 2030, condicionada al cálculo estructural, la cotización y el preservado; convencional si falta una condición |
| Fondo de reposición | Provisión anual constante desde la primera reposición; la cobertura sostenida se mide con y sin el fondo |
| Política adaptativa | Cada ampliación tiene su condición; si el efectivo externo proyectado pasa el tope, se congela un año |
| Crecimiento orgánico con excepciones explícitas | Compra única del rodeo fundador y núcleo de cachorras, justificados por su valor marginal |
| Reglas biológicas y pisos aprobados en la búsqueda | La búsqueda local controla vacas, cerdas, huerta, gallinas, colmenas, café y cacao |

## Reoptimización del 12 de diciembre de 2026 (versión 18)

| Decisión | Cómo la aplica el modelo |
|---|---|
| Tres propuestas con tope estricto de efectivo externo: USD 200.000, USD 300.000 y USD 400.000 | El máximo déficit de la caja mensual y la suma de inyecciones externas quedan bajo el tope. El optimizador apunta al 95 % del tope |
| Sin préstamos, donaciones ni aportes extraordinarios de la Orden | El único financiamiento es el efectivo externo de la propuesta |
| Producción, infraestructura, transformación, mercado y financiamiento en un solo problema | La red comercial (localidades, locales, flete y personal) entra en la optimización con su costo y su rampa |
| Crecimiento con reproducción propia | Vacas de fundación y vaquillonas retenidas; cerdas de genética inicial limitadas y cachorras retenidas; se compran pollitos BB y alevines |
| La escala de 181.550 pollitos y 3.240 m² deja de ser fija | El galpón se dimensiona por secciones de 360 m² según el margen de cada canal |
| Dos hectáreas de tilapia | Piso de 2 ha al final del horizonte en las tres propuestas |
| Continuidad de clientes | La venta a comercios e instituciones de cada localidad no baja de un año al siguiente |
| Versiones anteriores como historial | Rama `version-antes-reoptimizacion`, corridas en `modelo/corridas/historico_antes_reoptimizacion` y el documento consolidado anterior en el anexo del nuevo |

## Decisiones expresas de la Orden

| Decisión | Fecha | Cómo la aplica el modelo |
|---|---|---|
| Producción agropecuaria propia. Solo se vende lo que produce la finca | 11/12/2026, reiterada en la auditoría | Ninguna actividad compra producto terminado. La prueba de producción propia corre en cada corrida |
| Se pueden comprar insumos, material de implantación, reproductores, pollitos BB, alevines, maquinaria, materiales y servicios | 11/12/2026 | Maíz, soya y núcleo comprados para el alimento; pollitos, alevines, vientres lecheros y cerdas de plantel comprados |
| Cerdos en ciclo completo con vientres propios. No se compran lechones para engorde | Auditoría de cierre del 11/12/2026 | El engorde con lechón comprado (CEE y CEB) queda con tope cero en el optimizador |
| Dos hectáreas de tilapia como objetivo de diseño | 11/12/2026 | Estanques de 2 ha en el bajo en las tres implementaciones |
| Trabajo humano digno. No se automatiza para reemplazar trabajadores | Versión 10 | El trabajo es un objetivo del modelo y no un costo a eliminar |
| Bosque y áreas protegidas preservados | Versión 5.1, reiterada | Las actividades dentro del bosque quedan con tope cero. El sitio avícola ocupa 0,68 ha de bosque y queda condicionado a la autorización de desmonte |
| Galpones lejos de Lepanto y del seminario por el olor | Revisión 7.1 | Sitio sur-sudeste, a 583 m del seminario |
| Piso de 60 % del gasto anual | Versión 5.1, reiterado el 11/12/2026 | Indicador de cada implementación. Desde el 11/12/2026 se compara con el gasto de cada año |
| Población actual de 20 personas: 16 seminaristas y 4 padres | 11/12/2026 | Gasto actual de USD 99.000 por año |
| Ingreso de 8 seminaristas por año, formación de 9 años, 4 padres residentes y capacidad máxima de 100 residentes | 11/12/2026 | Régimen de 76 residentes desde 2034 y gasto de USD 376.200 por año. Reemplaza el gasto fijo de USD 495.000 del 9/12/2026, que queda como el gasto con la casa llena |
| USD 450 por persona y por mes durante 11 meses, con un mes de vacaciones | 9 y 11/12/2026 | USD 4.950 por persona y por año. Las vacaciones no son egresos |
| Los egresados no se quedan como padres residentes | 11/12/2026 | Cuatro padres durante todo el horizonte |
| Ningún producto queda sin destino | 11/12/2026 | Queso adicional, cría de terneros, venta por la red comercial, venta mayorista condicionada, mermas y transformación ajustada al destino. Sin cambios de escala, superficie, obra ni calendario |
| Huerta y frutales por especie, dentro de las superficies aprobadas | 11/12/2026 | Once hortalizas en sectores rotados en 0,23 ha y siete frutales con marco y curva propios. Cambian la composición, los parámetros y la inversión en plantas de los frutales; no cambian superficies, escalas ni calendarios |
| Suero de la quesería en la ración porcina | 11/12/2026 | Ración de mínimo costo con suero líquido en las categorías que lo admiten, limitada por el suero de cada mes. El ahorro es menor costo de la ración y no se factura |
| La leche no se vende cruda | 11/12/2026 | La norma ecuatoriana no permite su consumo directo |
| 25 personas de la Orden como trabajo sin costo | 8 y 9/12/2026 | 6.250 jornales por año sin costo monetario |
| Retiros, visitas y las 500 ha quedan fuera del plan | 8 y 9/12/2026 | No están en el modelo |
| Máxima ganancia sostenible y mínimo efectivo externo razonable, sin achicar el proyecto | 11/12/2026 | Las tres implementaciones llegan a la misma escala final |
| Sistema comercial profesional sin venta por pedidos individuales | 11/12/2026 | Comercio minorista independiente, institucional y gastronómico, mayoristas, locales propios con productos propios y venta en origen. Mezcla de canales por optimización con la producción fija. Las escalas productivas no cambian |
| Los locales propios venden solo productos propios | 11/12/2026 | No se compran productos para completar el surtido |
| No se reduce la explotación ni se agregan negocios | Versiones 13 y 13.2 | Las corridas fijan como piso el 97 % de la escala final de las actividades principales |

## Decisiones técnicas propuestas y aceptadas

| Decisión | Versión |
|---|---|
| Venta propia por pedidos en Pedro Pablo Gómez, Jipijapa, Paján y Puerto López | 12 y 13. Eliminada por la Orden el 11/12/2026 |
| Sitio de granjas sur-sudeste y segundo sitio porcino a ubicar en el bloque sur | 8 y 13.2 |
| Estanques de tilapia en el bajo, reservorios, pozos y cosecha de techos | 13.2 |
| Unidad avícola de 3.240 m² en tres galpones de 12 × 90 m | 13.2 |
| Presupuesto de galpón de USD 70 por m² de obra relevado por la Orden y USD 30 de equipo como referencia | 13.2 |
| Galpones de caña guadua con mano de obra propia como implementación B condicionada | 13.2 |
| Tres implementaciones del mismo proyecto con distinto efectivo externo. La opción sin límite de efectivo externo quedó retirada el 11/12/2026 | 13.2 |

## Alternativas estudiadas y descartadas

| Alternativa | Motivo |
|---|---|
| Sitio de granjas en el extremo norte | Casas alrededor (revisión 7.1) |
| Compra de producto terminado para revender | Decisión de producción propia (11/12/2026) |
| Engorde con lechón comprado | Decisión de ciclo completo con vientres propios (auditoría de cierre) |
| Actividades en el bosque de pendiente media | Preservación del bosque |
| Local propio dimensionado por consumidores equivalentes | Reemplazado el 11/12/2026 por locales con costo completo dentro del sistema comercial |
| Venta por pedidos individuales, reparto a domicilio y captación de hogares | Eliminada por la Orden el 11/12/2026 |
| Ponedoras comerciales, pollos con balanceado comprado, camión propio y venta de lechones | Estudiadas por el optimizador y no elegidas en ninguna implementación |

## Decisiones tomadas por iniciativa propia durante las versiones

| Decisión | Motivo | Estado |
|---|---|---|
| Jornal contratado de USD 25 por día | Costo formal del salario básico de 2026. La Orden había indicado USD 20 | Pendiente de confirmación de la Orden |
| Inversión de cada año cargada de enero a marzo desde 2028 | El cronograma de esos años tiene precisión anual. Es la convención prudente para el efectivo | Vigente. 2027 sigue el plan trimestral |
| Costos de operación completos desde el primer año de cada módulo | Los animales en crecimiento comen antes de venderse | Vigente |
| Precio de venta del cerdo al 85 % del relevado por kg de canal | Diferencia entre canal y cortes vendidos | Vigente, a validar con ventas |
| Ningún local propio abre en 2027 | El primer año se vende a comercios e instituciones y se prueban precio, rotación y recompra | Vigente |
| Participación alcanzable por canal y localidad, compra semanal por cliente, precio institucional y márgenes del comercio | Sin datos de compradores identificados. Se publican como hipótesis con su sensibilidad | A validar con las pruebas comerciales V1 y V9 |
| La implementación A conserva su nombre | Es la definición aprobada de su plan productivo. Con el sistema comercial profesional pide más efectivo externo que B y C | Pendiente de decisión de la Orden |
| Granja porcina comercial al 40 % el primer año | Supone cerdas compradas servidas: primeros cerdos terminados hacia el séptimo mes | Vigente desde la auditoría de cierre |
| Obra avícola pagada por secciones enteras de 360 m² | La obra no se hace por lote de pollitos | Vigente desde la auditoría de cierre |
| Queso de medio año en 2027 | La planta láctea se construye en el segundo semestre | Vigente desde la auditoría de cierre |
| Implementación recomendada con tope de USD 250.000 en el optimizador | Con USD 53.870 menos de efectivo externo el plan de tope USD 200.000 llega al 60 % tres años después | Vigente. La decisión final es de la Orden |

## Cambios de producción que dejó la reoptimización de la auditoría

| Cambio | Motivo | Estado |
|---|---|---|
| El chorizo fresco tipo cuencano sale de A, B y C, donde tenía 2 t por año | Con el precio relevado rinde menos que vender la carne fresca. Volver a incluirlo cuesta unos USD 2.855 por año de aporte en C | Pendiente de decisión de la Orden |
| Los cerdos terminados de régimen bajan de 1.580 a 1.520 por año | Dentro del piso de 97 % de la escala de referencia | Informado |

## Hipótesis y condiciones pendientes

Las validaciones V1 a V8 están en [validaciones.md](validaciones.md). Las principales son el precio y la demanda reales, la infiltración del bajo, el caudal de los pozos, la respuesta de Agrocalidad sobre el sitio avícola y la granja porcina comercial, la autorización de desmonte, el presupuesto de galpones y el inventario del guadual existente.
