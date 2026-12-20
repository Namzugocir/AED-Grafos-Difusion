#!/usr/bin/env python3
"""Entrada única para instalar, reproducir y comprobar AED Grafos."""
import argparse
import csv
import datetime as dt
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQ = ROOT / 'requirements-entrega.txt'
RESULTS = ROOT / 'results'
MENU = {'1': ('todo', 'Instalar y reproducir todo'),
        '2': ('pruebas', 'Compilar y ejecutar las pruebas C++'),
        '3': ('figuras', 'Regenerar gráficas desde resultados locales'),
        '4': ('verificar', 'Verificar resultados automáticamente'),
        '5': ('independiente', 'Ejecutar comprobaciones independientes'),
        '6': ('referencias', 'Consultar resultados de referencia'),
        '7': ('preparar', 'Instalar y comprobar dependencias, sin ejecutar experimentos')}

class Informe:
    def __init__(self, modo):
        carpeta = RESULTS / 'ejecuciones'
        carpeta.mkdir(parents=True, exist_ok=True)
        marca = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
        self.base = carpeta / marca
        self.log = self.base.with_suffix('.log').open('w', encoding='utf-8')
        self.datos = {'modo': modo, 'inicio_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
                      'sistema': platform.platform(), 'python_lanzador': sys.version.split()[0],
                      'estado': 'en_curso', 'pasos': [], 'herramientas': {}}
        self.inicio = time.monotonic()
        self.guardar()

    def mensaje(self, texto):
        print(texto, flush=True)
        self.log.write(texto + '\n'); self.log.flush()

    def guardar(self):
        p = self.base.with_suffix('.json')
        tmp = p.with_suffix('.tmp')
        tmp.write_text(json.dumps(self.datos, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        tmp.replace(p)

    def ejecutar(self, nombre, cmd):
        cmd = [str(x) for x in cmd]
        paso = {'nombre': nombre, 'comando': cmd, 'estado': 'en_curso'}
        self.datos['pasos'].append(paso); self.guardar()
        self.mensaje('\n>>> ' + nombre + '\n    ' + subprocess.list2cmdline(cmd))
        t = time.monotonic()
        env = os.environ.copy()
        env.pop('PYTHONOPTIMIZE', None)
        env.update(PYTHONUNBUFFERED='1', PYTHONIOENCODING='utf-8', PYTHONUTF8='1', MPLBACKEND='Agg')
        try:
            with subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace') as p:
                try:
                    for linea in p.stdout:
                        self.mensaje(linea.rstrip('\r\n'))
                    codigo = p.wait()
                except KeyboardInterrupt:
                    p.terminate(); p.wait(); raise
            paso['codigo_salida'] = codigo
            if codigo: raise RuntimeError(f'{nombre}: código de salida {codigo}. Consulte el registro.')
            paso['estado'] = 'correcto'
        except BaseException:
            paso['estado'] = 'error'; raise
        finally:
            paso['segundos'] = round(time.monotonic()-t, 3); self.guardar()

    def cerrar(self, estado, error=None):
        self.datos['estado'] = estado
        self.datos['segundos'] = round(time.monotonic()-self.inicio,3)
        self.datos['fin_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
        if error: self.datos['error'] = str(error)
        self.guardar()
        self.mensaje(f'\nEstado: {estado}. Duración: {self.datos["segundos"]:.1f} s')
        self.mensaje(f'Informe: {self.base.with_suffix(".json")}\nRegistro: {self.base.with_suffix(".log")}')
        self.log.close()


def herramientas(informe):
    compilador = shutil.which('g++')
    make = shutil.which('mingw32-make' if os.name == 'nt' else 'make')
    if not make and os.name == 'nt': make = shutil.which('make')
    faltan = [n for n,v in [('g++ compatible con C++17',compilador),('GNU Make',make)] if not v]
    if faltan:
        raise RuntimeError('No se encuentran en PATH: '+', '.join(faltan)+'. Consulte README.md; no se modifica el sistema.')
    for nombre, exe in [('g++', compilador), ('make', make)]:
        r = subprocess.run([exe, '--version'], capture_output=True, text=True, errors='replace', check=True)
        informe.datos['herramientas'][nombre] = r.stdout.splitlines()[0]
    if 'GNU Make' not in informe.datos['herramientas']['make']:
        raise RuntimeError('Se requiere GNU Make.')
    informe.guardar()
    return make


def ayuda_entorno():
    if os.name == 'nt':
        return ('Consulte docs/INSTALACION.md (Windows), instale Python 3.13 con pip y '
                'renombre .venv si está incompleta.')
    return 'Ejecute bash instalar_linux.sh --solo-instalar o siga docs/INSTALACION.md.'


def comprobar_entorno_virtual(py):
    # Detecta también un intérprete que existe pero carece de pip (p. ej. ensurepip falló).
    codigo = ('import sys, ssl, ctypes, bz2, lzma, sqlite3; '
              'raise SystemExit(0 if sys.version_info[:2] == (3,13) '
              'and sys.prefix != sys.base_prefix else 1)')
    try:
        if subprocess.run([str(py), '-I', '-c', codigo], capture_output=True).returncode:
            raise RuntimeError('El .venv existente no es un entorno Python 3.13 completo. ' + ayuda_entorno())
        if subprocess.run([str(py), '-I', '-m', 'pip', '--version'], capture_output=True).returncode:
            raise RuntimeError('El .venv existente no tiene pip y puede estar incompleto. ' + ayuda_entorno())
    except OSError as e:
        raise RuntimeError('No se puede utilizar el intérprete de .venv. ' + ayuda_entorno()) from e


def entorno(informe, actual=False):
    if sys.version_info[:2] != (3,13):
        raise RuntimeError('Se requiere Python 3.13. ' + ayuda_entorno())
    if actual:
        py = Path(sys.executable)
    else:
        carpeta = ROOT / '.venv'
        py = carpeta / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
        if not py.is_file():
            if carpeta.exists() or carpeta.is_symlink():
                raise RuntimeError('.venv existe pero no contiene un intérprete válido. ' + ayuda_entorno())
            try:
                informe.ejecutar('Crear entorno virtual', [sys.executable,'-m','venv',carpeta])
            except RuntimeError as e:
                raise RuntimeError('No se pudo crear .venv con pip. ' + ayuda_entorno()) from e
        comprobar_entorno_virtual(py)
    codigo = 'import importlib.metadata as m,json; print(json.dumps({x.metadata["Name"].lower():x.version for x in m.distributions()}))'
    def versiones():
        r=subprocess.run([str(py),'-c',codigo],capture_output=True,text=True,check=True)
        return json.loads(r.stdout)
    requeridas = dict(l.strip().lower().split('==') for l in REQ.read_text().splitlines() if l.strip() and not l.startswith('#'))
    instaladas = versiones()
    diferencias = [n for n,v in requeridas.items() if instaladas.get(n)!=v]
    if diferencias:
        if actual: raise RuntimeError('Entorno actual no coincide con requirements-entrega.txt: '+', '.join(diferencias))
        informe.ejecutar('Instalar dependencias fijadas', [py,'-m','pip','install','-r',REQ])
        instaladas = versiones()
        if any(instaladas.get(n)!=v for n,v in requeridas.items()): raise RuntimeError('Las dependencias instaladas no coinciden con las requeridas.')
    if not actual: informe.ejecutar('Comprobar dependencias (pip check)',[py,'-m','pip','check'])
    informe.ejecutar('Comprobar importación de bibliotecas', [py, '-I', '-c', 'import numpy, pandas, matplotlib, networkx; print("OK: bibliotecas importadas")'])
    informe.datos['herramientas']['python_proyecto'] = subprocess.check_output([str(py),'--version'],text=True).strip()
    informe.datos['dependencias'] = {n:instaladas[n] for n in requeridas}
    informe.datos['entorno_actual'] = actual
    informe.guardar()
    return py


def script(informe, py, nombre, *args):
    informe.ejecutar(nombre, [py, '-u', ROOT/'scripts'/nombre, *args])


def verificar_auditoria():
    a,b = (json.loads((RESULTS/n).read_text(encoding='utf-8')) for n in ('auditoria_referencia.json','auditoria_local.json'))
    if a!=b: raise RuntimeError('La auditoría local difiere de la referencia.')


def contar_csv(nombre):
    with (RESULTS/nombre).open(encoding='utf-8',newline='') as f:
        return sum(1 for _ in csv.DictReader(f))


def resumen(informe):
    conteos = {n:sum(contar_csv(f'{n}_{r}_local.csv') for r in ('facebook','email')) for n in ('difusion','influencia','hibrida','sensibilidad','horizonte')}
    conteos['cascadas_total'] = sum(conteos.values())
    conteos['recomendaciones'] = contar_csv('recomendacion_local.csv')
    conteos['tablas'] = len(list((RESULTS/'figuras').glob('tanda*/tabla*.csv')))
    conteos['figuras_png'] = len(list((RESULTS/'figuras').glob('tanda*/F*.png')))
    conteos['diagramas_png'] = len(list((RESULTS/'figuras').glob('tanda*/D*.png')))
    esperados={'cascadas_total':140200,'recomendaciones':112880,'tablas':16,'figuras_png':21,'diagramas_png':5}
    for k,v in esperados.items():
        if conteos[k]!=v: raise RuntimeError(f'{k}: {conteos[k]} registros, se esperaban {v}')
    informe.datos['conteos_verificados']=conteos; informe.guardar()
    for k,v in conteos.items(): informe.mensaje(f'{k}: {v}')


def exigir_resultados_locales():
    nombres = ['auditoria_local.json','recomendacion_local.csv','kuairec_preprocesado_local.json']
    nombres += [f'{n}_{r}_local.{ext}' for r in ('facebook','email') for n,ext in [('estructura','json'),('centralidad','json'),('difusion','csv'),('influencia','csv'),('hibrida','csv'),('sensibilidad','csv'),('horizonte','csv'),('benchmark','csv')]]
    faltan = [n for n in nombres if not (RESULTS/n).is_file()]
    if faltan:
        raise RuntimeError(f'Faltan resultados locales ({len(faltan)} archivos, por ejemplo {faltan[0]}). Ejecute primero iniciar.py --todo.')


def elegir():
    print('\nAED GRAFOS — reproducción\n'+'\n'.join(f'[{k}] {v[1]}' for k,v in MENU.items())+'\n[0] Salir')
    while True:
        try: o=input('Seleccione una opción: ').strip()
        except EOFError: return None
        if o=='0': return None
        if o in MENU: return MENU[o][0]
        print('Opción incorrecta.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group()
    for k,(modo,desc) in MENU.items(): g.add_argument('--'+modo, dest='modo', action='store_const',const=modo,help=desc)
    d=p.add_mutually_exclusive_group(); d.add_argument('--datos',type=Path,help='Copiar originales desde esta carpeta en vez de descargarlos'); d.add_argument('--sin-descarga',action='store_true',help='Exigir originales ya presentes en data/raw')
    p.add_argument('--entorno-actual',action='store_true',help='Modo técnico: usar intérprete actual con versiones exactas, sin instalar nada')
    a=p.parse_args(); modo=a.modo or elegir()
    if not modo: return 0
    if modo=='referencias':
        print('Resultados originales:', RESULTS, '\nGráficas de referencia:', RESULTS/'referencia_figuras', '\nComprobación manual: README.md, apartado 4.')
        return 0
    informe=Informe(modo)
    try:
        make=herramientas(informe) if modo in ('todo','pruebas','preparar') else None
        if modo=='pruebas':
            informe.ejecutar('Compilar y ejecutar pruebas C++',[make,'-B','all','test'])
        else:
            if modo not in ('todo','preparar'): exigir_resultados_locales()
            py=entorno(informe,a.entorno_actual)
            if modo=='preparar':
                informe.mensaje('Entorno preparado. No se han descargado datos ni ejecutado experimentos.')
            elif modo=='todo':
                args=['--copiar',str(a.datos.resolve())] if a.datos else [] if a.sin_descarga else ['--descargar']
                script(informe,py,'obtener_datos.py',*args)
                informe.ejecutar('Reproducción completa',[py,'-u',ROOT/'reproducir.py','--make',make])
                resumen(informe)
            elif modo=='figuras':
                informe.ejecutar('Regenerar y contrastar figuras',[py,'-u',ROOT/'reproducir.py','--solo-figuras'])
            elif modo=='verificar':
                script(informe,py,'obtener_datos.py')
                verificar_auditoria()
                for n in ('estructura','centralidad','difusion','influencia','recomendacion','hibrida','sensibilidad'):
                    script(informe,py,'comparar_'+n+'.py')
                script(informe,py,'verificar_figuras.py','--autoprueba')
                resumen(informe)
            elif modo=='independiente':
                informe.ejecutar('Contrastes independientes',[py,'-u',ROOT/'reproducir.py','--independiente'])
        informe.cerrar('correcto'); return 0
    except (Exception,KeyboardInterrupt) as e:
        informe.mensaje('ERROR: '+(str(e) or 'Ejecución interrumpida'))
        informe.cerrar('interrumpido' if isinstance(e,KeyboardInterrupt) else 'error',str(e) or 'Interrumpido')
        return 130 if isinstance(e,KeyboardInterrupt) else 1

if __name__=='__main__':
    raise SystemExit(main())
