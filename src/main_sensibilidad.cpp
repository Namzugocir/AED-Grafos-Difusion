#include "Hibrida.h"
#include "Influencia.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <set>
#include <cassert>
#include <stdexcept>
using Temporal=std::vector<std::vector<std::pair<int,int>>>;
// One fixed uniform draw per arc; thresholds depend on publication age.
CascadaHibrida temporal(const Temporal& red,int origen,const std::vector<Exposicion>& ev,const std::vector<int>& um){
 std::vector<bool> visto(red.size());std::vector<int> frente{origen},sig;visto[origen]=true;CascadaHibrida a;a.acumulados={1};std::size_t i=0;
 for(int t=1;!frente.empty()||i<ev.size();++t){sig.clear();auto activar=[&](int v){if(visto[v])return false;visto[v]=true;sig.push_back(v);return true;};int p=um[std::min<std::size_t>(t-1,um.size()-1)];
  for(int u:frente)for(auto [v,x]:red[u])if(x<p)activar(v);
  while(i<ev.size()&&ev[i].ronda==t){auto e=ev[i++];++a.intentos;if(visto[e.usuario])++a.redundantes;else if(!e.acepta)++a.rechazos;else{activar(e.usuario);++a.activacionesExternas;}}
  a.acumulados.push_back(a.acumulados.back()+static_cast<int>(sig.size()));frente.swap(sig);
 }return a;
}
std::pair<Bits,Bits> coberturas(const Adyacencias& red,int origen){std::vector<int>d(red.size(),-1),q{origen};d[origen]=0;Bits temprano((red.size()+63)/64),fin(temprano.size());for(std::size_t i=0;i<q.size();++i){int u=q[i];auto b=std::uint64_t(1)<<(u%64);fin[u/64]|=b;if(d[u]<=3)temprano[u/64]|=b;for(int v:red[u])if(d[v]<0){d[v]=d[u]+1;q.push_back(v);}}return {temprano,fin};}
void pruebas(){Temporal r(4);r[0]={{1,100}};r[1]={{2,600}};r[2]={{3,100}};assert(temporal(r,0,{}, {1000}).acumulados.back()==4);assert(temporal(r,0,{}, {1000,500,250}).acumulados.back()==2);assert(temporal(r,0,{{1,2,true}}, {1000,500,250}).acumulados.back()==4);assert(temporal(r,0,{{5,2,true}}, {1000,500,250,125,62,31}).acumulados.back()==3);
 std::mt19937_64 rng(5);for(int it=0;it<100;++it){int n=2+uniforme(rng,18);Temporal rt(n);Adyacencias ac(n);for(int u=0;u<n;++u)for(int v=0;v<n;++v)if(u!=v&&uniforme(rng,3)==0){int x=uniforme(rng,10000);rt[u].push_back({v,x});if(x<2000)ac[u].push_back(v);}std::vector<Exposicion> ev{{1,static_cast<int>(uniforme(rng,n)),true},{5,static_cast<int>(uniforme(rng,n)),true}};auto x=temporal(rt,0,ev,{2000});auto y=propagarHibrida(ac,{0},ev);for(int t=0;t<=n+6;++t)assert(x.hasta(t)==y.hasta(t));assert(x.activacionesExternas==y.activacionesExternas&&x.redundantes==y.redundantes);auto b=coberturas(ac,0);auto z=propagar(ac,{0});int c=0,f=0;for(int j=0;j<n;++j){c+=(b.first[j/64]>>(j%64))&1;f+=(b.second[j/64]>>(j%64))&1;}assert(c==z.acumulados[std::min<std::size_t>(3,z.acumulados.size()-1)]&&f==z.acumulados.back());}std::cout<<"OK: sensibilidad temporal y cobertura con horizonte\n";}
