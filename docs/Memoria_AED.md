# AED1 — Análisis de la influencia, conectividad y viralización de contenidos en redes sociales mediante algoritmos de grafos

**Universidad de Murcia · Grado en Ingeniería Informática · Curso 2026/27**  
**Actividad del tema 4 — Grafos**  
**Memoria de trabajo acumulativa, v0.8, tanda 5 (1 de diciembre de 2026). No es la versión final de entrega.**

Autores: [completar con los dos integrantes y sus aportaciones reales]. Entrega prevista: 22 de diciembre de 2026. Las secciones pendientes se completarán con experimentos ejecutados, no con resultados hipotéticos. Este documento es la fuente de referencia de la futura memoria PDF.

## 1. Introducción y objetivos

Las redes sociales pueden modelarse mediante grafos que representan usuarios, relaciones e interacciones. El proyecto investiga cómo condicionan la topología y la posición de los usuarios la posibilidad de difundir información, y cómo pueden complementar esa difusión los sistemas de recomendación de vídeos cortos. No se pretende reconstruir algoritmos propietarios ni determinar qué plataforma comercial (TikTok, Instagram Reels o YouTube Shorts) es superior sin datos comparables.

Se distinguen dos bloques: A) conectividad, centralidad y simulación de difusión en redes sociales de Facebook y correo electrónico; B) recomendación sobre un grafo bipartito usuario–vídeo de KuaiRec (Kuaishou). Se amplía el estudio con difusión híbrida mediante exposiciones externas simuladas (E5), sin transferir perfiles entre datasets. Exposición, consumo y retransmisión son fenómenos distintos.

Preguntas e hipótesis a contrastar:

| ID | Hipótesis | Estado |
|---|---|---|
| H1 | Mayor grado no implica necesariamente mayor alcance en una cascada. | Evaluación inicial E3: el grado funciona bien; centralidad alta no garantiza ventaja. Falta análisis individual más amplio. |
| H2 | Diversificar semillas entre regiones de la red puede mejorar el alcance con presupuesto fijo. | E3c: respaldo parcial mediante cobertura de vecindades y alcance marginal; falta contraste explícito por comunidades. |
| H3 | La dirección de las aristas afecta la alcanzabilidad. | Contraste controlado E3: la proyección aumenta alcance al añadir arcos inversos. |
| H4 | La recomendación basada en afinidad puede superar a la aleatoria en relevancia observada. | E4: respaldo en el protocolo de KuaiRec; popularidad obtiene más precisión que afinidad. |
| H5 | La exposición externa puede reducir la dependencia de la posición inicial en un modelo simulado. | E5: respaldo con cuota igual y en escenarios de origen aleatorio; la cuota adaptativa por éxito inicial puede ampliar la brecha. |
| H6 | Categorías de contenido diferentes presentan patrones distintos de consumo y concentración de audiencia. | Ampliación pendiente. |

## 2. Requisitos de la actividad y marco teórico

La hoja `AED1.Actividad.T4.pdf`, pp. 1–2, requiere un problema real, selección justificada de datos, núcleo de algoritmos en C++, experimentación reproducible, memoria PDF, código y documentación del uso de IA y de aportaciones individuales. Se permite Python para tratamiento, visualización y análisis. Se sigue el temario `tema4-grupo3.pdf`: representaciones mediante listas de adyacencia (diapositivas 10–14/91), recorridos DFS/BFS, componentes conexas y fuertemente conexas (66–69/91) y puntos de articulación (77–81/91). En la diapositiva 68/91 aparece denominado Tarjan el procedimiento de dos DFS con grafo invertido; aquí se usa el nombre habitual Kosaraju y orden decreciente de finalización. No debe confundirse con el DFS de valores bajos para articulaciones.

## 3. Datos y auditoría (fase 1)

### 3.1. Fuentes originales

- KuaiRec: https://kuairec.com/ y https://zenodo.org/records/18164998 (`KuaiRec.zip`, `user_features_raw.csv`, `video_raw_categories_multi.csv`).
- Facebook Social Circles, SNAP: https://snap.stanford.edu/data/ego-Facebook.html (`facebook_combined.txt.gz`, `facebook.tar.gz`).
- Email-Eu-core, SNAP: https://snap.stanford.edu/data/email-Eu-core.html (`email-Eu-core.txt.gz`, `email-Eu-core-department-labels.txt.gz`).

Los siete archivos se preservan sin modificar. `scripts/auditar.py` calcula hashes SHA-256, estadísticas y cobertura de datos; `results/auditoria_referencia.json` conserva el inventario exacto, incluidas las huellas. El alumno ejecutó la auditoría en Windows y comunicó `Auditorias identicas: True` y `Campos diferentes: []`, lo que acredita la coincidencia del contenido completo del JSON con la referencia Linux. Los datos no se redistribuyen en los paquetes de código: se descargan de sus fuentes.

| Dataset | Vértices / usuarios | Aristas / interacciones | Uso |
|---|---:|---:|---|
| Facebook | 4.039 | 88.234 aristas no dirigidas | Difusión social principal |
| Email-Eu-core | 1.005 | 25.571 arcos originales; 24.929 sin bucles | Difusión dirigida; 42 departamentos |
| KuaiRec matriz grande | 7.176 | 12.530.806 registros; 10.728 vídeos | Consumo y recomendación |
| KuaiRec matriz pequeña | 1.411 | 4.676.570 registros; 3.327 vídeos | Evaluación complementaria |

### 3.2. Limitaciones de KuaiRec y decisión de alcance

El fichero `social_network.csv` registra 472 usuarios y 670 arcos recíprocos (335 amistades únicas), repartidos en 192 componentes; la mayor tiene 8 usuarios. Sobre los 7.176 perfiles, 6.704 carecen de aristas observadas. No implica que carezcan de amistades reales. Por tanto, no es un grafo adecuado para modelar difusión social de toda la plataforma. Se opta por un grafo bipartito de interacciones observadas. La matriz grande y la pequeña no se sumarán directamente ni se asumirán observaciones independientes. Periodo registrado: 05/07–05/09/2020. En la matriz pequeña hay 181.992 fechas ausentes; se excluyen si el experimento requiere orden temporal. Hay ratios de reproducción >1 (4.237.441 y 1.514.717 respectivamente), no se tratan como errores automáticamente. `watch_ratio` mide consumo, no probabilidad de compartir. Hay 10.598 registros diarios sin duración de vídeo. Las categorías descriptivas presentan IDs adicionales, repetidos o ausentes, y un problema de lectura con el lector C de pandas; se utilizó el motor Python sin omitir explícitamente filas. `item_categories.csv` tiene 10.728 IDs únicos y es la primera referencia para las categorías. No se usarán variables demográficas innecesarias. Los conteos de autores no significan correspondencia con los usuarios observados. No se observan destinatarios de compartidos ni cascadas reales.

### 3.3. Preprocesamiento (v0.1)

`scripts/preprocesar.py` lee gzip, conserva todos los extremos de aristas originales, descarta bucles, deduplica (normaliza pares en no dirigidos) y asigna IDs internos consecutivos en orden ascendente de ID original. Genera un fichero TXT con cabecera `V E dirigido` (0/1) y pares de vértices, y un CSV de correspondencia. Email pierde exactamente 642 bucles; Facebook conserva las 88.234 aristas. La salida del alumno coincide con la referencia. El preprocesamiento se ejecutó correctamente con `-u` después de un primer intento interrumpido sin diagnóstico concluyente.

## 4. Diseño e implementación

### 4.1. Infraestructura y recorridos (v0.1)

El TAD `Grafo` usa `std::vector<std::vector<int>>` y número fijo de vértices, aristas no ponderadas, sin bucles ni duplicados. Adyacencias salientes en dirigidos y simétricas en no dirigidos. Operaciones: constructor, inserción, consulta, vecinos, número de aristas y vértices, indicador de dirección y traspuesto. Memoria O(V+E); comprobar duplicados mediante búsqueda lineal supone O(grado saliente) por inserción, no se atribuye coste O(V+E) a toda la carga. BFS usa cola FIFO y devuelve distancias mínimas en aristas o -1 para inalcanzables. DFS iterativo usa pila; O(V+E) temporal, y puede almacenar entradas repetidas (O(V+E) auxiliar en esa versión). Se mantienen las operaciones v0.1.

### 4.2. Caracterización estructural (v0.2)

`Grafo::noDirigido` une adyacencias de entrada y salida usando el traspuesto y marcas por vértice, sin repetir aristas: O(V+E). `Estructura.h/.cpp` contiene:

- Grados de entrada y salida: recorrido de adyacencias, O(V+E). Para no dirigidos ambas listas contienen el grado ordinario. Densidad: E/[V(V−1)] en dirigidos y 2E/[V(V−1)] en no dirigidos, para V≥2. Reciprocidad dirigida = 2(E−E_proyección)/E, fracción de arcos con arco inverso.
- Componentes débiles: DFS sobre proyección no dirigida, O(V+E). Componentes fuertes: Kosaraju, DFS con orden de finalización y DFS en traspuesto en orden decreciente, O(V+E). Se almacenan etiquetas y tamaños; los IDs de componentes no tienen significado social.
- Articulaciones y puentes: DFS iterativo con marcos (vértice y siguiente vecino), tiempo de descubrimiento `tin` y valor `low` mínimo alcanzable descendiendo en el árbol y usando una arista de retroceso. Al retornar de un hijo w de v, v no raíz es articulación si low[w] ≥ tin[v]; una raíz lo es si tiene al menos dos hijos DFS. (v,w) es puente si low[w] > tin[v]. Se recorre cada componente. O(V+E) para detectar; se ordenan B puentes para exportar, O(B log B). Se aplica a grafos simples no dirigidos, y en Email a su proyección, no a puntos de articulación fuertes.
- BFS desde cada vértice: O(V(V+E)), histogramas de pares ordenados distintos (no se cuenta u=v), suma y máximo de distancias finitas. No se almacena matriz completa; memoria adicional O(V). Contadores de 64 bits. Media = suma / número de pares alcanzables. Diámetro global solo definido en grafo conexo o fuertemente conexo, respectivamente; se informa también el máximo finito para otros grafos. La CLI exporta `null` cuando una medida no se define. No se confunde distancia con número de intermediarios (para distancia d≥1 hay d−1 intermediarios).

El Makefile utiliza C++17 y `-O2 -g` en v0.2 para acelerar BFS repetidos. Depuración paso a paso más fiable con `-O0 -g` (recompilar con `-B`). No se estudia rendimiento comparativo todavía.

### 4.3. Centralidad (v0.3)

`Centralidad.h/.cpp` calcula grados de entrada y salida, número de alcanzables distintos del origen, cercanía armónica saliente normalizada y centralidad de intermediación normalizada. Las métricas se obtienen en C++17 sin librerías externas. En grafos no dirigidos, los grados de entrada y salida son equivalentes; en dirigidos, el grado saliente se utiliza como indicador de capacidad de contacto inicial. No se interpreta el grado de correo como seguidores reales.

Cercanía armónica: H(u) = [sumatorio sobre v distinto de u alcanzable de 1/d(u,v)]/(n−1). Los inalcanzables aportan cero; para n ≤ 1 se define cero. Se mide desde el origen (no la centralidad entrante por defecto de algunas bibliotecas). Intermediación: B(u) = [sumatorio sobre pares ordenados s,t distintos entre sí y de u, con camino finito, de sigma_st(u)/sigma_st]/[(n−1)(n−2)], donde sigma_st cuenta caminos mínimos y sigma_st(u) los que pasan por u. Para n ≤ 2 se define cero. Se usa el mismo denominador para grafos no dirigidos porque se recorren pares ordenados (equivalente a contar pares no ordenados y dividir por la mitad de ese denominador). Un camino mínimo no representa necesariamente una transmisión real.

Brandes (2001) permite calcular intermediación sin enumerar caminos mínimos. En cada BFS desde s se guardan distancias d, número de caminos mínimos sigma (sigma[s]=1), predecesores pred y orden de visita. Al explorar v→w con d[w]=d[v]+1 se suma sigma[v] a sigma[w] y se guarda v en pred[w]. En orden inverso de BFS se acumula delta[v] += (sigma[v]/sigma[w])*(1+delta[w]) para cada predecesor v de w; delta[w] se suma a la intermediación si w no es s. El mismo BFS acumula H y alcanzables. Grados O(V+E), cálculo conjunto O(V(V+E)), memoria auxiliar O(V+E) sin matriz de distancias. Para grafos conexos no ponderados equivale a O(VE); se mantiene el término V para aislados. Los recuentos sigma y las dependencias se almacenan en double: pueden perder exactitud en grafos extremos con cantidades enormes de caminos, no se ha observado discrepancia en los datasets probados. Referencia bibliográfica: U. Brandes, *A Faster Algorithm for Betweenness Centrality*, Journal of Mathematical Sociology 25(2), 163–177 (2001), DOI 10.1080/0022250X.2001.9990249. Es una ampliación de BFS, no una exigencia independiente del temario.

Python se limita a ordenar métricas ya calculadas, recuperar IDs originales, exportar CSV y calcular correlación de Spearman (Pearson sobre rangos medios). Para clasificar, se redondean los valores a 12 decimales; los empates reciben rango medio para correlaciones y se desempatan por ID interno ascendente para listas top-k de tamaño fijo. Se usa todo el grafo, incluidos aislados. Se conservan las métricas sin redondear en los JSON. No se usa un umbral de significación ni se infiere causalidad a partir de correlaciones descriptivas.

### 4.4. Simulación de difusión (v0.4)

Se implementa el modelo de cascada independiente (IC) con probabilidad uniforme p por arco orientado. Cada nodo recién activo tiene una sola oportunidad de activar cada vecino aún inactivo; las activaciones son irreversibles. Equivalentemente, se sortea previamente un estado Bernoulli(p) independiente para cada arco dirigido y se ejecuta BFS desde las semillas en la red de arcos activos (*live-edge graph*). El alcance es el número de vértices visitados, incluyendo las semillas; la distancia BFS indica la ronda de primera activación (ronda 0 para las semillas). La representación previa de los arcos activos evita que el orden de exploración modifique los sorteos. En Facebook cada amistad no dirigida da lugar a dos arcos orientados, con sorteos independientes; no se presupone que una transmisión en un sentido habilite la inversa. En Email se respeta la orientación remitente→destinatario. `Difusion.h/.cpp` contiene el algoritmo, admite múltiples semillas distintas y conserva la curva acumulada y suma de distancias. `main_difusion.cpp` es una CLI separada para no alterar la de caracterización. BFS usa cola vectorial con índice y marcas de distancia; complejidad O(V+E), espacio O(V+E) contando las listas activas. La preparación de arcos incluye ordenación de vecinos y búsqueda de pertenencia al grafo original (coste adicional, una vez por dataset). Se generan cinco redes activas por realización; el coste total depende también de repeticiones, probabilidades y estrategias.

