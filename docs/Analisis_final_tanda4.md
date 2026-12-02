# v0.8 — Tanda 4: sensibilidad, horizonte temporal y aplicaciones

## Objetivos y diseño

Se amplía el modelo de cascada independiente sobre Facebook (4039 vértices) y Email-Eu-core (1005), sin mezclar identidades con KuaiRec. Los experimentos anteriores se conservan. Se distinguen dos experimentos complementarios: (A) difusión híbrida con decaimiento y aceptación variable; (B) optimización del alcance temprano en el modelo estático. No se combinan ambos factores en B. No se usa un modelo comercial ni se calibra con tiempos de exposición reales.

A: p inicial 5, 10, 20%; semivida h=3,10 rondas o constante (h=0 en los CSV); q=10,50,90%; origen uniforme; 20 destinatarios uniformes distintos entre sí y del origen; recomendaciones todas en ronda 1 o ronda 5; control orgánico sin exposiciones por p y h. 200 realizaciones por configuración. 2 redes × 3 p × 3 h × (1+2×3) × 200 = 25.200 cascadas. Los mismos escenarios se usan dentro de una red para las comparaciones: semillas 84026 (arcos), 84027 (origen/destinatarios), 84028 (aceptación). Los generadores se reinician para cada p. Un sorteo entero uniforme [0,9999] fijo por arco orientado; umbral entero floor(100*p_pct*2^(-(t-1)/h)). Para h=0, 100*p_pct constante. El fichero de umbrales contiene 201 valores por combinación p/h, t=1..200 y cero al final, precomputados para reproducibilidad sin diferencias de punto flotante entre compiladores. Se propaga desde el frente anterior y luego se procesan exposiciones de esa ronda. Cada usuario se activa una sola vez; una exposición redundante consume presupuesto. q se mantiene constante con la edad para aislar el decaimiento de retransmisión, no de aceptación. Las rondas no equivalen a unidades temporales reales. Los resultados son alcances acumulados, no usuarios simultáneamente interesados. Se registran alcance final, ronda 3, 5 y 10, activaciones externas, redundancias e intentos. El caso constante utiliza nuevas semillas y escenarios, por lo que las medias no tienen por qué coincidir con v0.7.

B: mismo pool de v0.5 (101 candidatos Facebook, 78 Email), p=5,10,20%, 64 escenarios de entrenamiento y 200 independientes de evaluación por p y red. Semillas 85026, 85027, 85028 (azar para semillas de evaluación), pool con la semilla v0.5. Cinco estrategias: grado, diversificada, aleatoria, voraz a ronda 3 y voraz final. k=5,10,20 prefijos de una misma selección ordenada de longitud 20. 2×3×3×5×200=18.000 cascadas de evaluación. En cada red activa se calculan por BFS de cada candidato dos bitsets: vértices a distancia <=3 y vértices alcanzables sin límite. Para múltiples semillas la cobertura al horizonte es la unión de los bitsets individuales, porque la distancia multiorigen es el mínimo de las distancias individuales. Se reutiliza vorazCobertura, maximizando en cada paso la suma de ganancias marginales sobre los escenarios de entrenamiento. La evaluación se hace con escenarios nuevos. No se garantiza óptimo global ni se vuelve a entrenar para cada k. Coste del precálculo O(RC(V+E)), selección O(kCR ceil(V/64)), almacenamiento doble de bitsets O(RC ceil(V/64)); no se han medido tiempos específicos de esta extensión. El experimento A conserva el coste O(V+E+B+T) por cascada con B exposiciones ordenadas de antemano y T rondas procesadas, incluidas esperas a exposiciones futuras; los sorteos por escenario cuestan O(E+V). En el protocolo todos los eventos externos ocurren en una única ronda.

## Resultados principales

A: p inicial 10%, q=50%, alcance medio final en %.

| Red | Semivida | Temprana | Tardía | Diferencia (pp) | IC 95% pareado |
|---|---|---:|---:|---:|---|
| Facebook | Constante | 73,1238 | 73,1238 | 0 | [0;0] |
| Facebook | 10 | 61,0348 | 54,0787 | 6,9561 | [6,4586;7,4535] |
| Facebook | 3 | 34,4364 | 15,3523 | 19,0841 | [18,0171;20,1510] |
| Email | Constante | 66,0587 | 66,0587 | 0 | [0;0] |
| Email | 10 | 59,4398 | 54,5801 | 4,8597 | [4,3068;5,4126] |
| Email | 3 | 39,4378 | 21,1244 | 18,3134 | [16,4772;20,1496] |

