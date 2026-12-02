#include "Hibrida.h"
#include <algorithm>
#include <stdexcept>
int CascadaHibrida::hasta(int t) const {
    if(t<0||acumulados.empty()) throw std::invalid_argument("Ronda invalida");
    return acumulados[std::min<std::size_t>(t,acumulados.size()-1)];
}
CascadaHibrida propagarHibrida(const Adyacencias& activos,const std::vector<int>& semillas,
                              const std::vector<Exposicion>& exposiciones) {
    int n=static_cast<int>(activos.size());
    std::vector<bool> visto(n,false); std::vector<int> frente,siguiente;
    auto activar=[&](int u,std::vector<int>& destino){
        if(u<0||u>=n) throw std::out_of_range("Usuario invalido");
        if(visto[u]) return false;
        visto[u]=true; destino.push_back(u); return true;
    };
    for(int u:semillas) activar(u,frente);
    auto eventos=exposiciones;
    for(const auto& e:eventos) if(e.ronda<1||e.usuario<0||e.usuario>=n) throw std::invalid_argument("Exposicion invalida");
    std::stable_sort(eventos.begin(),eventos.end(),[](auto a,auto b){return a.ronda<b.ronda;});
    CascadaHibrida r; r.acumulados.push_back(static_cast<int>(frente.size()));
    std::size_t i=0;
    for(int t=1;!frente.empty()||i<eventos.size();++t){
        siguiente.clear();
        for(int u:frente) for(int v:activos[u]) activar(v,siguiente);
        while(i<eventos.size()&&eventos[i].ronda==t){
            const auto& e=eventos[i++]; ++r.intentos;
            if(visto[e.usuario]) ++r.redundantes;
            else if(!e.acepta) ++r.rechazos;
            else {activar(e.usuario,siguiente); ++r.activacionesExternas;}
        }
        if(!siguiente.empty()) r.ultimaActivacion=t;
        r.acumulados.push_back(r.acumulados.back()+static_cast<int>(siguiente.size()));
        frente.swap(siguiente);
    }
    while(r.acumulados.size()>1&&r.acumulados.back()==r.acumulados[r.acumulados.size()-2]) r.acumulados.pop_back();
    return r;
}
