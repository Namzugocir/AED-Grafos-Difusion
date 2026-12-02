#pragma once
#include <vector>
#include <cstddef>

// Grafo simple, con vertices numerados de 0 a n-1; sin bucles.
class Grafo {
    bool dirigido_;
    std::size_t aristas_ = 0;
    std::vector<std::vector<int>> ady_;
    void comprobar(int v) const;
public:
    Grafo(int n, bool dirigido);
    int numVertices() const;
    std::size_t numAristas() const;
    bool dirigido() const;
    bool insertarArista(int u, int v);
    bool existeArista(int u, int v) const;
    const std::vector<int>& vecinos(int u) const;
    Grafo traspuesto() const;
    Grafo noDirigido() const;
};
