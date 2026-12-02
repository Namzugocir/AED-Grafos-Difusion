"""Descarga o copia los originales y verifica SHA-256; no modifica los existentes."""
import argparse, hashlib, json, shutil, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
META = json.loads((ROOT/'results/auditoria_referencia.json').read_text(encoding='utf-8'))['files']
URLS = {n: (f'https://zenodo.org/records/18164998/files/{n}?download=1' if n in ('KuaiRec.zip','user_features_raw.csv','video_raw_categories_multi.csv') else f'https://snap.stanford.edu/data/{n}') for n in META}
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def comprobar(p, esperado):
    return p.is_file() and p.stat().st_size==esperado['bytes'] and sha(p)==esperado['sha256']
def main():
    ap=argparse.ArgumentParser(description=__doc__); g=ap.add_mutually_exclusive_group();g.add_argument('--descargar',action='store_true');g.add_argument('--copiar',type=Path);a=ap.parse_args()
    raw=ROOT/'data/raw';raw.mkdir(parents=True,exist_ok=True)
    for n,m in META.items():
        p=raw/n
        if p.exists():
            if not comprobar(p,m): raise SystemExit(f'ERROR: {p} no coincide; conserve una copia y sustituya manualmente')
        elif a.descargar or a.copiar:
            tmp=p.with_name(n+'.part')
            try:
                print(f'Obteniendo {n}...',flush=True)
                if a.copiar: shutil.copyfile(a.copiar/n,tmp)
                else:
                    with urllib.request.urlopen(URLS[n],timeout=120) as r,tmp.open('wb') as f:
                        total=0; anterior=-10
                        while bloque:=r.read(1024*1024):
                            f.write(bloque); total+=len(bloque)
                            porcentaje=100*total//m['bytes']
                            if porcentaje>=anterior+10:
                                print(f'  {n}: {total/1048576:.1f} / {m["bytes"]/1048576:.1f} MiB ({porcentaje} %)',flush=True)
                                anterior=porcentaje
                if not comprobar(tmp,m): raise ValueError(f'SHA-256 o tamaño incorrecto: {n}')
                tmp.replace(p)
            finally: tmp.unlink(missing_ok=True)
        else: raise SystemExit(f'Falta {n}; use --descargar o --copiar CARPETA')
        print(f'OK {n}: SHA-256',flush=True)
if __name__=='__main__':main()
