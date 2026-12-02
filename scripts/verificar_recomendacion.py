"""Referencia matricial independiente para usuarios seleccionados deterministamente."""
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parents[1]; data=root/'data/processed'
with (data/'kuairec_train.txt').open() as f:
    n,m,e=map(int,f.readline().split()); a=np.loadtxt(f,dtype=np.int64)
with (data/'kuairec_test.txt').open() as f:
    nn,mm,t=map(int,f.readline().split()); b=np.loadtxt(f,dtype=np.int64)
assert (n,m,e)==(nn,mm,len(a)) and t==len(b)
W=np.zeros((n,m),dtype=np.int64); W[a[:,0],a[:,1]]=a[:,2]; B=(W>0).astype(np.int64)
assert not W[b[:,0],b[:,1]].any()
r=pd.read_csv(root/'results/recomendacion_local.csv'); pop=B.sum(axis=0)
# Select 12 evenly spaced users; independent dense dot products, no C++ graph walk.
for u in np.linspace(0,n-1,12,dtype=int):
    test=b[b[:,0]==u]; ids=test[:,1]; labels=dict(zip(ids,test[:,2])); expected={}
    for name,X in [('afinidad_binaria',B),('afinidad_ponderada',W)]:
        dot=X@X[u]; norms=(X*X).sum(axis=1); valid=np.where((dot>0)&(np.arange(n)!=u))[0]
        scores=np.zeros(n,dtype=np.int64); scores[valid]=np.floor(1e9*dot[valid]/np.sqrt(norms[valid].astype(float)*norms[u])+0.5).astype(np.int64)
        top=sorted(valid,key=lambda i:(-scores[i],i))[:30]
        votes=scores[top]@X[top]; expected[name]=sorted(ids,key=lambda i:(-votes[i],i))[:20]
    expected['popularidad']=sorted(ids,key=lambda i:(-pop[i],i))[:20]
    mask=(1<<64)-1
    def hash64(x):
        x=(x+0x9e3779b97f4a7c15)&mask;x=((x^(x>>30))*0xbf58476d1ce4e5b9)&mask;x=((x^(x>>27))*0x94d049bb133111eb)&mask;return (x^(x>>31))>>1
    expected['aleatoria']=sorted(ids,key=lambda i:(-hash64((int(u)<<32)|int(i)),i))[:20]
    for name,rank in expected.items():
        z=r[(r.usuario==u)&(r.metodo==name)].sort_values('puesto');assert z.video.tolist()==rank,(u,name)
        assert z.relevante.tolist()==[labels[i] for i in rank] and z.popularidad_train.tolist()==[pop[i] for i in rank]
print('OK: 12 usuarios x 4 metodos contrastados por referencia matricial independiente')
