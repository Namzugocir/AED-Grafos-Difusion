#include "Difusion.h"
#include <cassert>
#include <iostream>
#include <stdexcept>
int main() {
    Grafo g(4,true); g.insertarArista(0,1); g.insertarArista(1,2);
    auto arcos=prepararArcos(g);
    assert(arcos.size()==4);
    auto cero=activarArcos(4,arcos,{0,0,0,0},0,true);
    assert(propagar(cero.original,{0}).acumulados==std::vector<int>{1});
    auto todos=activarArcos(4,arcos,{99,99,99,99},100,true);
    assert((propagar(todos.original,{0}).acumulados==std::vector<int>{1,2,3}));
    assert(propagar(todos.original,{2}).acumulados==std::vector<int>{1});
    assert((propagar(todos.proyeccion,{2}).acumulados==std::vector<int>{1,2,3}));
    assert((propagar(todos.original,{0,3,0}).acumulados==std::vector<int>{2,3,4}));
    assert(propagar(todos.original,{0}).sumaDistancias==3);
    assert(propagar(todos.original,{}).acumulados==std::vector<int>{0});
    bool error=false; try { propagar(todos.original,{4}); } catch(const std::out_of_range&) { error=true; } assert(error);
    // Enumerar los 4 estados equiprobables de las 2 aristas de un camino (p=0,5).
    int suma=0;
    for(int mascara=0;mascara<4;++mascara) {
        Adyacencias a(3); if(mascara&1) a[0].push_back(1); if(mascara&2) a[1].push_back(2);
        suma+=propagar(a,{0}).acumulados.back();
    }
    assert(suma==7); // E[alcance]=1+0,5+0,25
    Adyacencias diamante{{1,2},{3},{3},{0}};
    assert((propagar(diamante,{0}).acumulados==std::vector<int>{1,3,4}));
    // Secuencia estandar del motor y sorteo determinista.
    std::mt19937_64 r(5489); assert(r()==14514284786278117030ULL);
    std::mt19937_64 a(42),b(42);
    for(int i=0;i<1000;++i) {auto x=uniforme(a,100); assert(x<100&&x==uniforme(b,100));}
    std::cout<<"OK: pruebas de cascada independiente y BFS multisource\n";
}
