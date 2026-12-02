"""Lanzador de reproducción completa. No sobrescribe resultados de referencia."""
import argparse,json,os,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PY=sys.executable
EJECUCIONES=[('ejecutar_estructura.py','comparar_estructura.py'),('ejecutar_centralidad.py','comparar_centralidad.py','analizar_centralidad.py'),('ejecutar_difusion.py','analizar_difusion.py','comparar_difusion.py'),('ejecutar_influencia.py','analizar_influencia.py','comparar_influencia.py'),('ejecutar_recomendacion.py','analizar_recomendacion.py','comparar_recomendacion.py'),('ejecutar_hibrida.py','analizar_hibrida.py','comparar_hibrida.py'),('ejecutar_sensibilidad.py','comparar_sensibilidad.py'),('ejecutar_rendimiento.py',)]
FIGURAS=['graficas_difusion.py','graficas_estructura.py','graficas_recomendacion.py','graficas_sensibilidad.py','graficas_diagramas.py']
def run(cmd):
    print('\n>>> '+' '.join(map(str,cmd)),flush=True);subprocess.run(cmd,cwd=ROOT,check=True)
def script(n,*args):run([PY,'-u',str(ROOT/'scripts'/n),*args])
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--make',default='mingw32-make' if os.name=='nt' else 'make');p.add_argument('--solo-figuras',action='store_true');p.add_argument('--independiente',action='store_true',help='contrastes NetworkX y referencia matricial (requiere resultados locales)');a=p.parse_args()
    if a.independiente and a.solo_figuras:p.error('opciones incompatibles')
    if a.independiente:
        for n,args in [('verificar_grafos_pequenos.py',()),('verificar_estructura.py',('--local',)),('verificar_centralidad.py',('--local',)),('verificar_recomendacion.py',())]:script(n,*args)
        print('OK: contrastes independientes');return
    if not a.solo_figuras:
        script('obtener_datos.py')
        script('auditar.py','data/raw','--out','results/auditoria_local.json')
        r=ROOT/'results';x=json.loads((r/'auditoria_referencia.json').read_text(encoding='utf-8'));y=json.loads((r/'auditoria_local.json').read_text(encoding='utf-8'))
        if x!=y:raise SystemExit('Auditoría diferente: '+str([k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)]))
        print('OK auditoría completa')
        script('preprocesar.py');script('preprocesar_kuairec.py')
        run([a.make,'-B','all','test','benchmark'])
        for grupo in EJECUCIONES:
            for n in grupo:script(n)
    for n in FIGURAS:script(n)
    script('verificar_figuras.py','--autoprueba')
    print('OK: reproducción y comparación terminadas' if not a.solo_figuras else 'OK: figuras regeneradas y tablas contrastadas')
if __name__=='__main__':main()
