#pragma once
#include "Grafo.h"
#include <cstdint>
#include <utility>
#include <vector>

struct Componentes {
    std::vector<int> etiqueta; // ID de componente por vertice
    std::vector<int> tamanos;
};
struct Criticos {
    std::vector<int> articulaciones;
    std::vector<std::pair<int,int>> puentes;
};
struct Distancias {
    std::vector<std::uint64_t> histograma; // pares ordenados distintos, por distancia
    std::uint64_t alcanzables = 0, suma = 0;
    int maxima = 0; // maxima distancia finita; 0 si no hay pares alcanzables
};
Componentes componentesDebiles(const Grafo& g);
Componentes componentesFuertes(const Grafo& g);
Criticos puntosCriticos(const Grafo& g); // proyeccion no dirigida
Distancias analizarDistancias(const Grafo& g);
std::vector<int> gradosEntrada(const Grafo& g);
