#include "Grafo.h"
#include "Recorridos.h"
#include "Estructura.h"
#include "Centralidad.h"
#include <algorithm>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>

template<class T> void vectorJson(std::ostream& f,const std::vector<T>& xs) {
    f<<'[';
    for(std::size_t i=0;i<xs.size();++i) { if(i) f<<','; f<<xs[i]; }
    f<<']';
}
void escribirEstructura(const Grafo& g,const std::string& ruta) {
    std::cerr<<"Calculando componentes y puntos criticos...\n";
    auto debiles=componentesDebiles(g), fuertes=componentesFuertes(g);
    auto criticos=puntosCriticos(g); auto entrada=gradosEntrada(g);
    std::vector<int> salida; for(int u=0;u<g.numVertices();++u) salida.push_back(static_cast<int>(g.vecinos(u).size()));
    std::cerr<<"Calculando distancias BFS desde todos los vertices...\n";
    auto dist=analizarDistancias(g);
    const auto n=static_cast<std::uint64_t>(g.numVertices());
    const auto pares=n>1?n*(n-1):0;
    auto proyectadas=g.noDirigido().numAristas();
    std::ofstream f(ruta); if(!f) throw std::runtime_error("No se puede escribir: "+ruta);
    f<<std::setprecision(17)<<"{\n\"vertices\":"<<n<<",\n\"aristas\":"<<g.numAristas()<<",\n\"dirigido\":"<<g.dirigido();
    f<<",\n\"aristas_proyeccion\":"<<proyectadas;
    f<<",\n\"densidad\":"; if(pares) f<<(g.dirigido()?1.0:2.0)*g.numAristas()/pares; else f<<"null";
    f<<",\n\"reciprocidad\":"; if(g.dirigido()&&g.numAristas()) f<<2.0*(g.numAristas()-proyectadas)/g.numAristas(); else f<<"null";
    f<<",\n\"grados_entrada\":"; vectorJson(f,entrada);
    f<<",\n\"grados_salida\":"; vectorJson(f,salida);
    f<<",\n\"componentes_debiles\":"; vectorJson(f,debiles.etiqueta);
    f<<",\n\"tamanos_debiles\":"; vectorJson(f,debiles.tamanos);
    f<<",\n\"componentes_fuertes\":"; vectorJson(f,fuertes.etiqueta);
    f<<",\n\"tamanos_fuertes\":"; vectorJson(f,fuertes.tamanos);
    f<<",\n\"articulaciones_proyeccion\":"; vectorJson(f,criticos.articulaciones);
    f<<",\n\"puentes_proyeccion\":[";
    for(std::size_t i=0;i<criticos.puentes.size();++i) { if(i) f<<','; f<<'['<<criticos.puentes[i].first<<','<<criticos.puentes[i].second<<']'; }
    f<<"],\n\"pares_posibles\":"<<pares<<",\n\"pares_alcanzables\":"<<dist.alcanzables<<",\n\"suma_distancias\":"<<dist.suma;
    f<<",\n\"histograma_distancias\":"; vectorJson(f,dist.histograma);
    f<<",\n\"distancia_media\":"; if(dist.alcanzables) f<<static_cast<double>(dist.suma)/dist.alcanzables; else f<<"null";
    f<<",\n\"distancia_maxima_finita\":"; if(dist.alcanzables) f<<dist.maxima; else f<<"null";
    f<<",\n\"diametro\":"; if(n==1) f<<0; else if(pares&&pares==dist.alcanzables) f<<dist.maxima; else f<<"null";
    f<<"\n}\n"; f.close(); if(!f) throw std::runtime_error("Error escribiendo resultados");
    std::cout<<"Analisis estructural guardado en "<<ruta<<'\n';
}
void escribirCentralidad(const Grafo& g,const std::string& ruta) {
    std::cerr<<"Calculando centralidades mediante BFS y Brandes...\n";
    auto c=calcularCentralidades(g);
    std::ofstream f(ruta); if(!f) throw std::runtime_error("No se puede escribir: "+ruta);
    f<<std::setprecision(17)<<"{\n\"vertices\":"<<g.numVertices()<<",\n\"dirigido\":"<<g.dirigido();
    f<<",\n\"grado_entrada\":"; vectorJson(f,c.entrada);
    f<<",\n\"grado_salida\":"; vectorJson(f,c.salida);
    f<<",\n\"alcanzables_sin_origen\":"; vectorJson(f,c.alcanzables);
    f<<",\n\"armonica_saliente\":"; vectorJson(f,c.armonica);
    f<<",\n\"intermediacion\":"; vectorJson(f,c.intermediacion);
    f<<"\n}\n"; f.close(); if(!f) throw std::runtime_error("Error escribiendo resultados");
    std::cout<<"Centralidades guardadas en "<<ruta<<'\n';
}
int main(int argc,char** argv) {
    try {
        if(argc!=2 && !(argc==4&&(std::string(argv[2])=="--estructura"||std::string(argv[2])=="--centralidad"))) { std::cerr<<"Uso: aed archivo_grafo.txt [--estructura|--centralidad salida.json]\n"; return 1; }
        std::ifstream f(argv[1]);
        int n,dir; long long m;
        if(!(f>>n>>m>>dir)||n<0||m<0||(dir!=0&&dir!=1)) throw std::runtime_error("Cabecera invalida");
        Grafo g(n,dir==1);
        for(long long i=0;i<m;++i) {
            int u,v; if(!(f>>u>>v)||!g.insertarArista(u,v)) throw std::runtime_error("Arista invalida o duplicada");
        }
        std::string extra; if(f>>extra) throw std::runtime_error("Datos sobrantes");
        std::cout<<"Vertices: "<<g.numVertices()<<"\nAristas: "<<g.numAristas()<<"\nDirigido: "<<g.dirigido()<<'\n';
        if(n) { auto d=bfs(g,0); int alcanzados=0; for(int x:d) if(x>=0) ++alcanzados; std::cout<<"Alcanzables desde 0 (incluido): "<<alcanzados<<'\n'; }
        if(argc==4) {
            if(std::string(argv[2])=="--estructura") escribirEstructura(g,argv[3]);
            else escribirCentralidad(g,argv[3]);
        }
    } catch(const std::exception& e) { std::cerr<<e.what()<<'\n'; return 1; }
}
