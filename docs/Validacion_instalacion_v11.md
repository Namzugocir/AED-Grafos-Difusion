# Registro de validación de la instalación — v1.1

Fecha: 20 de diciembre de 2026. La revisión responde a la dificultad de preparar Python 3.13, pip y venv en Linux. No cambia el núcleo algorítmico, los parámetros, los datos de referencia ni las versiones fijadas en `requirements-entrega.txt`.

## Incidencia reproducida

En Debian 13 con Python del sistema 3.13.5 y sin el soporte de ensurepip/venv, el lanzador anterior se detenía creando `.venv` (`ensurepip is not available`). Un segundo intento encontraba el intérprete parcial y fallaba con `No module named pip`. El nuevo instalador detecta un entorno inválido y lo aparta sin borrarlo. El lanzador proporciona además un mensaje explícito para resolverlo y una opción `--preparar` que no ejecuta experimentos.

## Pruebas reales de instalación

Se trabajó en carpetas separadas, partiendo del ZIP consolidado y la actualización de memoria de la versión publicada.

- Debian 13 (trixie), x86_64; G++ 14.2.0 y GNU Make 4.4.1 disponibles.
- `bash instalar_linux.sh --si --solo-instalar` sin `.venv`: uv existente 0.13.15 descargó CPython 3.13.18, creó el entorno con pip 26.3.1 e instaló desde el índice los 15 paquetes fijados. `pip check`, importaciones y comprobación de versiones correctas.
- Otra carpeta nueva, con `PATH=/usr/bin:/bin` (sin uv disponible): descarga real del instalador oficial de Astral, instalación local de uv 0.14.0/uvx, descarga de CPython 3.13.18, creación de `.venv`, pip y dependencias correctas. En la versión final se fija la descarga de uv 0.14.0 y se comprueba la compatibilidad de un uv existente; se repitió la preparación sin uv disponible con la URL específica, y terminó correctamente. Parte de las ruedas Python ya estaba en la caché del usuario en la repetición.
- Prueba de recuperación: se copió la carpeta `.venv` parcial de la versión anterior. El instalador conservó la copia con nombre `.venv-anterior-*`, volvió a preparar el entorno y terminó correctamente. Al repetir la instalación no recreó un entorno válido ni reinstaló las dependencias coincidentes.
- Las 8 pruebas del lanzador y las 11 del instalador pasaron, incluidas simulaciones de gestores `apt-get`, `dnf`, `yum`, `zypper`, `pacman` y `apk`, de ausencia de consentimiento, recuperación, fallos de instalación y rutas de datos con espacios. Las pruebas de los gestores utilizan herramientas simuladas y no modifican paquetes del sistema real. Los permisos de administrador no fueron necesarios en el Debian de prueba.

## Reproducción completa y verificación

En la segunda carpeta nueva se ejecutó:

```bash
PATH=/usr/bin:/bin bash instalar_linux.sh --si --datos ../originales_v11
.venv/bin/python iniciar.py --verificar
```

La primera orden preparó Python sin uv en el PATH y copió los siete originales independientes disponibles localmente. Sus tamaños y SHA-256 coincidieron. Se verificaron la auditoría, los hashes de preprocesamiento, los resultados y las tablas, incluidos los controles negativos del comparador. El núcleo C++ ejecutó las ocho baterías de pruebas. El tiempo registrado del modo `todo` (después de preparar el entorno) fue 166,9 s; la verificación posterior, 3,0 s. Los tiempos dependen del equipo.

Salida final:

```text
OK 16 tablas; 26 pares SVG/PNG presentes; tiempos no comparados numéricamente
OK: reproducción y comparación terminadas
difusion: 17000
influencia: 48000
hibrida: 32000
sensibilidad: 25200
horizonte: 18000
cascadas_total: 140200
recomendaciones: 112880
tablas: 16
figuras_png: 21
diagramas_png: 5
Estado: correcto. Duración: 166.9 s
Instalación y reproducción: correctas.
```

Se conservan sin cambios los algoritmos y referencias de v1.0; las 15 versiones de las bibliotecas son idénticas. La última revisión del script fija la URL del instalador de uv a la versión real utilizada en esta reproducción (0.14.0) y esa descarga se contrastó también por separado. El PDF se recompiló a partir de LaTeX, conserva las 21 páginas y dispone de enlaces al repositorio, Releases y el manual.

Alcance de las pruebas: la descarga real de uv, Python y paquetes de Python sí se ejecutó; para la reproducción se reutilizaron los siete originales mediante `--datos` y no se repitieron sus descargas remotas completas. Se comprobó Linux Debian 13, no todas las arquitecturas y distribuciones ni una instalación real de paquetes del sistema en cada una. La validación independiente NetworkX/NumPy se conserva de la versión anterior; el modo `--verificar` se ejecutó de nuevo. La vía de Windows se mantiene y no se ha repetido una instalación de Windows en esta revisión.
