#!/usr/bin/env bash
# AED Grafos: prepara el entorno Linux y ejecuta la práctica.
# No modifica el Python del sistema ni los archivos de configuración de la shell.
set -Eeuo pipefail

uso() {
    cat <<'EOF'
Uso: bash instalar_linux.sh [--solo-instalar] [--si] [--datos CARPETA | --sin-descarga]

Sin argumentos: prepara el entorno y ejecuta toda la práctica.
--solo-instalar  Prepara las herramientas y dependencias, sin descargar datos ni simular.
--datos CARPETA Copia los originales desde esa carpeta (se verifican los hashes).
--sin-descarga  Exige que los originales estén en data/raw; NO impide instalar dependencias.
--si            Acepta el plan sin la pregunta inicial; sudo puede pedir contraseña.
--ayuda         Muestra esta ayuda sin cambiar ningún archivo.

Manual: docs/INSTALACION.md
EOF
}
fallo() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
UV_VERSION=0.14.0
UV_URL="https://astral.sh/uv/$UV_VERSION/install.sh"
solo=0; si=0; modo_datos=''; datos=''
while (($#)); do
    case "$1" in
        --ayuda|-h|--help) uso; exit 0 ;;
        --solo-instalar) solo=1; shift ;;
        --si) si=1; shift ;;
        --datos)
            ((${#} >= 2)) || fallo 'Falta la carpeta de --datos.'
            [[ -z "$modo_datos" ]] || fallo 'Use solo una opción de datos.'
            [[ -d "$2" ]] || fallo "No existe la carpeta de datos: $2"
            datos=$(cd -- "$2" && pwd -P); modo_datos=copiar; shift 2 ;;
        --sin-descarga)
            [[ -z "$modo_datos" ]] || fallo 'Use solo una opción de datos.'
            modo_datos=local; shift ;;
        *) fallo "Opción desconocida: $1. Consulte --ayuda." ;;
    esac
done
[[ $solo == 0 || -z "$modo_datos" ]] || fallo 'Las opciones de datos no se usan con --solo-instalar.'
[[ $(uname -s) == Linux ]] || fallo 'Este instalador es para Linux. En Windows consulte el manual.'
cd -- "$ROOT"
[[ -f iniciar.py && -f Makefile && -f requirements-entrega.txt ]] || fallo 'No se encuentra el proyecto completo.'

# Entorno ya preparado: se puede reutilizar incluso sin uv en el sistema.
# -I evita que un PYTHONPATH externo o paquetes personales falseen la comprobación.
venv_valido() {
    [[ -x .venv/bin/python ]] &&
    .venv/bin/python -I -c 'import sys, ssl, ctypes, bz2, lzma, sqlite3; assert sys.version_info[:2] == (3, 13) and sys.prefix != sys.base_prefix' >/dev/null 2>&1 &&
    .venv/bin/python -I -m pip --version >/dev/null 2>&1
}
compilador_valido() {
    command -v g++ >/dev/null &&
    printf '#include <optional>\nint main(){std::optional<int> x=1;return *x-1;}\n' |
        g++ -x c++ -std=c++17 -fsyntax-only - >/dev/null 2>&1
}
make_valido() {
    command -v make >/dev/null && [[ $(make --version 2>/dev/null) == *'GNU Make'* ]]
}
uv_compatible() {
    local ayuda
    "$1" --version >/dev/null 2>&1 || return 1
    ayuda=$("$1" --no-config venv --help 2>/dev/null) || return 1
    [[ $ayuda == *--managed-python* && $ayuda == *--python* && $ayuda == *--seed* ]]
}
uv_disponible() {
    if [[ -x "$ROOT/.herramientas/bin/uv" ]] && uv_compatible "$ROOT/.herramientas/bin/uv"; then
        UV="$ROOT/.herramientas/bin/uv"
    elif command -v uv >/dev/null && uv_compatible uv; then
        UV=$(command -v uv)
    else
        UV=''; return 1
    fi
}

necesita_cpp=0; necesita_descarga=0; necesita_uv=0; nuevo_entorno=0
compilador_valido && make_valido || necesita_cpp=1
if ! venv_valido; then
    nuevo_entorno=1
    if ! uv_disponible; then
        necesita_uv=1
        if ! command -v curl >/dev/null && ! command -v wget >/dev/null; then
            necesita_descarga=1
        fi
    fi
fi

# Se elige el gestor por su disponibilidad, solo cuando faltan herramientas.
# No se añaden repositorios ni se actualiza toda la distribución.
paquetes=(); gestor=''; admin=()
if ((necesita_cpp || necesita_descarga)); then
    if command -v apt-get >/dev/null; then
        gestor=apt
        ((necesita_cpp)) && paquetes+=(build-essential)
    elif command -v dnf >/dev/null; then
        gestor=dnf
        ((necesita_cpp)) && paquetes+=(gcc-c++ make)
    elif command -v yum >/dev/null; then
        gestor=yum
        ((necesita_cpp)) && paquetes+=(gcc-c++ make)
    elif command -v zypper >/dev/null; then
        gestor=zypper
        ((necesita_cpp)) && paquetes+=(gcc-c++ make)
    elif command -v pacman >/dev/null; then
        gestor=pacman
        ((necesita_cpp)) && paquetes+=(gcc make)
    elif command -v apk >/dev/null; then
        gestor=apk
        ((necesita_cpp)) && paquetes+=(build-base)
    else
        fallo 'Gestor de paquetes no reconocido. Instale G++ (C++17), GNU Make y, si falta, curl o wget según su distribución. Consulte docs/INSTALACION.md.'
    fi
    if ((necesita_descarga)); then paquetes+=(curl ca-certificates); fi
    if ((EUID != 0)); then
        command -v sudo >/dev/null || fallo 'Se necesitan permisos de administración para las herramientas del sistema. Solicite su instalación o instálelas manualmente.'
        admin=(sudo)
    fi
fi

printf '\nAED Grafos — instalación y reproducción en Linux\nCarpeta: %s\n' "$ROOT"
if ((${#paquetes[@]})); then
    printf 'Paquetes del sistema que se solicitarán a %s: %s\n' "$gestor" "${paquetes[*]}"
    printf 'Solo este paso usa permisos de administración. El gestor puede instalar dependencias o actualizar esos paquetes.\n'
else
    printf 'G++ y GNU Make disponibles; no es necesario instalar paquetes del sistema.\n'
fi
if ((nuevo_entorno)); then
    if ((necesita_uv)); then
        printf 'Se descargará uv %s (incluye uvx) desde %s (binarios de Astral/GitHub) en .herramientas/bin/.\n' "$UV_VERSION" "$UV_URL"
    else
        printf 'Se utilizará uv existente: %s\n' "$UV"
    fi
    printf 'uv preparará CPython 3.13 y pip en un entorno aislado; si falta el intérprete gestionado, se descargará desde GitHub.\n'
    printf 'Se conservará cualquier .venv incompatible en una carpeta .venv-anterior-*.\n'
else
    printf 'Se reutilizará el entorno .venv de Python 3.13 con pip.\n'
fi
printf 'Bibliotecas Python con las versiones de requirements-entrega.txt (PyPI si faltan):\n'
cat requirements-entrega.txt
if ((solo)); then
    printf 'Solo instalación: no se descargarán datasets ni se ejecutarán experimentos.\n'
elif [[ $modo_datos == copiar ]]; then
    printf 'Datos: copiar originales desde %s; se verificará SHA-256.\n' "$datos"
elif [[ $modo_datos == local ]]; then
    printf 'Datos: se exigirán los originales en data/raw, sin descarga.\n'
else
    printf 'Datos: se descargarán los originales que falten desde SNAP y Zenodo (~416 MiB en total), comprobando SHA-256.\n'
fi
printf 'No se modifican Python global, PATH, perfiles de shell, repositorios de paquetes ni resultados de referencia. Se recomienda disponer de 4 GiB libres.\n'
if ((!si)); then
    [[ -t 0 ]] || fallo 'Sin terminal interactiva; revise el plan y use --si si lo acepta.'
    read -r -p '¿Continuar con este plan? [s/N] ' respuesta
    case "$respuesta" in s|S|si|SI|sí|Sí|SÍ) ;; *) printf 'Cancelado. No se han realizado cambios.\n'; exit 0 ;; esac
fi

mkdir -p results/ejecuciones
LOG="$ROOT/results/ejecuciones/instalacion_$(date -u +%Y%m%dT%H%M%SZ)_$$.log"
exec > >(tee -a "$LOG") 2>&1
trap 'rc=$?; if ((rc)); then printf "\nInstalación/ejecución detenida (código %s). Consulte %s y docs/INSTALACION.md.\n" "$rc" "$LOG" >&2; fi' EXIT
printf 'Registro de instalación: %s\n' "$LOG"
printf 'Distribución/kernel: '; uname -a
if [[ -r /etc/os-release ]]; then cat /etc/os-release; fi

if ((${#paquetes[@]})); then
    printf '\n>>> Instalar paquetes del sistema: %s (%s)\n' "${paquetes[*]}" "$gestor"
    case "$gestor" in
        apt) "${admin[@]}" apt-get update; "${admin[@]}" apt-get install -y "${paquetes[@]}" ;;
        dnf|yum) "${admin[@]}" "$gestor" install -y "${paquetes[@]}" ;;
        zypper) "${admin[@]}" zypper --non-interactive install "${paquetes[@]}" ;;
        pacman) "${admin[@]}" pacman -S --needed "${paquetes[@]}" ;;
        apk) "${admin[@]}" apk add "${paquetes[@]}" ;;
    esac
