#include "Centralidad.h"
#include <algorithm>
#include <vector>

Centralidades calcularCentralidades(const Grafo& g) {
    const int n=g.numVertices();
    Centralidades r;
    r.entrada.assign(n,0); r.salida.assign(n,0); r.alcanzables.assign(n,0);
    r.armonica.assign(n,0); r.intermediacion.assign(n,0);
    for(int u=0;u<n;++u) {
        r.salida[u]=static_cast<int>(g.vecinos(u).size());
        for(int v:g.vecinos(u)) ++r.entrada[v];
    }
    std::vector<int> d(n), orden; orden.reserve(n);
    std::vector<double> sigma(n), delta(n);
    std::vector<std::vector<int>> pred(n);
    // Un BFS por origen. El vector orden actua como cola FIFO.
    for(int s=0;s<n;++s) {
        std::fill(d.begin(),d.end(),-1);
        std::fill(sigma.begin(),sigma.end(),0);
        std::fill(delta.begin(),delta.end(),0);
        for(auto& p:pred) p.clear();
        orden.clear(); orden.push_back(s); d[s]=0; sigma[s]=1;
        double h=0;
        for(std::size_t i=0;i<orden.size();++i) {
            int v=orden[i];
            for(int w:g.vecinos(v)) {
                if(d[w]<0) { d[w]=d[v]+1; orden.push_back(w); h+=1.0/d[w]; }
                if(d[w]==d[v]+1) { sigma[w]+=sigma[v]; pred[w].push_back(v); }
            }
        }
        r.alcanzables[s]=static_cast<int>(orden.size())-1;
        if(n>1) r.armonica[s]=h/(n-1);
        // Propaga dependencias en orden inverso de distancia (Brandes).
        for(auto it=orden.rbegin();it!=orden.rend();++it) {
            int w=*it;
            for(int v:pred[w]) delta[v]+=(sigma[v]/sigma[w])*(1.0+delta[w]);
            if(w!=s) r.intermediacion[w]+=delta[w];
        }
    }
    // Acumulamos pares ordenados incluso en grafos no dirigidos.
    // La division entre (n-1)(n-2) equivale a normalizar los pares no ordenados.
    if(n>2) for(double& b:r.intermediacion) b/=static_cast<double>(n-1)*(n-2);
    return r;
}
