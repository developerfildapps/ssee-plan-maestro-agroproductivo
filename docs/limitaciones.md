# Limitaciones conocidas de la versión 18

## De la reoptimización (12/12/2026)

- El optimizador decide año por año. Mide la caja con el saldo anual y con una fracción del año para el primer trimestre. La simulación mensual mide el efectivo externo real. Cuando la simulación pasa el 95 % del tope, el optimizador se vuelve a resolver con un tope interno más bajo. La tabla de iteraciones está en la sección Reoptimización y propuestas.
- El optimizador entrega la mejor solución que encuentra en el tiempo dado. La brecha final de cada propuesta se publica. No se afirma que sea el óptimo global.
- Después del optimizador, una búsqueda local sobre la simulación mensual adelanta o posterga un año cada inversión. Solo acepta cambios que suben el valor actual del aporte, respetan el tope y pasan las pruebas de producción propia, agua y tierra. La búsqueda mejora el plan pero tampoco garantiza el óptimo global.
- La red se decide entre Pedro Pablo Gómez, Jipijapa, Paján y Puerto López. Portoviejo, Manta y Guayaquil quedan solo para mayoristas.
- Los locales propios pueden abrir en 2028, 2030, 2032, 2034 o 2036. La restricción a años pares acota la búsqueda.
- El reparto va con flete contratado. La compra de un camión propio se valuó con el plan fijo en dos fechas.
- El personal comercial es continuo en el optimizador, con medio puesto de holgura por categoría y por local. La simulación usa personas enteras.
- La venta anualizada a comercios e instituciones de cada localidad no baja de un año al siguiente. Sin esa regla el modelo abandonaba clientes al abrir un local.
- La huerta y los frutales van por un canal agregado en el optimizador. La simulación reparte esa producción entre comercios, instituciones y locales.
- El valor económico con el trabajo de la Orden a USD 25 el jornal es negativo en las tres propuestas. La rentabilidad monetaria es positiva porque ese trabajo no se paga en efectivo.
- El maíz de las raciones se compra casi entero: unos 260 t por año contra 6 a 9 t propias. El optimizador eligió usar la tierra plana y los jornales de la Orden en otras actividades.
- El suero de la quesería no entra en la ración en ninguna propuesta. Con 730 cerdos por año o menos el ahorro no cubre el manejo diario y el suero va a la compostera.
- La caña curada vendida pesa en el aporte. Sin comprador de caña el aporte de régimen de la propuesta recomendada baja unos USD 45.000 por año.
- El resultado depende del precio de venta. En la propuesta recomendada una baja de 2 % agota el tope de USD 300.000 y una baja de 1 % deja el aporte por debajo del 60 % del gasto. Las ampliaciones se deciden con las pruebas comerciales.
- El empleo pagado es de unos 7 puestos en régimen, casi todos comerciales. El trabajo de campo lo hace la Orden: unos 6.100 jornales por año.

## Heredadas de la versión 13.2

## Del modelo y los datos