fi
compilador_valido || fallo 'G++ no permite compilar C++17. Consulte el manual.'
make_valido || fallo 'Se necesita GNU Make. Consulte el manual.'
g++ --version; make --version

if ((nuevo_entorno)); then
    mkdir -p .herramientas/bin
    if ((necesita_uv)); then
        printf '\n>>> Descargar e instalar uv en la carpeta del proyecto\n'
        instalador="$ROOT/.herramientas/instalar_uv.sh"
        if command -v curl >/dev/null; then
            curl --fail --location --show-error --retry 2 -o "$instalador" "$UV_URL"
        elif command -v wget >/dev/null; then
            wget -O "$instalador" "$UV_URL"
        else
            fallo 'No se encuentra curl ni wget tras preparar las herramientas.'
        fi
        UV_UNMANAGED_INSTALL="$ROOT/.herramientas/bin" sh "$instalador"
        UV="$ROOT/.herramientas/bin/uv"
    fi
    "$UV" --version
    # Toda la instalación gestionada y su caché quedan dentro del proyecto.
    export UV_CACHE_DIR="$ROOT/.herramientas/cache"
    export UV_PYTHON_INSTALL_DIR="$ROOT/.herramientas/python"
    export UV_PYTHON_BIN_DIR="$ROOT/.herramientas/bin"
    export UV_PYTHON_DOWNLOADS=automatic
    if [[ -e .venv || -L .venv ]]; then
        anterior=".venv-anterior-$(date -u +%Y%m%dT%H%M%SZ)-$$"
        mv -- .venv "$anterior"
        printf 'Entorno anterior conservado en %s\n' "$anterior"
    fi
    printf '\n>>> Crear entorno Python 3.13 (incluye pip)\n'
    "$UV" --no-config venv --managed-python --python 3.13 --seed .venv
fi
venv_valido || fallo 'El entorno Python 3.13 con pip no está completo; reintente o siga docs/INSTALACION.md.'
.venv/bin/python --version
.venv/bin/python -m pip --version

printf '\n>>> Instalar y comprobar bibliotecas Python\n'
.venv/bin/python -u iniciar.py --preparar
if ((solo)); then
    printf '\nInstalación: correcta. Para ejecutar la práctica: .venv/bin/python iniciar.py --todo\n'
else
    args=(--todo)
    case "$modo_datos" in copiar) args+=(--datos "$datos") ;; local) args+=(--sin-descarga) ;; esac
    printf '\n>>> Reproducción completa de la práctica\n'
    .venv/bin/python -u iniciar.py "${args[@]}"
    printf '\nInstalación y reproducción: correctas.\n'
fi
printf 'Registro de instalación: %s\n' "$LOG"
