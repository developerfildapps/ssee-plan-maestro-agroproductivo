# Limitaciones conocidas de la versión 13.2 después de la auditoría de cierre

## Del modelo y los datos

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
- La Orden no informó la antigüedad de los 16 seminaristas actuales. El modelo los toma como dos cohortes de 8 que ingresaron en 2025 y 2026. La sección Evolución del seminario muestra la alternativa con los 16 repartidos en los nueve años de formación.
- La Orden no informó en qué mes ingresa y egresa cada cohorte. El modelo usa mayo.
- La leche que sobra va a queso adicional hasta 10 % sobre el volumen nominal de la planta láctea. Esa holgura es una hipótesis técnica a probar con una semana de operación.
- La venta del pollo que excede los pedidos en los años de crecimiento, las legumbres por pedidos y el maní en cáscara son proyecciones condicionadas a conseguir compradores (validación V9).
- Las mermas comerciales y el costo de acondicionamiento de hortalizas, fruta, plátano y legumbres son hipótesis con referencia, sin medición propia.
- Hortalizas, fruta y plátano tienen un precio por grupo porque la Orden no definió la composición de la huerta ni de los frutales.
- El suero de la quesería va a los cerdos, pero la dieta aprobada no lo descuenta: su ahorro de alimento no está en el modelo.

## De la plataforma

- Las imágenes satelitales y el mapa de calles dependen de los servicios de Esri y OpenStreetMap. Sin conexión, el mapa muestra solo las capas del proyecto.
- El avance marcado en el plan de ejecución 2027 se guarda solo en el navegador de cada dispositivo.
- Los simuladores del navegador recalculan con el plan fijo de cada implementación. Un cambio de precios no reoptimiza el plan. Para eso hay que correr el modelo de nuevo.
