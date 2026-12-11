# -*- coding: utf-8 -*-
"""Base central de parámetros de la versión 9 (10/12/2026). Fuente única: el modelo v9 y los documentos leen de acá.
Cada registro: clave, concepto, unidad, valores (conservador, central, optimizado), clase de certidumbre, fuente, fecha, lugar, nota.
Clases: OFICIAL estadística oficial; TECNICA referencia técnica documentada; PUBLICADO precio comercial publicado; HISTORICO referencia histórica;
RELEVADO relevamiento local de la Orden; PRESUP estimación presupuestaria; HIPOTESIS hipótesis pendiente de validación; DEFINICION definición de la Orden."""
import json
LB = 0.45359237
def r(clave, concepto, unidad, con, cen, opt, clase, fuente, fecha, lugar, nota=''):
    return dict(clave=clave, concepto=concepto, unidad=unidad, con=con, cen=cen, opt=opt, clase=clase, fuente=fuente, fecha=fecha, lugar=lugar, nota=nota)
V = 'Validación comercial y productiva pasada por la Orden'
P = [
 # ---- demanda por 1.000 consumidores equivalentes
 r('q_pollo', 'Pollo por 1.000 consumidores equivalentes', 'kg/año', 26000, 30000, 32000, 'OFICIAL', V + '; Ministerio de Agricultura 28 kg por persona, referencias sectoriales 31 a 32 kg', '2025-2026', 'Ecuador'),
 r('q_cerdo_total', 'Cerdo por 1.000 consumidores equivalentes, incluye el cerdo de los chacinados', 'kg/año', 10000, 12000, 12000, 'TECNICA', V + '; Asociación de Porcicultores, 12 kg por persona', '2026', 'Ecuador', 'El optimizado de 14.000 kg no tiene respaldo y no se usa'),
 r('q_chac', 'Chacinados por 1.000 consumidores equivalentes', 'kg/año', 1000, 2000, 2000, 'HIPOTESIS', V, '2026-12-10', 'Sin dato local', 'El optimizado de 3.000 kg no se usa'),
 r('q_queso', 'Queso fresco por 1.000 consumidores equivalentes', 'lb/año', 8000, 12000, 12000, 'HIPOTESIS', V, '2026-12-10', 'Sin dato local', 'El optimizado de 15.000 lb no se usa'),
 r('q_tilapia', 'Tilapia por 1.000 consumidores equivalentes', 'kg/año', 1500, 3000, 3000, 'HIPOTESIS', V, '2026-12-10', 'Sin dato local', 'El optimizado de 4.000 kg no se usa'),
 r('cerdo_por_chac', 'Canal de cerdo por kg de chacinado', 'kg/kg', 1.2, 1.2, 1.2, 'PRESUP', 'Modelo v6', '2026-12-09', 'Proyecto'),
 # ---- técnicos
 r('pollo_kg', 'Peso faenado por pollo', 'kg', 1.8, 1.8, 1.8, 'TECNICA', V, '2026-12-10', 'Ecuador'),
 r('pollo_mort', 'Mortalidad de pollos', 'fracción', 0.05, 0.05, 0.05, 'TECNICA', V, '2026-12-10', 'Ecuador'),
 r('jor_pollos', 'Jornales por 100 pollos, granja y faena', 'jornales', 4, 3, 3, 'HIPOTESIS', V, '2026-12-10', 'Sin cronometraje', 'El optimizado de 2 no tiene respaldo y no se usa'),
 r('jor_cerdos', 'Jornales por 10 cerdos de ciclo completo', 'jornales', 19.5, 16.25, 16.25, 'HIPOTESIS', V + '; 15, 12,5 y 12,5 de engorde más 30 % por cerdas y maternidad (supuesto)', '2026-12-10', 'Sin cronometraje', 'El optimizado de 8 no se usa'),
 r('til_rinde', 'Tilapia cosechada por hectárea de espejo', 'kg/ha/año', 4000, 6000, 6000, 'TECNICA', V + '; FAO, sistemas semiintensivos', '2026-12-10', 'General', 'El optimizado de 10.000 kg pide aireación sin presupuestar y no se usa'),
 r('til_fcr', 'Conversión de alimento de la tilapia', 'kg/kg', 1.9, 1.6, 1.4, 'TECNICA', V, '2026-12-10', 'General'),
 r('til_comercial', 'Peso comercial sobre peso vivo de tilapia entera eviscerada', 'fracción', 0.90, 0.90, 0.90, 'PRESUP', 'Supuesto del modelo', '2026-12-10', 'Proyecto'),
 r('leche', 'Leche por vaca en ordeño', 'L/día', 4.5, 6.0, 8.0, 'OFICIAL', 'ESPAC 2024 del INEC para la Costa (4,5), vía Expreso; central y optimizado de ' + V, '2024-2026', 'Costa de Ecuador', 'La validación atribuye 4,2 a la ESPAC 2025, sin verificar'),
 r('leche_por_kg_queso', 'Leche por kg de queso fresco', 'L/kg', 8, 8, 8, 'TECNICA', V, '2026-12-10', 'General'),
 r('gua_canas', 'Cañas cosechadas por hectárea de guadual maduro en ribera', 'cañas/ha/año', 800, 1000, 1200, 'TECNICA', V + '; INBAR, 800 a 1.200 culmos', '2026-12-10', 'Costa de Ecuador y Perú'),
 r('gua_aprov', 'Aprovechamiento comercial de la caña', 'fracción', 0.80, 0.85, 0.90, 'HIPOTESIS', V, '2026-12-10', 'Sin dato local'),
 # ---- precios y costos
 r('p_canap', 'Caña guadua curada', 'USD/caña', 3.50, 5.00, 7.00, 'HIPOTESIS', V + '; relevado de la Orden USD 7,00; histórico USD 7,50 a 8 en bodegas de otras provincias', '2026-12-10', 'Manabí', 'Sin comprador comprometido'),
 r('p_nucleo', 'Núcleo vitamínico y mineral', 'USD/kg', 3.00, 2.50, 1.75, 'HISTORICO', V + '; lista TADEC de enero de 2025, USD 2,09 a 2,58', '2025-01', 'Ecuador'),
 r('jornal', 'Jornal contratado', 'USD/día', 30, 25, 20, 'PRESUP', V + '; la Orden definió USD 20; un trabajador formal con salario básico de USD 482 cuesta USD 7.933 por año', '2026', 'Ecuador'),
 r('pv_costo', 'Costo anual de un punto de venta por 1.000 consumidores equivalentes', 'USD/año', 32000, 27600, 24200, 'PRESUP', V, '2026-12-10', 'Jipijapa y Paján', 'Alquiler sin anuncio verificable'),
 r('planta_balanceado', 'Planta de balanceado de 300 a 500 kg por hora', 'USD', 25000, 18000, 15000, 'PUBLICADO', V + '; contratación pública de Tungurahua 2026, USD 15.907 de equipos (sin verificar)', '2026', 'Ecuador'),
 r('sala_despiece', 'Sala de despiece y chacinados', 'USD', 25000, 20000, 15000, 'PRESUP', V, '2026-12-10', 'Ecuador'),
 r('planta_lactea', 'Planta láctea de 200 a 300 litros por lote', 'USD', 25000, 20000, 15000, 'PRESUP', V, '2026-12-10', 'Ecuador'),
 r('planta_preservado', 'Planta de preservado de guadua', 'USD', 22000, 15000, 12000, 'PRESUP', V, '2026-12-10', 'Ecuador'),
 r('contingencia', 'Contingencia sobre las cuatro plantas', 'fracción', 0.15, 0.15, 0.15, 'PRESUP', V, '2026-12-10', 'Proyecto'),
]
# ---- niveles de precio al público, USD por libra (independientes de la columna técnica)
PRECIOS = dict(
 est=dict(n='Estrés: extremo inferior de la referencia', pollo=1.17, cerdo=1.56, chac=1.45, queso=2.10, tilapia=1.60, clase='PUBLICADO parcial',
          fuente='Validación; la lista de Carnicería Del Gringo (Guayaquil, Babahoyo y Montalvo, 5/12/2026) solo muestra cortes de cerdo de USD 1,56 a 1,85, pechuga a USD 1,76 y caderas a USD 1,11'),
 ref=dict(n='Referencia de carnicería de ciudad', pollo=1.25, cerdo=1.90, chac=2.00, queso=2.10, tilapia=1.80, clase='PUBLICADO parcial',
          fuente='Validación; pollo de USD 1,15 a 1,40 en mercados de Guayaquil (Expreso, agosto de 2026); chacinados, queso y tilapia sin verificar'),
 med=dict(n='Intermedio entre la referencia y el relevado local', pollo=1.475, cerdo=2.075, chac=3.50, queso=2.55, tilapia=2.26, clase='HIPOTESIS', fuente='Promedio de los dos niveles'),
 loc=dict(n='Relevado local de la Orden', pollo=1.70, cerdo=2.25, chac=5.00, queso=3.00, tilapia=6.00*LB, clase='RELEVADO', fuente='Planilla OSE Precios del 10/12/2026; cerdo USD 2,00 a 2,50'),
)
if __name__ == '__main__':
    json.dump(dict(parametros=P, precios=PRECIOS), open('/home/claude/v9/params9.json', 'w'), indent=1, ensure_ascii=False); print(len(P), 'parámetros')
