#include "Influencia.h"
#include <algorithm>
#include <numeric>
#include <stdexcept>

std::vector<int> diversificar(const Grafo& g,int k) {
    int n=g.numVertices();
    if(k<0||k>n) throw std::invalid_argument("Presupuesto invalido");
    std::vector<bool> cubierto(n,false), elegido(n,false);
    std::vector<int> orden;
    for(int paso=0;paso<k;++paso) {
        int mejor=-1, ganancia=-1;
        for(int u=0;u<n;++u) if(!elegido[u]) {
            int puntos=!cubierto[u];
            for(int v:g.vecinos(u)) puntos+=!cubierto[v];
            if(puntos>ganancia) { mejor=u; ganancia=puntos; }
        }
        orden.push_back(mejor); elegido[mejor]=true; cubierto[mejor]=true;
        for(int v:g.vecinos(mejor)) cubierto[v]=true;
    }
    return orden;
}
std::vector<int> semillasAleatorias(int n,int k,std::mt19937_64& rng) {
    if(n<0||k<0||k>n) throw std::invalid_argument("Presupuesto invalido");
    std::vector<int> v(n); std::iota(v.begin(),v.end(),0);
    for(int i=0;i<k;++i) std::swap(v[i],v[i+uniforme(rng,n-i)]);
    v.resize(k); return v;
}
Bits alcanzablesBits(const Adyacencias& a,int u) {
    const int n=static_cast<int>(a.size());
    if(u<0||u>=n) throw std::out_of_range("Origen invalido");
    Bits b((n+63)/64,0); std::vector<int> q; q.reserve(n);
    auto visitar=[&](int v){ auto& w=b[v/64]; auto bit=std::uint64_t(1)<<(v%64); if(!(w&bit)){w|=bit;q.push_back(v);} };
    visitar(u);
    for(std::size_t i=0;i<q.size();++i) for(int v:a[q[i]]) visitar(v);
    return b;
}
SeleccionVoraz vorazCobertura(const std::vector<int>& candidatos,const Coberturas& c,int k) {
    if(k<0||static_cast<std::size_t>(k)>candidatos.size()||c.size()!=candidatos.size()||c.empty()||c[0].empty()||c[0][0].empty()) throw std::invalid_argument("Cobertura invalida");
    auto ids=candidatos; std::sort(ids.begin(),ids.end());
    if(std::adjacent_find(ids.begin(),ids.end())!=ids.end()) throw std::invalid_argument("Candidatos repetidos");
    const auto r=c[0].size(), w=c[0][0].size();
    for(const auto& x:c){ if(x.size()!=r) throw std::invalid_argument("Realizaciones incompatibles"); for(const auto& b:x) if(b.size()!=w) throw std::invalid_argument("Bits incompatibles"); }
    std::vector<Bits> unionActual(r,Bits(w,0)); std::vector<bool> usado(c.size(),false);
    SeleccionVoraz res; std::uint64_t total=0;
    for(int paso=0;paso<k;++paso) {
        std::size_t mejor=c.size(); std::uint64_t maxGanancia=0;
        for(std::size_t i=0;i<c.size();++i) if(!usado[i]) {
            std::uint64_t ganancia=0;
            for(std::size_t j=0;j<r;++j) for(std::size_t l=0;l<w;++l)
                ganancia+=__builtin_popcountll(c[i][j][l]&~unionActual[j][l]);
            if(mejor==c.size()||ganancia>maxGanancia||(ganancia==maxGanancia&&candidatos[i]<candidatos[mejor])) {mejor=i;maxGanancia=ganancia;}
        }
        usado[mejor]=true; total+=maxGanancia;
        for(std::size_t j=0;j<r;++j) for(std::size_t l=0;l<w;++l) unionActual[j][l]|=c[mejor][j][l];
        res.orden.push_back(candidatos[mejor]); res.coberturaAcumulada.push_back(total);
    }
    return res;
}
