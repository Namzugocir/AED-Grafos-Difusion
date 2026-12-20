"""Pruebas del instalador Linux con herramientas simuladas: nunca instala paquetes reales ni descarga archivos."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON_FALSO = '''#!/bin/bash
if [[ "$1" == -I ]]; then exit 0; fi
if [[ "$1" == --version ]]; then echo 'Python 3.13.5'; exit 0; fi
if [[ "$1" == -m && "$2" == pip ]]; then echo 'pip de prueba'; exit 0; fi
if [[ "$1" == -u && "$2" == iniciar.py ]]; then
    printf '%s\\n' "${@:3}" >> acciones.txt
    if [[ "${FALLAR_PREPARAR:-}" == 1 ]]; then exit 9; fi
    exit 0
fi
exit 3
'''


@unittest.skipUnless(os.name == 'posix' and os.uname().sysname == 'Linux', 'solo Linux')
class InstaladorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='aed-prueba-')
        self.addCleanup(self.tmp.cleanup)
        self.raiz = Path(self.tmp.name)
        self.proyecto = self.raiz / 'Proyecto con espacios'
        self.proyecto.mkdir()
        for n in ('instalar_linux.sh', 'iniciar.py', 'Makefile', 'requirements-entrega.txt'):
            shutil.copyfile(ROOT / n, self.proyecto / n)
        self.bin = self.raiz / 'bin'
        self.bin.mkdir()
        # PATH privado: solo las utilidades expresamente permitidas, sin sudo real.
        for n in ('bash', 'uname', 'dirname', 'cat', 'date', 'mkdir', 'mv', 'tee', 'sh'):
            ruta = shutil.which(n)
            if ruta is None:
                self.skipTest(f'Falta herramienta básica: {n}')
            (self.bin / n).symlink_to(ruta)
        self.env = os.environ.copy()
        self.env['PATH'] = str(self.bin)
        self.env['FALSO_PYTHON'] = str(self.raiz / 'python-falso')
        self.escribir(self.raiz / 'python-falso', PYTHON_FALSO)
        self.escribir(self.bin / 'g++', '#!/bin/bash\nexit 0\n')
        self.escribir(self.bin / 'make', '#!/bin/bash\necho "GNU Make 4.4"\n')
        self.escribir(self.bin / 'uv', '''#!/bin/bash
if [[ "$1" == --version ]]; then echo 'uv de prueba'; exit 0; fi
if [[ "$*" == '--no-config venv --help' ]]; then echo '--managed-python --python --seed'; exit 0; fi
if [[ "$*" != '--no-config venv --managed-python --python 3.13 --seed .venv' ]]; then exit 8; fi
if [[ "${FALLAR_UV:-}" == 1 ]]; then exit 7; fi
[[ "$UV_PYTHON_INSTALL_DIR" == "$PWD/.herramientas/python" ]] || exit 6
[[ "$UV_CACHE_DIR" == "$PWD/.herramientas/cache" ]] || exit 5
printf 'uv venv\\n' >> acciones.txt
mkdir -p .venv/bin
# Usamos mv/copia simulada sin llamar a pip ni a ninguna descarga.
cat "$FALSO_PYTHON" > .venv/bin/python
/bin/chmod +x .venv/bin/python
''')

    @staticmethod
    def escribir(ruta, texto):
        ruta.write_text(texto, encoding='utf-8')
        ruta.chmod(0o755)

    def ejecutar(self, *args, cwd=None):
        return subprocess.run(['bash', str(self.proyecto / 'instalar_linux.sh'), *args],
                              cwd=cwd or self.proyecto, env=self.env, input='',
                              capture_output=True, text=True, timeout=15)

    def acciones(self):
        p = self.proyecto / 'acciones.txt'
        return p.read_text().splitlines() if p.exists() else []

    def entorno_valido(self):
        carpeta = self.proyecto / '.venv/bin'
        carpeta.mkdir(parents=True)
        self.escribir(carpeta / 'python', PYTHON_FALSO)

    def test_ayuda_sin_cambios_y_opcion_invalida(self):
        antes = set(self.proyecto.iterdir())
        self.assertEqual(self.ejecutar('--ayuda').returncode, 0)
        self.assertNotEqual(self.ejecutar('--desconocido').returncode, 0)
        self.assertEqual(antes, set(self.proyecto.iterdir()))

    def test_sin_consentimiento_no_modifica(self):
        antes = set(self.proyecto.iterdir())
        r = self.ejecutar('--solo-instalar')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('Sin terminal interactiva', r.stdout + r.stderr)
        self.assertEqual(antes, set(self.proyecto.iterdir()))

    def test_instalacion_limpia_y_reutilizacion(self):
        r = self.ejecutar('--si', '--solo-instalar')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.acciones(), ['uv venv', '--preparar'])
        self.assertIn('Instalación: correcta', r.stdout)
        r = self.ejecutar('--si', '--solo-instalar')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.acciones(), ['uv venv', '--preparar', '--preparar'])
        self.assertFalse(list(self.proyecto.glob('.venv-anterior-*')))

    def test_recupera_venv_sin_pip(self):
        carpeta = self.proyecto / '.venv/bin'
        carpeta.mkdir(parents=True)
        self.escribir(carpeta / 'python', '#!/bin/bash\n[[ "$*" != *pip* ]]\n')
        (carpeta.parent / 'conservar.txt').write_text('copia anterior')
        r = self.ejecutar('--si', '--solo-instalar')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        copias = list(self.proyecto.glob('.venv-anterior-*'))
        self.assertEqual(len(copias), 1)
        self.assertEqual((copias[0] / 'conservar.txt').read_text(), 'copia anterior')
        self.assertEqual(self.acciones(), ['uv venv', '--preparar'])

    def test_fallo_uv_no_ejecuta_practica(self):
        self.env['FALLAR_UV'] = '1'
        r = self.ejecutar('--si')
        self.assertEqual(r.returncode, 7, r.stdout + r.stderr)
        self.assertIn('detenida', r.stdout + r.stderr)
        self.assertNotIn('Instalación y reproducción: correctas', r.stdout)
        self.assertEqual(self.acciones(), [])

    def test_fallo_dependencias_no_ejecuta_practica(self):
        self.entorno_valido()
        self.env['FALLAR_PREPARAR'] = '1'
        r = self.ejecutar('--si')
        self.assertEqual(r.returncode, 9, r.stdout + r.stderr)
        self.assertEqual(self.acciones(), ['--preparar'])
        self.assertNotIn('Instalación y reproducción: correctas', r.stdout)

    def test_datos_ruta_relativa_con_espacios(self):
        self.entorno_valido()
        datos = self.raiz / 'datos con espacios'
        datos.mkdir()
        r = self.ejecutar('--si', '--datos', datos.name, cwd=self.raiz)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.acciones(), ['--preparar', '--todo', '--datos', str(datos)])

    def test_sin_descarga(self):
        self.entorno_valido()
        r = self.ejecutar('--si', '--sin-descarga')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.acciones(), ['--preparar', '--todo', '--sin-descarga'])

    def test_gestor_apt_simulado(self):
        self.entorno_valido()
        (self.bin / 'g++').unlink()
        self.escribir(self.bin / 'apt-get', '''#!/bin/bash
printf 'apt-get %s\\n' "$*" >> acciones.txt
if [[ "$1" == install ]]; then
    printf '#!/bin/bash\\nexit 0\\n' > "${PATH}/g++"
    /bin/chmod +x "${PATH}/g++"
fi
''')
        self.escribir(self.bin / 'sudo', '#!/bin/bash\nexec "$@"\n')
        r = self.ejecutar('--si', '--solo-instalar')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.acciones(), ['apt-get update', 'apt-get install -y build-essential', '--preparar'])

    def test_otras_distribuciones_simuladas(self):
        self.entorno_valido()
        casos = {
            'dnf': 'install -y gcc-c++ make',
            'yum': 'install -y gcc-c++ make',
            'zypper': '--non-interactive install gcc-c++ make',
            'pacman': '-S --needed gcc make',
            'apk': 'add build-base',
        }
        self.escribir(self.bin / 'sudo', '#!/bin/bash\nexec "$@"\n')
        for gestor, argumentos in casos.items():
            with self.subTest(gestor=gestor):
                (self.bin / 'g++').unlink(missing_ok=True)
                (self.proyecto / 'acciones.txt').unlink(missing_ok=True)
                self.escribir(self.bin / gestor, '#!/bin/bash\nprintf "%s %s\\n" "${0##*/}" "$*" >> acciones.txt\nprintf "#!/bin/bash\\nexit 0\\n" > "${PATH}/g++"\n/bin/chmod +x "${PATH}/g++"\n')
                r = self.ejecutar('--si', '--solo-instalar')
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual(self.acciones(), [f'{gestor} {argumentos}', '--preparar'])
                (self.bin / gestor).unlink()

    def test_instala_uv_local_si_el_del_sistema_es_antiguo(self):
        uv_bueno = self.raiz / 'uv-compatible'
        shutil.copyfile(self.bin / 'uv', uv_bueno)
        uv_bueno.chmod(0o755)
        self.env['UV_BUENO'] = str(uv_bueno)
        self.escribir(self.bin / 'uv', '#!/bin/bash\nif [[ "$1" == --version ]]; then echo "uv antiguo"; exit 0; fi\nexit 1\n')
        self.escribir(self.bin / 'curl', '''#!/bin/bash
salida=''
while (($#)); do
  case "$1" in
    -o) salida="$2"; shift 2 ;;
    https://astral.sh/uv/0.14.0/install.sh) url=ok; shift ;;
    *) shift ;;
  esac
done
[[ "${url:-}" == ok && -n "$salida" ]] || exit 4
cat > "$salida" <<'EOF'
#!/bin/sh
/bin/cp "$UV_BUENO" "$UV_UNMANAGED_INSTALL/uv"
/bin/chmod +x "$UV_UNMANAGED_INSTALL/uv"
EOF
''')
        r = self.ejecutar('--si', '--solo-instalar')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.proyecto / '.herramientas/bin/uv').is_file())
        self.assertEqual(self.acciones(), ['uv venv', '--preparar'])
        self.assertIn('uv antiguo', (self.bin / 'uv').read_text())


if __name__ == '__main__':
    unittest.main()
