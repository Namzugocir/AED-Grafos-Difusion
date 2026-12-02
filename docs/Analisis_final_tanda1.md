# AED — v0.8, tanda 1: eficiencia, rendimiento marginal y velocidad

Fecha: 1 de diciembre de 2026. Fuente: CSV de referencia v0.5 y v0.7, reproducidos por el alumno en Windows. Las figuras y las tablas se regeneran con `scripts/graficas_difusion.py`. No se modifican los simuladores C++ ni se generan nuevas cascadas en esta tanda. Se reanalizan las 48.000 filas de influencia y los subconjuntos de difusión híbrida necesarios para cada comparación.

## Método

- Factor relativo = media de alcance de la estrategia / media de alcance aleatorio, con igual red, p y k. No se promedian cocientes por realización. Se incluyen las semillas en el alcance. Junto al factor se conservan usuarios medios, porcentaje de la red y diferencia en puntos porcentuales.
- IC aproximado 95% del factor: bootstrap percentil pareado con 4.000 remuestreos de las 200 filas conjuntas de cada configuración, NumPy RNG semilla 802026. Condicionado a los conjuntos seleccionados y a la red, no incluye incertidumbre del entrenamiento o muestreo de redes; sin corrección por comparaciones múltiples. El máximo observado se presenta descriptivamente, no como efecto general.
- Rendimiento marginal = (alcance(k2) − alcance(k1))/(k2 − k1), emparejando realizaciones y conservando prefijos de selección. Se verificó monotonía de las cascadas por presupuesto. Los intervalos de k no tienen igual longitud; se normalizan por semillas adicionales. No se presupone que todo incremento marginal sea decreciente: en diversificación Facebook p=10% el tramo 5→10 es superior al 1→5.
- Horizonte finito: para origen aleatorio, p=1,5,10,20,50%, se comparan las estrategias temporales temprana y tardía a t=3,5,10,20 y al final, manteniendo destinos, aceptación, arcos y origen. Se conserva el último alcance si la cascada ya terminó. IC normal pareado aproximado 95% sobre la diferencia. Se verificó dominancia temprana para todos los horizontes calculados y diferencia final exactamente nula en cada realización. No es una nueva simulación con decaimiento.

## Resultados principales

| Red | p | k | Estrategia | Media azar | Media estratégica | Factor | IC 95% factor |
|---|---:|---:|---|---:|---:|---:|---|
| Facebook | 1% | 1 | grado | 14,150 | 74,365 | 5,26 | [3,55;8,97] |
| Facebook | 1% | 1 | voraz | 14,150 | 143,190 | 10,12 | [6,88;17,27] |
| Facebook | 1% | 5 | grado | 53,000 | 240,875 | 4,54 | [3,80;5,66] |
| Facebook | 1% | 5 | voraz | 53,000 | 268,905 | 5,07 | [4,25;6,28] |
| Facebook | 1% | 10 | grado | 99,350 | 310,260 | 3,12 | [2,76;3,57] |
| Email | 1% | 1 | grado | 1,645 | 7,200 | 4,38 | [3,53;5,35] |
| Email | 1% | 5 | grado | 8,300 | 26,715 | 3,22 | [2,92;3,54] |

El mayor cociente observado (10,12×) equivale al 3,55% frente al 0,35% de la red Facebook (+3,19 pp); no implica viralización masiva. Los factores se aproximan a 1 en muchas configuraciones con p y k elevados. Para una semilla de grado saliente d, todos los vecinos susceptibles y transmisiones independientes, la probabilidad de superar la primera ronda es 1−(1−p)^d; explica parte del valor del grado a p bajo, pero no predice la propagación posterior. Con p=10% en Facebook, grado aporta 10,64 usuarios por semilla adicional de k=1 a 5 y cero en los dos tramos siguientes; diversificada aporta 10,64, 21,08 y 0,93; voraz 35,04, 2,87 y 1,13. No afirmar que grado siempre sea inferior ni que el voraz sea óptimo global. El valor de la diversidad depende de la topología y de la cobertura marginal; no se han medido comunidades ni audiencias comerciales explícitas.

Con p=10% y origen aleatorio, diferencia temprana−tardía en pp:

| Horizonte | Facebook | Email |
|---|---:|---:|
| 3 | 7,656 | 11,928 |
| 5 | 31,535 | 31,799 |
| 10 | 9,964 | 0,812 |
| 20 | 0,047 | 0,000 |
| final | 0 | 0 |

En ronda 5, IC 95% [29,92;33,15] Facebook y [28,34;35,26] Email. Facebook: 43,44% temprana frente a 11,90% tardía (3,65×), final 73,56% ambas. El resultado demuestra que un horizonte finito cambia la evaluación de utilidad sin modificar la dinámica; no implica que adelantar una publicación aumente universalmente su rendimiento a largo plazo. Las rondas no equivalen a unidades de tiempo reales.

## Interpretación y transferencia a escenarios reales

