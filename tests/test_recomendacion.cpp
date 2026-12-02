#include "Recomendacion.h"
#include <cassert>
#include <iostream>
int main(){GrafoBipartito g(4,5);g.insertar(0,0,100);g.insertar(0,1,200);g.insertar(1,0,100);g.insertar(1,2,100);g.insertar(2,1,200);g.insertar(2,3,200);g.insertar(3,4,100);auto s=puntuar(g,0,2);assert(s.binaria[2]==s.binaria[3]);assert(s.ponderada[3]>s.ponderada[2]);assert(s.binaria[4]==0);assert(ranking({3,2,4},s.binaria,2)==std::vector<int>({2,3}));assert(ranking({3,2,4},s.ponderada,2)==std::vector<int>({3,2}));auto z=puntuar(g,3,30);assert(z.binaria[0]==0);assert(mezcla64(0)==0xe220a8397b1dcdafULL);bool fallo=false;try{g.insertar(0,1,100);}catch(...){fallo=true;}assert(fallo);std::cout<<"OK: pruebas de grafo bipartito y recomendacion\n";}
