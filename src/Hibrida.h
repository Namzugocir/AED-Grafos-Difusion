#pragma once
#include "Difusion.h"
struct Exposicion { int ronda, usuario; bool acepta; };
struct CascadaHibrida {
    std::vector<int> acumulados;
    int intentos=0, activacionesExternas=0, redundantes=0, rechazos=0, ultimaActivacion=0;
    int hasta(int t) const;
};
// Arcos activos fijados; cada exposicion cuenta incluso si es redundante.
// En cada ronda primero se propaga organicamente y luego se exponen los objetivos.
CascadaHibrida propagarHibrida(const Adyacencias& activos,const std::vector<int>& semillas,
                              const std::vector<Exposicion>& exposiciones);
