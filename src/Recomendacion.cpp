#include "Recomendacion.h"
#include <algorithm>
#include <cmath>
#include <stdexcept>
GrafoBipartito::GrafoBipartito(int u,int v) {if(u<0||v<0) throw std::invalid_argument("Dimension"); usuarios.resize(u);videos.resize(v);}
void GrafoBipartito::insertar(int u,int v,int p){if(p<100||p>200) throw std::invalid_argument("Peso");auto& a=usuarios.at(u);auto& b=videos.at(v);if(!a.empty()&&a.back().id>=v)throw std::invalid_argument("Aristas deben estar ordenadas por usuario y video");a.push_back({v,p});b.push_back({u,p});}
std::uint64_t mezcla64(std::uint64_t x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
std::vector<int> ranking(const std::vector<int>& c,const std::vector<std::int64_t>& s,int k){if(k<0)throw std::invalid_argument("k");auto r=c;auto cmp=[&](int a,int b){return s.at(a)!=s.at(b)?s.at(a)>s.at(b):a<b;};if(static_cast<int>(r.size())>k){std::partial_sort(r.begin(),r.begin()+k,r.end(),cmp);r.resize(k);}else std::sort(r.begin(),r.end(),cmp);return r;}
Puntuaciones puntuar(const GrafoBipartito& g,int u,int k){
    const int n=g.usuarios.size(),m=g.videos.size();const auto& origen=g.usuarios.at(u);
    std::vector<std::int64_t> comunes(n),producto(n),norma(n),bin(n),pond(n);
    for(int i=0;i<n;++i)for(auto e:g.usuarios[i])norma[i]+=e.peso*e.peso;
    for(auto e:origen)for(auto f:g.videos[e.id])if(f.id!=u){++comunes[f.id];producto[f.id]+=e.peso*f.peso;}
    std::vector<int> c;
    for(int i=0;i<n;++i)if(comunes[i]){c.push_back(i);bin[i]=std::llround(1e9*comunes[i]/std::sqrt(double(origen.size())*g.usuarios[i].size()));pond[i]=std::llround(1e9*producto[i]/std::sqrt(double(norma[u])*norma[i]));}
    Puntuaciones r{std::vector<std::int64_t>(m),std::vector<std::int64_t>(m)};
    for(int i:ranking(c,bin,k))for(auto e:g.usuarios[i])r.binaria[e.id]+=bin[i];
    for(int i:ranking(c,pond,k))for(auto e:g.usuarios[i])r.ponderada[e.id]+=pond[i]*e.peso;
    return r;
}