1. Semillas estratégicas: potencial para campañas informativas con capacidad de difusión reducida o pocos recursos; habría que estimar probabilidades por enlace, coste de cada colaborador, solapamiento de audiencias y conversiones. La selección por grado es un baseline barato, no una recomendación universal. El coste computacional se estudiará con mediciones repetidas y desglose de precomputación, selección y evaluación.
2. Tiempo y atención: una alerta, evento o tendencia con plazo puede beneficiarse del alcance temprano. Una extensión distinta del truncamiento es p_uv(t)=p_uv(0) exp(−lambda*t), con lambda calibrado o sometido a sensibilidad. Se requeriría simular activaciones temporalmente y mantener sorteos emparejados. No se ha medido lambda, no hay conversión de rondas a horas y no se ha ejecutado esta extensión.
3. Recomendaciones: E4 aporta evidencia offline sobre preferencias observadas en Kuaishou; popularidad obtiene la mayor precisión y afinidad ponderada más cobertura con pequeña pérdida de precisión. Puede orientar comparaciones de ranking, diversidad y exposición de contenidos de baja popularidad. No identifica la propensión real de compartir ni mide el efecto causal de recomendar.
4. Retroalimentación: E5 muestra una regla concreta de asignación por éxito inicial que puede aumentar brecha y reducir suma de alcances; no representa todos los recomendadores. Un escenario más realista podría incorporar interés usuario-contenido, retención, satisfacción, novedad, presupuesto de impresiones por usuario, competencia y exploración. Comparar asignación por tasa de respuesta normalizada por impresiones, incertidumbre y cobertura marginal frente a cuota por éxito bruto. No confundir alcance, impresión, consumo y retransmisión.
5. Fuentes externas de contextualización (consultadas 1 diciembre 2026): TikTok describe señales de interacciones y visualización, e indica en su explicación pública que número de seguidores y éxito previo no son factores directos del recomendador (https://newsroom.tiktok.com/for-you-feed-spain?lang=es ; https://newsroom.tiktok.com/how-tik-tok-recommends-video-for-you?lang=en-MY). YouTube explica señales de historial, respuesta a recomendaciones, duración de visualización, satisfacción y factores externos en Shorts (https://support.google.com/youtube/answer/11914225?co=YOUTUBE._YTVideoType%3Dshorts&hl=en ; https://support.google.com/youtube/answer/16089387?hl=en ; https://support.google.com/youtube/answer/141805?hl=en). No revelan pesos ni una regla de impulsar automáticamente por velocidad inicial; el horario de publicación no se conoce como determinante del rendimiento a largo plazo según la ayuda pública de YouTube (https://support.google.com/youtube/answer/16533387). La literatura de maximización de influencia con plazos y retrasos proporciona un antecedente académico para la extensión temporal (https://ojs.aaai.org/index.php/AAAI/article/view/8204). Estas fuentes contextualizan, no validan nuestros parámetros ni las magnitudes de los experimentos.

## Inventario de figuras

Todas PNG a 300 ppp y SVG vectorial, en `results/figuras/tanda1`. Las figuras tienen identificadores de trabajo, no numeración definitiva de memoria. Paleta estable y marcadores por estrategia; la primera usa ejes logarítmicos para comparar factores (incluido 1×). Las tablas incluyen intervalos aunque F01 no dibuja todas las bandas para evitar saturación. F05 incluye barras de error, intervalos Monte Carlo aproximados. F02 muestra escalas verticales propias por panel, y F03 usuarios (no porcentajes) para visualizar valor marginal por red.

| Figura | Contenido | Uso previsto |
|---|---|---|
| F01 | Eficiencia relativa, dos redes y cuatro k | Resultado central, posiblemente dividir en dos para legibilidad en A4 |
| F02 | Alcance absoluto p=1 y 5% | Complemento indispensable para F01 |
| F03 | Rendimiento marginal p=10% | Redundancia y presupuesto |
| F04 | Curvas completas de 0 a 20 rondas, p=10% | Efecto temporal |
| F05 | Diferencia temprana/tardía con IC por horizonte y p | Aplicación a plazos limitados |

Tablas: `tabla_eficiencia_relativa.csv` (240 filas), `tabla_rendimiento_marginal.csv` (180), `tabla_horizonte_temporal.csv` (50). Regeneración local y referencia en Linux: tablas idénticas. Las imágenes pueden variar ligeramente por fuentes y renderizado entre sistemas. La visualización es un paso auxiliar en Python; no sustituye algoritmos C++.

## Siguientes tandas

2. Estructura, centralidad y coste computacional: medir repeticiones, mediana/dispersión, distinguir coste previo y coste marginal por selección. 3. Recomendación, calidad, diversidad, cuotas y desigualdad; incluir incertidumbre. 4. Síntesis y aplicaciones, sensibilidad temporal opcional y acotada (no imprescindible para entrega); H6 no evaluada. 5. Diagramas de algoritmos y selección de figuras para memoria. Antes del PDF revisar requisitos, bibliografía y contribuciones reales del segundo integrante. No convertir hipótesis externas en resultados demostrados.
