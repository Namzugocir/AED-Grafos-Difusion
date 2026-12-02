#include "Difusion.h"
#include <algorithm>
#include <stdexcept>

Cascada propagar(const Adyacencias& activos, const std::vector<int>& semillas) {
    const int n=static_cast<int>(activos.size());
    std::vector<int> distancia(n,-1), cola;
    cola.reserve(n);
    for(int u:semillas) {
        if(u<0 || u>=n) throw std::out_of_range("Semilla invalida");
        if(distancia[u]==-1) { distancia[u]=0; cola.push_back(u); }
    }
    Cascada r;
    if(cola.empty()) { r.acumulados.push_back(0); return r; }
    r.acumulados.push_back(static_cast<int>(cola.size()));
    for(std::size_t i=0;i<cola.size();++i) {
        int u=cola[i];
        for(int v:activos[u]) if(distancia[v]==-1) {
            distancia[v]=distancia[u]+1;
            cola.push_back(v);
            r.sumaDistancias+=static_cast<std::uint64_t>(distancia[v]);
            if(static_cast<int>(r.acumulados.size())<=distancia[v]) r.acumulados.push_back(0);
            ++r.acumulados[distancia[v]];
        }
    }
    for(std::size_t i=1;i<r.acumulados.size();++i) r.acumulados[i]+=r.acumulados[i-1];
    return r;
}
std::uint64_t uniforme(std::mt19937_64& rng,std::uint64_t limite) {
    if(!limite) throw std::invalid_argument("Limite cero");
    const std::uint64_t umbral=(std::uint64_t(0)-limite)%limite;
    std::uint64_t x;
    do { x=rng(); } while(x<umbral);
    return x%limite;
}
std::vector<ArcoDifusion> prepararArcos(const Grafo& g) {
    Grafo proy=g.noDirigido();
    std::vector<ArcoDifusion> arcos;
    for(int u=0;u<g.numVertices();++u) {
        auto vs=proy.vecinos(u);
        std::sort(vs.begin(),vs.end());
        for(int v:vs) arcos.push_back({u,v,!g.dirigido()||g.existeArista(u,v)});
    }
    return arcos;
}
RedesActivas activarArcos(int n,const std::vector<ArcoDifusion>& arcos,
                          const std::vector<int>& sorteos,int porcentaje,bool proyeccion) {
    if(n<0||porcentaje<0||porcentaje>100||arcos.size()!=sorteos.size()) throw std::invalid_argument("Configuracion invalida");
    RedesActivas r{Adyacencias(n),proyeccion?Adyacencias(n):Adyacencias{}};
    for(std::size_t i=0;i<arcos.size();++i) if(sorteos[i]<porcentaje) {
        const auto& a=arcos[i];
        if(a.original) r.original[a.origen].push_back(a.destino);
        if(proyeccion) r.proyeccion[a.origen].push_back(a.destino);
    }
    return r;
}
