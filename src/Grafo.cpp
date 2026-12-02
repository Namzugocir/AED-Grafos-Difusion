#include "Grafo.h"
#include <algorithm>
#include <stdexcept>
Grafo::Grafo(int n, bool dirigido): dirigido_(dirigido) {
    if(n < 0) throw std::invalid_argument("Numero negativo de vertices");
    ady_.resize(n);
}
void Grafo::comprobar(int v) const {
    if(v < 0 || v >= numVertices()) throw std::out_of_range("Vertice invalido");
}
int Grafo::numVertices() const { return static_cast<int>(ady_.size()); }
std::size_t Grafo::numAristas() const { return aristas_; }
bool Grafo::dirigido() const { return dirigido_; }
const std::vector<int>& Grafo::vecinos(int u) const { comprobar(u); return ady_[u]; }
bool Grafo::existeArista(int u,int v) const {
    comprobar(v); const auto& a=vecinos(u);
    return std::find(a.begin(),a.end(),v)!=a.end();
}
bool Grafo::insertarArista(int u,int v) {
    comprobar(u); comprobar(v);
    if(u==v || existeArista(u,v)) return false;
    ady_[u].push_back(v);
    if(!dirigido_) ady_[v].push_back(u);
    ++aristas_; return true;
}
Grafo Grafo::traspuesto() const {
    if(!dirigido_) return *this;
    Grafo t(numVertices(),true);
    for(int u=0;u<numVertices();++u) for(int v:ady_[u]) t.ady_[v].push_back(u);
    t.aristas_=aristas_; return t;
}

// Une sucesores y predecesores sin duplicados en O(V+E).
Grafo Grafo::noDirigido() const {
    if(!dirigido_) return *this;
    const Grafo t=traspuesto();
    Grafo r(numVertices(),false);
    std::vector<int> marca(numVertices(),-1);
    for(int u=0;u<numVertices();++u) {
        for(const auto* lista : {&ady_[u], &t.ady_[u]}) {
            for(int v:*lista) if(marca[v]!=u) {
                marca[v]=u; r.ady_[u].push_back(v);
                if(u<v) ++r.aristas_;
            }
        }
    }
    return r;
}
