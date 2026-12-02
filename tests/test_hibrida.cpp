#include "Hibrida.h"
#include <cassert>
#include <iostream>
#include <queue>
#include <limits>
#include <algorithm>
int main(){
    Adyacencias a{{1},{2},{3},{},{5},{}};
    auto base=propagarHibrida(a,{0},{}); assert(base.acumulados==propagar(a,{0}).acumulados);
    auto x=propagarHibrida(a,{0},{{1,4,true},{1,1,true},{2,5,false}});
    assert((x.acumulados==std::vector<int>{1,3,5,6}));assert(x.intentos==3&&x.activacionesExternas==1&&x.redundantes==2&&x.rechazos==0);
    auto late=propagarHibrida(a,{0},{{5,4,true},{5,1,true},{5,5,false}});assert(late.hasta(100)==6&&late.hasta(4)==4&&late.ultimaActivacion==6);
    auto empty=propagarHibrida(a,{},{{4,0,false}});assert(empty.hasta(8)==0&&empty.rechazos==1);
    // Referencia independiente: distancia minima desde fuentes con tiempos de llegada diferentes.
    std::mt19937_64 rng(7026);
    for(int r=0;r<100;++r){
        int n=2+uniforme(rng,14); Adyacencias g(n);
        for(int u=0;u<n;++u)for(int v=0;v<n;++v)if(u!=v&&uniforme(rng,5)==0)g[u].push_back(v);
        std::vector<Exposicion> ev;for(int i=0;i<8;++i)ev.push_back({1+static_cast<int>(uniforme(rng,7)),static_cast<int>(uniforme(rng,n)),uniforme(rng,2)==0});
        auto result=propagarHibrida(g,{0},ev); const int inf=10000;
        std::vector<int> d(n,inf);d[0]=0;for(auto e:ev)if(e.acepta)d[e.usuario]=std::min(d[e.usuario],e.ronda);
        // Bellman-Ford: relajar arcos unitarios n-1 veces.
        for(int i=1;i<n;++i)for(int u=0;u<n;++u)for(int v:g[u])d[v]=std::min(d[v],d[u]+1);
        for(int t=0;t<=n+8;++t)assert(result.hasta(t)==std::count_if(d.begin(),d.end(),[&](int z){return z<=t;}));
        assert(result.intentos==result.activacionesExternas+result.redundantes+result.rechazos);
    }
    std::cout<<"OK: pruebas de difusion hibrida, tiempos y presupuesto\n";
}
