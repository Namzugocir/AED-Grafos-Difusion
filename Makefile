CXX = g++
CXXFLAGS = -std=c++17 -Wall -Wextra -pedantic -g -O2 -Isrc
ifeq ($(OS),Windows_NT)
EXE = .exe
endif
CORE = src/Grafo.cpp src/Recorridos.cpp src/Estructura.cpp src/Centralidad.cpp
HEADERS = src/Grafo.h src/Recorridos.h src/Estructura.h src/Centralidad.h
all: aed$(EXE) difusion$(EXE) influencia$(EXE)
aed$(EXE): src/main.cpp $(CORE) $(HEADERS)
	$(CXX) $(CXXFLAGS) src/main.cpp $(CORE) -o $@
test_grafo$(EXE): tests/test_grafo.cpp $(CORE) $(HEADERS)
	$(CXX) $(CXXFLAGS) tests/test_grafo.cpp $(CORE) -o $@
test_estructura$(EXE): tests/test_estructura.cpp $(CORE) $(HEADERS)
	$(CXX) $(CXXFLAGS) tests/test_estructura.cpp $(CORE) -o $@
test_centralidad$(EXE): tests/test_centralidad.cpp $(CORE) $(HEADERS)
	$(CXX) $(CXXFLAGS) tests/test_centralidad.cpp $(CORE) -o $@
difusion$(EXE): src/main_difusion.cpp src/Difusion.cpp src/Difusion.h src/Grafo.cpp src/Grafo.h
	$(CXX) $(CXXFLAGS) src/main_difusion.cpp src/Difusion.cpp src/Grafo.cpp -o $@
test_difusion$(EXE): tests/test_difusion.cpp src/Difusion.cpp src/Difusion.h src/Grafo.cpp src/Grafo.h
	$(CXX) $(CXXFLAGS) tests/test_difusion.cpp src/Difusion.cpp src/Grafo.cpp -o $@
INFL = src/Influencia.cpp src/Difusion.cpp src/Grafo.cpp
INFL_H = src/Influencia.h src/Difusion.h src/Grafo.h
influencia$(EXE): src/main_influencia.cpp $(INFL) $(INFL_H)
	$(CXX) $(CXXFLAGS) src/main_influencia.cpp $(INFL) -o $@
test_influencia$(EXE): tests/test_influencia.cpp $(INFL) $(INFL_H)
	$(CXX) $(CXXFLAGS) tests/test_influencia.cpp $(INFL) -o $@
.PHONY: all test
test: test_grafo$(EXE) test_estructura$(EXE) test_centralidad$(EXE) test_difusion$(EXE) test_influencia$(EXE)
	./test_grafo$(EXE)
	./test_estructura$(EXE)
	./test_centralidad$(EXE)
	./test_difusion$(EXE)
	./test_influencia$(EXE)
	./test_recomendacion$(EXE)
	./test_hibrida$(EXE)
	./sensibilidad$(EXE) --test

REC = src/Recomendacion.cpp
REC_H = src/Recomendacion.h
all: recomendacion$(EXE)
recomendacion$(EXE): src/main_recomendacion.cpp $(REC) $(REC_H)
	$(CXX) $(CXXFLAGS) src/main_recomendacion.cpp $(REC) -o $@
test_recomendacion$(EXE): tests/test_recomendacion.cpp $(REC) $(REC_H)
	$(CXX) $(CXXFLAGS) tests/test_recomendacion.cpp $(REC) -o $@
test: test_recomendacion$(EXE)

HIB = src/Hibrida.cpp $(INFL)
HIB_H = src/Hibrida.h $(INFL_H)
all: hibrida$(EXE)
hibrida$(EXE): src/main_hibrida.cpp $(HIB) $(HIB_H)
	$(CXX) $(CXXFLAGS) src/main_hibrida.cpp $(HIB) -o $@
test_hibrida$(EXE): tests/test_hibrida.cpp $(HIB) $(HIB_H)
	$(CXX) $(CXXFLAGS) tests/test_hibrida.cpp $(HIB) -o $@
test: test_hibrida$(EXE)

# Benchmark independiente, no modifica los experimentos de referencia.
rendimiento$(EXE): src/main_rendimiento.cpp $(CORE) $(INFL) $(HEADERS) $(INFL_H)
	$(CXX) $(CXXFLAGS) src/main_rendimiento.cpp $(CORE) src/Influencia.cpp src/Difusion.cpp -o $@
.PHONY: benchmark
benchmark: rendimiento$(EXE)

# Tanda 4, experimentos complementarios
all: sensibilidad$(EXE)
sensibilidad$(EXE): src/main_sensibilidad.cpp $(HIB) $(HIB_H)
	$(CXX) $(CXXFLAGS) src/main_sensibilidad.cpp $(HIB) -o $@
.PHONY: sensibilidad-pruebas
sensibilidad-pruebas: sensibilidad$(EXE)
	./sensibilidad$(EXE) --test
test: sensibilidad$(EXE)