Para reproducibilidad se utiliza `std::mt19937_64` (semilla 44026) y una segunda secuencia para seleccionar el origen aleatorio (semilla XOR 0x9e3779b97f4a7c15). El muestreo entero uniforme emplea rechazo de la región sobrante antes del módulo, sin depender de `uniform_int_distribution` de cada biblioteca estándar. Los arcos se recorren en orden lexicográfico (u,v). Se sortean enteros 0–99, habilitando un arco si su valor es menor que p expresado en porcentaje entero. Los sorteos se comparten entre probabilidades, candidatos y, en Email, proyección no dirigida: reducen variabilidad de las comparaciones y permiten verificar monotonicidad. Las realizaciones son pseudoaleatorias; compartir sorteos implica que las 17.000 cascadas no son 17.000 observaciones independientes. El procedimiento sigue el modelo IC; referencia teórica: Kempe, Kleinberg y Tardos, *Maximizing the Spread of Influence through a Social Network*, KDD 2003, DOI 10.1145/956750.956769.

### 4.5. Recomendación en grafo bipartito (v0.6)

Se añade `GrafoBipartito` y `Recomendacion.cpp` en C++17: dos listas de adyacencia (usuarios→vídeos y vídeos→usuarios), pesos enteros de 100 a 200 para interacciones positivas, IDs densos y mapas a los IDs originales. El almacenamiento del grafo es O(U+I+E); la evaluación utiliza además una matriz de etiquetas de prueba de O(UI) bytes. El TAD exige orden creciente de vídeos por usuario, sin duplicados. Para cada usuario u, se recorren los caminos de longitud dos u→i→v y se acumula el producto de pesos o el número de vecinos comunes. La afinidad binaria es coseno entre vectores indicadores de vídeos positivos: |N(u)∩N(v)|/sqrt(|N(u)||N(v)|). La ponderada es coseno entre vectores de pesos: sum_i w_ui w_vi / sqrt(sum_i w_ui² sum_i w_vi²). Solo se consideran otros usuarios con al menos un vídeo positivo en común. Se redondea la similitud a enteros con escala 10^9, se eligen hasta 30 vecinos de mayor similitud y se suman votos sobre los caminos u→i→v→j: binario, sum_v sim(u,v) 1[v conectado a j]; ponderado, sum_v sim(u,v) w_vj. En empate se prefiere menor ID interno, tanto para vecinos como vídeos. Popularidad es el grado del vídeo en entrenamiento; azar es un orden pseudoaleatorio por hash SplitMix64 del par, independiente de las etiquetas. Las cuatro estrategias seleccionan sobre los mismos candidatos observados reservados, sin conocer su etiqueta. Se implementa `partial_sort` para los primeros 20 resultados.

Para un usuario, cálculo de normas O(U+E) en la implementación actual, acumulación de similitudes O(sum_{i∈N(u)} grado(i)), selección de L=30 vecinos O(U log L), puntuación de candidatos O(sum_{v∈TopL} grado(v)), ranking O(C_u log K) con K=20 y C_u candidatos. Espacio auxiliar O(U+I+C_u). Se repite para todos los usuarios. El cálculo de normas puede precomputarse una sola vez en una optimización posterior; no se exige para esta escala. Python prepara datos y calcula estadísticas; el grafo, afinidades y rankings se calculan en C++.

## 5. Experimentación y resultados

### E1. Caracterización de los grafos sociales

**Objetivo:** comparar conectividad, densidad, grado, distancias y redundancia local. Se ejecuta sobre los grafos completos procesados. No hay muestreo ni parámetros aleatorios para las métricas. Los resultados detallados están en `results/estructura_facebook.json` y `results/estructura_email.json`; los locales se escriben por separado.

| Métrica | Facebook | Email-Eu-core |
|---|---:|---:|
| Vértices | 4.039 | 1.005 |
| Aristas/arcos | 88.234 | 24.929 |
| Aristas proyección | 88.234 | 16.064 |
| Densidad | 1,0820 % | 2,4706 % |
| Reciprocidad | No aplica | 71,1220 % |
| Grado medio de salida (grado en Facebook) | 43,6910 | 24,8050 |
| Máximo grado de salida | 1.045 | 333 |
| Máximo grado de entrada | 1.045 | 211 |
| Componentes débiles | 1 | 20 |
| Mayor componente débil | 4.039 | 986 |
| Componentes fuertes (equivalentes a conexas en Facebook) | 1 | 203 |
| Mayor componente fuerte | 4.039 | 803 |
| Articulaciones en proyección | 11 | 73 |
| Puentes en proyección | 75 | 95 |
| Pares ordenados distintos posibles | 16.309.482 | 1.009.020 |
| Pares alcanzables | 16.309.482 | 792.429 |
| Alcanzabilidad | 100 % | 78,5345 % |
| Suma distancias | 60.222.874 | 2.102.171 |
| Distancia media finita | 3,692507 | 2,652819 |
| Distancia máxima finita | 8 | 7 |
| Diámetro global | 8 | No definido |

Distribución exacta de distancias mínimas (pares ordenados alcanzables):

| d | Facebook | Email |
|---:|---:|---:|
| 1 | 176.468 | 24.929 |
| 2 | 2.716.134 | 305.792 |
| 3 | 3.981.852 | 385.835 |
| 4 | 5.861.560 | 71.358 |
| 5 | 2.565.170 | 4.372 |
| 6 | 677.214 | 140 |
| 7 | 315.464 | 3 |
| 8 | 15.620 | 0 |

**Interpretación:** Facebook permite alcanzar a cualquier vértice desde cualquiera, y el 97,9700 % de sus pares se separa por ≤6 aristas. Email concentra 986 usuarios en su mayor componente débil pero solo 803 en la mayor fuerte; el resto de componentes fuertes son 202 unitarias y existen 19 aislados en la proyección. Entre pares alcanzables, 99,9996 % se separan por ≤6 aristas. Su menor distancia media no prueba mejor difusión, pues excluye el 21,4655 % de pares inalcanzables. Para atribuir cambios únicamente a la dirección se necesitará comparar Email con su propia proyección en condiciones controladas. Las articulaciones representan 0,2723 % de Facebook y 7,2637 % de Email; es una medida de vulnerabilidad a eliminación individual en no dirigidos, no prueba de resistencia global. El grado máximo de Facebook (ID interno 107) también es articulación; entre sus articulaciones hay nodos con grado desde 8 a 1.045. Por tanto, grado y articulación no son equivalentes, pero aún no se ha contrastado H1 mediante difusión. No se generaliza a toda la población de las plataformas ni se afirma formalmente una red de mundo pequeño sin análisis adicional (p. ej., clustering y modelo de referencia).

### Validación

- v0.1: pruebas C++ y resultados BFS idénticos en Linux y Windows (Facebook 4.039 alcanzables desde 0; Email 965, incluido el origen). Auditoría JSON idéntica confirmada por el alumno.
- v0.2: `make all test` en Linux; pruebas de recorridos previas y nuevas para grafos dirigidos/no dirigidos, ciclos, puentes, articulaciones raíz y no raíz, aislados, grafo vacío y distancias. Contrastados ambos datasets con NetworkX 3.6.1 (particiones completas, etiquetas ignorando su numeración, grado de cada vértice, articulaciones, puentes, histogramas completos y medidas derivadas). También 48 grafos pequeños aleatorios con semilla 42026, 0–11 vértices, dirigidos/no dirigidos, probabilidades de arista 0,15 y 0,65, usando el mismo comparador; todos superados. Segunda ejecución C++ Linux coincidente con las referencias. El alumno confirmó que los resultados de v0.2 coinciden en Windows con las referencias Linux. NetworkX es solo validación externa, no núcleo de la investigación.

### E2. Centralidad y comparación de rankings (v0.3)

**Objetivo:** comprobar si grado, cercanía e intermediación identifican a los mismos usuarios. Se calculan las tres métricas exactas (sin muestreo) sobre los grafos completos procesados. Referencias en `results/centralidad_{facebook,email}.json`; `ranking_*.csv` incluye métricas y rangos por usuario con ID original; `resumen_centralidad_*.json` incluye top-10, líderes, Spearman y coincidencias top-k. No se mide influencia conductual aún.

| Pareja de métricas | Spearman Facebook | Spearman Email | Top-10 común F/E | Top-50 común F/E | Top-100 común F/E |
|---|---:|---:|---:|---:|---:|
| Grado salida / armónica | 0,5263 | 0,9656 | 4 / 10 | 10 / 48 | 25 / 90 |
| Grado salida / intermediación | 0,7881 | 0,9390 | 5 / 6 | 9 / 39 | 15 / 81 |
| Armónica / intermediación | 0,5181 | 0,9226 | 6 / 6 | 27 / 38 | 45 / 80 |

En Email, Spearman de grado entrante con grado saliente, armónica e intermediación es 0,9005, 0,8773 y 0,8845, respectivamente. Las tres métricas principales comparten líder en cada red: Facebook ID 107 (1.045 conexiones, H=0,566489, B=0,480518) y Email ID 160 (333 salientes, 211 entrantes, H=0,635375, B=0,072121). Los líderes coinciden, pero no los rankings completos. Facebook ID 58 tiene solo 12 conexiones (rango medio 2.957,5 de grado), ocupa el 4.º puesto en armónica y 9.º en intermediación (B=0,084360). ID 1085: 66 conexiones, rango medio 858,5 de grado y 5.º de intermediación (B=0,149015). Ambos son ejemplos verificables de que las centralidades capturan aspectos diferentes. La intermediación de 107 representa aproximadamente 48,05 % de contribución normalizada de caminos mínimos entre otros vértices, no porcentaje de mensajes observados ni usuarios que lo siguen.

**Discusión:** los rankings son más similares en Email, pero no equivalentes. En Facebook, solo 15 de los 100 mayores grados están entre las 100 mayores intermediaciones. Esta discrepancia motiva comparar estrategias de difusión; no confirma H1 sobre cascadas. La forma de construcción de Facebook (combinación de redes egocéntricas) puede contribuir a la concentración de intermediación y limita la generalización; los dos datasets no representan poblaciones ni plataformas equiparables. Para la siguiente versión se propone medir alcance/velocidad bajo cascada independiente con diferentes semillas, incluido grado, armónica, intermediación y selección aleatoria. El nodo 58 es un caso ilustrativo, no una elección representativa por sí solo.

**Validación v0.3:** compilación C++17 en Linux con tres baterías de pruebas; casos analíticos de camino, grafo dirigido con aislado, diamante con dos caminos mínimos, completo, vacío, unitario y dos vértices. Comparación independiente de las métricas con NetworkX 3.6.1 sobre 48 grafos pequeños aleatorios (semilla 43026, probabilidades 0,15 y 0,65; dirigidos/no dirigidos, 0–11 vértices). Segunda ejecución C++ y análisis estadístico en Linux coinciden con las referencias en ambos datasets. Se repitió la caracterización de v0.2 y no hubo regresiones. Validación independiente completa de Facebook y Email con NetworkX superada. Validada en Windows: las tres baterías de pruebas, los JSON de centralidad y las correlaciones comunicadas por el alumno coinciden con la referencia. La comparación numérica usa tolerancia relativa 1e-10 y absoluta 1e-12 en vectores flotantes, exactitud en enteros. 

### E3. Difusión mediante cascada independiente (v0.4, una semilla)

Se ensayan p=1, 5, 10, 20 y 50 %; 200 realizaciones por estrategia y probabilidad. Facebook: siete estrategias (7.000 cascadas); Email: cinco estrategias en el grafo original y su proyección (10.000); total 17.000. El origen aleatorio se elige uniformemente en todo el conjunto de nodos, con reemplazo. Cada grupo top-10 (grado saliente, armónica saliente, intermediación) usa exactamente un origen por cascada y cada candidato aparece 20 veces por configuración; se rota por puesto del ranking, empates resueltos por ID interno tras redondeo a 12 decimales como en v0.3. Se incluye el líder por grado (también líder de otras centralidades) y, para Facebook, el usuario 58 y diez controles del mismo grado (12), seleccionados por orden SHA-256 de la cadena ASCII `44026:control:<id interno>`, excluyendo el 58. Estos controles constituyen una muestra fija, no todos los usuarios de grado 12. Candidatos guardados en `results/candidatos_difusion_*.txt`. Las métricas se obtienen del CSV de C++ con Python: media y mediana de alcance, desviación típica muestral (usuarios), alcance medio normalizado por el tamaño completo, porcentaje de cascadas sin retransmisión, rondas medias, porcentaje alcanzado hasta ronda 3 y curva acumulada media por ronda (se mantiene el alcance final después de terminar). Las comparaciones son descriptivas; todavía no se estiman intervalos de confianza ni significación. La variabilidad de los grupos incluye variación entre semillas iniciales y entre realizaciones.

**Alcance medio (% de la red completa, incluido el origen):**

**Facebook (grafo original)**

| Estrategia | p=1% | p=5% | p=10% | p=20% | p=50% |
|---|---:|---:|---:|---:|---:|
| aleatorio | 0,19 | 20,69 | 48,69 | 75,64 | 95,54 |
| top10_grado | 1,58 | 40,62 | 70,84 | 86,78 | 97,45 |
| top10_armonica | 0,66 | 38,52 | 67,46 | 85,04 | 97,45 |
| top10_intermediacion | 0,64 | 30,36 | 61,37 | 82,26 | 96,99 |
| lider_grado | 1,78 | 46,63 | 71,69 | 86,78 | 97,45 |
| caso58 | 0,08 | 6,93 | 26,69 | 66,37 | 97,45 |
| control_grado58 | 0,03 | 8,14 | 39,11 | 77,92 | 97,48 |

**Email (grafo original)**

