"""Benchmark C++ independiente: guarda tiempos locales, no exige igualdad temporal."""
import argparse, json, os, platform, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--repeticiones',type=int,default=5); p.add_argument('--referencia',action='store_true'); a=p.parse_args()
    if a.repeticiones<2: p.error('se requieren al menos dos repeticiones')
    suf='' if a.referencia else '_local'; exe=ROOT/('rendimiento.exe' if os.name=='nt' else 'rendimiento')
    for r,d in [('facebook','facebook_combined'),('email','email-Eu-core')]:
        print(f'{r}: benchmark ({a.repeticiones} repeticiones y calentamiento)',flush=True)
        subprocess.run([str(exe),f'data/processed/{d}.txt',f'results/benchmark_{r}{suf}.csv',str(a.repeticiones)],cwd=ROOT,check=True)
    compiler=subprocess.run(['g++','--version'],capture_output=True,text=True,check=True).stdout.splitlines()[0]
    (ROOT/'results'/f'benchmark_entorno{suf}.json').write_text(json.dumps({'plataforma':platform.platform(),'procesador':platform.processor(),'cpu_logicas':os.cpu_count(),'compilador':compiler,'flags':'-std=c++17 -Wall -Wextra -pedantic -g -O2 -Isrc (Makefile por defecto)','repeticiones':a.repeticiones,'calentamiento':1},indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
