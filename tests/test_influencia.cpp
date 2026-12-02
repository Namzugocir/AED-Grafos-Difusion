#include "Influencia.h"
#include <cassert>
#include <iostream>
#include <set>
#include <algorithm>
#include <numeric>
#include <stdexcept>
int main(){
    Grafo g(6,false);g.insertarArista(0,1);g.insertarArista(0,2);g.insertarArista(3,4);g.insertarArista(3,5);
    assert((diversificar(g,2)==std::vector<int>{0,3}));
    Adyacencias a={{1},{2},{},{4},{},{}};
    assert(alcanzablesBits(a,0)==Bits{7});assert(alcanzablesBits(a,3)==Bits{24});
    // Dos realizaciones: 0 y 1 redundantes, 2 aporta cobertura complementaria.
    Coberturas c={{{7},{3}},{{7},{3}},{{24},{28}}};
    auto v=vorazCobertura({0,1,2},c,3);
    assert((v.orden==std::vector<int>{0,2,1}));assert((v.coberturaAcumulada==std::vector<std::uint64_t>{5,10,10}));
    auto emp=vorazCobertura({2,1},{{{1}},{{1}}},2);assert((emp.orden==std::vector<int>{1,2}));
    Adyacencias largo(130);largo[0]={63,64,129};assert((alcanzablesBits(largo,0)==Bits{(1ULL<<63)|1ULL,1,2}));
    std::mt19937_64 r(42),s(42);auto x=semillasAleatorias(30,20,r),y=semillasAleatorias(30,20,s);
    assert(x==y&&std::set<int>(x.begin(),x.end()).size()==20);
    bool error=false;try{semillasAleatorias(1,2,r);}catch(const std::invalid_argument&){error=true;}assert(error);
    // Oraculo independiente: cierre transitivo (Warshall) y union de conjuntos.
    std::mt19937_64 rnd(122);
    for(int caso=0;caso<40;++caso){
        int n=2+static_cast<int>(uniforme(rnd,9));
        std::vector<int> candidatos(n);std::iota(candidatos.begin(),candidatos.end(),0);
        Coberturas cob(n);std::vector<std::vector<std::set<int>>> conjuntos(n);
        for(int rep=0;rep<4;++rep){
            Adyacencias red(n);std::vector<std::vector<bool>> cierre(n,std::vector<bool>(n));
            for(int i=0;i<n;++i){cierre[i][i]=true;for(int j=0;j<n;++j)if(i!=j&&uniforme(rnd,3)==0){red[i].push_back(j);cierre[i][j]=true;}}
            for(int k=0;k<n;++k)for(int i=0;i<n;++i)for(int j=0;j<n;++j)cierre[i][j]=cierre[i][j]||(cierre[i][k]&&cierre[k][j]);
            for(int i=0;i<n;++i){
                std::set<int> dest;for(int j=0;j<n;++j)if(cierre[i][j])dest.insert(j);
                auto bits=alcanzablesBits(red,i);for(int j=0;j<n;++j)assert(bool(bits[j/64]&(1ULL<<(j%64)))==bool(dest.count(j)));
                conjuntos[i].push_back(dest);cob[i].push_back(bits);
            }
        }
        auto res=vorazCobertura(candidatos,cob,n);std::set<int> usados;std::vector<std::set<int>> unionActual(4);
        for(int k=0;k<n;++k){
            int mejor=-1;std::size_t maximo=0;
            for(int i=0;i<n;++i)if(!usados.count(i)){
                auto temp=unionActual;std::size_t total=0;
                for(int r=0;r<4;++r){temp[r].insert(conjuntos[i][r].begin(),conjuntos[i][r].end());total+=temp[r].size();}
                if(mejor<0||total>maximo){mejor=i;maximo=total;}
            }
            assert(res.orden[k]==mejor&&res.coberturaAcumulada[k]==maximo);usados.insert(mejor);
            for(int r=0;r<4;++r)unionActual[r].insert(conjuntos[mejor][r].begin(),conjuntos[mejor][r].end());
        }
    }
    std::cout<<"OK: pruebas de diversificacion y maximizacion de influencia\n";
}
