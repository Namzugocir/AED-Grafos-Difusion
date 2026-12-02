#pragma once
#include <vector>
#include <utility>
#include <cstdint>
struct AristaVideo { int id, peso; };
class GrafoBipartito {
public:
    std::vector<std::vector<AristaVideo>> usuarios, videos;
    GrafoBipartito(int u,int v);
    void insertar(int u,int v,int peso);
};
// Cada puntuacion se obtiene solo del grafo de entrenamiento.
struct Puntuaciones { std::vector<std::int64_t> binaria, ponderada; };
Puntuaciones puntuar(const GrafoBipartito& g,int u,int vecinos);
std::uint64_t mezcla64(std::uint64_t x);
std::vector<int> ranking(const std::vector<int>& candidatos,const std::vector<std::int64_t>& puntuaciones,int k);
