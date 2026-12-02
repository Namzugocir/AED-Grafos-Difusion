# AED — v0.8, tanda 2: estructura, centralidad y coste computacional

Fecha: 1 de diciembre de 2026. Tanda 1 validada por el alumno en Windows. Se reutilizan las salidas verificadas v0.2, v0.3 y v0.5. La novedad experimental es un ejecutable de benchmark C++17 independiente; no modifica ni sustituye los algoritmos ni las 97.000 cascadas previas.

## Estructura y centralidad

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

## Protocolo del benchmark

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

## Figuras y reproducibilidad

`python scripts/graficas_estructura.py` emplea resultados locales; `--referencia` usa datos Linux. PNG a 300 ppp y SVG vectorial. F06 CCDF de grados; F07 distancias y pares inalcanzables; F08 rangos grado/intermediación; F09 tiempos por etapa (p=10% para entrenamiento, mediana y Q1–Q3; log); F10 sorteo/red activa vs BFS por p (mediana, Q1–Q3, log); F11 coste y mejora p=10%, k=20 (dos estados de preparación del voraz). Escalas de rangos y costes compartidas donde resulta útil. Tablas `tabla_estructura.csv`, `tabla_distancias.csv`, `tabla_rendimiento.csv`, `tabla_coste_beneficio.csv`. Referencia numérica incluida; las figuras se regeneran localmente, no se necesitan descargas separadas. Tiempos de Windows no deben coincidir con Linux; las comprobaciones deterministas sí. Próxima tanda: recomendación, concentración, retroalimentación, incertidumbre.

## Registro de IA

El alumno confirma que la tanda 1 funciona, aprueba continuar y solicita generar las figuras localmente sin descargar cada imagen. ChatGPT recupera los paquetes previos, desarrolla y compila el benchmark, mide cinco repeticiones y calentamiento por red, verifica controles contra v0.5, crea y revisa las seis figuras y documenta resultados/limitaciones. Validación local tanda 2 pendiente. No se atribuyen aportaciones no observadas al segundo integrante.