void ids(std::ostream& f,const std::vector<int>& v){for(std::size_t i=0;i<v.size();++i){if(i)f<<';';f<<v[i];}}
int main(int argc,char** argv){try{if(argc==2&&std::string(argv[1])=="--test"){pruebas();return 0;}if(argc!=7)throw std::runtime_error("Uso: sensibilidad grafo rankings umbrales temporal.csv horizonte.csv seleccion.csv");
 std::ifstream f(argv[1]);int n,dir;long long m;if(!(f>>n>>m>>dir)||n<21||m<0||(dir!=0&&dir!=1))throw std::runtime_error("Grafo invalido");Grafo g(n,dir==1);for(long long i=0;i<m;++i){int u,v;if(!(f>>u>>v)||!g.insertarArista(u,v))throw std::runtime_error("Arista invalida");}
 std::ifstream ranks(argv[2]);std::set<int> pool;std::vector<int> grado;for(std::string nombre:{"grado","armonica","intermediacion"}){std::string s;int k;if(!(ranks>>s>>k)||s!=nombre||k<20||k>n)throw std::runtime_error("Ranking invalido");for(int i=0;i<k;++i){int u;if(!(ranks>>u)||u<0||u>=n)throw std::runtime_error("ID invalido");pool.insert(u);if(nombre=="grado"&&i<20)grado.push_back(u);}}
 auto div=diversificar(g,20);for(int u:div)pool.insert(u);std::mt19937_64 rp(55026ULL^0x9e3779b97f4a7c15ULL);for(int u:semillasAleatorias(n,30,rp))pool.insert(u);std::vector<int> cand(pool.begin(),pool.end());auto arcos=prepararArcos(g);std::vector<int> sorteos(arcos.size());
 std::ifstream uf(argv[3]);std::vector<std::vector<int>> umbrales;for(int j=0;j<6;++j){std::vector<int> v(201);for(int& x:v)if(!(uf>>x)||x<0||x>10000)throw std::runtime_error("Umbral invalido");umbrales.push_back(v);}
 std::ofstream a(argv[4]),b(argv[5]),c(argv[6]);if(!a||!b||!c)throw std::runtime_error("Error salida");a<<"p_pct,rep,semivida,q_pct,politica,origen,alcance,ronda3,ronda5,ronda10,activaciones,redundantes,intentos\n";b<<"p_pct,rep,k,estrategia,alcance,ronda3,ronda5\n";c<<"p_pct,estrategia,orden,cobertura_train_total\n";c<<"0,pool,";ids(c,cand);c<<",\n";int ip=0;
 for(int p:{5,10,20}){std::cerr<<"p="<<p<<": decaimiento y aceptacion\n";std::mt19937_64 ra(84026),rs(84027),rq(84028);
  for(int r=0;r<200;++r){Temporal red(n);for(auto x:arcos){int s=uniforme(ra,10000);if(x.original)red[x.origen].push_back({x.destino,s});}auto s=semillasAleatorias(n,21,rs);int origen=s.front();std::vector<int> acept(20);for(auto& x:acept)x=uniforme(rq,100);
   for(int h:{0,3,10}){auto um=h==0?std::vector<int>{p*100}:umbrales[2*ip+(h==10)];auto guardar=[&](int q,const char* nom,const std::vector<Exposicion>& e){auto x=temporal(red,origen,e,um);a<<p<<','<<r<<','<<h<<','<<q<<','<<nom<<','<<origen<<','<<x.acumulados.back()<<','<<x.hasta(3)<<','<<x.hasta(5)<<','<<x.hasta(10)<<','<<x.activacionesExternas<<','<<x.redundantes<<','<<x.intentos<<'\n';};guardar(0,"organica",{});for(int q:{10,50,90})for(int t:{1,5}){std::vector<Exposicion> ev;for(int i=0;i<20;++i)ev.push_back({t,s[i+1],acept[i]<q});guardar(q,t==1?"temprana":"tardia",ev);}}}
  ++ip;std::cerr<<"p="<<p<<": optimizacion horizonte\n";Coberturas temprano(cand.size(),std::vector<Bits>(64)),final=temprano;std::mt19937_64 rt(85026);for(int r=0;r<64;++r){for(auto& x:sorteos)x=uniforme(rt,100);auto red=activarArcos(n,arcos,sorteos,p,false).original;for(std::size_t i=0;i<cand.size();++i){auto par=coberturas(red,cand[i]);temprano[i][r]=std::move(par.first);final[i][r]=std::move(par.second);}}
  auto et=vorazCobertura(cand,temprano,20),ef=vorazCobertura(cand,final,20);for(auto item:std::vector<std::pair<std::string,SeleccionVoraz*>>{{"voraz_r3",&et},{"voraz_final",&ef}}){c<<p<<','<<item.first<<',';ids(c,item.second->orden);c<<','<<item.second->coberturaAcumulada.back()<<'\n';}
  std::mt19937_64 re(85027),rr(85028);for(int r=0;r<200;++r){for(auto& x:sorteos)x=uniforme(re,100);auto red=activarArcos(n,arcos,sorteos,p,false).original;auto azar=semillasAleatorias(n,20,rr);for(auto item:std::vector<std::pair<std::string,std::vector<int>*>>{{"grado",&grado},{"diversificada",&div},{"aleatoria",&azar},{"voraz_r3",&et.orden},{"voraz_final",&ef.orden}})for(int k:{5,10,20}){auto v=propagar(red,std::vector<int>(item.second->begin(),item.second->begin()+k));b<<p<<','<<r<<','<<k<<','<<item.first<<','<<v.acumulados.back()<<','<<v.acumulados[std::min<std::size_t>(3,v.acumulados.size()-1)]<<','<<v.acumulados[std::min<std::size_t>(5,v.acumulados.size()-1)]<<'\n';}}
 }a.close();b.close();c.close();if(!a||!b||!c)throw std::runtime_error("Error escritura");}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
