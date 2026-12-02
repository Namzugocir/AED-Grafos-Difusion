#include "Difusion.h"
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <set>

struct Estrategia { std::string nombre; std::vector<int> candidatos; };
static void escribir(std::ostream& f, int p,int rep,const std::string& modelo,
                     const std::string& estrategia,int u,const Cascada& c) {
    f<<p<<','<<rep<<','<<modelo<<','<<estrategia<<','<<u<<','<<c.acumulados.back()<<','
     <<c.acumulados.size()-1<<','<<c.sumaDistancias<<',';
    for(std::size_t i=0;i<c.acumulados.size();++i) { if(i) f<<';'; f<<c.acumulados[i]; }
    f<<'\n';
}
int main(int argc,char** argv) {
    try {
        if(argc!=6) throw std::runtime_error("Uso: difusion grafo.txt candidatos.txt salida.csv repeticiones semilla");
        std::ifstream f(argv[1]); int n,dir; long long m;
        if(!(f>>n>>m>>dir)||n<=0||m<0||(dir!=0&&dir!=1)) throw std::runtime_error("Cabecera invalida");
        Grafo g(n,dir==1);
        for(long long i=0;i<m;++i) { int u,v; if(!(f>>u>>v)||!g.insertarArista(u,v)) throw std::runtime_error("Arista invalida"); }
        std::string extra; if(f>>extra) throw std::runtime_error("Datos sobrantes en grafo");
        std::ifstream cf(argv[2]); int k;
        if(!(cf>>k)||k<1) throw std::runtime_error("Candidatos invalidos");
        std::vector<Estrategia> estrategias; std::set<std::string> nombres{"aleatorio"};
        for(int i=0;i<k;++i) {
            Estrategia e; int cantidad;
            if(!(cf>>e.nombre>>cantidad)||cantidad<1||cantidad>n||!nombres.insert(e.nombre).second||e.nombre.find_first_of(",;")!=std::string::npos) throw std::runtime_error("Estrategia invalida");
            std::set<int> unicos;
            for(int j=0;j<cantidad;++j) { int u; if(!(cf>>u)||u<0||u>=n||!unicos.insert(u).second) throw std::runtime_error("Candidato invalido"); e.candidatos.push_back(u); }
            estrategias.push_back(e);
        }
        if(cf>>extra) throw std::runtime_error("Datos sobrantes en candidatos");
        int repeticiones=std::stoi(argv[4]); std::uint64_t semilla=std::stoull(argv[5]);
        if(repeticiones<=0) throw std::runtime_error("Repeticiones invalidas");
        for(const auto& e:estrategias) if(repeticiones%static_cast<int>(e.candidatos.size())) throw std::runtime_error("Repeticiones no divisibles por candidatos");
        std::mt19937_64 rng(semilla), origenes(semilla^0x9e3779b97f4a7c15ULL);
        auto arcos=prepararArcos(g); std::vector<int> sorteos(arcos.size());
        std::ofstream out(argv[3]); if(!out) throw std::runtime_error("No se puede escribir CSV");
        out<<"p_pct,rep,modelo,estrategia,origen,alcance,rondas,suma_distancias,curva\n";
        for(int r=0;r<repeticiones;++r) {
            int azar=static_cast<int>(uniforme(origenes,n));
            for(int& x:sorteos) x=static_cast<int>(uniforme(rng,100));
            for(int p:{1,5,10,20,50}) {
                auto redes=activarArcos(n,arcos,sorteos,p,g.dirigido());
                auto ejecutar=[&](const std::string& nombre,int u) {
                    escribir(out,p,r,"original",nombre,u,propagar(redes.original,{u}));
                    if(g.dirigido()) escribir(out,p,r,"proyeccion",nombre,u,propagar(redes.proyeccion,{u}));
                };
                ejecutar("aleatorio",azar);
                for(const auto& e:estrategias) ejecutar(e.nombre,e.candidatos[r%e.candidatos.size()]);
            }
            if((r+1)%50==0||r+1==repeticiones) std::cerr<<"  "<<r+1<<'/'<<repeticiones<<" realizaciones\n";
        }
        out.close(); if(!out) throw std::runtime_error("Error escribiendo CSV");
    } catch(const std::exception& e) { std::cerr<<e.what()<<'\n'; return 1; }
}
