#pragma once
#include "Difusion.h"
#include <cstdint>

// Orden de semillas que maximiza la cobertura marginal de vecindades cerradas.
std::vector<int> diversificar(const Grafo& g, int k);
// Muestreo sin reemplazo (orden anidado para distintos presupuestos).
std::vector<int> semillasAleatorias(int n, int k, std::mt19937_64& rng);
using Bits = std::vector<std::uint64_t>;
Bits alcanzablesBits(const Adyacencias& activos, int origen);
// cobertura[candidato][realizacion][palabra], sobre realizaciones de entrenamiento.
using Coberturas = std::vector<std::vector<Bits>>;
struct SeleccionVoraz { std::vector<int> orden; std::vector<std::uint64_t> coberturaAcumulada; };
SeleccionVoraz vorazCobertura(const std::vector<int>& candidatos, const Coberturas& cobertura, int k);
