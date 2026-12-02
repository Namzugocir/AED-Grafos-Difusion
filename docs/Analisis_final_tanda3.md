# v0.8 — Tanda 3: recomendación, concentración y retroalimentación

## Datos y protocolo

Análisis secundario de los resultados v0.6 (112.880 posiciones, 1.411 usuarios, 4 métodos, 20 posiciones por usuario) y v0.7 (32.000 cascadas). No se entrenan nuevos recomendadores, no se cambian parámetros ni se mezclan identidades entre redes. Se verifican SHA-256 de los ficheros procesados de entrenamiento y prueba; se contrasta el grado de entrenamiento y la etiqueta de relevancia de cada recomendación contra dichos ficheros, unicidad usuario/método/vídeo, puestos 1–20, precisiones individuales y agregadas, cobertura y contrastes de cuotas. El preprocesamiento Linux se regeneró desde KuaiRec.zip y coincidieron los hashes de referencia. Se ejecutó el script en modo referencia y en modo local con copias de los mismos CSV de referencia renombradas; las cinco tablas son idénticas byte a byte. Esto valida las rutas y reproducibilidad con los mismos datos, no sustituye la ejecución Windows. Tanda 2: alumno solicita continuar, no comunica los tiempos de Windows ni una validación explícita de esos resultados.

## Concentración y calidad

Para cada k=5,10,20 y método se cuenta el número de posiciones de recomendación asignadas a cada uno de los 3327 vídeos (incluidos los ceros). Cobertura = fracción con al menos una posición; Gini = 2 sum(i x_i)/(n sum(x_i)) − (n+1)/n, x_i ordenados ascendentemente, i=1..n. Lorenz: acumulados normalizados de esa misma distribución. Cuota top 1%: suma de posiciones de los 34 vídeos más recomendados por cada método (ceil(0,01 n); no necesariamente los mismos vídeos ni los más populares durante entrenamiento). HHI=sum(s_i²), donde s_i es la cuota de posiciones; catálogo efectivo = 1/HHI (número equivalente de vídeos con reparto uniforme). Estas son métricas de exposición simulada mediante rankings, no impresiones reales ni alcance viral. La precisión es binaria (watch_ratio >= 1); la cobertura no equivale a diversidad semántica. Resultados k=10:

| Método | Precisión (%) | Vídeos distintos | Gini | Cuota top 1% (%) | Catálogo efectivo |
|---|---:|---:|---:|---:|---:|
| Aleatoria | 32,8916 | 3287 | 0,2634 | 2,4451 | 2721,55 |
| Popularidad | 85,2870 | 102 | 0,9839 | 67,1510 | 59,44 |
| Afinidad binaria | 75,0177 | 877 | 0,8997 | 22,5230 | 305,98 |
| Afinidad ponderada | 83,5578 | 393 | 0,9662 | 45,9674 | 109,83 |

Ponderada amplía cobertura 3,85× respecto a popularidad y reduce la concentración del top 1% en 21,18 pp, con pérdida media de precisión de 1,7293 pp (IC normal pareado por usuario v0.6 [-2,3349; -1,1236] pp). La mejora en cobertura no implica que la exposición sea uniforme. Para k=10, ponderada supera a popularidad en 304 usuarios (21,55%), empata en 658 (46,63%) y empeora en 449 (31,82%); binaria mejora en 201, empata en 380 y empeora en 830; azar 19, 26, 1366. Se comparan aciertos por usuario con el mismo k, sin inferir un test causal ni generalizar a otros usuarios.

## Deciles según popularidad de entrenamiento

Se ordenan todos los vídeos por grado (número de aristas positivas de entrenamiento), empate por ID interno ascendente; se dividen en diez grupos con np.array_split (333 o 332 vídeos). Los empates pueden caer en deciles adyacentes. El decil 10 tiene los grados más altos. Se mide cuota de pares reservados por grupo, proporción positiva de esos pares, cuota de posiciones recomendadas, aciertos y número de vídeos distintos. El grado no es número de seguidores, ni el decil indica antigüedad o condición de pequeño creador. La proporción de pares reservados por decil ronda el 10%, de modo que no hay una gran diferencia de disponibilidad entre deciles en esta muestra. La tasa de positivos de prueba crece del 0,8992% (D1) al 75,6003% (D10); asociación predictiva dentro de la división por pares, no causal ni cronológica. Parte de la ventaja de popularidad se explica por la prevalencia de relevancia en vídeos con alto grado. El universo de candidatos incluye solo pares reservados observados, no todos los contenidos futuros.

| Método (k=10) | Cuota fuera de D10 (%) | Posiciones fuera D10 | Aciertos fuera D10 | Vídeos distintos fuera D10 | Vídeos fuera D10 con >=1 acierto |
|---|---:|---:|---:|---:|---:|
| Aleatoria | 90,3118 | 12743 | 3597 | 2959 | 1742 |
| Popularidad | 0 | 0 | 0 | 0 | 0 |
| Afinidad binaria | 31,7364 | 4478 | 3010 | 558 | 495 |
| Afinidad ponderada | 2,7073 | 382 | 256 | 105 | 83 |

