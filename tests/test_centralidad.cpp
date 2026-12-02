#include "Centralidad.h"
#include <cassert>
#include <cmath>
#include <iostream>
void igual(double a,double b) { assert(std::abs(a-b)<1e-12); }
int main() {
    Grafo camino(3,false); camino.insertarArista(0,1); camino.insertarArista(1,2);
    auto c=calcularCentralidades(camino);
    assert(c.salida==std::vector<int>({1,2,1}));
    igual(c.armonica[0],.75); igual(c.armonica[1],1); igual(c.intermediacion[1],1); igual(c.intermediacion[0],0);
    Grafo dir(4,true); dir.insertarArista(0,1); dir.insertarArista(1,2);
    c=calcularCentralidades(dir);
    assert(c.entrada==std::vector<int>({0,1,1,0}));
    assert(c.salida==std::vector<int>({1,1,0,0}));
    assert(c.alcanzables==std::vector<int>({2,1,0,0}));
    igual(c.armonica[0],.5); igual(c.armonica[1],1.0/3); igual(c.armonica[3],0); igual(c.intermediacion[1],1.0/6);
    Grafo diamante(4,true); for(int v:{1,2}) {diamante.insertarArista(0,v); diamante.insertarArista(v,3);}
    c=calcularCentralidades(diamante); igual(c.intermediacion[1],1.0/12); igual(c.intermediacion[2],1.0/12);
    Grafo completo(4,false); for(int u=0;u<4;++u) for(int v=u+1;v<4;++v) completo.insertarArista(u,v);
    c=calcularCentralidades(completo); for(int u=0;u<4;++u) {igual(c.armonica[u],1); igual(c.intermediacion[u],0);}
    assert(calcularCentralidades(Grafo(0,true)).armonica.empty());
    c=calcularCentralidades(Grafo(1,false)); igual(c.armonica[0],0); igual(c.intermediacion[0],0);
    Grafo dos(2,true); dos.insertarArista(0,1); c=calcularCentralidades(dos); igual(c.armonica[0],1); igual(c.intermediacion[0],0);
    std::cout<<"OK: pruebas de centralidad y Brandes\n";
}
