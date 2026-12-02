# AED1 — Tanda 5: selección de figuras y guion de la memoria final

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