| Estrategia | p=1% | p=5% | p=10% | p=20% | p=50% |
|---|---:|---:|---:|---:|---:|
| aleatorio | 0,14 | 20,19 | 39,81 | 56,38 | 71,07 |
| top10_grado | 0,60 | 46,20 | 65,62 | 78,23 | 89,40 |
| top10_armonica | 0,57 | 45,97 | 65,62 | 78,23 | 89,40 |
| top10_intermediacion | 0,49 | 45,96 | 65,62 | 78,23 | 89,40 |
| lider_grado | 0,70 | 46,19 | 65,62 | 78,23 | 89,40 |

**Interpretación:** con p=5 %, en Facebook el origen aleatorio obtiene 20,69 %, top-10 grado 40,62 %, armónica 38,52 %, intermediación 30,36 % y líder 46,63 %. En Email, aleatorio 20,19 %, mientras los tres top-10 se sitúan alrededor del 46 %. Las diferencias se reducen conforme crece p; en Email top-10 y líder coinciden en alcance final por realización a p≥10 %, aunque las curvas temporales difieren. Para Facebook p=5 %, el 33 % de las realizaciones aleatorias no retransmite y la mediana es 111 usuarios frente a una media de 835,745 (desviación típica 938,69): la media oculta considerable variabilidad. Con p=50 %, los grupos centrales de Facebook se acercan a 97,45 % de alcance; en Email dirigido a 89,40 %. No son tasas empíricas de difusión ni evidencia de que Facebook sea una plataforma superior: topologías, muestras y significado de las aristas son distintos.

**Caso del usuario 58:** su alta cercanía/intermediación y bajo grado (12) no garantizan alcance final. Con p=5 %, obtiene 6,93 % de alcance, frente a 8,14 % de los controles de grado 12; con p=10 %, 26,69 % frente a 39,11 %. En p=20 %, su alcance hasta ronda 3 es 10,42 % frente a 4,11 % de los controles, pero al final 66,37 % frente a 77,92 %. En p=50 %, alcance final casi igual (97,45 % vs 97,48 %) con alcance temprano 47,18 % vs 18,02 %. El criterio de velocidad y el de cobertura final pueden discrepar; un nodo bien situado puede acceder pronto a regiones centrales cuando la cascada prospera, pero el bajo grado limita oportunidades iniciales. No se afirma una diferencia significativa: se trata de un caso seleccionado y diez controles. H1 se mantiene como cuestión a estudiar con un conjunto más amplio de usuarios; los resultados actuales favorecen grado para las estrategias evaluadas de alcance final, y no sustentan superioridad general de Brandes.

**E3b. Dirección de las aristas:** se toma Email y su proyección no dirigida, interpretada para difusión como añadir los arcos inversos que faltaban. Se conservan candidatos, semillas y sorteos de los arcos originales; los nuevos arcos tienen sus propios sorteos. Así se compara el efecto de permitir transmisiones inversas dentro del modelo, no una intervención que mantenga constante el número de arcos orientados. El alcance en la proyección nunca disminuye para un mismo origen y realización, por construcción. Ejemplos: p=5 %, aleatorio 20,19→29,18 % (+8,99 puntos porcentuales), top-10 grado 46,20→53,47 % (+7,27 pp); p=20 %, aleatorio 56,38→67,19 % (+10,81 pp), top-10 grado 78,23→81,41 % (+3,18 pp); p=50 %, aleatorio 71,07→84,29 % (+13,22 pp), top-10 grado 89,40→91,62 % (+2,22 pp). H3 queda respaldada dentro del modelo. No se generaliza a la conducta real de los usuarios.

**Validación v0.4:** compilación Linux GCC 14.2.0 y cuatro baterías de pruebas C++ superadas. Pruebas nuevas: p=0 y p=100, camino dirigido e inverso en proyección, vértice aislado, BFS multiorigen con repetición de semilla, error por origen fuera de rango, ciclo y diamante con convergencia, enumeración de los cuatro estados equiprobables de un camino de dos arcos a p=50 % (esperanza exacta 1,75), secuencia conocida de MT19937-64 y repetibilidad del muestreo. El analizador comprueba para todas las cascadas unicidad de la combinación, número de realizaciones, consistencia de curva acumulada, rondas, suma de distancias y monotonía en probabilidades y proyección. Segunda ejecución con los mismos datos, candidatos y semilla: igualdad exacta de CSV de cascadas, candidatos, resúmenes y curvas (ignorando terminadores de línea). v0.4 validada en Windows: el alumno confirma que las ejecuciones y comparaciones coinciden. No se valida contra trazas reales de retransmisión (no disponibles) ni se mide significación estadística aún.

### E3c. Maximización de influencia con varias semillas (v0.5)

**Objetivo:** comparar selección de usuarios iniciales con un presupuesto común, evitando confundir la capacidad de difusión de una semilla individual con la cobertura conjunta de varias. Se conservan las aristas originales de Facebook y Email; las dos orientaciones de cada arista de amistad tienen sorteos independientes en IC. No se usa la proyección de Email en este experimento.

**Métodos:** (1) aleatoria uniforme sin reemplazo (Fisher–Yates parcial y `uniforme` de v0.4); (2–4) prefijos de rankings por grado saliente, armónica saliente e intermediación; (5) diversificada: selecciona sucesivamente el vértice que maximiza el número de elementos nuevos en su vecindad cerrada saliente, incluyendo a sí mismo; (6) voraz IC: maximiza el incremento de alcance total acumulado sobre realizaciones de entrenamiento. Los empates en las selecciones deterministas se resuelven por menor ID interno. El conjunto de candidatos de IC es la unión de top-30 de cada ranking, las 20 semillas diversificadas y 30 usuarios uniformes sin reemplazo, eliminando duplicados (101 candidatos Facebook, 78 Email). Se obtiene un orden de 20 semillas para cada probabilidad; se usan prefijos de longitud 1, 5, 10 y 20. No se garantiza óptimo global: el pool es limitado y la función esperada se estima por Monte Carlo. Diversificación de vecindades es una aproximación estructural, no una detección de comunidades ni una comparación directa de pertenencia a departamentos.

**Implementación C++17:** `Influencia.h/.cpp`, `main_influencia.cpp`. Para una realización de arcos activos L, el conjunto alcanzado desde S es la unión de los conjuntos alcanzados desde cada semilla: R_L(S) = unión_{u∈S} R_L(u). Se realiza BFS para cada candidato y realización de entrenamiento; el conjunto resultante se codifica en palabras de 64 bits. Para cada candidato no seleccionado, la ganancia marginal es la suma, sobre realizaciones, del número de bits activos en su cobertura que aún no están en la unión de las semillas actuales (AND con complemento y `__builtin_popcountll`, disponible en GCC de ambos entornos). Se añade el candidato de mayor ganancia y se actualiza la unión mediante OR. La evaluación utiliza el BFS multiorigen de v0.4, no la aproximación de vecindades. Si n=|V|, m=|E|, C número de candidatos, R realizaciones de entrenamiento, k presupuesto máximo y W=ceil(n/64), la diversificación cuesta O(k(n+m)); el cálculo de las coberturas cuesta O(R C (n+m)) y el voraz O(k C R W), con almacenamiento O(C R W) palabras, además de grafo y BFS. No se enumeran combinaciones de k vértices. Estos costes no incluyen centralidades previas ni carga del grafo.

**Diseño:** p∈{1,5,10,20,50} %, k∈{1,5,10,20}; 64 realizaciones de entrenamiento por p y grafo; 200 realizaciones de evaluación por configuración; 6 estrategias, 24.000 cascadas por grafo, 48.000 en total. Semilla base 55026; MT19937-64, semillas derivadas XOR distintas para pool, entrenamiento, evaluación y selección aleatoria. Los mismos sorteos por arco se comparten entre estrategias y presupuestos en evaluación, y se reutilizan por umbral de p. Entrenamiento y evaluación se generan con flujos separados. El conjunto aleatorio de cada realización es anidado por presupuesto y se conserva entre p. Los órdenes voraces pueden cambiar con p. Cada cascada registra p, realización, k, estrategia, IDs de semillas, alcance total, alcance a ronda 3, rondas y suma de distancias. El alcance incluye semillas; los tiempos son rondas abstractas, no tiempo real.

**Resultados de alcance medio (% sobre todos los vértices), p=10%:**

| Red | k | Aleatoria | Grado | Armónica | Intermediación | Diversificada | Voraz |
|---|---:|---:|---:|---:|---:|---:|---:|
| Facebook | 1 | 50,43 | 72,02 | 72,02 | 72,02 | 72,02 | 72,02 |
| Facebook | 5 | 72,77 | 73,08 | 72,09 | 72,62 | 73,08 | 75,50 |
| Facebook | 10 | 73,24 | 73,08 | 72,51 | 75,23 | 75,69 | 75,85 |
| Facebook | 20 | 73,93 | 73,08 | 72,54 | 75,75 | 75,92 | 76,13 |
| Email | 1 | 39,06 | 65,62 | 65,62 | 65,62 | 65,62 | 65,75 |
| Email | 5 | 65,47 | 65,62 | 65,62 | 65,62 | 65,63 | 66,20 |
| Email | 10 | 65,98 | 65,63 | 65,63 | 65,62 | 65,75 | 66,64 |
| Email | 20 | 66,35 | 65,63 | 65,63 | 65,63 | 65,92 | 67,14 |

**Resultados con k=10 y varias probabilidades (% de alcance medio):**

| Red | p (%) | Aleatoria | Grado | Armónica | Intermediación | Diversificada | Voraz |
|---|---:|---:|---:|---:|---:|---:|---:|
| Facebook | 1 | 2,46 | 7,68 | 6,44 | 6,21 | 6,31 | 7,64 |
| Facebook | 5 | 50,72 | 53,45 | 50,97 | 54,50 | 55,21 | 54,90 |
| Facebook | 10 | 73,24 | 73,08 | 72,51 | 75,23 | 75,69 | 75,85 |
| Facebook | 20 | 87,37 | 86,79 | 86,72 | 88,64 | 89,21 | 89,32 |
| Facebook | 50 | 97,40 | 97,37 | 97,37 | 97,47 | 97,67 | 97,64 |
| Email | 1 | 1,56 | 4,37 | 4,37 | 4,10 | 3,64 | 4,20 |
| Email | 5 | 46,90 | 46,35 | 46,35 | 46,32 | 46,75 | 47,38 |
| Email | 10 | 65,98 | 65,63 | 65,63 | 65,62 | 65,75 | 66,64 |
| Email | 20 | 78,56 | 78,35 | 78,35 | 78,35 | 78,38 | 79,23 |
| Email | 50 | 89,53 | 89,42 | 89,42 | 89,42 | 89,42 | 90,04 |

**Interpretación:** en Facebook p=10%, pasar de k=5 a k=20 por grado apenas cambia el alcance medio (73,08% redondeado en ambos casos); el método voraz llega a 76,13%, con diferencia de 3,05 pp a k=20. En Email p=10%, grado también se satura cerca del 65,63%, frente al 67,14% voraz a k=20. Una selección aleatoria con varias semillas puede superar grado (ejemplo Facebook p=10%, k=20: 73,93% vs 73,08%). La redundancia de alcance entre semillas es una interpretación compatible con los resultados, no una medición de comunidades. H2 recibe respaldo parcial mediante una operacionalización de diversificación por vecindades; no se ha contrastado aún pertenencia explícita a comunidades. El voraz no domina siempre: Facebook p=5%, k=10, diversificada 55,21% frente a voraz 54,90%; Email p=1%, k=10, grado 4,37% frente a voraz 4,20%. No se garantiza generalización desde entrenamiento finito.

**Velocidad frente a cobertura:** Facebook p=10%, k=10: grado 57,50% a ronda 3 y 73,08% final; diversificada 62,32% y 75,69%; voraz 14,84% y 75,85%. Maximizar solo alcance final puede penalizar el alcance temprano. En Facebook p=5%, k=10: grado 31,91% temprano, diversificada 31,38%, voraz 9,68%. Se propone discutir funciones objetivo alternativas sensibles al horizonte temporal, sin afirmar resultados de una estrategia no ejecutada. En Email p=10%, k=10, también se observa este contraste (60,69% grado vs 16,42% voraz a ronda 3). Los caminos de transmisión son simulados.

**Incertidumbre:** se calcula para cada estrategia y configuración la diferencia de alcance en puntos porcentuales respecto a grado en la misma realización. IC normal aproximado 95%: media de diferencias ±1,96 s_d/sqrt(200), con desviación muestral de las diferencias. Se conservan también mediana, desviación típica de alcance, alcance a ronda 3 y porcentaje de cascadas sin nuevas activaciones. Ejemplos: Facebook p=5%, k=10, voraz +1,45 pp [1,15;1,75]; p=10%, k=10 +2,77 [2,57;2,97], k=20 +3,05 [2,86;3,24]. Email p=5%, k=10 +1,03 [0,98;1,09]; p=10%, k=20 +1,51 [1,47;1,55]; p=1%, k=10 −0,17 [−0,25;−0,08]. Intervalos condicionados a topología y entrenamiento fijo; no incluyen variabilidad por volver a entrenar, error de muestreo de usuarios ni corrección por comparaciones múltiples. Son descriptivos de Monte Carlo y no se interpretan como evidencia causal sobre plataformas reales.

**Coste:** en Linux GCC 14.2.0, `-O2`, una ejecución de referencia registra 7 ms para diversificar 20 semillas en Facebook, 119–984 ms para entrenar voraz por p (252 ms p=5%, 362 ms p=10%); Email 0 ms a resolución de milisegundo para diversificar, 20–174 ms para voraz. Son mediciones puntuales de reloj de pared, sin benchmark repetido, sin incluir centralidades y dependientes del equipo. Las selecciones de rankings reutilizan el cálculo anterior; no se compara su coste total con el entrenamiento. Los tiempos se exportan separados y no se exige reproducirlos.

**Validación:** cinco baterías C++ superadas en Linux. Test nuevo con casos de vecindades disjuntas, cobertura redundante, empates, cruce de frontera de palabras de 64 bits, muestreo sin repetición y errores de presupuesto; 40 casos aleatorios pequeños con cuatro realizaciones comparados contra cierre transitivo de Warshall y cálculo de uniones mediante conjuntos. El analizador comprueba para todas las cascadas IDs válidos, unicidad de configuración, número de realizaciones, correspondencia con selecciones, coherencia de alcance/rondas, anidación de presupuestos, monotonía de alcance final y temprano al aumentar k y, para estrategias de orden fijo, al aumentar p. Comprueba también ganancias marginales de entrenamiento no crecientes. Dos ejecuciones Linux completas produjeron archivos de rankings, selecciones, cascadas y resúmenes idénticos (se excluyen tiempos). v0.4 validada en Windows por confirmación del alumno; v0.5 validada en Windows por confirmación del alumno (todas las ejecuciones y resultados coinciden).

