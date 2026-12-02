# AED1 — Fase 1: auditoría de datos

## Reproducción
Entorno probado: Python 3.13.5, pandas 2.2.3, NumPy 2.3.5 (Linux). Desde esta carpeta, crear un entorno virtual con `python -m venv .venv`, activarlo y ejecutar `python -m pip install -r requirements.txt`. Colocar los siete archivos originales en una carpeta `data/raw` (o indicar su ubicación real). Ejecutar:

```
python auditar.py data/raw --out auditoria_replicada.json
```

El JSON incluye hashes SHA-256, recuentos y estadísticas. Los recuentos deben coincidir; pueden existir diferencias mínimas de redondeo en medias. No requiere extracción previa ni conexión a Internet una vez instaladas dependencias. No modifica originales. La auditoría lee las matrices por bloques. No es todavía la implementación C++ de los algoritmos de la entrega.

## Fuentes originales
- https://zenodo.org/records/18164998 : KuaiRec.zip, user_features_raw.csv, video_raw_categories_multi.csv
- https://snap.stanford.edu/data/ego-Facebook.html : facebook_combined.txt.gz, facebook.tar.gz
- https://snap.stanford.edu/data/email-Eu-core.html : email-Eu-core.txt.gz, email-Eu-core-department-labels.txt.gz

## Decisiones propuestas
- Facebook: grafo de amistad principal para difusión y centralidad.
- Email-Eu-core: grafo dirigido de comunicación; eliminar bucles en el modelo de difusión y documentarlo.
- KuaiRec: grafo bipartito de consumo y experimentos de recomendación, no cascadas reales. El grafo de amistad observado es demasiado fragmentado (335 aristas, componente máxima 8). Ausencia de relaciones observadas no equivale a ausencia de amigos reales.
- Comparar recomendaciones aleatorias y por afinidad con igual presupuesto, usando perfiles históricos y evaluación separada. No identificar los escenarios con TikTok, Reels o Shorts.
- Usar la matriz grande para separación temporal; la pequeña como evaluación complementaria, no sumarlas directamente. La matriz pequeña tiene 181992 registros sin fecha; excluirlos de experimentos temporales y documentarlo. No convertir watch_ratio en probabilidad de compartir.
- Evitar variables demográficas y geográficas innecesarias. El fichero de categorías descriptivas requiere reconciliar IDs duplicados, extra y ausentes antes de usarlo; emplear item_categories como referencia inicial.

## Experimentos propuestos
E1: BFS/DFS, componentes, SCC, grado, distancias y centralidad en Facebook y Email.
E2: comparar grado, cercanía armónica e intermediación con cascada independiente; semillas fijas, múltiples repeticiones, alcance relativo y por ronda.
E3: comparar estrategias de selección de k semillas con igual k y probabilidad; controlar tamaño y dirección del grafo.
E4: KuaiRec, construir grafo bipartito ponderado a partir de interacciones históricas, comparar recomendación aleatoria, popularidad y afinidad mediante evaluación temporal; medir relevancia observada, cobertura y diversidad. La evaluación fuera de línea no estima causalidad ni difusión real.
E5 opcional: simulación de exposiciones externas en Facebook y Email; sin transferir perfiles de usuarios de una plataforma a otra.

## Registro inicial de uso de IA
ChatGPT: propuesta metodológica, inspección de los siete archivos, implementación y ejecución del script de auditoría, interpretación preliminar y recomendaciones de entorno. Se detectó un fallo del lector C de pandas en el CSV de descripciones; se utilizó el lector Python sin omitir líneas explícitamente. Pendiente de validación por ambos alumnos, implementación C++, pruebas, experimentos y registro de contribuciones reales de cada integrante.
