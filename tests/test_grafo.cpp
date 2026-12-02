#include "Grafo.h"
#include "Recorridos.h"
#include <cassert>
#include <iostream>
#include <stdexcept>
int main() {
    Grafo g(5,false);
    assert(g.insertarArista(0,1)); assert(g.insertarArista(0,2)); assert(g.insertarArista(1,3));
    assert(!g.insertarArista(1,0)); assert(!g.insertarArista(0,0));
    assert(g.numAristas()==3 && g.existeArista(1,0));
    assert((bfs(g,0)==std::vector<int>{0,1,1,2,-1}));
    assert((dfs(g,0)==std::vector<int>{0,1,3,2}));
    Grafo d(3,true); d.insertarArista(0,1); d.insertarArista(1,2);
    assert(!d.existeArista(1,0)); assert((bfs(d,2)==std::vector<int>{-1,-1,0}));
    assert((bfs(d.traspuesto(),2)==std::vector<int>{2,1,0}));
    bool error=false; try {g.insertarArista(0,5);} catch(const std::out_of_range&) {error=true;} assert(error);
    assert(Grafo(0,false).numVertices()==0);
    std::cout<<"OK: pruebas de Grafo, BFS y DFS\n";
}