### E4. Recomendación de vídeos cortos (v0.6)

**Protocolo.** Se usa exclusivamente `KuaiRec 2.0/data/small_matrix.csv` dentro de `KuaiRec.zip`. 1.411 usuarios, 3.327 vídeos, 4.676.570 pares distintos, sin watch_ratio ausentes ni negativos. Relevancia operacional: watch_ratio >= 1 (tiempo acumulado al menos igual a la duración, no necesariamente agrado ni compartir); 1.515.050 positivos (32,40%). Pesos de positivos: floor(100 min(r,2)+1e-8), limitando el impacto de repeticiones extremas. División determinista por par con SplitMix64 de los IDs internos y semilla 66026; hash módulo 5 = 0 para test. No se usa timestamp (no se trata de predicción futura). No se emplea big_matrix ni metadatos externos en este experimento para evitar cruces de pares y tener un protocolo simple con exposición casi completa. Las etiquetas de prueba no intervienen en puntuaciones ni selección de vecinos; solo delimitan el conjunto de candidatos observados y permiten medir resultados. Los negativos de entrenamiento no se incorporan como aristas. Se conservan 3.740.220 pares observados para entrenamiento, de los que 1.211.085 son aristas positivas; 936.350 pares para prueba, de los que 303.965 son positivos. Todos los usuarios tienen positivos en entrenamiento y prueba; 17 vídeos sin aristas positivas en entrenamiento. El grafo positivo tiene densidad 1.211.085/(1.411×3.327). Se excluyen todos los pares de entrenamiento del ranking (candidatos de test únicamente). La comprobación de hashes SHA-256 garantiza reproducibilidad del split y los mapas. No se utiliza información de prueba para elegir L=30 ni pesos; valores fijados como decisiones iniciales, no hiperparámetros optimizados.

**Métricas.** Para cada usuario, precisión@K = aciertos/K, recall@K = aciertos/positivos reservados, nDCG@K = sum_{j=1..K} y_j/log2(j+1) dividido por DCG ideal con min(K,positivos) unos. Hit rate: al menos un acierto. Promedios macro por usuario. Cobertura de catálogo: número de vídeos distintos recomendados entre todos los usuarios dividido por 3.327; popularidad media: grado de entrenamiento medio de los vídeos recomendados. K=5,10,20. Todas las estrategias se evalúan sobre los mismos 1.411 usuarios. La cobertura de catálogo no es cobertura de audiencia.

| Método | Precisión@10 | Recall@10 | nDCG@10 | Vídeos distintos@10 | Cobertura@10 | Grado medio@10 |
|---|---:|---:|---:|---:|---:|---:|
| Aleatoria | 0,328916 | 0,015306 | 0,329280 | 3.287 | 98,80% | 368,31 |
| Popularidad | 0,852870 | 0,044142 | 0,865614 | 102 | 3,07% | 964,52 |
| Afinidad binaria | 0,750177 | 0,038201 | 0,753730 | 877 | 26,36% | 805,81 |
| Afinidad ponderada | 0,835578 | 0,043305 | 0,846041 | 393 | 11,81% | 923,30 |

| Método | Precisión@5 | Precisión@20 | Cobertura@5 | Cobertura@20 |
|---|---:|---:|---:|---:|
| Aleatoria | 32,79% | 32,80% | 89,12% | 99,94% |
| Popularidad | 88,09% | 82,00% | 2,07% | 4,87% |
| Afinidad binaria | 75,58% | 74,37% | 20,98% | 33,33% |
| Afinidad ponderada | 85,64% | 80,65% | 7,63% | 17,25% |

**Interpretación:** H4 (afinidad frente a azar) recibe apoyo para el criterio de relevancia y protocolo utilizados. Popularidad supera a las dos afinidades en precisión, recall y nDCG; no afirmar que personalización gana a popularidad. Afinidad ponderada recupera parte de la precisión perdida por la binaria: a K=10 pierde 1,73 pp respecto a popularidad pero cubre 393 frente a 102 vídeos (3,85×). Binaria cubre 877 (8,60×) con pérdida de 10,27 pp. Azar tiene alta cobertura pero baja precisión. La mejora relativa ponderada frente a azar en precisión@10 es 2,54×. Cobertura no mide calidad por sí sola ni demuestra viralización, reparto equitativo de exposición o beneficio de creadores. Los candidatos dependen de la exposición observada y del split aleatorio; no es una simulación online ni temporal y no estima el efecto de recomendar un vídeo no observado. La alta precisión de popularidad puede reflejar preferencias compartidas y composición de la muestra. El recall es bajo por el número elevado de positivos por usuario; no comparar directamente con datasets de candidatos negativos muestreados. Se incluyen diferencias de precisión pareadas por usuario e intervalos normales aproximados (ponderada vs popularidad @10: −1,73 pp [−2,33;−1,12]); usuarios comparten catálogo y grafo, por lo que estos intervalos son descriptivos, no inferencia independiente sobre una población. No se han comparado umbrales de relevancia, splits alternativos, L alternativos ni modelos temporales.

**Validación:** seis baterías de pruebas C++ superadas en Linux; nuevas pruebas de pesos, caminos de longitud tres, empates, nodos sin vecinos, duplicados y hash. Comprobación matricial independiente NumPy de 12 usuarios equiespaciados × 4 métodos (48 rankings completos top20), incluidos etiquetas y popularidad. Se verifican separación entrenamiento/prueba, hashes, número de usuarios, rankings sin repetidos, etiquetas y número de positivos. Dos ejecuciones C++ en Linux produjeron rankings y métricas coincidentes; 112.880 recomendaciones individuales. El tiempo de ejecución C++ observado fue 2,27 s (una ejecución, incluye lectura/escritura, excluye preprocesamiento y análisis), no benchmark comparativo. Validación v0.6 Windows confirmada por el alumno: ejecución satisfactoria y autorización de continuar. Se conserva el CSV de cada recomendación y métricas por usuario para gráficas posteriores.

### Prioridades de visualización (decisión del alumno tras v0.5)

El alumno destaca especialmente la ventaja relativa de seleccionar semillas estratégicas con baja probabilidad, la rapidez de expansión (por su posible relación con recomendaciones de vídeos cortos) y el coste computacional. Incorporar estas prioridades en la memoria definitiva y elaborar las figuras a partir de CSV reales: (1) alcance absoluto y cociente de alcance medio respecto a azar por p, k, estrategia y dataset, con diferencias absolutas para evitar exagerar cocientes de bases pequeñas; (2) curvas acumuladas por ronda y alcance a horizonte fijo, no confundir rondas con tiempo real; (3) alcance marginal por semilla y saturación de estrategias; (4) coste de selección, coste de centralidades reutilizadas y coste de evaluación por separado, con mediciones repetidas y ejes adecuados; (5) precisión/nDCG frente a cobertura del catálogo, y distribución de popularidad de vídeos recomendados. Con p=1%, Facebook k=10 grado 7,6816% vs azar 2,4598% (3,12×), voraz 7,6404% (3,11×); con k=5 grado 4,54× y voraz 5,07×; Email k=10 grado 2,80×; k=1 Facebook voraz 10,12× pero con alcance absoluto 3,55% frente a 0,35% y gran efecto del denominador. No generalizar a otros parámetros. Con p=10%, k=10 Facebook, diversificada 62,32% a ronda 3 y 75,69% final frente a voraz 14,84% y 75,85% (v0.5). Diferencias de coste (7 ms diversificada, 362 ms voraz para p=10% Facebook, sin centralidades) deben interpretarse con cautela hasta benchmark repetido.

### E5. Difusión híbrida: momento de exposición y retroalimentación (v0.7)

**Objetivos.** Separar el efecto del momento de exposición del efecto del presupuesto y de la selección de destinatarios, y estudiar cómo una regla de retroalimentación por éxito temprano podría alterar la distribución de alcance entre contenidos. Este experimento utiliza Facebook y Email-Eu-core como topologías reales de soporte y contenidos ficticios; no utiliza KuaiRec para asignar probabilidades de aceptación a usuarios de estas redes ni reconstruye los algoritmos de TikTok, Reels o Shorts. E4 estudia relevancia observada de recomendaciones; E5 estudia difusión simulada. Son complementarios, no datos de una misma plataforma.

**Protocolo.** Dos orígenes: líder por grado saliente (desempate menor ID interno) y usuario aleatorio uniforme distinto del líder. p=1,5,10,20,50%; q=50% de aceptación externa, fijo y no estimado. 200 realizaciones por p y dataset, semilla base 66026, `std::mt19937_64` y `uniforme` de v0.4. Secuencias separadas para arcos, origen/público y aceptación. Se reutilizan los sorteos entre estrategias, orígenes y probabilidades. Cada escenario dispone de una lista aleatoria ordenada de 20 destinatarios distintos que excluye ambos orígenes (muestreo de 22 sin reemplazo y filtrado); alternativamente se usa una lista de 20 destinatarios de cobertura marginal de vecindades cerradas de v0.5, derivada de un orden de 22 y filtrada igual. Sorteo de aceptación fijo por destinatario en el escenario, no por ronda. Cada arista activa puede transmitir a partir de la ronda siguiente a la activación del origen. En cada ronda se procesan primero nuevas activaciones orgánicas y después exposiciones externas. Una exposición cuenta como intento aun si el receptor ya está activo; si no está activo, se clasifica como aceptación o rechazo. Se mide alcance acumulado por contenido, incluida la semilla. No hay olvido, caducidad, competencia por atención ni límite de rondas. Se conserva el último instante de activación, no el último intento. Se espera hasta procesar todas las exposiciones aunque la difusión orgánica se detenga antes.

| Política | Presupuesto | Rondas y regla |
|---|---:|---|
| orgánica | 0 | Sin exposición |
| temprana | 20 | Ronda 1, público aleatorio |
| tardía | 20 | Ronda 5, mismo público |
| repartida | 20 | 5 en cada ronda 1–4, mismo público y orden |
| adaptativa temporal | 20 | Ronda 3 si alcance orgánico a ronda 2 >=10 (semilla incluida), ronda 5 en otro caso |
| diversificada temprana | 20 | Ronda 1, público por cobertura estructural; no afinidad temática |
| cuota igual | 20 en total | 10 por contenido en ronda 3 |
| cuota adaptativa | 20 en total | 15 para el contenido de mayor alcance orgánico a ronda 2, 5 para el otro, en ronda 3; empates alternados por paridad de realización |

Las dos últimas políticas son un segundo experimento de asignación entre contenidos, no se comparan directamente como presupuestos de 20 por contenido. Cada contenido recibe el prefijo de longitud correspondiente del mismo público potencial, y comparte realizaciones de arcos/aceptación con el otro para aislar el efecto del origen y la cuota. Un usuario puede conocer ambos contenidos. La competencia se limita al presupuesto de exposición. No se modela un sistema online de elección repetida ni crecimiento de presupuesto. Se ejecutan 2×5×200×2×8=32.000 cascadas; 2.000 escenarios de red y realización, con comparaciones pareadas, no 32.000 muestras independientes. Hay 200 pares de contenidos por p y red para el análisis de cuotas.

**Implementación.** `Hibrida.h/.cpp` usa BFS por fronteras con una cola temporal de exposiciones ordenadas por ronda; la marca de visita impide activar dos veces. Complejidad por cascada O(V+E+B log B+T), B número de exposiciones, T rondas procesadas incluyendo esperas; espacio auxiliar O(V+B+T), además del grafo activo. La generación de arcos activos es O(V+E) por escenario (preparación inicial con ordenación aparte); selección diversificada calculada una vez por dataset. `main_hibrida.cpp` organiza las políticas, ejecuta las cascadas y guarda CSV. Los scripts Python solo automatizan, verifican y agregan.

**Invariante y explicación teórica.** Con arcos activos fijos, semilla inicial S y conjunto A de objetivos cuya aceptación externa sería positiva, el conjunto final es R(S) ∪ ⋃_{a∈A} R(a). Si un destinatario ya estaba activo al recibir la exposición, su alcanzabilidad ya está contenida en la unión. Adelantar una exposición no retrasa ninguna activación; el tiempo de llegada es el mínimo de d(S,v) y t_a+d(a,v) para exposiciones aceptadas. Por eso temprana, tardía, repartida y adaptativa temporal tienen exactamente el mismo alcance final por realización; no es una hipótesis estadística. El alcance temprano sí cambia. Esta propiedad deja de ser necesariamente cierta con caducidad, plazo finito, probabilidades dependientes del tiempo o cuotas que cambien destinatarios. Los resultados se verifican en todas las realizaciones; una referencia de relajación Bellman–Ford sobre arcos unitarios valida tiempos de llegada en 100 grafos sintéticos.

**Resultados de velocidad (origen aleatorio, p=10%, porcentajes de la red).**

| Red | Política | Ronda 3 | Ronda 5 | Ronda 10 | Final |
|---|---|---:|---:|---:|---:|
| Facebook | organica | 3.42% | 11.68% | 37.45% | 49.99% |
| Facebook | temprana | 11.08% | 43.44% | 70.73% | 73.56% |
| Facebook | tardia | 3.42% | 11.90% | 60.76% | 73.56% |
| Facebook | repartida | 5.74% | 28.76% | 69.14% | 73.56% |
| Facebook | adaptativa_tiempo | 3.57% | 15.44% | 62.76% | 73.56% |
| Facebook | diversa_temprana | 16.75% | 43.80% | 71.01% | 74.94% |
| Email | organica | 6.56% | 27.37% | 34.69% | 34.69% |
| Email | temprana | 18.49% | 59.89% | 66.22% | 66.22% |
| Email | tardia | 6.56% | 28.09% | 65.41% | 66.22% |
| Email | repartida | 11.05% | 49.25% | 66.22% | 66.22% |
| Email | adaptativa_tiempo | 6.94% | 28.37% | 65.41% | 66.22% |
| Email | diversa_temprana | 36.36% | 64.49% | 66.00% | 66.00% |

