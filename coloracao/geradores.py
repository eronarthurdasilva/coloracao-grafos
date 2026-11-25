"""
geradores.py
============
Geradores de instâncias (a "massa de teste" exigida no item (f) do enunciado).

Todos os geradores aleatórios recebem uma SEMENTE (seed). Com a mesma semente
o grafo gerado é sempre o mesmo -> os experimentos são reprodutíveis, e o grupo
inteiro consegue regerar exatamente os mesmos dados do relatório.

Famílias de grafos:
  - aleatorio(n, p)        : Erdős–Rényi G(n, p). Cada par de vértices vira
                             aresta com probabilidade p. É o caso "médio".
  - k_particionado(n,k,p)  : grafo com uma k-coloração "plantada" (sabemos que
                             X(G) <= k). Útil para testar se a heurística
                             "descobre" a estrutura escondida.
  - bipartido_aleatorio    : X(G) <= 2. Heurísticas ruins podem usar muito mais.
  - completo(n)            : K_n, X = n (pior caso para o número de cores).
  - ciclo(n)               : X = 2 se n é par, X = 3 se n é ímpar.
  - petersen()             : grafo clássico com X = 3 (usado nos testes).
"""

from __future__ import annotations

import random

from .grafo import Grafo


def aleatorio(n: int, p: float, semente: int = 0) -> Grafo:
    """Grafo de Erdős–Rényi G(n, p)."""
    rng = random.Random(semente)
    g = Grafo(n)
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < p:
                g.adicionar_aresta(u, v)
    return g


def k_particionado(n: int, k: int, p: float, semente: int = 0) -> Grafo:
    """
    Grafo k-partido aleatório: os vértices são divididos em k classes e só
    existem arestas ENTRE classes diferentes (com probabilidade p).
    Logo, colorir cada classe com uma cor é uma coloração válida: X(G) <= k.
    """
    rng = random.Random(semente)
    classe = [i % k for i in range(n)]
    rng.shuffle(classe)  # embaralha para a classe não depender do índice
    g = Grafo(n)
    for u in range(n):
        for v in range(u + 1, n):
            if classe[u] != classe[v] and rng.random() < p:
                g.adicionar_aresta(u, v)
    return g


def bipartido_aleatorio(n: int, p: float, semente: int = 0) -> Grafo:
    """Caso particular de k_particionado com k = 2 (X(G) <= 2)."""
    return k_particionado(n, 2, p, semente)


def completo(n: int) -> Grafo:
    """Grafo completo K_n (todas as arestas): X = n."""
    g = Grafo(n)
    for u in range(n):
        for v in range(u + 1, n):
            g.adicionar_aresta(u, v)
    return g


def ciclo(n: int) -> Grafo:
    """Ciclo C_n: X = 2 (n par) ou X = 3 (n ímpar)."""
    g = Grafo(n)
    for u in range(n):
        g.adicionar_aresta(u, (u + 1) % n)
    return g


def petersen() -> Grafo:
    """Grafo de Petersen (10 vértices, 15 arestas): X = 3."""
    g = Grafo(10)
    for i in range(5):
        g.adicionar_aresta(i, (i + 1) % 5)          # pentágono externo
        g.adicionar_aresta(i, i + 5)                # raios
        g.adicionar_aresta(5 + i, 5 + (i + 2) % 5)  # estrela interna
    return g
