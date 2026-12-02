#include "Centralidad.h"
#include "Influencia.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
using Clock=std::chrono::steady_clock;
static double ms(Clock::time_point t){return std::chrono::duration<double,std::milli>(Clock::now()-t).count();}
template<class T> std::vector<int> ranking(const std::vector<T>& x){
    std::vector<int> ids(x.size()); std::iota(ids.begin(),ids.end(),0);
    std::vector<long long> q; for(auto v:x) q.push_back(std::llround(static_cast<double>(v)*1e12));
    std::sort(ids.begin(),ids.end(),[&](int a,int b){return q[a]!=q[b]?q[a]>q[b]:a<b;}); return ids;
}
int main(int argc,char** argv){try{
    if(argc!=4) throw std::runtime_error("Uso: rendimiento grafo salida.csv repeticiones");
    std::ifstream f(argv[1]); int n,dir; long long m; if(!(f>>n>>m>>dir)||n<30||m<0||(dir!=0&&dir!=1))throw std::runtime_error("Cabecera invalida");
    Grafo g(n,dir!=0); for(long long i=0;i<m;++i){int u,v;if(!(f>>u>>v)||!g.insertarArista(u,v))throw std::runtime_error("Arista invalida");}
    std::string extra; if(f>>extra)throw std::runtime_error("Datos sobrantes");
    int reps=std::stoi(argv[3]);if(reps<1)throw std::runtime_error("Repeticiones invalidas");
    std::ofstream out(argv[2]);if(!out)throw std::runtime_error("Salida invalida");
    out<<"rep,p_pct,etapa,operaciones,ms,control\n"<<std::setprecision(12);
    const int train=64, eval=200; const std::uint64_t seed=55026;
    for(int rep=-1;rep<reps;++rep){
        std::cerr<<"  repeticion "<<rep+1<<"/"<<reps<<" (0=calentamiento)\n";
        auto emit=[&](int p,const char* etapa,int ops,double tiempo,std::uint64_t control){if(rep>=0)out<<rep<<','<<p<<','<<etapa<<','<<ops<<','<<tiempo<<','<<control<<'\n';};
        auto t=Clock::now();auto arcos=prepararArcos(g);std::vector<int> sorteos(arcos.size());double prep=ms(t);emit(0,"preparar_arcos",1,prep,arcos.size());
        t=Clock::now();std::vector<int> grados(n);for(int u=0;u<n;++u)grados[u]=static_cast<int>(g.vecinos(u).size());auto rg=ranking(grados);double dt=ms(t);emit(0,"grado_y_ranking",1,dt,rg[0]);
        t=Clock::now();auto c=calcularCentralidades(g);dt=ms(t);emit(0,"centralidades",1,dt,c.alcanzables[rg[0]]);if(c.salida!=grados)throw std::runtime_error("Grados distintos");
        t=Clock::now();auto rh=ranking(c.armonica),rb=ranking(c.intermediacion);dt=ms(t);emit(0,"ranking_armonica_intermediacion",1,dt,rh[0]+rb[0]);
        t=Clock::now();auto div=diversificar(g,20);dt=ms(t);emit(0,"diversificar",1,dt,div[0]);
        std::mt19937_64 rr(seed);t=Clock::now();std::uint64_t check=0;for(int i=0;i<1000;++i)check+=semillasAleatorias(n,20,rr)[0];dt=ms(t);emit(0,"aleatoria",1000,dt,check);
        t=Clock::now();std::set<int> pool;for(const auto* r:{&rg,&rh,&rb})pool.insert(r->begin(),r->begin()+30);pool.insert(div.begin(),div.end());std::mt19937_64 rp(seed^0x9e3779b97f4a7c15ULL);for(int u:semillasAleatorias(n,30,rp))pool.insert(u);std::vector<int> cand(pool.begin(),pool.end());dt=ms(t);emit(0,"pool",1,dt,cand.size());
        for(int p:{1,5,10,20,50}){
            std::mt19937_64 rt(seed^0x243f6a8885a308d3ULL);t=Clock::now();Coberturas cov(cand.size(),std::vector<Bits>(train));
            for(int r=0;r<train;++r){for(int& x:sorteos)x=static_cast<int>(uniforme(rt,100));auto red=activarArcos(n,arcos,sorteos,p,false);for(std::size_t i=0;i<cand.size();++i)cov[i][r]=alcanzablesBits(red.original,cand[i]);}
            dt=ms(t);emit(p,"precalcular_coberturas",1,dt,cand.size()*train);
            t=Clock::now();auto v=vorazCobertura(cand,cov,20);dt=ms(t);emit(p,"voraz_seleccion",1,dt,v.coberturaAcumulada.back());
            std::mt19937_64 re(seed^0x13198a2e03707344ULL);std::vector<int> s(rg.begin(),rg.begin()+20);double draw=0,bfs=0;check=0;
            for(int r=0;r<eval;++r){t=Clock::now();for(int& x:sorteos)x=static_cast<int>(uniforme(re,100));auto red=activarArcos(n,arcos,sorteos,p,false);draw+=ms(t);t=Clock::now();auto a=propagar(red.original,s);bfs+=ms(t);check+=a.acumulados.back();}
            emit(p,"activar_arcos",eval,draw,check);emit(p,"bfs_cascada",eval,bfs,check);
        }
        out.flush();if(!out)throw std::runtime_error("Error escribiendo");
    }
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
