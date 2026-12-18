# Anotación humana de textos sintéticos (pendiente)

1. Cada integrante recibe su CSV `pln_validacion_anotador_1.csv` o `pln_validacion_anotador_2.csv`. No abrir `pln_corpus.csv`, las etiquetas de generación ni las predicciones durante la anotación.
2. Clasificar cada texto en un tema principal: quality, billing, delivery, returns, availability, price, service, general; sentimiento: negative, positive, neutral. Si contiene varios temas, elegir el motivo principal; registrar ambigüedad en notes. Considerar negación, ironía y contexto.
3. Comparar anotaciones por text_id; calcular acuerdo simple y kappa de Cohen para ambas dimensiones; resolver desacuerdos por consenso documentado. Rellenar `pln_validacion_consenso.csv` solo después de la revisión real.
4. Entrenar únicamente con pln_entrenamiento.csv (etiquetas de generación). Evaluar métodos contra consenso humano sin reajustar con la muestra de evaluación.
5. El corpus es artificial, equilibrado por construcción y de diversidad limitada. Los resultados solo evalúan el escenario sintético, no el comportamiento real de los clientes. No usar estas opiniones en modelos de abandono ni presentarlas como prevalencias reales.
