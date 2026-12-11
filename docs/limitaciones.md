# Limitaciones conocidas de la versión 13.2

## Del modelo y los datos

- El presupuesto de los galpones de caña guadua es una hipótesis. Solo el cemento tiene precio publicado. Por eso la implementación B queda condicionada a cotizaciones, al cálculo estructural y al inventario de caña, y las otras tres usan el presupuesto vigente de USD 70 por m² de obra y USD 30 por m² de equipo.
- La consulta a Agrocalidad sobre los numerales 13.1.3 de la Resolución 0286 y 6.1.3 de la Resolución 0287 no se envió. El texto está en la sección Diseño avícola y en las descargas.
- El sitio avícola del sur-sudeste ocupa 0,68 ha de bosque y unos 0,3 ha de camino. Necesita autorización de desmonte antes de cualquier obra.
- El relieve del bloque norte sale del levantamiento. El del bloque sur es una estimación a partir de FinnApp y la vista 3D lo marca con otra clase de certidumbre.
- Las 17 fotos con GPS de la obra de Lepanto caen entre 87 y 137 m fuera del lindero digitalizado. Puede ser la franja de 11 ha anexadas sin título o un corrimiento del lindero. Falta confirmarlo con una recorrida con GPS del tramo.
- El segundo sitio de cerdos es una zona de búsqueda de 700 m de radio. No es una ubicación.
- Lepanto tiene dos puntos de referencia en los archivos del proyecto, a 723 m y a 902 m de los galpones. Falta confirmar cuál corresponde a las viviendas.
- El modelo decide por año y carga la inversión de cada año en el primer trimestre. Por eso el pico de efectivo de las cuatro implementaciones cae en marzo.
- La caña de la plantación propia usada en las obras de 2031 y 2033 también figura como venta en el modelo. Son 680 cañas y menos del 0,2 % de las ventas. No se corrigió en esta versión.
- Los precios de venta y la demanda son supuestos del plan hasta la validación V1 con los primeros lotes.

## De la plataforma

- Las imágenes satelitales y el mapa de calles dependen de los servicios de Esri y OpenStreetMap. Sin conexión, el mapa muestra solo las capas del proyecto.
- El avance marcado en el plan de ejecución 2027 se guarda solo en el navegador de cada dispositivo.
- Los simuladores del navegador recalculan con el plan fijo de cada implementación. Un cambio de precios no reoptimiza el plan. Para eso hay que correr el modelo de nuevo.
