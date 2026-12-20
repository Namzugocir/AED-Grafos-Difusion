# Manual de instalación y ejecución — AED Grafos

Guzmán Rico Chazarra e Iván María Quereda Herrero · AED I · 2026/27

La práctica utiliza C++ para los algoritmos y Python para el preprocesamiento, los análisis, las gráficas y las comprobaciones. Se proporciona **una vía automática y otra manual**, que preparan el mismo entorno. No es necesario instalar ambas.

## 1. Qué se necesita y qué se instala

Descargar el ZIP de la entrega completa desde [Releases de GitHub](https://github.com/Namzugocir/AED-Grafos-Difusion/releases) y descomprimirlo en una carpeta propia, con permiso de escritura. En una terminal, entrar en la carpeta que contiene `iniciar.py`, `Makefile` e `instalar_linux.sh`. Este último archivo pertenece a la actualización de instalación de la práctica.

| Herramienta o archivo | Para qué sirve | Dónde queda |
| --- | --- | --- |
| G++ con C++17 y GNU Make | Compilar y ejecutar C++ | Instalación del sistema, si no estaban disponibles |
| `curl` o `wget`, certificados TLS | Descargar el instalador de uv por HTTPS, si es necesario | Instalación del sistema, solo si faltan las herramientas de descarga |
| `uv` (Astral, 0.14.0 si se descarga) | Obtener Python 3.13 y crear el entorno virtual con `pip`, incluso si el sistema no tiene Python, pip o venv disponibles | Se reutiliza un uv compatible; si falta, se instalan `uv` y `uvx` en `.herramientas/bin/` |
| CPython 3.13.x | Ejecutar el código Python; las revisiones 3.13.x mantienen la versión principal y secundaria de la práctica | `.herramientas/python/` si lo instala uv; se aprovecha un `.venv` ya válido |
| Entorno virtual `.venv` y `pip` | Aislar e instalar las dependencias, sin tocar las bibliotecas del sistema | Carpeta del proyecto |
| 15 bibliotecas de `requirements-entrega.txt` | Datos, gráficas y validación | `.venv`, con versiones fijadas |
| Siete archivos de datos (~416 MiB) | Datos originales de los experimentos | `data/raw/` |

**Bibliotecas exactas:**

```text
numpy==2.3.5
pandas==2.2.3
matplotlib==3.10.8
contourpy==1.3.3
cycler==0.12.1
fonttools==4.63.0
kiwisolver==1.5.0
packaging==25.0
pillow==12.3.0
pyparsing==3.3.2
python-dateutil==2.9.0.post0
pytz==2026.2
tzdata==2026.2
six==1.17.0
networkx==3.6.1
```

No se necesitan VS Code, Git, GitHub Desktop, Docker ni LaTeX para ejecutar la práctica. Se recomienda disponer de al menos 4 GiB libres y conexión a Internet para las descargas que falten. La ejecución en Windows desde una carpeta nueva con los datos ya descargados tardó unos 5 minutos y medio; la preparación inicial, las descargas y el equipo pueden aumentar el tiempo.

## 2. Linux: instalación y ejecución automáticas (recomendada)

Desde la carpeta del proyecto:

```bash
bash instalar_linux.sh
```

El instalador muestra el plan (paquetes del sistema, Python, bibliotecas y datos) y pide confirmación. Solo solicita permisos de administración si necesita instalar herramientas del sistema. Si ya hay G++ y GNU Make compatibles y un entorno virtual Python 3.13 correcto, se reutilizan. Si falta el entorno, uv permite obtener Python 3.13 independientemente de la versión de Python del sistema.

Después instala las bibliotecas exactas, descarga los datos que falten, valida su integridad, compila, ejecuta las pruebas y todos los experimentos, compara los resultados y genera las gráficas. Una carpeta `.venv` incompleta o incompatible se aparta sin borrarla (`.venv-anterior-*`). No modifica los paquetes de Python del sistema ni PATH, los perfiles de shell o los repositorios del gestor de paquetes.

El script utiliza los gestores `apt-get`, `dnf`, `yum`, `zypper`, `pacman` o `apk` si necesita paquetes. Si el gestor no está reconocido, existe una política que impide descargar software, no hay permisos o la plataforma no admite las herramientas, indicará el problema; en esos casos se puede seguir el manual. **No se garantiza la compatibilidad con absolutamente todas las distribuciones, arquitecturas o versiones antiguas de Linux.** Está orientado a sistemas Linux habituales con Bash, G++ C++17 y GNU Make, y una arquitectura soportada por uv/CPython y las bibliotecas de Python.

Para preparar todo excepto los datos y experimentos:

```bash
bash instalar_linux.sh --solo-instalar
```

A continuación se puede ejecutar:

```bash
.venv/bin/python iniciar.py --todo
```

Si ya se tienen los siete originales en otra carpeta:

```bash
bash instalar_linux.sh --datos /ruta/a/los/datos
```

Si ya están en `data/raw/` y no se quiere descargar ningún dataset:

```bash
bash instalar_linux.sh --sin-descarga
```

`--sin-descarga` se refiere **solo a los datos**, no a uv, Python o las bibliotecas. `--si` acepta el plan sin la pregunta inicial (puede seguir solicitándose la contraseña de sudo o una confirmación del gestor, p. ej. pacman). `--ayuda` muestra las opciones sin instalar nada.

## 3. Linux: instalación manual, paso a paso

Es el mismo procedimiento que automatiza el script. Puede inspeccionarse o ejecutarse cada paso por separado y omitir aquello que ya esté instalado. No ejecutar el instalador completo con `sudo`: solo los comandos de paquetes del sistema lo necesitan si no se es administrador.

### Paso 1. Comprobar el compilador y las herramientas

```bash
g++ --version
make --version
```

Si ambos funcionan y G++ soporta C++17, GNU Make es la versión de Make y ya se dispone de `curl` o `wget` (solo necesarios si hay que descargar uv), continuar con el paso 2. Si falta alguno, elegir **solo** el grupo correspondiente al gestor de paquetes del sistema. La distribución puede consultarse con `cat /etc/os-release`.

**Debian, Ubuntu, Linux Mint y derivados (apt):**

```bash
sudo apt-get update
sudo apt-get install build-essential
```

Si no se tiene ni `curl` ni `wget`: `sudo apt-get install curl ca-certificates`.

**Fedora y derivados con dnf:**

```bash
sudo dnf install gcc-c++ make
```

Si no hay descargador: `sudo dnf install curl ca-certificates`. En distribuciones que usan `yum`, sustituir `dnf` por `yum`.

**openSUSE (zypper):**

```bash
sudo zypper install gcc-c++ make
```

Si no hay descargador: `sudo zypper install curl ca-certificates`.

**Arch Linux y derivados (pacman):**

```bash
sudo pacman -S --needed gcc make
```

Si no hay descargador: `sudo pacman -S --needed curl ca-certificates`. Si los índices están desactualizados, seguir el procedimiento de mantenimiento de la distribución; no usar `pacman -Sy` para una actualización parcial. El instalador no realiza una actualización completa del sistema.

**Alpine (apk):** `sudo apk add build-base` y, si falta el descargador, `sudo apk add curl ca-certificates`. Si se trabaja como root en un sistema donde no existe sudo, ejecutar únicamente estos comandos de paquetes sin `sudo` (la compatibilidad de las ruedas Python en Alpine/musl depende de las versiones y la arquitectura).

Si se tiene acceso restringido a la instalación de paquetes, solicitar únicamente el compilador y Make al administrador. No hace falta que el administrador instale Python globalmente.

Comprobar C++17 y GNU Make:

```bash
printf '#include <optional>\nint main(){std::optional<int> x=1;return *x-1;}\n' | g++ -x c++ -std=c++17 -fsyntax-only -
make --version
```

### Paso 2. Obtener uv (sin cambiar la versión de Python del sistema)

Si ya existe un entorno `.venv` válido, con Python 3.13 y pip, se puede ir directamente al paso 4. Si ya se dispone de uv compatible, comprobar `uv --version` y `uv --no-config venv --help` (deben aparecer `--managed-python`, `--python` y `--seed`) y utilizar su ruta con `UV=uv` en el paso 3. Si no admite estas opciones, instalar la versión local del paso siguiente sin modificar la del sistema. También puede reutilizarse un uv local en `.herramientas/bin/uv`.

En caso contrario, descargar y ejecutar el instalador oficial de Astral; los siguientes comandos lo instalan dentro de la carpeta del proyecto, no globalmente:

```bash
mkdir -p .herramientas/bin
curl --fail --location --show-error --retry 2 -o .herramientas/instalar_uv.sh https://astral.sh/uv/0.14.0/install.sh
```

Alternativa si se tiene wget en lugar de curl:

```bash
wget -O .herramientas/instalar_uv.sh https://astral.sh/uv/0.14.0/install.sh
```

Se puede revisar el archivo descargado con un editor o `less .herramientas/instalar_uv.sh` antes de ejecutarlo. Solo si se ha descargado correctamente y se acepta su contenido:

```bash
UV_UNMANAGED_INSTALL="$PWD/.herramientas/bin" sh .herramientas/instalar_uv.sh
.herramientas/bin/uv --version
```

El instalador oficial descarga los binarios de uv 0.14.0 (incluido `uvx`) desde GitHub y `UV_UNMANAGED_INSTALL` evita que modifique los perfiles de la shell o PATH. Documentación: [instalación de uv](https://docs.astral.sh/uv/getting-started/installation/) y [opciones del instalador](https://docs.astral.sh/uv/configuration/installer/). También es posible obtener uv directamente desde sus [releases oficiales](https://github.com/astral-sh/uv/releases) y colocar el ejecutable correspondiente a la arquitectura en `.herramientas/bin/uv`.

### Paso 3. Preparar Python 3.13 y su entorno virtual

Si existe `.venv`, comprobar cuál es su estado:

```bash
.venv/bin/python -I -c 'import sys, ssl, ctypes, bz2, lzma, sqlite3; assert sys.version_info[:2] == (3, 13) and sys.prefix != sys.base_prefix'
.venv/bin/python -I -m pip --version
```

Si ambos comandos funcionan, **no es necesario crear de nuevo** el entorno; pasar al paso 4. Si existe pero falta Python, su versión no es 3.13, o no tiene pip, apartarlo sin borrarlo:

```bash
if [ -e .venv ] || [ -L .venv ]; then
    mv -- .venv ".venv-anterior-$(date -u +%Y%m%dT%H%M%SZ)-$$"
fi
```

Para crear un entorno nuevo mediante uv:

```bash
export UV_CACHE_DIR="$PWD/.herramientas/cache"
export UV_PYTHON_INSTALL_DIR="$PWD/.herramientas/python"
export UV_PYTHON_BIN_DIR="$PWD/.herramientas/bin"
export UV_PYTHON_DOWNLOADS=automatic
UV="$PWD/.herramientas/bin/uv"
# Si va a utilizar uv instalado globalmente, en su lugar: UV=uv
"$UV" --no-config venv --managed-python --python 3.13 --seed .venv
```

`--python 3.13` selecciona la rama exigida y la descarga de GitHub si falta; `--managed-python` evita depender de una instalación del sistema incompleta; `--seed` instala pip en el entorno virtual. No es necesario instalar `python3-pip` o `python3-venv` globalmente para esta vía. Las variables `export` de la vía manual corresponden a esta sesión de terminal, no se escriben en ningún archivo de perfil. [Documentación de versiones de Python en uv](https://docs.astral.sh/uv/concepts/python-versions/).

Comprobar:

```bash
.venv/bin/python --version
.venv/bin/python -m pip --version
```

La primera orden debe mostrar `Python 3.13.x`; la segunda debe indicar una ruta dentro de `.venv`.

### Alternativa al paso 2 y 3: Python 3.13 nativo, sin uv

Si se prefiere no descargar uv, se puede usar cualquier CPython 3.13 funcional que incluya `venv` y `ensurepip`. Puede estar instalado a través del gestor de paquetes o de una instalación personal de Python. No hay que cambiar la versión predeterminada de `python3`.

Por ejemplo, en Debian 13 (y distribuciones con esos paquetes en sus repositorios):

```bash
sudo apt-get update
sudo apt-get install python3.13 python3.13-venv
python3.13 --version
```

`python3.13-venv` permite crear el entorno con su propio pip, de modo que no hace falta usar `sudo pip install` ni instalar pip globalmente. Si el gestor informa de que no existe el paquete `python3.13`, no instalar 3.15 en su lugar: la alternativa portable con uv está en el paso 2. Para utilizar otra instalación personal de Python, seguir la [documentación oficial de Python 3.13](https://docs.python.org/3.13/using/unix.html) y utilizar la ruta exacta de su intérprete con soporte `venv` y `ensurepip`.

Apartar primero cualquier `.venv` incompleta como en el paso 3. Después:

```bash
python3.13 -m venv .venv
.venv/bin/python --version
.venv/bin/python -m pip --version
```

Si la creación falla por `ensurepip is not available`, no continuar: instalar el paquete de soporte `venv` de esa versión o utilizar uv. Volver a apartar la carpeta parcial antes de reintentar.

### Paso 4. Instalar todas las dependencias Python

No se requiere activar el entorno: se llama de forma explícita al intérprete de `.venv`.

```bash
.venv/bin/python -m pip install -r requirements-entrega.txt
.venv/bin/python -m pip check
.venv/bin/python iniciar.py --preparar
```

Los paquetes se obtienen del índice PyPI configurado en el equipo, normalmente [pypi.org](https://pypi.org/), o de la caché de pip del usuario, si ya están disponibles. No se debe cambiar ninguna versión fijada para forzar una instalación. La primera orden instala los paquetes exactos; la segunda comprueba dependencias; la tercera comprueba también que las versiones coinciden y que las bibliotecas principales se pueden importar. Al finalizar mostrará `Estado: correcto`, sin haber descargado datos ni ejecutado experimentos.

El instalador automático realiza este paso llamando directamente a `iniciar.py --preparar`, que instala y comprueba las dependencias solo si hace falta. Se utiliza el mismo fichero de versiones en ambas vías.

### Paso 5. Datos originales

El comando de reproducción del paso 6 obtiene automáticamente los siete archivos que falten y los comprueba mediante SHA-256. Si se prefiere revisar y descargar manualmente cada archivo, están disponibles en estas páginas:

| Archivo original | Fuente y descarga |
|---|---|
| `KuaiRec.zip` | [Zenodo](https://zenodo.org/records/18164998/files/KuaiRec.zip?download=1) |
| `user_features_raw.csv` | [Zenodo](https://zenodo.org/records/18164998/files/user_features_raw.csv?download=1) |
| `video_raw_categories_multi.csv` | [Zenodo](https://zenodo.org/records/18164998/files/video_raw_categories_multi.csv?download=1) |
| `facebook.tar.gz` | [SNAP](https://snap.stanford.edu/data/facebook.tar.gz) |
| `facebook_combined.txt.gz` | [SNAP](https://snap.stanford.edu/data/facebook_combined.txt.gz) |
| `email-Eu-core.txt.gz` | [SNAP](https://snap.stanford.edu/data/email-Eu-core.txt.gz) |
| `email-Eu-core-department-labels.txt.gz` | [SNAP](https://snap.stanford.edu/data/email-Eu-core-department-labels.txt.gz) |

Guardar los siete archivos originales con los nombres indicados, **sin descomprimir**, en `data/raw/`. Comprobarlos:

```bash
.venv/bin/python scripts/obtener_datos.py
```

Se debe obtener `OK ...: SHA-256` para cada archivo. Si hay una descarga incompleta o incorrecta, conservar una copia y sustituir únicamente ese fichero. Los hashes y tamaños esperados están en `results/auditoria_referencia.json` y no se deben modificar.

### Paso 6. Ejecutar la práctica

```bash
.venv/bin/python iniciar.py --todo
```

Si ya se colocaron y comprobaron todos los originales manualmente, puede exigir que no haya ninguna descarga de datasets:

```bash
.venv/bin/python iniciar.py --todo --sin-descarga
```

El lanzador comprueba las herramientas y dependencias, verifica los originales, preprocesa, compila con GNU Make, ejecuta las pruebas C++ y todos los experimentos, compara los resultados y genera las figuras. No sobrescribe las referencias. La salida final debe mostrar `Estado: correcto` y los recuentos de referencia (140.200 cascadas, 112.880 recomendaciones, 16 tablas, 21 gráficas y 5 diagramas). Los logs y los informes JSON se encuentran en `results/ejecuciones/`.

## 4. Windows: instalación manual (PowerShell)

La vía que ya se utilizaba en Windows sigue disponible. Abrir la carpeta del proyecto en PowerShell.

1. Instalar Python 3.13.x, no la última versión genérica. En [Python 3.13.17](https://www.python.org/downloads/release/python-31317/) se puede seleccionar el instalador de Windows correspondiente a la arquitectura (normalmente 64 bits), no el paquete embebido. Si se usa el gestor oficial de Python para Windows, también se puede solicitar la rama con `py install 3.13`. En el instalador tradicional mantener seleccionados pip, venv/standard library y el lanzador `py`; incluir Python en PATH si se ofrece esa opción. Abrir de nuevo PowerShell y verificar `py -3.13 --version`.
2. Si faltan G++ y GNU Make, descargar [MSYS2](https://www.msys2.org/). Abrir la terminal **MSYS2 UCRT64** (no PowerShell) y actualizar el entorno según las instrucciones de su instalador con `pacman -Syu` (puede pedir cerrar y volver a abrir la terminal y repetir el comando). En UCRT64 instalar:

   ```bash
   pacman -S --needed mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-make
   ```

   Añadir la carpeta `ucrt64\bin` de MSYS2 al PATH del usuario de Windows (habitualmente `C:\msys64\ucrt64\bin`). Cerrar y volver a abrir PowerShell. Verificar:

   ```powershell
   g++ --version
   mingw32-make --version
   ```

3. Con las herramientas preparadas basta con:

   ```powershell
   py -3.13 iniciar.py --todo
   ```

   Para separar la instalación y la ejecución manualmente, si no hay `.venv` válido:

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe -m pip --version
   .\.venv\Scripts\python.exe -m pip install -r requirements-entrega.txt
   .\.venv\Scripts\python.exe -m pip check
   .\.venv\Scripts\python.exe iniciar.py --preparar
   .\.venv\Scripts\python.exe iniciar.py --todo
   ```

   Si existe una `.venv` incompleta o de otra versión, apartarla antes de crearla de nuevo: `Rename-Item .venv ('.venv-anterior-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))`.

Los originales se descargan y verifican igual que en Linux (paso 5) y se pueden reutilizar con `--datos` o `--sin-descarga`.

## 5. Comprobaciones posteriores (ambos sistemas)

| Acción | Linux | Windows (PowerShell) |
|---|---|---|
| Menú | `.venv/bin/python iniciar.py` | `py -3.13 iniciar.py` |
| Solo pruebas C++ | `.venv/bin/python iniciar.py --pruebas` | `py -3.13 iniciar.py --pruebas` |
| Verificar resultados | `.venv/bin/python iniciar.py --verificar` | `py -3.13 iniciar.py --verificar` |
| Validación independiente | `.venv/bin/python iniciar.py --independiente` | `py -3.13 iniciar.py --independiente` |
| Regenerar figuras | `.venv/bin/python iniciar.py --figuras` | `py -3.13 iniciar.py --figuras` |

Las últimas tres opciones necesitan una reproducción completa previa. Los resultados locales se guardan en `results/` y las imágenes en `results/figuras/`. El README contiene también ejemplos de comprobación manual de los CSV y JSON sin confiar en nuestros comparadores.

## 6. Problemas frecuentes y recuperación

| Mensaje o situación | Cómo resolverlo |
|---|---|
| `python3.13: command not found` | Usar `bash instalar_linux.sh` (uv obtiene la rama correcta), o los pasos 2 y 3 del manual. |
| `ensurepip is not available` / `No module named pip` | El entorno no terminó de crearse. El instalador detecta y aparta `.venv` incompleta; la vía manual explica cómo apartarla y crear de nuevo el entorno con uv o con `python3.13-venv`. |
| `externally-managed-environment` | No instalar paquetes globales con `pip`. Usar `.venv/bin/python -m pip ...`. |
| `g++` / `make` no encontrados | Seguir el paso 1 para el gestor de paquetes correspondiente o pedir al administrador que las instale. |
| Error de SSL, proxy, GitHub, PyPI, SNAP o Zenodo | Comprobar la conexión, proxy y certificados del equipo. No desactivar la verificación TLS. Si el acceso está restringido, utilizar medios permitidos para obtener las herramientas, ruedas Python y originales, y repetir el paso correspondiente. |
| `No matching distribution found` | Revisar arquitectura, acceso a PyPI y Python 3.13. No sustituir versiones sin validar los resultados; si la plataforma no está soportada, usar un Linux compatible. |
| `SHA-256 o tamaño incorrecto` | Sustituir solo el original defectuoso por una copia correcta de la fuente. No alterar los hashes. |
| Ejecuté el instalador antes y no acabó | Repetir `bash instalar_linux.sh`. Reutiliza `.venv` si es correcta y las descargas ya completas; aparta la incompleta. |

Si una operación falla se detiene el proceso y no se anuncia un resultado correcto. El instalador genera `results/ejecuciones/instalacion_*.log`; los comandos Python generan su propio log e informe JSON. Si hace falta remitir una incidencia, adjuntar el registro y la salida de `cat /etc/os-release` (revisar las rutas personales antes de compartirlos).

Los archivos `.herramientas/`, `.venv/`, `.venv-anterior-*` son locales y no deben subirse a GitHub ni entregarse como parte del código. No borrar `.herramientas/` mientras se use un entorno virtual que depende de su Python. Las copias antiguas de `.venv` se pueden borrar manualmente cuando la instalación nueva funcione. Para quitar una instalación gestionada por uv de esta práctica, cerrar las ejecuciones, eliminar primero la `.venv` correspondiente y después `.herramientas/`; las herramientas que ya existían o las instaladas por el gestor del sistema no se eliminan automáticamente.
