#include "Recorridos.h"
#include <queue>
#include <stdexcept>
std::vector<int> bfs(const Grafo& g,int origen) {
    g.vecinos(origen); // valida el origen
    std::vector<int> d(g.numVertices(),-1);
    std::queue<int> q; d[origen]=0; q.push(origen);
    while(!q.empty()) {
        int u=q.front(); q.pop();
        for(int v:g.vecinos(u)) if(d[v]==-1) { d[v]=d[u]+1; q.push(v); }
    }
    return d;
}
std::vector<int> dfs(const Grafo& g,int origen) {
    g.vecinos(origen);
    std::vector<bool> visto(g.numVertices(),false);
    std::vector<int> orden, pila{origen};
    while(!pila.empty()) {
        int u=pila.back(); pila.pop_back();
        if(visto[u]) continue;
        visto[u]=true; orden.push_back(u);
        const auto& a=g.vecinos(u);
        for(auto it=a.rbegin();it!=a.rend();++it) if(!visto[*it]) pila.push_back(*it);
    }
    return orden;
}