Con p=10%, h=3, la sensibilidad a q es:

| Red | Orgánica | q10 temprana/tardía | q50 temprana/tardía | q90 temprana/tardía |
|---|---:|---:|---:|---:|
| Facebook | 10,77 | 18,73 / 11,79 | 34,44 / 15,35 | 40,84 / 18,10 |
| Email | 18,12 | 27,17 / 18,83 | 39,44 / 21,12 | 43,43 / 23,48 |

La ventaja máxima observada entre las 54 comparaciones es 22,74 pp en Facebook, p=10%, h=3, q=90%, IC [21,73;23,75]. No afirmar que h menor siempre implica diferencia mayor: la interacción con p y q puede cambiar el resultado (p=5%, q=10% Facebook: ventaja h=10 5,0 pp frente a h=3 2,2 pp). Se comprueba alcance temprano >= tardío en cada escenario, y alcance final igual sin decaimiento, en cada escenario. Dado umbral no creciente y sorteos acoplados, adelantar activaciones permite recorrer los mismos caminos como mínimo tan pronto; por inducción sobre la ronda, el tiempo de activación temprano no supera el tardío. No es una prueba de cómo opera una plataforma. Se debe distinguir la edad global de publicación de la pérdida de interés individual después de recibir contenido.

B: p=10%, k=10, porcentajes de alcance en ronda 3 / final.

| Estrategia | Facebook | Email |
|---|---:|---:|
| Aleatoria | 23,32 / 73,23 | 38,90 / 65,98 |
| Grado | 57,49 / 73,12 | 60,71 / 65,63 |
| Diversificada | 62,19 / 75,68 | 59,90 / 65,78 |
| Voraz ronda 3 | 62,61 / 75,38 | 60,92 / 65,77 |
| Voraz final | 12,34 / 75,53 | 20,00 / 66,67 |

Voraz ronda 3 frente a voraz final: diferencia en ronda 3 +50,27 pp [49,89;50,64] Facebook y +40,92 pp [40,10;41,75] Email. Diferencia final −0,15 pp [−0,78;0,47] Facebook y −0,91 pp [−0,93;−0,89] Email. En las 18 configuraciones (2 redes × 3 p × 3 k), las diferencias a ronda 3 favorecen al voraz temporal con IC que excluye 0; el alcance final medio favorece al voraz final en las 18, con IC que excluye 0 en 17. El voraz temporal no es necesariamente mejor que grado o diversificada (en el ejemplo, la mejora en Facebook frente a diversificada es pequeña). No se concluye significación de esas últimas diferencias sin contrastes específicos. Los IC son normales pareados, 1,96 s_d/sqrt(200), no corregidos por multiplicidad, condicionales a las redes y las selecciones entrenadas. No cuantifican incertidumbre sobre parámetros reales ni sobre otros entrenamientos. No se calibran p, q, h con observaciones comerciales.

## Síntesis aplicada y decisiones para la memoria final

