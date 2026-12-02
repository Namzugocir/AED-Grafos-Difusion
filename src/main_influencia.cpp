#include "Influencia.h"
#include <algorithm>
#include <chrono>
#include <fstream>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>

struct Estrategia {std::string nombre; std::vector<int> orden;};
static void escribirIds(std::ostream& f,const std::vector<int>& v) {
    for(std::size_t i=0;i<v.size();++i){if(i)f<<';';f<<v[i];}
}
static void comprobarSalida(std::ofstream& f) { f.close(); if(!f) throw std::runtime_error("Error escribiendo resultados"); }
int main(int argc,char** argv) {
    try {
        if(argc!=9) throw std::runtime_error("Uso: influencia grafo rankings salida.csv seleccion.csv tiempos.csv entrenamiento evaluacion semilla");
        std::ifstream f(argv[1]); int n,dir; long long m;
        if(!(f>>n>>m>>dir)||n<20||m<0||(dir!=0&&dir!=1)) throw std::runtime_error("Cabecera invalida");
        Grafo g(n,dir==1);
        for(long long i=0;i<m;++i){int u,v;if(!(f>>u>>v)||!g.insertarArista(u,v))throw std::runtime_error("Arista invalida");}
        std::string extra; if(f>>extra) throw std::runtime_error("Datos sobrantes en grafo");
        std::ifstream ranks(argv[2]); std::vector<Estrategia> fijas; std::set<int> pool;
        for(const std::string nombre:{"grado","armonica","intermediacion"}) {
            std::string leido; int cantidad; if(!(ranks>>leido>>cantidad)||leido!=nombre||cantidad<20||cantidad>n) throw std::runtime_error("Ranking invalido");
            Estrategia e{nombre,{}}; std::set<int> ids;
            for(int j=0;j<cantidad;++j){int u;if(!(ranks>>u)||u<0||u>=n||!ids.insert(u).second)throw std::runtime_error("ID invalido"); e.orden.push_back(u);pool.insert(u);}
            e.orden.resize(20); fijas.push_back(e);
        }
        if(ranks>>extra)throw std::runtime_error("Datos sobrantes en rankings");
        const int train=std::stoi(argv[6]), eval=std::stoi(argv[7]); const auto semilla=std::stoull(argv[8]);
        if(train<=0||eval<=0) throw std::runtime_error("Repeticiones invalidas");
        std::ofstream out(argv[3]), sel(argv[4]), tiempos(argv[5]); if(!out||!sel||!tiempos) throw std::runtime_error("No se puede escribir");
        out<<"p_pct,rep,k,estrategia,semillas,alcance,ronda3,rondas,suma_distancias\n";
        sel<<"p_pct,estrategia,orden,cobertura_train_total\n";
        tiempos<<"p_pct,etapa,milisegundos\n";
        auto ahora=[](){return std::chrono::steady_clock::now();}; auto inicio=ahora();
        auto tiempo=[&](int p,const char* etapa,auto t){tiempos<<p<<','<<etapa<<','<<std::chrono::duration_cast<std::chrono::milliseconds>(ahora()-t).count()<<'\n';};
        fijas.push_back({"diversificada",diversificar(g,20)}); tiempo(0,"diversificar",inicio);
        for(int u:fijas.back().orden)pool.insert(u);
        std::mt19937_64 rngPool(semilla^0x9e3779b97f4a7c15ULL);
        for(int u:semillasAleatorias(n,std::min(n,30),rngPool))pool.insert(u);
        std::vector<int> candidatos(pool.begin(),pool.end());
        sel<<"0,pool,"; escribirIds(sel,candidatos); sel<<",\n";
        for(const auto& e:fijas){sel<<"0,"<<e.nombre<<',';escribirIds(sel,e.orden);sel<<",\n";}
        auto arcos=prepararArcos(g); std::vector<int> sorteos(arcos.size());
        for(int p:{1,5,10,20,50}) {
            std::cerr<<"  p="<<p<<"%: entrenamiento ("<<train<<", "<<candidatos.size()<<" candidatos)...\n";
            inicio=ahora();
            // Reiniciar la misma secuencia para cada p: acoplamiento por umbral.
            std::mt19937_64 rngTrain(semilla^0x243f6a8885a308d3ULL);
            Coberturas c(candidatos.size(),std::vector<Bits>(train));
            for(int r=0;r<train;++r){
                for(int& x:sorteos)x=static_cast<int>(uniforme(rngTrain,100));
                auto red=activarArcos(n,arcos,sorteos,p,false);
                for(std::size_t i=0;i<candidatos.size();++i)c[i][r]=alcanzablesBits(red.original,candidatos[i]);
            }
            auto v=vorazCobertura(candidatos,c,20); tiempo(p,"entrenar_voraz",inicio);
            sel<<p<<",voraz,";escribirIds(sel,v.orden);sel<<',';
            for(std::size_t i=0;i<v.coberturaAcumulada.size();++i){if(i)sel<<';';sel<<v.coberturaAcumulada[i];}sel<<'\n';
            std::cerr<<"  p="<<p<<"%: evaluacion independiente ("<<eval<<")...\n";
            auto estrategias=fijas; estrategias.push_back({"voraz",v.orden});
            std::mt19937_64 rngTest(semilla^0x13198a2e03707344ULL),rngRandom(semilla^0xa4093822299f31d0ULL);
            inicio=ahora();
            for(int r=0;r<eval;++r){
                for(int& x:sorteos)x=static_cast<int>(uniforme(rngTest,100));
                auto red=activarArcos(n,arcos,sorteos,p,false);
                auto grupos=estrategias; grupos.push_back({"aleatoria",semillasAleatorias(n,20,rngRandom)});
                for(const auto& e:grupos)for(int k:{1,5,10,20}){
                    std::vector<int> s(e.orden.begin(),e.orden.begin()+k);
                    auto a=propagar(red.original,s);
                    out<<p<<','<<r<<','<<k<<','<<e.nombre<<',';escribirIds(out,s);
                    out<<','<<a.acumulados.back()<<','<<a.acumulados[std::min<std::size_t>(3,a.acumulados.size()-1)]<<','<<a.acumulados.size()-1<<','<<a.sumaDistancias<<'\n';
                }
            }
            tiempo(p,"evaluar_todas",inicio);
        }
        comprobarSalida(out);comprobarSalida(sel);comprobarSalida(tiempos);
    } catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