- El presupuesto de los galpones de caña guadua es una hipótesis. Solo el cemento tiene precio publicado. Por eso la implementación B queda condicionada a cotizaciones, al cálculo estructural y al inventario de caña, y las otras usan el presupuesto de referencia de USD 70 por m² de obra relevado por la Orden y USD 30 por m² de equipo, sin cotización.
- La consulta a Agrocalidad sobre los numerales 13.1.3 de la Resolución 0286 y 6.1.3 de la Resolución 0287 no se envió. El texto está en la sección Diseño avícola y en las descargas.
- El sitio avícola del sur-sudeste ocupa 0,68 ha de bosque y unos 0,3 ha de camino. Necesita autorización de desmonte antes de cualquier obra.
- El relieve del bloque norte sale del levantamiento. El del bloque sur es una estimación a partir de FinnApp y la vista 3D lo marca con otra clase de certidumbre.
- El segundo sitio de cerdos es una zona de búsqueda de 700 m de radio. No es una ubicación.
- Lepanto tiene dos puntos de referencia en los archivos del proyecto, a 723 m y a 902 m de los galpones. Falta confirmar cuál corresponde a las viviendas.
- El modelo decide por año. En 2027 la inversión sigue el plan trimestral y la primera venta es en agosto. Desde 2028 carga la inversión de cada año en el primer trimestre: por eso el pico de efectivo cae en marzo.
- Las reglas de obra avícola por secciones enteras y de medio año de queso en 2027 se aplican al valuar cada plan. El optimizador eligió los planes sin esas reglas: un plan óptimo con ellas puede ser algo distinto.
- La granja porcina comercial rinde 40 % el primer año: supone cerdas compradas servidas. El traspatio no produce el año de su construcción.
- Los costos de operación de cada módulo se cargan completos desde el primer año.
- El jornal contratado es de USD 25 por día. La Orden había indicado USD 20 y falta su confirmación.
- La caña propia que va a la obra de los galpones de guadua se descuenta de la venta desde 2031. Cuando sale de la caña ya preservada, el preservado queda pagado dos veces: en la planta y en el presupuesto del galpón. Son unos USD 1.300 en 20 años en la implementación B, a favor de la prudencia.
- Las cañas de obra de 2027 a 2030 salen del guadual existente, que no está inventariado. El modelo no carga su compra.
- Los precios por canal y la capacidad de cada canal en cada localidad son supuestos del plan hasta las pruebas comerciales V1 y V9 con establecimientos reales. La participación alcanzable de la Orden es una hipótesis: con la mitad, el aporte de la implementación C cae a USD -4.451 por año; con 50 % más, sube a USD 223.066 y llega al 60 % del gasto en 2032.
- Los kilómetros por camino salen de la distancia en línea recta por 1,35. El costo del furgón refrigerado, el flete contratado, el alquiler de cada localidad y los equipos de los locales son estimaciones sin cotización.
- El modelo comercial decide cada año con el mercado maduro y opera con la rampa real de clientes. No optimiza los 20 años a la vez: un local podría convenir antes o después de lo que muestra el plan.
- La Orden no informó la antigüedad de los 16 seminaristas actuales. El modelo los toma como dos cohortes de 8 que ingresaron en 2025 y 2026. La sección Evolución del seminario muestra la alternativa con los 16 repartidos en los nueve años de formación.
- La Orden no informó en qué mes ingresa y egresa cada cohorte. El modelo usa mayo.
- La leche que sobra va a queso adicional hasta 10 % sobre el volumen nominal de la planta láctea. Esa holgura es una hipótesis técnica a probar con una semana de operación.
- La venta a mayoristas del pollo que la red todavía no coloca en los años de crecimiento, las legumbres y el maní en cáscara son proyecciones condicionadas a conseguir compradores (validación V9).
- Las mermas comerciales y el costo de acondicionamiento de cada especie de la huerta y de los frutales, del plátano y de las legumbres son hipótesis con referencia, sin medición propia.
- Rendimientos, marcos de plantación, coeficientes de trabajo y calendarios de la huerta y de los frutales son hipótesis de referencia para ladera con riego. Se ajustan con los registros de los dos primeros años.
- Pimiento, pepino, zapallo, berenjena, acelga, lechuga, cilantro, hierbas aromáticas y guanábana no tienen precio relevado y su precio al comercio es una hipótesis. Las demás especies parten de precios publicados del SIPA, de la prensa de Manabí o de la planilla de precios de la Orden.
- La demanda de la casa por especie y el consumo por persona que dimensiona el mercado de cada especie son supuestos del plan. Lo que la red comercial no coloca va a la compostera sin valor.
- Con las 0,23 ha aprobadas, la huerta de la implementación C cubre en régimen unos 57 % de los kilos de hortalizas que necesita la casa y los frutales unos 77 % de la fruta. La estación de lluvias limita el tomate de enero a marzo y la cebolla y el camote se guardan poco tiempo.
- Los archivos del proyecto no registran conteo ni ubicación de aguacates, naranjos ni limoneros existentes. El plan compra todas las plantas. El inventario de la validación V11 reduce la compra y adelanta la cosecha.
- La composición del suero propio no está medida. El modelo usa la del suero dulce líquido de referencia de Iowa State y un tope del 25 % de la materia seca de la ración. La validación V10 analiza el suero y el consumo de los cerdos antes del primer año de uso.
- El reparto mensual de la leche, de 85 % a 120 % del promedio, es una hipótesis.
- El suero entra en la ración desde el año en que su ahorro cubre el manejo y los jornales: 2032 en B y C y 2038 en A. Antes va a la compostera.

## De la plataforma

- Las imágenes satelitales y el mapa de calles dependen de los servicios de Esri y OpenStreetMap. Sin conexión, el mapa muestra solo las capas del proyecto.
- El avance marcado en el plan de ejecución 2027 se guarda solo en el navegador de cada dispositivo.
- Los simuladores del navegador recalculan con el plan fijo de cada implementación. Un cambio de precios no reoptimiza el plan. Para eso hay que correr el modelo de nuevo.
