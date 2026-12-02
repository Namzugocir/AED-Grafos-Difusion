"""Ejecuta el algoritmo C++ sobre los ficheros preprocesados."""
from pathlib import Path
import subprocess, sys, os, time
root=Path(__file__).resolve().parents[1]
ref='--referencia' in sys.argv
exe=root/('recomendacion.exe' if os.name=='nt' else 'recomendacion')
output=root/'results'/('recomendacion.csv' if ref else 'recomendacion_local.csv')
start=time.perf_counter()
subprocess.run([str(exe),str(root/'data/processed/kuairec_train.txt'),str(root/'data/processed/kuairec_test.txt'),str(output)],check=True,cwd=root)
print(f'Recomendaciones guardadas en {output.name}; {time.perf_counter()-start:.3f} s (no se compara tiempo).')
