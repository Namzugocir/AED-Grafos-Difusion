#pragma once
#include "Grafo.h"
#include <vector>

struct Centralidades {
    std::vector<int> entrada, salida, alcanzables;
    std::vector<double> armonica, intermediacion;
};
// Cercania armonica saliente y Brandes normalizados, grafo simple no ponderado.
Centralidades calcularCentralidades(const Grafo& g);
