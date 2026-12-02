#include "Hibrida.h"
#include "Influencia.h"
#include <algorithm>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
static void escribir(std::ostream& out,int p,int rep,const std::string& origen,int semilla,const std::string& politica,const CascadaHibrida& a,int momento,int previo){
    out<<p<<','<<rep<<','<<origen<<','<<semilla<<','<<politica<<','<<momento<<','<<previo<<','<<a.intentos<<','<<a.activacionesExternas<<','<<a.redundantes<<','<<a.rechazos<<','<<a.acumulados.back()<<','<<a.ultimaActivacion<<',';
    for(std::size_t i=0;i<a.acumulados.size();++i){if(i)out<<';';out<<a.acumulados[i];} out<<'\n';
}
int main(int argc,char** argv){
 try{
    if(argc!=5)throw std::runtime_error("Uso: hibrida grafo salida.csv repeticiones semilla");
    std::ifstream f(argv[1]); int n,dir; long long m;
    if(!(f>>n>>m>>dir)||n<22||m<0||(dir!=0&&dir!=1))throw std::runtime_error("Cabecera invalida");
    Grafo g(n,dir==1); for(long long i=0;i<m;++i){int u,v;if(!(f>>u>>v)||!g.insertarArista(u,v))throw std::runtime_error("Arista invalida");}
    std::string extra;if(f>>extra)throw std::runtime_error("Datos sobrantes");
    int reps=std::stoi(argv[3]); auto seed=std::stoull(argv[4]); if(reps<=0)throw std::runtime_error("Repeticiones invalidas");
    int lider=0; for(int u=1;u<n;++u) if(g.vecinos(u).size()>g.vecinos(lider).size())lider=u;
    auto orden=diversificar(g,22); auto arcos=prepararArcos(g); std::vector<int> sorteos(arcos.size());
    std::ofstream out(argv[2]); if(!out)throw std::runtime_error("Error de salida");
    out<<"p_pct,rep,origen,semilla,politica,ronda_externa,alcance_previo2,intentos,externos,redundantes,rechazos,final,ultima_ronda,curva\n";
    for(int p:{1,5,10,20,50}){
      std::cerr<<"  p="<<p<<"%: "<<reps<<" escenarios hibridos...\n";
      std::mt19937_64 rngArcos(seed^0x243f6a8885a308d3ULL),rngPublico(seed^0x13198a2e03707344ULL),rngAcepta(seed^0xa4093822299f31d0ULL);
      for(int rep=0;rep<reps;++rep){
        for(int& x:sorteos)x=static_cast<int>(uniforme(rngArcos,100));
        auto red=activarArcos(n,arcos,sorteos,p,false);
        int aleatorio=static_cast<int>(uniforme(rngPublico,n-1)); if(aleatorio>=lider)++aleatorio;
        // Mismo publico y mismos sorteos de aceptacion para comparar politicas y origenes.
        auto filtrar=[&](const std::vector<int>& candidatos){std::vector<int> r;for(int u:candidatos)if(u!=lider&&u!=aleatorio){r.push_back(u);if(r.size()==20)break;}return r;};
        auto publico=filtrar(semillasAleatorias(n,22,rngPublico)), diverso=filtrar(orden);
        std::vector<bool> acepta(n); for(int u=0;u<n;++u)acepta[u]=uniforme(rngAcepta,100)<50;
        auto sim=[&](int s,const std::vector<int>& targets,int cantidad,int ronda,bool repartir=false){
            std::vector<Exposicion> ev; for(int i=0;i<cantidad;++i){int u=targets[i];ev.push_back({repartir?1+i/5:ronda,u,acepta[u]});}
            return propagarHibrida(red.original,{s},ev);
        };
        auto baseL=sim(lider,publico,0,0),baseA=sim(aleatorio,publico,0,0);
        // Competencia por un presupuesto total, no por atencion ni exclusividad de usuarios.
        bool ganaL=baseL.hasta(2)>baseA.hasta(2)||(baseL.hasta(2)==baseA.hasta(2)&&rep%2==0);
        for(bool esLider:{true,false}){
            int s=esLider?lider:aleatorio; std::string origen=esLider?"lider":"aleatorio";
            const auto& base=esLider?baseL:baseA; int previo=base.hasta(2);
            auto emitir=[&](const std::string& pol,const CascadaHibrida& a,int momento){escribir(out,p,rep,origen,s,pol,a,momento,previo);};
            emitir("organica",base,0);
            auto temprano=sim(s,publico,20,1),tardio=sim(s,publico,20,5),repartido=sim(s,publico,20,1,true);
            int momento=previo>=10?3:5;
            auto adaptativo=sim(s,publico,20,momento);
            if(temprano.acumulados.back()!=tardio.acumulados.back()||temprano.acumulados.back()!=repartido.acumulados.back()||temprano.acumulados.back()!=adaptativo.acumulados.back())throw std::logic_error("Invariante de alcance final");
            emitir("temprana",temprano,1);emitir("tardia",tardio,5);emitir("repartida",repartido,1);emitir("adaptativa_tiempo",adaptativo,momento);
            emitir("diversa_temprana",sim(s,diverso,20,1),1);
            emitir("cuota_igual",sim(s,publico,10,3),3);
            emitir("cuota_adaptativa",sim(s,publico,(esLider==ganaL)?15:5,3),3);
        }
      }
    }
    out.close();if(!out)throw std::runtime_error("Error escribiendo resultados");
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
