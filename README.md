# AED Grafos — difusión y recomendación de contenidos

**Guzmán Rico Chazarra e Iván María Quereda Herrero** · AED I · 2026/27.

**[Memoria (PDF)](memoria/memoria.pdf) · [Descarga del proyecto v1.0](https://github.com/Namzugocir/AED-Grafos-Difusion/releases) · [Figuras de referencia](results/referencia_figuras/)**

## 1. Antes de empezar

1. Descargar el ZIP del proyecto completo desde la entrega o la Release `v1.0` de GitHub. No hace falta instalar Git.
2. Descomprimir el ZIP y abrir una terminal en la carpeta que contiene `iniciar.py` y `Makefile`.
3. Comprobar los requisitos indicados abajo. Si ya están instalados, pasar directamente al apartado 2.

Requisitos del sistema (solo si faltan, se instalan una vez):

- Python 3.13, con `venv` y `pip` ([descarga](https://www.python.org/downloads/)).
- G++ compatible con C++17 y GNU Make, disponibles en PATH. En Windows, se pueden instalar con MSYS2 UCRT64; en la terminal UCRT64: `pacman -S --needed mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-make`. Añadir la carpeta `ucrt64/bin` de la instalación a PATH y abrir una terminal nueva. En Debian/Ubuntu, el paquete `build-essential` proporciona G++ y Make; instalar también Python 3.13 y su soporte `venv` si faltan.
- Conexión a Internet para instalar las dependencias y descargar los datos (salvo que ya estén disponibles), y al menos 2 GB libres.

VS Code, Git, GitHub Desktop y LaTeX no son necesarios para reproducir los experimentos. El lanzador no instala herramientas del sistema ni modifica PATH.

En Windows se puede comprobar la instalación desde PowerShell con `py -3.13 --version`, `g++ --version` y `mingw32-make --version`. En Linux, con `python3.13 --version`, `g++ --version` y `make --version`. Para MSYS2: [instalación oficial](https://www.msys2.org/).

## 2. Reproducción en un comando

**Windows (PowerShell):**

```powershell
py -3.13 iniciar.py --todo
```

**Linux:**

```bash
python3.13 iniciar.py --todo
```

El lanzador comprueba herramientas, crea `.venv` si falta, instala las dependencias fijadas, obtiene los siete archivos originales que falten, valida su SHA-256, compila, ejecuta las pruebas y todos los experimentos, compara los resultados y genera las figuras. Al finalizar muestra el estado real de ejecución y guarda un informe JSON y un registro de texto en `results/ejecuciones/`. Si falla un paso, devuelve un código distinto de cero, conserva el registro y no anuncia éxito.

En nuestra ejecución en Windows desde una carpeta nueva, con los datos ya descargados, la reproducción tardó aproximadamente 5 minutos y medio, incluyendo la instalación de las dependencias Python. Las descargas de los datos y las diferencias de hardware pueden aumentar la duración.

También puede abrirse el menú con `py -3.13 iniciar.py` (Linux: `python3.13 iniciar.py`). Las opciones son `--todo`, `--pruebas`, `--figuras`, `--verificar`, `--independiente` y `--referencias`. Las opciones de figuras, verificación e independiente necesitan los resultados locales de una ejecución completa. La opción de pruebas solo requiere G++ y Make, y la de referencias permite consultar los datos incluidos sin ejecutar experimentos.

### Si ya se dispone de los datos

Copiar los siete archivos originales sin descomprimir a `data/raw/`, o indicar la carpeta donde están:

```powershell
py -3.13 iniciar.py --todo --datos "C:\ruta\a\los\datos"
```

En Linux: `python3.13 iniciar.py --todo --datos /ruta/a/los/datos`. Usar `--sin-descarga` para exigir que ya estén en `data/raw/`. Los ficheros existentes se verifican y no se reemplazan automáticamente si son incorrectos. Si falla una descarga, se puede reintentar o copiar manualmente los originales; no se conservan descargas parciales.

| Fuente | Archivo(s) |
|---|---|
| [KuaiRec](https://kuairec.com/), [Zenodo](https://zenodo.org/records/18164998) | `KuaiRec.zip`, `user_features_raw.csv`, `video_raw_categories_multi.csv` |
| [Facebook, SNAP](https://snap.stanford.edu/data/ego-Facebook.html) | `facebook_combined.txt.gz`, `facebook.tar.gz` |
| [Email-Eu-core, SNAP](https://snap.stanford.edu/data/email-Eu-core.html) | `email-Eu-core.txt.gz`, `email-Eu-core-department-labels.txt.gz` |

Los originales (~416 MiB) no se incluyen en el ZIP para evitar duplicar su distribución. La opción técnica `--entorno-actual` permite usar un intérprete con todas las versiones exactas ya instaladas, sin crear ni modificar un entorno. No es necesaria para el uso normal.

## 3. Qué ejecuta el lanzador

1. Verificación de originales, auditoría completa y preprocesamiento de los tres datasets.
2. Compilación con `make -B all test benchmark` (Windows: `mingw32-make`), incluidas las ocho baterías de pruebas C++.
3. Análisis estructural y centralidades; experimentos de difusión, influencia, recomendación, difusión híbrida y sensibilidad; análisis y comparaciones.
4. Benchmark: cinco repeticiones por red, más calentamiento; no se exige igualdad de tiempos entre equipos.
5. Generación de 21 gráficas y cinco diagramas en PNG y SVG, junto con 16 tablas; comparación numérica de las tablas y control negativo.

Cada programa se anuncia en la terminal y se comprueba su código de salida. Un error detiene la reproducción. El lanzador muestra `Estado: correcto` al finalizar y el informe incluye los recuentos verificados. Los resultados de referencia no se sobrescriben: las salidas locales en `results/` llevan `_local`, las nuevas figuras se escriben en `results/figuras/`. Se pueden volver a ejecutar los comandos sin borrar los originales. No usar la opción `--referencia` de los scripts de experimentos si se quieren preservar los resultados de referencia.

## 4. Verificación: tres alternativas complementarias

### A. Automática

Después de reproducir el trabajo, ejecutar `py -3.13 iniciar.py --verificar` (Linux: `python3.13 iniciar.py --verificar`). Comprueba la auditoría, los archivos de resultados locales y las 16 tablas de las figuras, además de la presencia de 26 pares de imágenes. La opción `--figuras` regenera las imágenes y vuelve a comprobar las tablas. En Windows: `py -3.13 iniciar.py --figuras`; en Linux: `python3.13 iniciar.py --figuras`. Los tiempos se miden localmente; se comprueba su validez, no su igualdad entre equipos.

La autoprueba modifica un factor en una copia temporal y exige que el comparador lo rechace. No altera los resultados originales. Los comparadores están en `scripts/comparar_*.py` y `scripts/verificar_figuras.py`. Esta comprobación no compara píxeles ni garantiza que cada gráfica represente fielmente sus datos; la inspección visual y del código siguen siendo útiles.

### B. Contrastes independientes de algoritmos

Después de la reproducción completa, ejecutar `py -3.13 iniciar.py --independiente` (Linux: `python3.13 iniciar.py --independiente`). Utiliza NetworkX para verificar la estructura y las centralidades de grafos sintéticos y de Facebook y Email; utiliza una implementación matricial NumPy para contrastar 48 rankings de KuaiRec. No verifica independientemente cada simulación ni cada ranking. Las bibliotecas de validación no sustituyen al núcleo C++.

### C. Comprobación manual de resultados y gráficas

El profesor puede abrir CSV/JSON directamente, revisar código y fórmulas, o usar cualquier herramienta de cálculo independiente. Tres ejemplos verificables a partir de las salidas **sin ejecutar el comparador**:

- `results/influencia_facebook_local.csv`: filtrar `p_pct=1`, `k=1`; calcular la media de `alcance` para `voraz` (143,19) y `aleatoria` (14,15 aproximadamente). Dividir: ~10,12. Comparar con F01 y `tabla_eficiencia_relativa.csv`.
- `results/recomendacion_local.csv`: filtrar `metodo=popularidad`, `puesto<=10`. La media de `relevante` es ~0,8529 y hay 102 valores distintos de `video` entre 14.110 posiciones. Contrastar con F12 y `tabla_concentracion_recomendacion.csv`.
- `results/estructura_email_local.json`: `pares_alcanzables=792429`, `pares_posibles=1009020`; cociente ~78,5345 %. Contrastar con F07 y `tabla_distancias.csv`.

Por ejemplo, con pandas desde el intérprete interactivo (o en un notebook independiente):

```python
import pandas as pd
x = pd.read_csv('results/influencia_facebook_local.csv')
z = x[(x.p_pct == 1) & (x.k == 1)].groupby('estrategia').alcance.mean()
print(z['voraz'], z['aleatoria'], z['voraz']/z['aleatoria'])
r = pd.read_csv('results/recomendacion_local.csv')
y = r[(r.metodo == 'popularidad') & (r.puesto <= 10)]
print(len(y), y.relevante.mean(), y.video.nunique())
```

Las imágenes regeneradas están en `results/figuras/tanda1/` a `tanda5/`. Las imágenes de referencia están en las carpetas correspondientes de `results/referencia_figuras/`, con el mismo identificador Fxx/Dxx. Abra ambas en un visor; compare leyendas, escalas, unidades, curvas y tablas. El PDF utiliza las referencias Linux, no tiempos del ordenador que lo reproduce. En `memoria/figuras/` están las doce imágenes exactas incluidas en la memoria. Los gráficos pueden variar por fuentes y renderizado; las cifras deterministas deben coincidir y los tiempos pueden variar.

## 5. Código y documentos

- `src/`: TAD Grafo, BFS/DFS, Estructura, Centralidad, Difusion, Influencia, Recomendacion, Hibrida y ejecutables de experimentos.
- `tests/`: pruebas de C++; `sensibilidad --test` incluye la octava batería. `python tests/test_lanzador.py` comprueba además el menú, el tratamiento de errores y la descarga simulada del lanzador sin instalar dependencias.
- `scripts/`: Python para preprocesar, ejecutar, analizar y verificar. `experiments/`: configuración de sensibilidad.
- `data/raw/`, `data/processed/`: originales y derivados. `results/`: referencias y salidas reproducibles.
- `memoria/memoria.tex`: fuente LaTeX; `memoria/memoria.pdf`: memoria compilada; `memoria/figuras/`: imágenes incluidas. Para editar en Overleaf, subir solo `memoria.tex` y `figuras/` manteniendo rutas; localmente `cd memoria; latexmk -pdf memoria.tex` o dos pasadas de `pdflatex memoria.tex`.
- `docs/Memoria_AED.md`: memoria técnica acumulativa y registro detallado de IA; `docs/Analisis_final_tanda*.md`: protocolos y tablas.
- `docs/Validacion_v09.txt`: transcripción de reproducción desde el proyecto reconstruido en Linux.

