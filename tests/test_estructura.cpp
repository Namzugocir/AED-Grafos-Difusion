#include "Estructura.h"
#include <algorithm>
#include <cassert>
#include <iostream>
int main() {
    Grafo g(6,false);
    for(auto e:std::vector<std::pair<int,int>>{{0,1},{1,2},{2,0},{2,3},{3,4}}) g.insertarArista(e.first,e.second);
    auto c=componentesDebiles(g); assert((c.tamanos==std::vector<int>{5,1}));
    assert(componentesFuertes(g).etiqueta==c.etiqueta);
    auto k=puntosCriticos(g); assert((k.articulaciones==std::vector<int>{2,3}));
    assert((k.puentes==std::vector<std::pair<int,int>>{{2,3},{3,4}}));
    auto d=analizarDistancias(g); assert(d.alcanzables==20 && d.maxima==3 && d.suma==34);
    assert((d.histograma==std::vector<std::uint64_t>{0,10,6,4}));
    Grafo a(6,true);
    for(auto e:std::vector<std::pair<int,int>>{{0,1},{1,0},{1,2},{2,3},{3,2},{3,4}}) a.insertarArista(e.first,e.second);
    auto p=a.noDirigido(); assert(!p.dirigido() && p.numAristas()==4);
    auto f=componentesFuertes(a); auto t=f.tamanos; std::sort(t.begin(),t.end());
    assert((t==std::vector<int>{1,1,2,2})); assert(f.etiqueta[0]==f.etiqueta[1] && f.etiqueta[2]==f.etiqueta[3] && f.etiqueta[0]!=f.etiqueta[2]);
    assert((componentesDebiles(a).tamanos==std::vector<int>{5,1}));
    assert((gradosEntrada(a)==std::vector<int>{1,1,2,1,1,0}));
    assert((puntosCriticos(a).articulaciones==std::vector<int>{1,2,3}));
    auto da=analizarDistancias(a); assert(da.alcanzables==12 && da.maxima==4);
    Grafo vacio(0,true); assert(componentesFuertes(vacio).tamanos.empty()); assert(analizarDistancias(vacio).alcanzables==0); assert(puntosCriticos(vacio).puentes.empty());
    Grafo solo(1,false); assert(componentesDebiles(solo).tamanos[0]==1); assert(puntosCriticos(solo).articulaciones.empty());
    Grafo estrella(4,false); for(int i=1;i<4;++i) estrella.insertarArista(0,i); assert((puntosCriticos(estrella).articulaciones==std::vector<int>{0}));
    std::cout<<"OK: pruebas de estructura, componentes, puntos criticos y distancias\n";
}
