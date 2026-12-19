# OnlineRetailII-IA-BI | Complementos E2/E3 (v0.3)

Prototipo académico para priorización mensual de clientes y asignación de recursos de fidelización. Fuente real: Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D (CC BY 4.0). Se conserva E1 sin modificar. Las tablas agregadas son adaptaciones; no se republica la capa plata detallada ni informes personales. No se incluye material del docente.

## Versión vigente para E2A
Usar únicamente la muestra V0.3. Los nombres con sufijo v02 del piloto y de la metodología E3 identifican componentes que siguen vigentes sin cambios. Consultar [control del corpus](gobernanza/control_pln.md). Durante la anotación abrir únicamente la plantilla individual y el protocolo.

## Anotaciones E2A · 19/12/2026
Los dos anotadores confirmaron las decisiones sobre 16 discrepancias. El archivo [pln_validacion_consenso.csv](datos/sinteticos/pln_validacion_consenso.csv) contiene los 200 casos de evaluación. Ejecutar `python scripts/verificar_consenso.py` para comprobarlos y `python scripts/comparar_anotaciones.py` para reproducir el acuerdo previo. El campo pending_rows de esa comparación cuenta discrepancias iniciales. Usar únicamente text como entrada del modelo y reservar topic y sentiment para la evaluación final. Ver el [protocolo](gobernanza/protocolo_anotacion.md).

## Ejecución
Instalar requirements.txt y ejecutar `python scripts/preparar_datos.py --out salida_local`. Descarga UCI y comprueba SHA-256 del XLSX; reproduce la proyección analítica necesaria de E1, no todas las 24 columnas de E1. Alternativamente `--e1-zip RUTA` utiliza el ZIP original de entrega (plata); esta ruta fue ejecutada con éxito. La reconstrucción local desde Excel original E1 se completó; las cinco tablas coinciden con las de plata E1 (rtol 1e-10 / atol 1e-8). Descarga UCI y ejecución Colab limpio pendientes. El notebook de preparación incluye descarga automática desde GitHub una vez publicado, con opción de fijar SHA de commit. No incluye entrenamiento de modelos, SHAP, optimización ni tablero definitivo.

`python scripts/generar_complementos.py` con la opción --regenerar-pln regenera solo el corpus. --regenerar-anomalias reproduce los escenarios de forma independiente (protege anotaciones existentes). Ejecutar python scripts/generar_piloto_v02.py para piloto estratificado y resumen. Los CSV ya generados están en datos/sinteticos. No requiere API de IA. No ejecutar sobre anotaciones humanas completadas sin respaldarlas.

## Reglas metodológicas
- La plata E1 contiene exclusión retrospectiva de 9 compras extremas; se recalcula la regla limitada a las 100 mayores compras exclusivamente con el prefijo al corte para evitar usar reversiones futuras. La etiqueta se calcula al cierre del horizonte de 90 días, sin usar datos posteriores. Es inactividad observada, no abandono contractual. La regla de deduplicación de E1 se conserva. La asignación de seudónimo usa el mapa histórico de E1 y no es predictor ni anonimización.
- RFM: 180 días; 30/11/2011 para descripción; población candidata a fidelización: compras elegibles durante el mes del corte. Train junio-noviembre 2010, validación marzo-abril 2011, prueba agosto 2011. Cortes intermedios solo monitoreo; noviembre 2011 para scoring, sin etiquetas maduras. No usar los cortes intermedios para ajustar el modelo.
- KPI semanal: importe positivo identificado antes de excluir reversiones retrospectivas. Se conserva columna comparadora E1. Semana sin registros no equivale necesariamente a cierre o fallo. Anomalías artificiales solo en validación/prueba. Un punto sin inyección no está certificado como normal.
- PLN: corpus sintético, no opiniones reales, no ligado a identificadores de clientes. Entrenamiento con etiquetas de intención, dos anotaciones completas y consenso confirmado. Familias semánticas de evaluación diferentes; textos basados en plantillas, no muestra poblacional.
- Parámetros económicos: propuestas hipotéticas revisables en GBP, no estimaciones de costos/márgenes. El piloto A/B es una demostración simulada, no evidencia de efecto real. Diseñar experimento prospectivo.
- El repositorio público contiene exclusivamente código, agregados, textos y escenarios artificiales, parámetros y documentación. Los datos individuales derivados solo se entregan al docente por canal restringido y se regeneran en el entorno de ejecución.

## Estado
Base E3 V02 conservada y contrastada con P_S3: cuatro perfiles de referencia (NO clusters K-means), piloto sintético heterogéneo, hipótesis y restricciones, plantillas vacías. Pendientes: prueba remota en Colab, validación de supuestos, modelos E2A/E2B, optimización y tablero E3. No se afirma que se hayan completado los entregables.

Ver gobernanza/metodologia_E3_v02.md para decisiones y límites.
