import argparse, ast, gzip, json, hashlib, zipfile, tarfile
from pathlib import Path
from collections import Counter
import pandas as pd

def graph(vertices, edges, directed):
    arcs=set(edges); loops=sum(a==b for a,b in arcs); clean={(a,b) for a,b in arcs if a!=b}; pairs={tuple(sorted((a,b))) for a,b in clean}; adj={v:set() for v in vertices}
    for a,b in pairs: adj[a].add(b); adj[b].add(a)
    seen=set(); sizes=[]
    for v in sorted(vertices):
        if v in seen: continue
        stack=[v]; seen.add(v); size=0
        while stack:
            a=stack.pop(); size+=1
            for b in adj[a]-seen: seen.add(b); stack.append(b)
        sizes.append(size)
    return dict(vertices=len(vertices), raw_edges=len(edges), unique_arcs=len(arcs), loops=loops, undirected_edges=len(pairs), reciprocal_arc_fraction=(sum((b,a) in clean for a,b in clean)/max(1,len(clean)) if directed else None), components=len(sizes), largest=max(sizes,default=0), isolates=sum(not x for x in adj.values()), component_sizes=dict(Counter(sizes)))

def main():
    p=argparse.ArgumentParser(); p.add_argument('data',type=Path); p.add_argument('--out',type=Path,default=Path('auditoria.json')); a=p.parse_args(); d=a.data; result={}; files=['KuaiRec.zip','user_features_raw.csv','video_raw_categories_multi.csv','facebook.tar.gz','facebook_combined.txt.gz','email-Eu-core.txt.gz','email-Eu-core-department-labels.txt.gz']; result['files']={}
    for name in files:
        f=d/name
        with f.open('rb') as stream: digest=hashlib.file_digest(stream,'sha256').hexdigest()
        result['files'][name]={'bytes':f.stat().st_size,'sha256':digest}
    with zipfile.ZipFile(d/'KuaiRec.zip') as z:
        def read(name,**kw):
            with z.open('KuaiRec 2.0/data/'+name+'.csv') as f: return pd.read_csv(f,engine="python",**kw) if name=="kuairec_caption_category" else pd.read_csv(f,**kw)
        u=read('user_features'); users=set(map(int,u.user_id)); s=read('social_network'); edges=[(int(r.user_id),int(v)) for r in s.itertuples() for v in ast.literal_eval(r.friend_list)]; endpoints={v for e in edges for v in e}; result['kuai_social']={'rows':len(s),'source_users':s.user_id.nunique(),'endpoints':len(endpoints),'outside_profiles':len(endpoints-users),'observed_graph':graph(endpoints,edges,True),'all_profile_graph':graph(users|endpoints,edges,True)}
        for name in ['big_matrix','small_matrix']:
            ids=set(); vids=set(); n=0; missing=Counter(); dates=[]; above=0; neg=0; total=0.; valid=0; zero=0
            with z.open('KuaiRec 2.0/data/'+name+'.csv') as f:
                for c in pd.read_csv(f,chunksize=200000):
                    n+=len(c); ids.update(map(int,c.user_id.unique())); vids.update(map(int,c.video_id.unique())); missing.update(c.isna().sum().to_dict()); dates.extend([float(c.date.min()),float(c.date.max())]); w=c.watch_ratio; above+=int((w>1).sum()); neg+=int((w<0).sum()); zero+=int((c.video_duration<=0).sum()); total+=float(w.sum()); valid+=int(w.count())
            result[name]=dict(rows=n,users=len(ids),videos=len(vids),missing=dict(missing),date_min=min(dates),date_max=max(dates),watch_ratio_above_one=above,watch_ratio_negative=neg,nonpositive_duration=zero,watch_ratio_mean=total/valid,social_overlap=len(ids&endpoints),profile_overlap=len(ids&users))
        for name in ['item_categories','kuairec_caption_category','item_daily_features','user_features']:
            t=read(name); key='user_id' if name=='user_features' else 'video_id'; result[name]=dict(rows=len(t),unique_ids=int(t[key].nunique()),columns=list(t.columns),missing={k:int(v) for k,v in t.isna().sum().items() if v})
            if name=='kuairec_caption_category': result[name]['top_categories']=t.first_level_category_name.value_counts().head(15).to_dict()
            if name=='item_daily_features': result[name].update(date_min=int(t.date.min()),date_max=int(t.date.max()),author_ids=int(t.author_id.nunique()),duplicate_video_dates=int(t.duplicated(['video_id','date']).sum()))
    for name,key in [('user_features_raw','user_id'),('video_raw_categories_multi','video_id')]:
        t=pd.read_csv(d/(name+'.csv')); result[name]=dict(rows=len(t),unique_ids=int(t[key].nunique()),columns=list(t.columns),missing={k:int(v) for k,v in t.isna().sum().items() if v})
    for name,directed in [('facebook_combined',False),('email-Eu-core',True)]:
        with gzip.open(d/(name+'.txt.gz'),'rt') as f: edges=[tuple(map(int,line.split())) for line in f if line.strip() and not line.startswith('#')]
        result[name]=graph({v for e in edges for v in e},edges,directed)
    with gzip.open(d/'email-Eu-core-department-labels.txt.gz','rt') as f: labels=[tuple(map(int,line.split())) for line in f if line.strip()]; result['email_labels']=dict(rows=len(labels),departments=len({b for a,b in labels}))
    with tarfile.open(d/'facebook.tar.gz') as t: result['facebook_archive']={'files':sum(m.isfile() for m in t.getmembers()),'ego_graphs':sum(m.name.endswith('.edges') for m in t.getmembers())}
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=int),encoding='utf-8')
if __name__=='__main__': main()