La precisión fuera de D10 es 28,23% azar, 67,22% binaria y 67,02% ponderada (condicionada a los vídeos que selecciona cada método; no comparación causal con idénticos vídeos). Popularidad no tiene recomendaciones fuera del decil superior, por lo que su precisión allí no está definida. Las variantes de afinidad no recomiendan ningún vídeo de D1–D3 con k=10. Por ello, afirmar que la personalización resuelve la visibilidad de todos los contenidos minoritarios sería excesivo. El 90% inferior incluye vídeos moderadamente populares; no es una definición de nicho temático. Los 17 vídeos sin aristas positivas no tienen representación colaborativa. Hipótesis de aplicación: explorar una cuota de descubrimiento o reordenación que combine afinidad y penalización de concentración, y medir precisión, cobertura, satisfacción y exposición. No se implementa ni evalúa todavía esa nueva política.

## Retroalimentación y coste de exposición

Se recalculan contrastes pareados de cuota adaptativa (15/5 según alcance orgánico a ronda 2) frente a igualitaria (10/10) por red y p, usando las mismas 200 realizaciones. Brecha = alcance líder menos alcance origen aleatorio; suma = alcances por contenido sumados (puede exceder 100%, no usuarios únicos). IC normal pareado 95%, sin corrección por comparaciones múltiples, condicionado a la topología y al modelo. A p=5% la brecha aumenta 7,62 pp en Facebook [5,49;9,76] y 7,08 en Email [4,80;9,35]. La suma disminuye 5,57 pp [-7,72;-3,43] y 6,75 pp [-9,03;-4,48], respectivamente. A p=10% y 20% se mantiene la dirección del efecto con IC que excluyen 0 para ambas métricas en ambas redes. A p=1% el aumento de brecha es positivo, pero los IC de la suma incluyen cero; a p=50% los IC de ambas métricas incluyen cero en las dos redes. No generalizar a toda probabilidad ni concluir que cualquier recomendador adaptativo empeora la eficiencia. El modelo no incluye calidad intrínseca desigual, competencia exclusiva, señal de satisfacción ni aprendizaje iterativo de recomendadores.

Se clasifica cada exposición externa de v0.7 (20 por cascada; 4.000 por combinación red,p,origen,política): activación externa de susceptible, rechazo de susceptible, redundancia (ya informado antes de procesar la exposición, incluida activación orgánica de esa misma ronda). Las tres categorías son mutuamente excluyentes y suman 100%. Con p=10%:

| Red | Origen | Redundancia temprana (%) | Redundancia repartida (%) | Redundancia tardía (%) |
|---|---|---:|---:|---:|
| Facebook | Aleatorio | 0,05 | 5,425 | 11,675 |
| Facebook | Líder | 2,425 | 17,85 | 41,825 |
| Email | Aleatorio | 0,20 | 10,125 | 27,225 |
| Email | Líder | 3,125 | 30,15 | 65,025 |

En Email, origen líder, las activaciones externas caen del 49,125% al 17,675% de intentos al retrasar exposición. Esto no es pérdida de alcance final en el modelo estático: las recomendaciones redundantes apuntan a personas que ya conocen el contenido. Es una pérdida de oportunidades de activación directa y puede motivar reasignación adaptativa a usuarios aún no expuestos, hipótesis no contrastada aquí. Las rondas no equivalen a tiempo real. En plataformas reales puede existir valor en exposiciones repetidas; el modelo lo descarta por construcción. El éxito temprano no identifica por sí solo calidad; puede depender de la posición del origen. Los experimentos de difusión y de KuaiRec no identifican una relación causal entre afinidad, retención y viralización comercial.

## Figuras y reproducibilidad

`python scripts/graficas_recomendacion.py` utiliza CSV locales y ficheros procesados previos; `--referencia` usa CSV/JSON de referencia y requiere los mismos ficheros procesados verificados. No se necesita recompilar C++ ni instalar dependencias nuevas. Salida `results/figuras/tanda3`: F12 precisión/cobertura k=5,10,20; F13 curvas de Lorenz y Gini k=10; F14 cuota por decil y relevancia de prueba; F15 comparación pareada por usuario; F16 cambio de brecha y suma con IC; F17 composición de exposiciones externas p=10%. PNG 300 ppp y SVG. Cinco tablas: `tabla_concentracion_recomendacion.csv`, `tabla_deciles_popularidad.csv`, `tabla_precision_pareada.csv`, `tabla_efecto_cuotas.csv`, `tabla_eficiencia_exposiciones.csv`. Precisión ausente en estratos sin recomendaciones (CSV vacío, no cero). Figuras generadas y revisadas en Linux; el alumno las regenera localmente. No se requiere descargar imágenes separadas. Próxima tanda: sensibilidad, aplicaciones y conclusiones; distinguir evidencia, hipótesis y limitaciones.

## Registro de IA

El alumno pide continuar con la tercera tanda y previamente indicó que generará figuras localmente. ChatGPT recupera los resultados de referencia, regenera los ficheros procesados KuaiRec y verifica hashes, desarrolla el script de análisis secundario, genera y revisa seis figuras, recalcula cinco tablas y valida modos de lectura con entradas idénticas. Documenta resultados e interpretación y actualiza la memoria acumulativa. No se atribuyen aportaciones no observadas al compañero.