- La selección inicial puede multiplicar el alcance cuando p es bajo (v0.5/tanda 1: hasta 10,12× en Facebook con una semilla y p=1%, pero el alcance pasa de 0,35% a 3,55%). Incluir factor y absoluto; no confundir difusión con conversiones ni prometer viralidad.
- Diversificar puede reducir redundancia a coste reducido; en Facebook con p=10%, k=20 obtiene 93% de la mejora del voraz respecto a grado con un coste 66 veces menor (tanda 2; referencia Linux, candidatos preparados). No extrapolar tiempos a millones de usuarios.
- El tiempo debe entrar explícitamente en la función objetivo. En redes estáticas adelantar exposiciones cambia velocidad, no alcance final; con decaimiento puede cambiar ambos. Para alertas o contenido de vigencia limitada, optimizar alcance a un plazo es una hipótesis de diseño. Para campañas de larga vida, considerar alcance final y coste.
- La recomendación ponderada de KuaiRec obtiene 83,56% de precisión@10 y 393 vídeos distintos frente a 85,29% y 102 de popularidad (v0.6/tanda 3). La afinidad binaria reduce concentración, pero no resuelve los deciles inferiores. La cobertura no equivale a diversidad temática o equidad entre creadores. Los candidatos y evaluación son pares reservados observados y no una predicción temporal.
- Premiar exclusivamente el éxito inicial puede agrandar la brecha y reducir la suma de alcances bajo el reparto 15/5 frente a 10/10 (v0.7/tanda 3), por redundancia y rendimientos decrecientes. No se generaliza a todo recomendador adaptativo. Una plataforma puede combinar retención, satisfacción, novedad, diversidad y probabilidad incremental de exposición; sus reglas y pesos son desconocidos. No se demuestra causalidad comercial. Posibles experimentos posteriores: aleatorizar momento de exposición y política de asignación, controlar calidad/antigüedad, medir alcance único, satisfacción, retorno, diversidad y costes; usar tasas heterogéneas p_uv(t), q_uv(t), señales observables y validación temporal. Una alternativa de objetivo multiobjetivo sería maximizar w*alcance a H + (1-w)*alcance final bajo un presupuesto, o penalizar coste y concentración. No se implementa una política multiobjetivo ni se ajustan coeficientes reales.
- H1: respaldo parcial (centralidades diferentes y su utilidad depende de objetivo); H2: respaldo condicional a configuración (no siempre gana diversificación); H3: respaldo dentro del modelo de aristas (comparación dirigida/proyección); H4: afinidad supera azar, no popularidad en precisión agregada; H5: depende de política de exposición, con decaimiento importa el momento y asignación adaptativa puede amplificar desigualdad; H6 (categorías) queda no evaluada como ampliación opcional, no se presenta como conclusión.

## Reproducibilidad y figuras

Compilar `make all test` (Windows `mingw32-make all test`). El nuevo ejecutable `sensibilidad --test` verifica cuatro casos de cadena y 100 grafos sintéticos: equivalencia de curvas y contadores con `propagarHibrida` a probabilidad constante y cobertura de bitsets con BFS individual. Regresión de siete baterías anteriores superada en Linux, compilación del nuevo módulo sin avisos tras corregir advertencias de temporales. `python scripts/ejecutar_sensibilidad.py` produce tres CSV por red con sufijo `_local`; usa rankings locales de v0.5. `python scripts/comparar_sensibilidad.py` compara exactamente los seis CSV normalizando saltos de línea. Segunda ejecución real Linux con los rankings de referencia copiados como locales: seis CSV coincidentes. `python scripts/graficas_sensibilidad.py` comprueba cardinalidades, unicidad de escenarios, presupuesto, monotonía de alcances, pool de candidatos, igualdad sin decaimiento y pares temprano/tardío, genera cuatro figuras y cuatro tablas; modo `--referencia` usa ficheros sin sufijo; tablas idénticas byte a byte con los mismos datos. Figuras PNG 300 ppp y SVG en `results/figuras/tanda4`. Referencias numéricas en `results/referencia_tanda4`.

- F18: alcance final por semivida, p=10%, q=50%.
- F19: sensibilidad de alcance a q, p=10%, h=3.
- F20: alcance en ronda 3 y final por objetivo de selección, p=10%, k=10.
- F21: mapa de calor de ventaja temprana para p, q y h en ambas redes.

No se necesitan nuevas dependencias. Se acumulan 140.200 cascadas de evaluación (97.000 previas + 43.200 nuevas), sin contar entrenamiento ni benchmarking; 112.880 recomendaciones de KuaiRec aparte. 21 figuras experimentales hasta la tanda 4. La tanda 5 seleccionará figuras, diagramas, nomenclatura, revisión de afirmaciones y alcance de la memoria. No hace falta descargar figuras individualmente. Validación Windows de tanda 4 pendiente; no se han recibido logs de tandas 2 y 3, aunque el alumno aprobó continuar. El código nuevo es un ejecutable experimental que reutiliza los módulos anteriores; pendiente de revisión final de legibilidad y organización del código. No se modifican otros proyectos.

## Registro de IA

El alumno solicitó continuar y había propuesto estudiar la pérdida de interés, velocidad, coste y relevancia práctica. ChatGPT recuperó el código y resultados de las versiones anteriores, implementó los experimentos en C++, seleccionó p, q, h y horizonte, verificó casos sintéticos y regresión, ejecutó las 43.200 cascadas dos veces, generó tablas y figuras y redactó interpretación y limitaciones. Pendiente reproducción local y revisión de autoría del segundo integrante. No se atribuyen aportaciones no acreditadas.
