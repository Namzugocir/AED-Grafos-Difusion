#pragma once
#include "Grafo.h"
#include <cstdint>
#include <random>
#include <vector>

using Adyacencias = std::vector<std::vector<int>>;
struct Cascada {
    std::vector<int> acumulados; // incluye las semillas en t=0
    std::uint64_t sumaDistancias = 0;
};
// BFS multisource sobre los arcos activos. Cada usuario se activa como maximo una vez.
Cascada propagar(const Adyacencias& activos, const std::vector<int>& semillas);
// Sorteo uniforme entero portable, sin depender de uniform_int_distribution.
std::uint64_t uniforme(std::mt19937_64& rng, std::uint64_t limite);
struct ArcoDifusion { int origen, destino; bool original; };
std::vector<ArcoDifusion> prepararArcos(const Grafo& g);
struct RedesActivas { Adyacencias original, proyeccion; };
// Un sorteo por arco orientado; la proyeccion comparte los sorteos de los arcos originales.
RedesActivas activarArcos(int n, const std::vector<ArcoDifusion>& arcos,
                          const std::vector<int>& sorteos, int porcentaje, bool proyeccion);
