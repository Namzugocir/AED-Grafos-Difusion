#include "Recomendacion.h"
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
int main(int argc,char** argv){try{
    if(argc!=4)throw std::runtime_error("Uso: recomendacion train test salida");
    std::ifstream a(argv[1]),b(argv[2]);std::ofstream o(argv[3]);int n,m,nn,mm;long long e,t;
    if(!(a>>n>>m>>e)||!(b>>nn>>mm>>t)||n!=nn||m!=mm||n<=0||m<=0||e<0||t<0||!o)throw std::runtime_error("Cabeceras invalidas");
    GrafoBipartito g(n,m);int u,v,w;for(long long j=0;j<e;++j){if(!(a>>u>>v>>w))throw std::runtime_error("Train incompleto");g.insertar(u,v,w);}if(a>>u)throw std::runtime_error("Train sobrante");
    std::vector<std::vector<int>> test(n);std::vector<int> pos(n);std::vector<std::int64_t> pop(m),azar(m);
    for(int i=0;i<m;++i)pop[i]=g.videos[i].size();
    std::vector<std::vector<unsigned char>> verdad(n,std::vector<unsigned char>(m,2));
    for(long long j=0;j<t;++j){if(!(b>>u>>v>>w)||u<0||u>=n||v<0||v>=m||(w!=0&&w!=1)||verdad[u][v]!=2)throw std::runtime_error("Test invalido");verdad[u][v]=w;test[u].push_back(v);pos[u]+=w;}if(b>>u)throw std::runtime_error("Test sobrante");
    for(int i=0;i<n;++i)for(auto x:g.usuarios[i])if(verdad[i][x.id]!=2)throw std::runtime_error("Fuga train/test");
    o<<"usuario,metodo,positivos_test,candidatos,puesto,video,relevante,popularidad_train\n";
    for(int i=0;i<n;++i){if(i%100==0)std::cerr<<"Usuario "<<i<<"/"<<n<<"\n";if(test[i].empty())continue;
        auto s=puntuar(g,i,30);for(int j:test[i])azar[j]=static_cast<std::int64_t>(mezcla64((static_cast<std::uint64_t>(i)<<32)|static_cast<unsigned>(j))>>1);
        const std::vector<std::pair<std::string,const std::vector<std::int64_t>*>> metodos={{"aleatoria",&azar},{"popularidad",&pop},{"afinidad_binaria",&s.binaria},{"afinidad_ponderada",&s.ponderada}};
        for(const auto& metodo:metodos){auto r=ranking(test[i],*metodo.second,20);for(std::size_t j=0;j<r.size();++j){int x=r[j];o<<i<<','<<metodo.first<<','<<pos[i]<<','<<test[i].size()<<','<<j+1<<','<<x<<','<<int(verdad[i][x])<<','<<pop[x]<<'\n';}}
    }if(!o)throw std::runtime_error("Error escribiendo resultados");
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;} }
