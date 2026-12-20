# AED Grafos — difusión y recomendación de contenidos

**Guzmán Rico Chazarra e Iván María Quereda Herrero** · AED I · 2026/27.

**[Memoria (PDF)](memoria/memoria.pdf) · [Descarga del proyecto](https://github.com/Namzugocir/AED-Grafos-Difusion/releases) · [Figuras de referencia](results/referencia_figuras/)**

## 1. Descarga y preparación

Descargar el ZIP completo de la entrega o desde [Releases](https://github.com/Namzugocir/AED-Grafos-Difusion/releases), descomprimirlo y abrir una terminal en la carpeta que contiene `iniciar.py` y `Makefile`. No hace falta instalar Git, VS Code o LaTeX.

**[Manual de instalación paso a paso: qué se instala, cómo hacerlo manualmente en Linux y Windows, y cómo solucionar errores](docs/INSTALACION.md).** Las dos vías de Linux preparan el mismo Python 3.13 y las mismas versiones de las bibliotecas. Se recomienda una conexión a Internet y 4 GiB libres para la preparación y los datos.

## 2. Reproducción

### Linux: instalación y ejecución automáticas

```bash
bash instalar_linux.sh
```

El script muestra las herramientas y paquetes que va a instalar y pide confirmación. Si faltan G++ o GNU Make usa el gestor de paquetes del sistema. Si no hay un entorno Python 3.13 completo, utiliza uv para obtener uno con pip aislado dentro del proyecto, sin cambiar el Python global. Reutiliza un `.venv` correcto y aparta uno incompleto sin borrarlo. Después instala las bibliotecas, obtiene y comprueba los datos, compila, ejecuta las pruebas y los experimentos, contrasta los resultados y genera las figuras.

Si solo se quiere preparar el entorno, usar `bash instalar_linux.sh --solo-instalar`. Para una instalación sin el instalador, seguir el [manual](docs/INSTALACION.md#3-linux-instalación-manual-paso-a-paso). Una vez preparado, todos los comandos Python se ejecutan mediante `.venv/bin/python`.

### Windows (PowerShell)

Seguir las instrucciones de Windows del [manual](docs/INSTALACION.md#4-windows-instalación-manual-powershell): Python 3.13 con pip y venv, G++ C++17 y GNU Make (MSYS2 UCRT64). Después:

```powershell
py -3.13 iniciar.py --todo
```

En nuestro equipo Windows, con los datos ya disponibles, la ejecución desde una carpeta nueva tardó aproximadamente cinco minutos y medio. Las descargas iniciales y las características del ordenador pueden aumentar la duración. Cada operación queda registrada en `results/ejecuciones/`. Si falla un paso, la ejecución se detiene y el estado indica error.

### Si ya se dispone de los datos

Copiar los siete originales sin descomprimir a `data/raw/`, o indicar la carpeta donde están:

```bash
bash instalar_linux.sh --datos /ruta/a/los/datos
```

```powershell
py -3.13 iniciar.py --todo --datos "C:\ruta\a\los\datos"
```

La opción `--sin-descarga` exige que ya estén en `data/raw/` (no bloquea la instalación de dependencias Python). Los originales se verifican por tamaño y SHA-256 y no se reemplazan automáticamente si son incorrectos. El [manual](docs/INSTALACION.md#paso-5-datos-originales) incluye enlaces de descarga individual de SNAP y Zenodo y comandos de verificación. Los originales (~416 MiB) no se incluyen en el ZIP para evitar duplicar su distribución.

Las opciones del menú incluyen reproducir todo, preparar el entorno (`--preparar`), pruebas C++, figuras, verificación, contrastes independientes y referencias. El modo técnico `--entorno-actual` utiliza un intérprete con todas las versiones exactas ya instaladas, sin crear ni modificar un entorno. No es necesario para el uso normal.

## 3. Qué ejecuta el lanzador

1. Verificación de originales, auditoría completa y preprocesamiento de los tres datasets.
2. Compilación con `make -B all test benchmark` (Windows: `mingw32-make`), incluidas las ocho baterías de pruebas C++.
3. Análisis estructural y centralidades; experimentos de difusión, influencia, recomendación, difusión híbrida y sensibilidad; análisis y comparaciones.
4. Benchmark: cinco repeticiones por red, más calentamiento; no se exige igualdad de tiempos entre equipos.
5. Generación de 21 gráficas y cinco diagramas en PNG y SVG, junto con 16 tablas; comparación numérica de las tablas y control negativo.

Cada programa se anuncia en la terminal y se comprueba su código de salida. Un error detiene la reproducción. El lanzador muestra `Estado: correcto` al finalizar y el informe incluye los recuentos verificados. Los resultados de referencia no se sobrescriben: las salidas locales en `results/` llevan `_local`, las nuevas figuras se escriben en `results/figuras/`. Se pueden volver a ejecutar los comandos sin borrar los originales. No usar la opción `--referencia` de los scripts de experimentos si se quieren preservar los resultados de referencia.

## 4. Verificación: tres alternativas complementarias

### A. Automática

Después de reproducir el trabajo, ejecutar `py -3.13 iniciar.py --verificar` (Linux: `.venv/bin/python iniciar.py --verificar`). Comprueba la auditoría, los archivos de resultados locales y las 16 tablas de las figuras, además de la presencia de 26 pares de imágenes. La opción `--figuras` regenera las imágenes y vuelve a comprobar las tablas. En Windows: `py -3.13 iniciar.py --figuras`; en Linux: `.venv/bin/python iniciar.py --figuras`. Los tiempos se miden localmente; se comprueba su validez, no su igualdad entre equipos.

La autoprueba modifica un factor en una copia temporal y exige que el comparador lo rechace. No altera los resultados originales. Los comparadores están en `scripts/comparar_*.py` y `scripts/verificar_figuras.py`. Esta comprobación no compara píxeles ni garantiza que cada gráfica represente fielmente sus datos; la inspección visual y del código siguen siendo útiles.

### B. Contrastes independientes de algoritmos

Después de la reproducción completa, ejecutar `py -3.13 iniciar.py --independiente` (Linux: `.venv/bin/python iniciar.py --independiente`). Utiliza NetworkX para verificar la estructura y las centralidades de grafos sintéticos y de Facebook y Email; utiliza una implementación matricial NumPy para contrastar 48 rankings de KuaiRec. No verifica independientemente cada simulación ni cada ranking. Las bibliotecas de validación no sustituyen al núcleo C++.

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
- `docs/INSTALACION.md`: manual de instalación y ejecución en Linux y Windows.
- `instalar_linux.sh`: instalación automática y reproducción de Linux.
- `docs/Validacion_instalacion_v11.md`: validación de la instalación limpia y reproducción en Debian; `tests/test_instalador_linux.py` contiene las pruebas simuladas del instalador.
- `docs/Memoria_AED.md`: memoria técnica acumulativa y registro detallado de IA; `docs/Analisis_final_tanda*.md`: protocolos y tablas.
- `docs/Validacion_v09.txt`: transcripción de reproducción desde el proyecto reconstruido en Linux.

