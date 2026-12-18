# Control previo al modelado de opiniones sintéticas

En la [V0.2](https://github.com/LuisVZ1/OnlineRetailII-IA-BI/tree/35cdecd1d3f3df17bb586f045c8f62b2778b7b89), la revisión de 34 mensajes con el cierre «I would appreciate a clear response» encontró 21 sin una petición que lo justificara. El barrido por reglas señaló 717 de 3.000 mensajes para revisión. Esa cifra incluye 126 señales lingüísticas específicas y no constituye una tasa de error. Aunque los textos completos eran únicos, 918 de 1.600 mensajes de aplicación (57,4 %) reutilizaban una frase central del entrenamiento.

Antes de entrenar se regeneraron los 3.000 textos con identificadores aleatorios y se eliminaron los cierres añadidos de forma independiente. Se conservaron las frecuencias por partición, tema y polaridad previstos. Se usaron productos en plural y descripciones generales de defectos para evitar daños incompatibles con el material.

| Partición | Textos únicos | Patrones exclusivos |
|---|---:|---:|
| Entrenamiento | 1.200 | 96 |
| Evaluación | 200 | 48 |
| Aplicación | 1.600 | 96 |

En V0.3 cada mensaje contiene una sola frase central. Al sustituir el producto por un marcador y comparar los patrones en minúsculas, ninguno se repite entre particiones. La coincidencia exacta con entrenamiento en aplicación bajó a 0 de 1.600. Persiste similitud de vocabulario y estructura dentro de cada clase. Este control no mide la precisión del clasificador ni garantiza independencia semántica.

La evaluación requiere dos anotaciones independientes, acuerdo observado y kappa de Cohen por dimensión antes del consenso. La aplicación es ilustrativa. Las frecuencias sintéticas no representan opiniones de clientes de UCI.
