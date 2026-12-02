"""Split determinista por par, sin usar datos de prueba al construir el grafo."""
from pathlib import Path
import hashlib, json, zipfile
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
raw=ROOT/'data/raw/KuaiRec.zip'; out=ROOT/'data/processed'; out.mkdir(exist_ok=True)
print('Leyendo small_matrix.csv...',flush=True)
with zipfile.ZipFile(raw) as z, z.open('KuaiRec 2.0/data/small_matrix.csv') as f:
    d=pd.read_csv(f,usecols=['user_id','video_id','watch_ratio'])
if d.duplicated(['user_id','video_id']).any(): raise ValueError('Pares duplicados')
if not np.isfinite(d.watch_ratio).all() or (d.watch_ratio<0).any(): raise ValueError('Ratios invalidos')
users=np.sort(d.user_id.unique()); videos=np.sort(d.video_id.unique())
u=np.searchsorted(users,d.user_id); v=np.searchsorted(videos,d.video_id)
# SplitMix64, aritmetica modular de 64 bits, clave de par y semilla publica.
x=(u.astype(np.uint64)<<np.uint64(32)) | v.astype(np.uint64)
x=x+np.uint64(66026)+np.uint64(0x9e3779b97f4a7c15)
x=(x^(x>>np.uint64(30)))*np.uint64(0xbf58476d1ce4e5b9)
x=(x^(x>>np.uint64(27)))*np.uint64(0x94d049bb133111eb)
x=x^(x>>np.uint64(31)); test=x%np.uint64(5)==0
positive=d.watch_ratio.to_numpy()>=1.0
# Pesos enteros, 100..200; se evita que las repeticiones extremas dominen.
w=np.floor(np.minimum(d.watch_ratio.to_numpy(),2)*100+1e-8).astype(np.int32)
train=~test & positive
pairs=pd.DataFrame({'u':u[train],'v':v[train],'w':w[train]}).sort_values(['u','v'])
held=pd.DataFrame({'u':u[test],'v':v[test],'y':positive[test].astype(int)}).sort_values(['u','v'])
for name, frame in [('kuairec_train.txt',pairs),('kuairec_test.txt',held)]:
    with (out/name).open('w',encoding='ascii',newline='\n') as f:
        f.write(f'{len(users)} {len(videos)} {len(frame)}\n'); frame.to_csv(f,sep=' ',header=False,index=False,lineterminator='\n')
for name,ids in [('usuarios',users),('videos',videos)]:
    pd.DataFrame({'id':np.arange(len(ids)),'original':ids}).to_csv(out/f'kuairec_{name}.csv',index=False,lineterminator='\n')
meta={'usuarios':len(users),'videos':len(videos),'pares':len(d),'train_observados':int((~test).sum()),'train_aristas_positivas':int(train.sum()),'test_pares':int(test.sum()),'test_positivos':int((test&positive).sum()),'train_usuarios_sin_positivos':int(len(users)-pairs.u.nunique()),'train_videos_sin_positivos':int(len(videos)-pairs.v.nunique()),'semilla_split':66026,'sha256':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in ['kuairec_train.txt','kuairec_test.txt','kuairec_usuarios.csv','kuairec_videos.csv']}}
(ROOT/'results/kuairec_preprocesado_local.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n',encoding='utf-8'); print(json.dumps(meta,indent=2))
