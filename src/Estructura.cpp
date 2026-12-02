#include "Estructura.h"
#include "Recorridos.h"
#include <algorithm>
#include <cstddef>

namespace {
// DFS con marcos explicitos: conserva el instante de retorno de cada hijo.
struct Marco { int u; std::size_t siguiente; };
std::vector<int> ordenFinal(const Grafo& g) {
    std::vector<bool> visto(g.numVertices(),false);
    std::vector<int> orden;
    std::vector<Marco> pila;
    for(int r=0;r<g.numVertices();++r) if(!visto[r]) {
        visto[r]=true; pila.push_back({r,0});
        while(!pila.empty()) {
            auto& m=pila.back(); const auto& vecinos=g.vecinos(m.u);
            if(m.siguiente==vecinos.size()) { orden.push_back(m.u); pila.pop_back(); }
            else { int v=vecinos[m.siguiente++]; if(!visto[v]) {visto[v]=true; pila.push_back({v,0});} }
        }
    }
    return orden;
}
Componentes etiquetar(const Grafo& g,const std::vector<int>& orden) {
    Componentes c; c.etiqueta.assign(g.numVertices(),-1);
    std::vector<int> pila;
    for(int r:orden) if(c.etiqueta[r]==-1) {
        int id=static_cast<int>(c.tamanos.size()), tam=0;
        c.etiqueta[r]=id; pila.push_back(r);
        while(!pila.empty()) {
            int u=pila.back(); pila.pop_back(); ++tam;
            for(int v:g.vecinos(u)) if(c.etiqueta[v]==-1) {c.etiqueta[v]=id; pila.push_back(v);}
        }
        c.tamanos.push_back(tam);
    }
    return c;
}
}
Componentes componentesDebiles(const Grafo& g) {
    std::vector<int> orden(g.numVertices());
    for(int u=0;u<g.numVertices();++u) orden[u]=u;
    return etiquetar(g.noDirigido(),orden);
}
Componentes componentesFuertes(const Grafo& g) {
    if(!g.dirigido()) return componentesDebiles(g);
    auto orden=ordenFinal(g); std::reverse(orden.begin(),orden.end());
    return etiquetar(g.traspuesto(),orden);
}
Criticos puntosCriticos(const Grafo& original) {
    const Grafo g=original.noDirigido(); const int n=g.numVertices();
    std::vector<int> tin(n,-1), low(n), padre(n,-1), hijos(n,0);
    std::vector<bool> art(n,false);
    std::vector<Marco> pila;
    Criticos c; int reloj=0;
    for(int r=0;r<n;++r) if(tin[r]==-1) {
        tin[r]=low[r]=reloj++; pila.push_back({r,0});
        while(!pila.empty()) {
            auto& m=pila.back(); int u=m.u; const auto& vecinos=g.vecinos(u);
            if(m.siguiente<vecinos.size()) {
                int v=vecinos[m.siguiente++];
                if(v==padre[u]) continue;
                if(tin[v]==-1) {
                    padre[v]=u; ++hijos[u]; tin[v]=low[v]=reloj++; pila.push_back({v,0});
                } else low[u]=std::min(low[u],tin[v]);
            } else {
                pila.pop_back(); int p=padre[u];
                if(p==-1) art[u]=hijos[u]>1;
                else {
                    low[p]=std::min(low[p],low[u]);
                    if(padre[p]!=-1 && low[u]>=tin[p]) art[p]=true;
                    if(low[u]>tin[p]) c.puentes.emplace_back(std::min(u,p),std::max(u,p));
                }
            }
        }
    }
    for(int u=0;u<n;++u) if(art[u]) c.articulaciones.push_back(u);
    // La ordenacion solo estabiliza el formato de salida, no es parte del DFS.
    std::sort(c.puentes.begin(),c.puentes.end());
    return c;
}
Distancias analizarDistancias(const Grafo& g) {
    Distancias r;
    for(int u=0;u<g.numVertices();++u) {
        auto d=bfs(g,u);
        for(int x:d) if(x>0) {
            if(r.histograma.size()<=static_cast<std::size_t>(x)) r.histograma.resize(x+1,0);
            ++r.histograma[x]; ++r.alcanzables; r.suma+=x; r.maxima=std::max(r.maxima,x);
        }
    }
    return r;
}
std::vector<int> gradosEntrada(const Grafo& g) {
    std::vector<int> d(g.numVertices(),0);
    for(int u=0;u<g.numVertices();++u) for(int v:g.vecinos(u)) ++d[v];
    return d;
}