Facebook a ronda 5: temprana 43,44% frente a tardía 11,90% (3,65×), final común 73,56%. Email: 59,89% frente a 28,09% (2,13×), final común 66,22%. Sin exposiciones los alcances finales son 49,99% y 34,69%; las comparaciones de calendario con idéntico presupuesto son distintas de la comparación contra orgánica (presupuesto adicional). La selección diversificada cambia el público y por tanto puede alterar el alcance final: a p=10%, origen aleatorio, 74,94% en Facebook, pero 66,00% en Email frente a 66,22% con público aleatorio. No garantiza mejora universal. A p=1%, origen aleatorio, temprano alcanza finalmente 2,43% Facebook frente a 0,27% orgánico, y 1,72% Email frente a 0,16% orgánico: cocientes grandes con base pequeña y gasto externo adicional, no eficiencia con presupuesto igual. Reportar siempre diferencia absoluta además de relativa. Las curvas medias se conservan hasta la última ronda de cada grupo y se mantienen constantes más allá. La probabilidad q no es un dato de KuaiRec.

**Resultados de asignación adaptativa (p=5%).**

| Red | Política | Cuota media líder | Cuota media aleatorio | Alcance líder | Alcance aleatorio | Brecha líder−aleatorio |
|---|---|---:|---:|---:|---:|---:|
| Facebook | Igual | 10 | 10 | 48,50% | 46,80% | 1,70 pp |
| Facebook | Adaptativa | 15 | 5 | 49,52% | 40,20% | 9,32 pp |
| Email | Igual | 10 | 10 | 46,69% | 43,98% | 2,70 pp |
| Email | Adaptativa | 14,95 | 5,05 | 46,85% | 37,07% | 9,78 pp |

Con p=5%, el líder recibe 15 exposiciones en 100% de escenarios Facebook y 99,5% Email. Diferencia de brechas adaptativa−igual: Facebook +7,62 pp (IC normal pareado aproximado 95% [5,49;9,76]), Email +7,08 pp [4,80;9,35]. La suma de los alcances de los dos contenidos, expresada como puntos porcentuales respecto al tamaño de la red (puede llegar a 200%, no es número de usuarios únicos), cambia −5,57 pp [−7,72;−3,43] Facebook y −6,75 pp [−9,03;−4,48] Email. La redistribución reduce esa suma en este escenario, al favorecer al contenido que ya alcanza una parte amplia y presenta rendimientos decrecientes. Se evalúan también p=1,10,20,50%; no todos los intervalos excluyen cero. La retroalimentación modelada (una asignación a ronda 3 por crecimiento observado a ronda 2) puede amplificar la ventaja inicial, no demuestra que las plataformas reales operen así ni que toda regla adaptativa sea perjudicial. Los intervalos son descriptivos de Monte Carlo bajo esta configuración fija, no inferencia poblacional ni corrección por comparaciones múltiples.

**Validación.** Compilación completa forzada y siete baterías C++ en Linux; 100 casos sintéticos contrastados con Bellman–Ford; comprobación de conservación de presupuesto, clasificación de exposiciones, curvas no decrecientes, coincidencia de alcance final temporal y dominancia temprana, regla exacta de asignación, 32.000 cascadas. Segunda ejecución con igualdad exacta del CSV de cascadas, resúmenes, curvas y cuotas para ambos datasets. Se conservan las 32.000 filas individuales. Validación v0.7 Windows confirmada por el alumno; resultados coincidentes. Los destinos individuales se regeneran a partir de las secuencias deterministas y no se guardan por separado. La regla de selección, q=50%, cuotas 20/10/15/5 y umbral temporal 10 son decisiones experimentales del asistente, no estimadas de datos ni optimizadas. Sin sensibilidad a q, cuotas alternativas o competencia real. H5 recibe respaldo parcial: la cuota igual y la exposición adicional reducen la brecha en diversos escenarios; la cuota adaptativa la puede agravar. H6 (categorías) permanece opcional y no evaluada, no atribuir resultados.

**Prioridades para la siguiente etapa de memoria y figuras.** Generar figuras reproducibles de velocidad por ronda (E3 y E5), cociente respecto a azar junto con alcance absoluto y diferencia en pp (E3c), rendimiento marginal por semilla, comparación de coste de selección con intervalos/medianas de repeticiones sobre el mismo equipo y costes de centralidades separados, precisión frente a cobertura (E4), y brecha de alcance y suma de alcances por cuota (E5). Añadir análisis de sensibilidad si es viable y no desplaza la entrega; H6 no debe presentarse como verificada. Las figuras definitivas deben derivarse de los CSV, no de las ilustraciones de la conversación. Mantener claro el vínculo entre algoritmos de grafos y cada resultado. Completar bibliografía, revisión del enunciado, trazabilidad IA, contribuciones de los dos integrantes y entorno reproducible.

## 6. Reproducibilidad

Entorno del alumno: Windows, PowerShell 5.1, MSYS2 UCRT64 G++ 16.1.0, GDB 17.2, GNU Make 4.4.1 (`mingw32-make`), Git 2.56.1, Python 3.13.17, VS Code 1.148.0. Entorno de referencia fase 1: Linux, Python 3.13.5, pandas 2.2.3, NumPy 2.3.5. Dependencias directas fijadas en `requirements.txt`; faltan versiones transitivas definitivas y validación de una instalación limpia final. `requirements-validacion.txt` fija NetworkX para validación opcional. VS Code no es requisito; configuraciones de depuración Windows específicas del alumno. Los originales se colocan en `data/raw` y nunca se modifican. Comandos desde la raíz (Windows):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/auditar.py data/raw --out results/auditoria_local.json
.\.venv\Scripts\python.exe -u scripts/preprocesar.py
mingw32-make -B all test
.\.venv\Scripts\python.exe -u scripts/ejecutar_estructura.py
.\.venv\Scripts\python.exe scripts/comparar_estructura.py
```

Linux: Python 3.13 (`python3.13`), `.venv/bin/python`, `make -B all test`. Para validación opcional instalar `requirements-validacion.txt` y ejecutar `scripts/verificar_estructura.py --local` y `scripts/verificar_grafos_pequenos.py`. Los JSON locales se comparan campo a campo; tolerancia relativa 1e-12 para escalares flotantes. No se incluyen tiempos en las referencias. No requiere IA para reproducir.

Para v0.3, sobre la misma raíz y entorno virtual, después de compilar y probar:

```powershell
.\.venv\Scripts\python.exe -u scripts/ejecutar_centralidad.py
.\.venv\Scripts\python.exe scripts/comparar_centralidad.py
.\.venv\Scripts\python.exe scripts/analizar_centralidad.py
```

En Linux usar `.venv/bin/python`. Los dos primeros comandos ejecutan y comparan los resultados numéricos; el tercero genera rankings y resúmenes locales. Validación independiente opcional con NetworkX: `scripts/verificar_centralidad.py --local` (comparación sobre grafos completos potencialmente lenta), `--solo-pequenos` para casos sintéticos rápidos. No se requieren nuevas dependencias para las ejecuciones principales.

Para v0.4, tras reproducir las centralidades de v0.3 y aplicar la actualización sobre la misma raíz:

```powershell
mingw32-make -B all test
.\.venv\Scripts\python.exe -u scripts/ejecutar_difusion.py
.\.venv\Scripts\python.exe scripts/analizar_difusion.py
.\.venv\Scripts\python.exe scripts/comparar_difusion.py
```

Linux: `make -B all test` y `.venv/bin/python`. Los scripts generan resultados con sufijo `_local`; `--referencia` en los dos primeros scripts Python permite regenerar referencias, no necesario para la comparación normal. El simulador recibe archivos de grafo, candidatos, salida, repeticiones y semilla; las cinco probabilidades están fijadas en el código C++. `results/difusion_*.csv` conserva cada cascada (incluyendo curva de activaciones acumuladas), `resumen_difusion_*.csv` las estadísticas, `curvas_difusion_*.csv` las curvas medias, y `candidatos_difusion_*.txt` las cohortes exactas. No se requieren dependencias adicionales. Para reproducir desde cero se ejecuta primero el preprocesamiento y la centralidad local. Los tiempos dependen del equipo y no forman parte de la comparación.

Para v0.5, tras reproducir las centralidades de v0.3:

```powershell
mingw32-make -B all test
.\.venv\Scripts\python.exe -u scripts/ejecutar_influencia.py
.\.venv\Scripts\python.exe scripts/analizar_influencia.py
.\.venv\Scripts\python.exe scripts/comparar_influencia.py
```

Linux: `make -B all test` y `.venv/bin/python`. Los archivos `results/influencia_*.csv`, `seleccion_influencia_*.csv`, `rankings_influencia_*.txt`, `resumen_influencia_*.csv` y `tiempos_influencia_*.csv` conservan realizaciones, candidatos y órdenes, parámetros derivados, estadísticas y tiempos respectivamente. Las ejecuciones normales escriben `_local`; `--referencia` regenera las referencias. La comparación excluye tiempos y normaliza terminadores de línea. No se requieren nuevas dependencias. Se reutilizan los JSON de centralidad `_local`.

Para v0.6, después de aplicar el ZIP sobre la misma raíz:

```powershell
mingw32-make -B all test
.\.venv\Scripts\python.exe -u scripts/preprocesar_kuairec.py
.\.venv\Scripts\python.exe -u scripts/ejecutar_recomendacion.py
.\.venv\Scripts\python.exe scripts/analizar_recomendacion.py
.\.venv\Scripts\python.exe scripts/comparar_recomendacion.py
```

Linux: `make -B all test` y `.venv/bin/python`. Sin dependencias nuevas. Opcional `scripts/verificar_recomendacion.py` contrasta 12 usuarios con una referencia NumPy matricial. La salida local usa `_local`; para regenerar referencias copiar el JSON de preprocesamiento local a `kuairec_preprocesado.json` y usar `--referencia` en ejecución y análisis. Los hashes de los cuatro ficheros preprocesados se comparan exactamente; rankings por texto normalizando terminadores de línea, métricas con tolerancia numérica 1e-8. Los tiempos se excluyen. `data/raw/KuaiRec.zip` permanece intacto. Los ficheros preprocesados no se distribuyen; se generan desde el original.

Para v0.7, conservando el proyecto anterior:

```powershell
mingw32-make -B all test
.\.venv\Scripts\python.exe -u scripts/ejecutar_hibrida.py
.\.venv\Scripts\python.exe scripts/analizar_hibrida.py
.\.venv\Scripts\python.exe scripts/comparar_hibrida.py
```

Linux: `make -B all test`, `.venv/bin/python`. Sin dependencias nuevas. Los CSV `hibrida_{facebook,email}.csv`, `resumen_hibrida_*.csv`, `curvas_hibrida_*.csv` y `cuotas_hibrida_*.csv` contienen realizaciones, estadísticas, curvas y comparaciones de cuotas. Los resultados locales llevan `_local`; `--referencia` en ejecución y análisis regenera los resultados de referencia. Se compara texto normalizando terminadores de línea, sin mediciones de tiempo de pared. No se necesita regenerar KuaiRec. La fase de implementación principal queda completada, pero quedan análisis finales, posibles extensiones opcionales y memoria PDF.

## 7. Discusión y limitaciones (provisional)

Los datasets no son muestras representativas equiparables de toda una plataforma. Los grafos de amistad, comunicación y consumo representan relaciones distintas. La propagación real depende también de conducta individual, tiempo y mecanismos de exposición no observados. Los resultados estructurales caracterizan el potencial de alcanzabilidad, no viralidad empírica. Queda desarrollar los experimentos restantes, visualizaciones definitivas, métricas de rendimiento, cierre del entorno y documentación final. No atribuir a los alumnos contribuciones no realizadas.

## 8. Registro acumulativo de uso de IA y aportaciones

| Etapa | Uso de ChatGPT | Aportaciones y validación humana observadas |
|---|---|---|
| Selección del tema | Propuestas, roadmap, investigación inicial de datasets y viabilidad. | El alumno elige redes sociales y plantea vídeos cortos, solicita viabilidad y aprueba el enfoque. |
| Fase 1 | Script de auditoría, análisis de archivos, interpretación, diseño experimental y documentación. | El alumno proporciona originales y reproduce auditoría en Windows con igualdad exacta. |
| Entorno | Instrucciones y paquete de prueba, diagnóstico de rutas MSYS2 y selección de depuradores. | El alumno instala y configura herramientas, ejecuta y confirma pruebas Python y C++. |
| v0.1 | Código Grafo/BFS/DFS, preprocesamiento, tests, Makefile, documentación y pruebas Linux. | El alumno ejecuta preprocesamiento, compilación, tests y BFS en Windows; coincidencia confirmada. |
| v0.2 | Diseño, implementación de algoritmos de estructura, pruebas, verificación NetworkX, resultados y memoria inicial. | El alumno autoriza continuar y solicita memoria acumulativa. El alumno aplicó la actualización, ejecutó las pruebas y confirmó resultados coincidentes en Windows. |
| v0.3 | Diseño e implementación Brandes y armónica, pruebas, comparación de rankings, resultados y memoria. | El alumno confirma v0.2, autoriza avanzar, compila v0.3, ejecuta las tres baterías de pruebas y reproduce centralidades y correlaciones en Windows. |
| v0.4 | Implementación C++ del modelo IC por arcos activos, diseño experimental, pruebas, 17.000 cascadas, análisis y documentación. | El alumno valida v0.3 en Windows y solicita continuar. El alumno confirma que todo funciona y los resultados coinciden en Windows. |

| v0.5 | Diseño de estrategias, implementación C++ de diversificación y voraz por conjuntos de alcanzabilidad, pruebas Warshall, 48.000 cascadas, intervalos Monte Carlo y documentación. | El alumno confirma v0.4 y autoriza avanzar. El alumno ejecutó v0.5 en Windows y confirmó que los resultados coinciden; destacó alcance relativo a baja transmisión, velocidad de expansión y coste computacional, y solicitó priorizar sus gráficas en la memoria final. |

| v0.6 | Diseño del protocolo de evaluación por pares, grafo bipartito ponderado en C++, rankings, métricas, validación matricial, análisis y documentación. | El alumno confirma v0.5, destaca mejoras relativas, velocidad, coste y solicita gráficas finales; autoriza avanzar. El alumno confirma que todo funciona perfectamente en Windows y solicita continuar. |

| v0.7 | Diseño e implementación de BFS temporal y exposiciones externas en C++, simulación de 32.000 cascadas, verificación Bellman–Ford, análisis pareado de calendarios y cuotas, actualización de memoria. | El alumno confirma v0.6 y autoriza avanzar. Validación v0.7 Windows confirmada por el alumno; resultados coincidentes. |

Debe completarse con nombres, contribuciones reales del segundo integrante, revisión crítica de algoritmos por ambos y decisiones adoptadas, conforme al enunciado. Este registro no sustituye la memoria final.


## 9. Análisis final v0.8 — tanda 1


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


**Registro de IA y aportación humana v0.8:** el alumno confirma la v0.7 en Windows, pide gráficas en tandas, interpretación realista y posibles extensiones. ChatGPT reanaliza los CSV, desarrolla el script y los intervalos, verifica regeneración y elabora figuras y documentación. Validación local de la nueva generación de figuras pendiente.


## 10. Análisis final v0.8 — tanda 2: estructura, centralidad y coste computacional

Fecha: 1 de diciembre de 2026. Tanda 1 validada por el alumno en Windows. Se reutilizan las salidas verificadas v0.2, v0.3 y v0.5. La novedad experimental es un ejecutable de benchmark C++17 independiente; no modifica ni sustituye los algoritmos ni las 97.000 cascadas previas.

### Estructura y centralidad

| Indicador | Facebook | Email-Eu-core |
|---|---:|---:|
| Grado medio de salida | 43,6910 | 24,8050 |
| Grado mediano de salida | 25 | 14 |
| Grado máximo de salida | 1045 | 333 |
| Grado cero de salida | 0 | 181 |
| Número de usuarios en top 1% (techo) | 41 | 11 |
| Cuota del grado total de salida del top 1% | 6,4459% | 8,7127% |
| Gini de grado de salida | 0,541413 | 0,616250 |
| Pares ordenados alcanzables | 100% | 78,5345% |
| Distancia media finita | 3,692507 | 2,652819 |

El Gini se calcula sobre todos los vértices (también los de grado cero), con grados ordenados crecientemente x_i: G=2 sum(i*x_i)/(n*sum(x_i))−(n+1)/n. La CCDF es P(D≥d), sobre todos los vértices; los grados cero se indican en la leyenda, no aparecen en eje log. No se ajusta ninguna ley de potencias, ni se afirma que las redes sean libres de escala. El grado total saliente contabiliza incidencias orientadas; en Facebook una arista no dirigida contribuye a dos grados.

F07 emplea como denominador todos los pares ordenados de usuarios distintos; incluye una categoría inalcanzable. La distancia media anterior está condicionada a pares alcanzables. En Email el 21,4655% de pares carecen de camino, aun con p=100%. La difusión híbrida puede crear nuevas oportunidades de exposición sin que exista un camino desde el origen. No se extrapolan cifras a otras redes.

F08 muestra los rangos medios por empates (normalizados como 100*rango/n), grado saliente frente a intermediación, para todos los usuarios. Spearman 0,7881 y 0,9390 respectivamente; grado vs armónica 0,5263 y 0,9656. Usuario 58 (ID original) destacado. Correlación global elevada no garantiza equivalencia del top-k o del alcance: en Email se observan 81 coincidencias de 100 entre grado/intermediación; en Facebook 15. La red de Email no es una red de seguidores de creadores.

### Protocolo del benchmark

`make benchmark` (Windows: `mingw32-make benchmark`) compila `src/main_rendimiento.cpp` reutilizando el núcleo existente, con C++17, -O2, g++ 14.2.0 en referencia Linux x86_64; AMD EPYC 9V74 (modelo informado por lscpu), 5 CPU lógicas visibles. Monohilo. `scripts/ejecutar_rendimiento.py` registra entorno; un calentamiento completo no registrado y cinco repeticiones registradas por red. Medición de reloj monotónico `steady_clock`, tiempo de pared en ms. Se excluye lectura del grafo, escritura de salidas y destrucción fuera de los intervalos cronometrados. El orden de etapas es fijo; los tiempos son descriptivos y dependen de la máquina y carga. Los cuartiles Q1 y Q3 describen dispersión entre cinco repeticiones, no son intervalos de confianza. La aleatoria se promedia sobre 1.000 selecciones por repetición y la evaluación sobre 200 realizaciones por p, con 20 semillas por grado. No se incluyen las seis estrategias en esta microevaluación. Semilla base 55026, mismo pool v0.5 (101 y 78), 64 escenarios de entrenamiento, cinco p. Para cada p se mide sorteo y construcción de la red activa por separado del BFS; se mide precálculo de coberturas (incluye generar arcos activos de entrenamiento) por separado de la selección voraz. Rankings C++ por métrica redondeada a 12 decimales, empate por ID; se comprueba que la cardinalidad de pool y cobertura acumulada final de entrenamiento y suma de alcances de evaluación de grado k=20 coinciden con v0.5 en los 10 pares red/p y las cinco repeticiones. No es una comparación de todos los IDs individuales. El código de benchmark no altera código de producción.

270 filas de tiempos (27 etapas/configuraciones × 5 repeticiones × 2 redes). Resumen por etapa, mediana, Q1, Q3, mínimo y máximo. Para los costes combinados, sumar etapas dentro de cada repetición y tomar la mediana de esas sumas, no sumar medianas. Voraz con candidatos preparados excluye cálculo previo de centralidades, rankings, diversificación, construcción del pool y arcos; incluye entrenamiento por p y selección. Voraz desde grafo cargado incluye todas esas etapas previas. En una aplicación que reutiliza los rankings, parte de ese coste se amortiza; no confundir coste de preparar con coste marginal de recuperar una selección ya hecha. Grado usa directamente tamaños de listas y ordenación O(V log V); cálculo de grado saliente O(V) en esta representación; cálculo conjunto de grados de entrada y salida O(V+E); Brandes+armónica exactos O(V(V+E)); diversificar O(k(V+E)); entrenamiento O(RC(V+E)) en peor caso (también sorteo de arcos por escenario); voraz con bitsets O(kCR ceil(V/64)); BFS O(V+E). Preparación de arcos incluye proyección y ordenación, no debe confundirse con BFS. El payload de bitsets es C R ceil(V/64) palabras de 64 bits, excluye vectores, grafo y otros buffers. No se midió RSS/pico de memoria.

### Resultados (medianas Linux, ms)

| Etapa | Facebook | Email |
|---|---:|---:|
| Aleatoria (una selección de 20) | 0,001431 | 0,000485 |
| Grado y ranking | 0,2527 | 0,0513 |
| Diversificación, k=20 | 5,955 | 0,794 |
| Centralidades conjuntas | 1017,149 | 69,540 |
| Rankings armónica/intermediación | 0,474 | 0,102 |
| Preparación arcos | 2,274 | 1,666 |
| Construcción de pool | 0,014 | 0,012 |
| Coberturas de entrenamiento, p=10% | 372,085 | 75,636 |
| Selección voraz (coberturas ya calculadas), p=10% | 22,497 | 4,221 |
| Voraz, candidatos/arcos preparados, p=10% | 394,120 | 79,857 |
| Voraz, desde grafo cargado, p=10% | 1420,604 | 152,741 |
| Sorteo y red activa, una realización p=10% | 1,62948 | 0,28973 |
| BFS de una realización, p=10%, 20 semillas grado | 0,08004 | 0,01495 |

En Facebook, con p=10% y k=20, diversificar mejora 2,8391 pp sobre grado frente a 3,0520 pp del voraz. Consigue aproximadamente el 93% de la mejora del voraz, a ~1/66 del tiempo de entrenamiento+selección del voraz con candidatos y arcos preparados (y ~1/239 del coste desde grafo cargado); diferencia entre los alcances medios de ambos 0,2129 pp, aproximadamente 8,6 usuarios. Es una comparación descriptiva, no un contraste de equivalencia; el coste no incluye el coste de contratar semillas. En Email diversificar mejora 0,2925 pp y voraz 1,5090 pp: la elección cambia con la topología. A p=50% en Facebook, diversificar mejora 0,3063 pp y voraz 0,2716 pp: no afirmar que la estrategia voraz domine. En Email p=1%, k=20, voraz queda 0,1383 pp por debajo de grado. La complejidad de un algoritmo no equivale automáticamente a mayor valor de negocio. No se ha medido escalabilidad en muestras de tamaño controlado ni rendimiento a escala de plataformas. Las centralidades se calculan conjuntamente, por lo que su coste no puede atribuirse por separado a cercanía o intermediación. La activación de arcos en la implementación recorre también candidatos inversos de la proyección Email para mantener acoplamiento; no es una implementación optimizada exclusivamente para el original. En Facebook el coste de construir la red activa supera ampliamente el BFS, lo que motiva reutilizar realizaciones para comparar estrategias; no demuestra que sea así en todas las implementaciones.

### Figuras y reproducibilidad

`python scripts/graficas_estructura.py` emplea resultados locales; `--referencia` usa datos Linux. PNG a 300 ppp y SVG vectorial. F06 CCDF de grados; F07 distancias y pares inalcanzables; F08 rangos grado/intermediación; F09 tiempos por etapa (p=10% para entrenamiento, mediana y Q1–Q3; log); F10 sorteo/red activa vs BFS por p (mediana, Q1–Q3, log); F11 coste y mejora p=10%, k=20 (dos estados de preparación del voraz). Escalas de rangos y costes compartidas donde resulta útil. Tablas `tabla_estructura.csv`, `tabla_distancias.csv`, `tabla_rendimiento.csv`, `tabla_coste_beneficio.csv`. Referencia numérica incluida; las figuras se regeneran localmente, no se necesitan descargas separadas. Tiempos de Windows no deben coincidir con Linux; las comprobaciones deterministas sí. Próxima tanda: recomendación, concentración, retroalimentación, incertidumbre.

### Registro de IA

El alumno confirma que la tanda 1 funciona, aprueba continuar y solicita generar las figuras localmente sin descargar cada imagen. ChatGPT recupera los paquetes previos, desarrolla y compila el benchmark, mide cinco repeticiones y calentamiento por red, verifica controles contra v0.5, crea y revisa las seis figuras y documenta resultados/limitaciones. Validación local tanda 2 pendiente. No se atribuyen aportaciones no observadas al segundo integrante.

---

## v0.8 — Tanda 3: recomendación, concentración y retroalimentación

### Datos y protocolo

Análisis secundario de los resultados v0.6 (112.880 posiciones, 1.411 usuarios, 4 métodos, 20 posiciones por usuario) y v0.7 (32.000 cascadas). No se entrenan nuevos recomendadores, no se cambian parámetros ni se mezclan identidades entre redes. Se verifican SHA-256 de los ficheros procesados de entrenamiento y prueba; se contrasta el grado de entrenamiento y la etiqueta de relevancia de cada recomendación contra dichos ficheros, unicidad usuario/método/vídeo, puestos 1–20, precisiones individuales y agregadas, cobertura y contrastes de cuotas. El preprocesamiento Linux se regeneró desde KuaiRec.zip y coincidieron los hashes de referencia. Se ejecutó el script en modo referencia y en modo local con copias de los mismos CSV de referencia renombradas; las cinco tablas son idénticas byte a byte. Esto valida las rutas y reproducibilidad con los mismos datos, no sustituye la ejecución Windows. Tanda 2: alumno solicita continuar, no comunica los tiempos de Windows ni una validación explícita de esos resultados.

### Concentración y calidad

Para cada k=5,10,20 y método se cuenta el número de posiciones de recomendación asignadas a cada uno de los 3327 vídeos (incluidos los ceros). Cobertura = fracción con al menos una posición; Gini = 2 sum(i x_i)/(n sum(x_i)) − (n+1)/n, x_i ordenados ascendentemente, i=1..n. Lorenz: acumulados normalizados de esa misma distribución. Cuota top 1%: suma de posiciones de los 34 vídeos más recomendados por cada método (ceil(0,01 n); no necesariamente los mismos vídeos ni los más populares durante entrenamiento). HHI=sum(s_i²), donde s_i es la cuota de posiciones; catálogo efectivo = 1/HHI (número equivalente de vídeos con reparto uniforme). Estas son métricas de exposición simulada mediante rankings, no impresiones reales ni alcance viral. La precisión es binaria (watch_ratio >= 1); la cobertura no equivale a diversidad semántica. Resultados k=10:

| Método | Precisión (%) | Vídeos distintos | Gini | Cuota top 1% (%) | Catálogo efectivo |
|---|---:|---:|---:|---:|---:|
| Aleatoria | 32,8916 | 3287 | 0,2634 | 2,4451 | 2721,55 |
| Popularidad | 85,2870 | 102 | 0,9839 | 67,1510 | 59,44 |
| Afinidad binaria | 75,0177 | 877 | 0,8997 | 22,5230 | 305,98 |
| Afinidad ponderada | 83,5578 | 393 | 0,9662 | 45,9674 | 109,83 |

Ponderada amplía cobertura 3,85× respecto a popularidad y reduce la concentración del top 1% en 21,18 pp, con pérdida media de precisión de 1,7293 pp (IC normal pareado por usuario v0.6 [-2,3349; -1,1236] pp). La mejora en cobertura no implica que la exposición sea uniforme. Para k=10, ponderada supera a popularidad en 304 usuarios (21,55%), empata en 658 (46,63%) y empeora en 449 (31,82%); binaria mejora en 201, empata en 380 y empeora en 830; azar 19, 26, 1366. Se comparan aciertos por usuario con el mismo k, sin inferir un test causal ni generalizar a otros usuarios.

### Deciles según popularidad de entrenamiento

Se ordenan todos los vídeos por grado (número de aristas positivas de entrenamiento), empate por ID interno ascendente; se dividen en diez grupos con np.array_split (333 o 332 vídeos). Los empates pueden caer en deciles adyacentes. El decil 10 tiene los grados más altos. Se mide cuota de pares reservados por grupo, proporción positiva de esos pares, cuota de posiciones recomendadas, aciertos y número de vídeos distintos. El grado no es número de seguidores, ni el decil indica antigüedad o condición de pequeño creador. La proporción de pares reservados por decil ronda el 10%, de modo que no hay una gran diferencia de disponibilidad entre deciles en esta muestra. La tasa de positivos de prueba crece del 0,8992% (D1) al 75,6003% (D10); asociación predictiva dentro de la división por pares, no causal ni cronológica. Parte de la ventaja de popularidad se explica por la prevalencia de relevancia en vídeos con alto grado. El universo de candidatos incluye solo pares reservados observados, no todos los contenidos futuros.

| Método (k=10) | Cuota fuera de D10 (%) | Posiciones fuera D10 | Aciertos fuera D10 | Vídeos distintos fuera D10 | Vídeos fuera D10 con >=1 acierto |
|---|---:|---:|---:|---:|---:|
| Aleatoria | 90,3118 | 12743 | 3597 | 2959 | 1742 |
| Popularidad | 0 | 0 | 0 | 0 | 0 |
| Afinidad binaria | 31,7364 | 4478 | 3010 | 558 | 495 |
| Afinidad ponderada | 2,7073 | 382 | 256 | 105 | 83 |

La precisión fuera de D10 es 28,23% azar, 67,22% binaria y 67,02% ponderada (condicionada a los vídeos que selecciona cada método; no comparación causal con idénticos vídeos). Popularidad no tiene recomendaciones fuera del decil superior, por lo que su precisión allí no está definida. Las variantes de afinidad no recomiendan ningún vídeo de D1–D3 con k=10. Por ello, afirmar que la personalización resuelve la visibilidad de todos los contenidos minoritarios sería excesivo. El 90% inferior incluye vídeos moderadamente populares; no es una definición de nicho temático. Los 17 vídeos sin aristas positivas no tienen representación colaborativa. Hipótesis de aplicación: explorar una cuota de descubrimiento o reordenación que combine afinidad y penalización de concentración, y medir precisión, cobertura, satisfacción y exposición. No se implementa ni evalúa todavía esa nueva política.

### Retroalimentación y coste de exposición

Se recalculan contrastes pareados de cuota adaptativa (15/5 según alcance orgánico a ronda 2) frente a igualitaria (10/10) por red y p, usando las mismas 200 realizaciones. Brecha = alcance líder menos alcance origen aleatorio; suma = alcances por contenido sumados (puede exceder 100%, no usuarios únicos). IC normal pareado 95%, sin corrección por comparaciones múltiples, condicionado a la topología y al modelo. A p=5% la brecha aumenta 7,62 pp en Facebook [5,49;9,76] y 7,08 en Email [4,80;9,35]. La suma disminuye 5,57 pp [-7,72;-3,43] y 6,75 pp [-9,03;-4,48], respectivamente. A p=10% y 20% se mantiene la dirección del efecto con IC que excluyen 0 para ambas métricas en ambas redes. A p=1% el aumento de brecha es positivo, pero los IC de la suma incluyen cero; a p=50% los IC de ambas métricas incluyen cero en las dos redes. No generalizar a toda probabilidad ni concluir que cualquier recomendador adaptativo empeora la eficiencia. El modelo no incluye calidad intrínseca desigual, competencia exclusiva, señal de satisfacción ni aprendizaje iterativo de recomendadores.

Se clasifica cada exposición externa de v0.7 (20 por cascada; 4.000 por combinación red,p,origen,política): activación externa de susceptible, rechazo de susceptible, redundancia (ya informado antes de procesar la exposición, incluida activación orgánica de esa misma ronda). Las tres categorías son mutuamente excluyentes y suman 100%. Con p=10%:

| Red | Origen | Redundancia temprana (%) | Redundancia repartida (%) | Redundancia tardía (%) |
|---|---|---:|---:|---:|
| Facebook | Aleatorio | 0,05 | 5,425 | 11,675 |
| Facebook | Líder | 2,425 | 17,85 | 41,825 |
| Email | Aleatorio | 0,20 | 10,125 | 27,225 |
| Email | Líder | 3,125 | 30,15 | 65,025 |

En Email, origen líder, las activaciones externas caen del 49,125% al 17,675% de intentos al retrasar exposición. Esto no es pérdida de alcance final en el modelo estático: las recomendaciones redundantes apuntan a personas que ya conocen el contenido. Es una pérdida de oportunidades de activación directa y puede motivar reasignación adaptativa a usuarios aún no expuestos, hipótesis no contrastada aquí. Las rondas no equivalen a tiempo real. En plataformas reales puede existir valor en exposiciones repetidas; el modelo lo descarta por construcción. El éxito temprano no identifica por sí solo calidad; puede depender de la posición del origen. Los experimentos de difusión y de KuaiRec no identifican una relación causal entre afinidad, retención y viralización comercial.

### Figuras y reproducibilidad

`python scripts/graficas_recomendacion.py` utiliza CSV locales y ficheros procesados previos; `--referencia` usa CSV/JSON de referencia y requiere los mismos ficheros procesados verificados. No se necesita recompilar C++ ni instalar dependencias nuevas. Salida `results/figuras/tanda3`: F12 precisión/cobertura k=5,10,20; F13 curvas de Lorenz y Gini k=10; F14 cuota por decil y relevancia de prueba; F15 comparación pareada por usuario; F16 cambio de brecha y suma con IC; F17 composición de exposiciones externas p=10%. PNG 300 ppp y SVG. Cinco tablas: `tabla_concentracion_recomendacion.csv`, `tabla_deciles_popularidad.csv`, `tabla_precision_pareada.csv`, `tabla_efecto_cuotas.csv`, `tabla_eficiencia_exposiciones.csv`. Precisión ausente en estratos sin recomendaciones (CSV vacío, no cero). Figuras generadas y revisadas en Linux; el alumno las regenera localmente. No se requiere descargar imágenes separadas. Próxima tanda: sensibilidad, aplicaciones y conclusiones; distinguir evidencia, hipótesis y limitaciones.

### Registro de IA

El alumno pide continuar con la tercera tanda y previamente indicó que generará figuras localmente. ChatGPT recupera los resultados de referencia, regenera los ficheros procesados KuaiRec y verifica hashes, desarrolla el script de análisis secundario, genera y revisa seis figuras, recalcula cinco tablas y valida modos de lectura con entradas idénticas. Documenta resultados e interpretación y actualiza la memoria acumulativa. No se atribuyen aportaciones no observadas al compañero.


---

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

---

# v0.8 — Tanda 5: selección de figuras y guion de la memoria final

**Decisión editorial (1 de diciembre de 2026).** El alumno pide que la memoria sea proporcionada a segundo curso de Ingeniería Informática. La memoria acumulativa conserva todos los experimentos como respaldo; no se entregará literalmente como PDF. No se añaden simulaciones ni se amplía el alcance de la implementación.

## 1. Comprobaciones y alcance

Se ha vuelto a leer el enunciado `AED1.Actividad.T4.pdf`, pp. 1–2. Exige problema práctico, datasets justificados, núcleo C++ relacionado con grafos de clase, programas reproducibles, visualización, conclusiones, memoria PDF, código, documentación de IA y aportaciones individuales. No indica número obligatorio de páginas. La propuesta editorial es **14–18 páginas de cuerpo principal**, flexible, más anexos solo si aportan valor. No confundir propuesta con requisito docente.

Se han inspeccionado las 21 figuras PNG de las tandas 1–4, y comprobado que están acompañadas de sus 21 SVG. El 1 de diciembre se ha ejecutado `make test` sobre el proyecto reconstruido de las fases anteriores en Linux: 8/8 baterías correctas. `python scripts/comparar_sensibilidad.py` devuelve coincidencia para Facebook y Email; compara archivos locales de referencia generados en Linux en la fase anterior. No es una nueva ejecución de las 43.200 cascadas ni una verificación de Windows. La aprobación del alumno permite seguir, pero no se dispone de las salidas de las últimas tandas ni de los tiempos Windows de la tanda 2. La memoria mantiene esta distinción. Queda una revisión final de compilación desde una extracción limpia, dependencias, instrucciones y autoría.

## 2. Selección de figuras experimentales

Nueve figuras para el cuerpo principal; las demás quedan como soporte (anexos opcionales o resultados reproducibles, sin necesidad de incluirlas todas en el PDF). Conservar identificadores de origen Fxx para rastreabilidad; la numeración de la memoria será consecutiva según orden de aparición. No reducir F01 a media columna: contiene ocho paneles. Mostrar junto a ella el alcance absoluto, por tabla o F02 si hay espacio. No interpretar razones altas como alcance masivo.

| ID | Archivo en results/figuras | Destino | Uso o justificación |
|---|---|---|---|
| F01 | tanda1/F01_eficiencia_relativa.svg | Principal | Mejora frente al azar según p y k. Acompañar de valores absolutos. |
| F02 | tanda1/F02_alcance_baja_transmision.svg | Soporte | Complemento de F01; tabla breve en el cuerpo. |
| F03 | tanda1/F03_rendimiento_marginal.svg | Soporte | Rendimientos decrecientes; resumir en párrafo y tabla. |
| F04 | tanda1/F04_velocidad_hibrida.svg | Principal | Misma exposición, distinto momento: diferencia temporal. |
| F05 | tanda1/F05_horizonte_temporal.svg | Soporte | Complemento de F04 para otras probabilidades. |
| F06 | tanda2/F06_distribucion_grado.svg | Soporte | Desigualdad del grado; no afirmar ley de potencias. |
| F07 | tanda2/F07_distancias_alcanzabilidad.svg | Soporte | Sustituible por tabla de conectividad y distancias. |
| F08 | tanda2/F08_rangos_centralidad.svg | Principal | Diferencia entre grado e intermediación en las redes. |
| F09 | tanda2/F09_coste_etapas.svg | Soporte | Desglose del benchmark; tabla breve. |
| F10 | tanda2/F10_coste_cascada.svg | Soporte | Generación de arcos vs BFS; detalle técnico. |
| F11 | tanda2/F11_coste_beneficio.svg | Principal | Coste frente a mejora de alcance; especificar hardware y preparación. |
| F12 | tanda3/F12_precision_cobertura.svg | Principal | Precisión y cobertura de recomendadores. |
| F13 | tanda3/F13_lorenz_exposicion.svg | Soporte | Lorenz y Gini; no es necesario explicar ambas métricas en profundidad. |
| F14 | tanda3/F14_deciles_popularidad.svg | Principal | Concentración de recomendaciones y relevancia de prueba por decil. |
| F15 | tanda3/F15_precision_por_usuario.svg | Soporte | Heterogeneidad individual. |
| F16 | tanda3/F16_efecto_cuotas.svg | Principal | Retroalimentación: diferencia de brecha y suma de alcances. |
| F17 | tanda3/F17_eficiencia_exposicion.svg | Soporte | Activaciones, rechazos y redundancias. |
| F18 | tanda4/F18_decaimiento_temporal.svg | Principal | Con decaimiento, recomendar pronto mejora el alcance final. |
| F19 | tanda4/F19_aceptacion_externa.svg | Soporte | Sensibilidad a q. |
| F20 | tanda4/F20_objetivo_horizonte.svg | Principal | Optimizar alcance a tres rondas frente a alcance final. |
| F21 | tanda4/F21_mapa_sensibilidad.svg | Soporte | Interacción p, q y h; matriz completa opcional. |

Prioridades de maquetación: unidades y denominadores en cada pie; F01 usa escalas logarítmicas; F11 usa eje de tiempo logarítmico; F16 es suma de alcances, no audiencia única; F04 y F18 usan colores diferentes para «temprana» en las versiones originales, armonizar al maquetar o regenerar conservando datos (las leyendas ya identifican las series). Usar PNG 300 ppp si el editor no soporta SVG. Evitar figuras diminutas, títulos duplicados y pies que repitan literalmente el texto. Las mediciones locales de Windows pueden variar y no se mezclarán con las medianas de Linux sin identificar cada entorno.

## 3. Diagramas didácticos

Se han preparado cinco diagramas sintéticos con Matplotlib (sin datos ni dependencias nuevas), todos en SVG y PNG 300 ppp. Generación: `python scripts/graficas_diagramas.py`, salida `results/figuras/tanda5/`. Ilustran el código existente; no constituyen resultados empíricos ni representan plataformas comerciales.

| ID | Archivo (sin extensión) | Destino |
|---|---|---|
| D01 | D01_flujo_proyecto | Opcional: resumen visual de los dos bloques y C++/Python. |
| D02 | D02_adyacencia_bfs | Principal: grafo dirigido, listas y distancias desde 0; -1 indica inalcanzable. |
| D03 | D03_cascada_hibrida | Principal: arcos activos y exposición externa; orden orgánica/exposición/nuevo frente. |
| D04 | D04_cobertura_marginal | Soporte o principal si la explicación del voraz lo necesita: ejemplo de unión de bitsets. |
| D05 | D05_grafo_bipartito | Principal: camino usuario–vídeo–usuario–vídeo y separación de prueba. |

## 4. Guion de redacción (no es la memoria definitiva)

| Sección | Extensión orientativa | Contenido imprescindible |
|---|---:|---|
| Introducción y objetivos | 1 pág. | Problema real y preguntas: alcance, rapidez, coste, recomendación. |
| Datos y representación | 2 págs. | Tabla de los tres datasets, aristas dirigidas/no dirigidas, bipartito, D02, preprocesamiento y separación de prueba. |
| Algoritmos y metodología | 3–4 págs. | BFS, DFS, conectividad, grado/cercanía/intermediación, cascada, selección diversificada/voraz, D03, D05, afinidad. Explicar ideas y costes; no copiar archivos enteros. Semillas, p, k, repeticiones y comparación pareada. |
| Resultados sociales | 3–4 págs. | F08, F01, F04, F11; tabla de conectividad, alcance absoluto y rendimientos marginales. |
| Recomendación y exposición | 2–3 págs. | F12, F14, F16; KuaiRec con definición de relevancia y contraste de políticas. |
| Sensibilidad y aplicaciones | 2 págs. | F18, F20; distinguir decaimiento simulado de predicción comercial. |
| Conclusiones, reproducibilidad y uso de IA | 1–2 págs. | Responder a objetivos, limitaciones, instrucciones para reproducir, contribuciones reales, referencias. |

La estimación es orientativa; portada, índice y referencias pueden modificar la extensión. Usar anexos para protocolos detallados, contraste estadístico, variantes y tablas completas, no para repetir todas las gráficas. Una tabla de complejidades basta para el cuerpo. Explicar IC de forma breve (incertidumbre de Monte Carlo bajo el modelo, no garantía estadística sobre plataformas); detalles de bootstrap y Gini/HHI pueden quedar en soporte. Priorizar conceptos del temario. No afirmar que los datos representan cascadas reales, que p o q son tasas observadas, que las rondas son horas, que popularidad de un vídeo equivale a seguidores o que las plataformas premian necesariamente el éxito temprano. H6 se deja sin evaluar y no se presentará como resultado.

## 5. Resultados imprescindibles para la síntesis

- Con p=1%, k=1, Facebook: voraz 143,19 frente a 14,15 usuarios de media (10,12×, 3,55% frente a 0,35% de la red). No presentar como viralización masiva. Con k=10 grado 3,12× frente al azar.
- Con p=10%, k=20, Facebook: 73,08% grado, 75,92% diversificada y 76,13% voraz. Diversificación obtiene cerca del 93% de la mejora del voraz sobre grado, ~66 veces menos tiempo (Linux, candidato preparado para voraz; mediana). No extrapolar a escala industrial.
- Con p=10% y presupuesto de 20 exposiciones externas, Facebook: 43,44% temprano frente a 11,90% tardío tras cinco rondas; mismo alcance final en modelo constante. Con h=3, q=50%, 34,44% frente a 15,35% final (nuevo experimento con nuevos escenarios).
- KuaiRec top-10: popularidad 85,29% precisión y 102 vídeos distintos; afinidad ponderada 83,56% y 393. Popularidad destina 100% de posiciones al decil superior; afinidad ponderada 97,29%, binaria 68,26%. No confundir precisión con satisfacción ni cobertura con diversidad temática.
- Con p=5%, cuota adaptativa amplía brecha líder/aleatorio y reduce suma de alcances respecto a cuota igualitaria en ambas redes. Es una regla simulada concreta, no una evaluación de TikTok.
- Con p=10%, k=10, Facebook: voraz temporal 62,61% a ronda 3 y voraz final 12,34%; alcance final 75,38% y 75,53%. Diversificada 62,19% a ronda 3; no se han medido tiempos del nuevo voraz temporal.

## 6. Pendientes antes de entregar

1. Redactar la v0.9 desde este guion, con referencias a fuentes primarias y métodos realmente usados.
2. Verificar instalación reproducible desde cero, fijar dependencias transitivas, comandos y enlaces de descarga; comprobar README y scripts sin rutas personales. Validación Windows de tandas recientes según evidencia aportada, no atribuir ejecuciones no confirmadas.
3. Revisar estilo y comentarios del código, nombres, organización y licencia/atribución de datasets; conservar resultados reproducibles y separar ficheros generados.
4. Incorporar nombres y aportaciones reales de ambos integrantes y registro transparente de asistencia de IA. Preparar defensa de BFS, DFS, centralidades, maximización y bipartito; comprobar comprensión real de los alumnos.
5. Exportar PDF, comprobar figuras, referencias, paginación y legibilidad; preparar paquete de código y resultados.

No se modifican archivos de otros proyectos. Tanda 5 no cambia los algoritmos ni las cifras. ChatGPT recuperó y contrastó los archivos, ejecutó las pruebas existentes y el comparador de sensibilidad, creó cinco diagramas y seleccionó el material. El alumno determinó el nivel de profundidad y pidió reducir complejidad de la memoria final. No se atribuye al segundo integrante ninguna actividad no acreditada.

---

# v0.9 — Borrador LaTeX y reproducción consolidada (1 de diciembre de 2026)

Se revisaron las dos páginas del enunciado `AED1.Actividad.T4.pdf` y las 16 páginas de la memoria anterior de la tienda online. El enunciado de grafos no prescribe índice o número de páginas: exige T1–T5, núcleo C++ vinculado al temario, investigación aplicada, resultados verificables, PDF, código, documentación de IA y aportaciones individuales. Se conserva la estructura de análisis/diseño, código, informe de desarrollo y conclusiones de la práctica anterior, ampliándola con objetivos, metodología y resultados. El borrador `memoria/memoria.tex` se compila con pdfLaTeX, tiene nueve figuras experimentales y tres diagramas, 19 páginas totales (16 de contenido principal), referencias y campos explícitos pendientes. No se trasladan los nombres del segundo integrante, aportaciones ni horas de la práctica anterior sin confirmación. Se ha destacado BFS, DFS, componentes, traspuesto, articulaciones y Warshall como referencia de pruebas. Brandes, cascada, selección voraz y afinidad se explican como aplicaciones o ampliaciones, no se afirma que todas aparezcan en teoría. Se documenta el uso sustancial de ChatGPT (código, experimentos, documentación, visualizaciones y borrador), decisiones del alumno y validaciones Windows comunicadas. Falta revisión de comprensión y contribuciones reales del segundo miembro.

El proyecto se reconstruyó en una carpeta nueva a partir de las actualizaciones. Se preparó un ZIP consolidado, sin ejecutables, entorno virtual, resultados locales ni datos originales (416 MiB; revisar condiciones de redistribución). Contiene código, tests, resultados y todas las figuras de referencia, README de instalación, `requirements-entrega.txt` con versiones del entorno Linux, memoria PDF y fuente LaTeX. `scripts/obtener_datos.py` verifica tamaño y SHA-256, permite copiar originales o intentar descargar desde los enlaces públicos. Las páginas originales de Zenodo y Stanford SNAP están confirmadas; los MD5 de los tres archivos de Zenodo coinciden con la publicación. No se probó la descarga remota del ZIP, ni la instalación de los requisitos fijados en una venv nueva de Windows.

`reproducir.py` ejecuta la auditoría, preprocesamiento, compilación, ocho baterías de pruebas, experimentos completos, análisis, comparadores, benchmark y generación de las 26 figuras. Se ejecutó efectivamente en Linux desde la carpeta reconstruida, con los siete originales copiados y el entorno Python existente. Todas las comparaciones de resultados deterministas pasaron; se conservaron los tiempos de referencia Linux y los tiempos locales se excluyen de la igualdad. `scripts/verificar_figuras.py --autoprueba` compara las 16 tablas de figuras con tolerancias, comprueba los 26 pares de imágenes y detectó una modificación deliberada de un factor en una copia temporal. Las imágenes no se comparan píxel a píxel ni se verifica automáticamente que el código de dibujo corresponda a todos los datos; se entregan imágenes de referencia, scripts y datos para inspección manual. Se ejecutó además la comprobación independiente de estructura y centralidad con NetworkX (48 grafos pequeños para cada familia, y las dos redes reales), y los 48 rankings con referencia matricial NumPy, con resultados coincidentes. Los logs se incluyen en docs con rutas del entorno sustituidas por rutas relativas. El README proporciona ejemplos manuales independientes: 143,19/14,15 = 10,1194 para influencia Facebook p=1%, k=1; 14.110 recomendaciones de popularidad top-10, precisión 0,8528703 y 102 vídeos distintos para KuaiRec. Los números se recalcularon a partir de CSV locales. Se verificó visualmente la paginación del PDF y se revisaron las figuras incluidas.

Pendiente antes de v1.0: revisión del texto por los dos alumnos, confirmar autores, contribuciones y valoraciones, prueba desde extracción del paquete en Windows y entorno limpio con requisitos fijados, revisar distribución de originales y límite de entrega, revisión técnica final del código y uniformidad visual. No se añade nueva experimentación. No se modifica la biblioteca de otros proyectos.


---

# v0.9.1 — Automatización de la entrega (2 de diciembre de 2026)

Se confirma que los integrantes son Guzmán Rico Chazarra e Iván María Quereda Herrero. Según la información facilitada por Guzmán, ambos participaron en la elección y orientación del tema, revisión de las partes importantes del código, seguimiento de la metodología, contraste local de resultados con Visual Studio Code, selección de resultados y revisión y redacción parcial de la memoria. Guzmán propuso estudiar velocidad, pérdida de interés, coste y aplicaciones a vídeos cortos y preparó el entorno. Las valoraciones personales propuestas deben reflejar el contraste entre la utilidad de la IA para abordar problemas más realistas y el aprendizaje menos profundo de implementación manual; la redacción atribuida a Iván requiere su conformidad. Se documentará expresamente la intervención extensa de ChatGPT en el código, metodología, experimentos, gráficas y borrador LaTeX.

Decisión editorial: conservar la memoria técnica como respaldo, redactar el PDF final como práctica de AED, con tono cercano al documento anterior, sin referirse a los estudiantes de forma externa ni citar a la propia asignatura o universidad como fuente bibliográfica. Destacar algoritmos del temario y explicar ampliaciones cuando sean necesarias. No incluir marcas de borrador, listas de tareas pendientes ni atribuir trabajos no realizados en el PDF final; distinguir limitaciones del modelo y posibles ampliaciones legítimas. Se conserva por ahora el PDF v0.9 sin cambios, porque primero se cierra la entrega técnica.

Se acepta GitHub como complemento de la entrega oficial y una única descarga consolidada etiquetada v1.0 cuando se cierre el proyecto. El ZIP de LaTeX sirve solo para editar el documento; el ZIP completo sirve para reproducir los experimentos. No se ha publicado ningún repositorio en esta fase.

Se añade `iniciar.py` como entrada de terminal (sin dependencias externas propias). Con Python 3.13, G++ y GNU Make instalados, `py -3.13 iniciar.py --todo` en Windows o `python3.13 iniciar.py --todo` en Linux crea `.venv`, comprueba e instala las versiones de `requirements-entrega.txt`, verifica los requisitos, obtiene los originales que falten y ejecuta `reproducir.py`. La opción `--datos CARPETA` reutiliza archivos existentes; `--sin-descarga` exige que estén en `data/raw`. No se modifica la instalación global ni se reemplazan archivos originales incorrectos. Se añade progreso de descarga y se conservan SHA-256, copia temporal y limpieza ante error. El menú ofrece además `--pruebas`, `--figuras`, `--verificar`, `--independiente` y `--referencias`. Los modos de comprobación y figuras requieren resultados locales, sin recurrir silenciosamente a las referencias. Cada ejecución registra códigos de salida, duración, herramientas, dependencias, estado y salida de los subprogramas en JSON y log en `results/ejecuciones/`. El recuento final se obtiene leyendo los CSV y las figuras generadas; el comparador sigue comprobando el contenido de las tablas, no la igualdad visual de imágenes. El README se simplifica a un comando principal y conserva ejemplos de cálculo manual independientes. Se añaden cinco pruebas Python del lanzador y de la descarga simulada. La prueba negativa deliberada de una estructura local y la prueba negativa de una tabla verifican que el sistema rechaza datos alterados; se restauraron los archivos tras las pruebas.

Reproducción ejecutada desde la carpeta extraída de v0.9 en Linux, con `--todo --entorno-actual --datos` y las versiones exactas ya instaladas. Finalizó en 170,2 s en este entorno: siete originales con SHA-256 coincidente, ocho baterías C++ superadas, 140.200 cascadas, 112.880 recomendaciones, 16 tablas coincidentes, 21 gráficas y cinco diagramas. `--verificar` y `--figuras` terminaron con código cero. Se probó la creación de una venv nueva y la instalación se detuvo con error de pip al no encontrar distribuciones en el índice disponible en el entorno de ejecución; el informe registró estado error y código 1. Por tanto, la instalación limpia con acceso a Internet y la descarga remota real quedan para la verificación de entrega. La descarga simulada sí prueba progreso, integridad, reutilización y rechazo de archivos alterados. El núcleo C++, los parámetros y todas las referencias numéricas de v0.9 permanecen idénticos byte a byte; los cambios se limitan a automatización y documentación. No se redistribuyen los originales, el entorno virtual ni ejecutables. Las incidencias de validación se mantienen en el registro técnico, no como marcas de trabajo incompleto en el futuro PDF.

La opción `--independiente` del nuevo lanzador también concluyó correctamente: 48 grafos sintéticos, estructura y centralidades de ambas redes con NetworkX, y 48 rankings de KuaiRec con referencia matricial. Se verificó la extracción del ZIP en otra carpeta, el menú y el rechazo de la generación de figuras cuando aún no hay resultados locales.


---

# Revisión de entrega — fases 2, 3 y 4 (2 de diciembre de 2026)

Guzmán confirma que la ejecución desde una carpeta nueva de v0.9.1 en Windows, con copia de los siete originales desde el proyecto anterior, terminó sin problemas en aproximadamente cinco minutos y medio. Se considera validada por el usuario la instalación local de dependencias y la reproducción con datos existentes. No equivale a una prueba de descarga remota completa de originales. En Linux se conservan las comprobaciones y registros previos.

Se creó un repositorio Git local en rama main, configurando identidad y correo privado, y se comprobó la exclusión de datos originales/procesados, entorno virtual, ejecutables, resultados y figuras locales. Se añadió .gitattributes con LF y reglas binarias. El usuario confirma que `git push -u origin main` terminó correctamente (224 objetos, 10,40 MiB transferidos) y que `git status` muestra la rama sincronizada con origin/main y el árbol limpio. Repositorio: https://github.com/Namzugocir/AED-Grafos-Difusion. La publicación de la Release v1.0 y la comprobación de accesibilidad para el profesor corresponden a la fase de entrega, no se realizan desde este entorno.

Se revisó la memoria LaTeX con las preferencias editoriales indicadas: tono de práctica, referencia a AED de forma natural, eliminación de citas bibliográficas de la asignatura y marcas de borrador, explicación de los algoritmos vistos en teoría y ampliaciones, autoría de Guzmán Rico Chazarra e Iván María Quereda Herrero, aportaciones compartidas y uso extenso de IA declarado. Se incorporaron valoraciones personales redactadas a partir de las ideas comunicadas por Guzmán; corresponde a ambos confirmar que reflejan sus opiniones antes de la entrega. Se sustituyeron las antiguas instrucciones por iniciar.py y las alternativas de verificación, se añadió el enlace al repositorio y a Releases y se documentó la ejecución Windows. El PDF conserva las nueve figuras experimentales y tres diagramas, sin cambios de cifras ni de algoritmos. Se compiló con pdfLaTeX en dos pasadas y se revisaron las 21 páginas renderizadas. El README enlaza el PDF, las figuras y las Releases, aclara los requisitos, el comando único, el tiempo observado y la verificación automática, independiente y manual. No se repiten simulaciones porque no se modifica el código experimental ni las referencias.

El documento académico se entrega sin anotaciones de tareas pendientes; este registro técnico conserva el historial y los límites de validación. La actualización de fase 4 contiene únicamente README, memoria.tex, memoria.pdf y el registro técnico. No modifica la configuración Git ni los resultados locales. El ZIP de entrega definitivo podrá generarse desde el commit etiquetado v1.0, excluyendo automáticamente los archivos ignorados. La descarga remota real de los originales no se ha ejecutado en el entorno de ChatGPT; se mantiene la alternativa de copia de originales verificados por SHA-256.
