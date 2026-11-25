"""
grafo.py
========
Estrutura de dados do grafo usada em todo o projeto.

Escolha de representação: LISTA DE ADJACÊNCIA com conjuntos (set).
  - adj[v] é o conjunto de vizinhos do vértice v.
  - Consultar "u é vizinho de v?" custa O(1) (média), graças ao set.
  - Percorrer os vizinhos de v custa O(grau(v)).
  - Memória: O(n + m), ao contrário da matriz de adjacência (O(n^2)),
    o que é importante nos experimentos com grafos grandes.

Os vértices são numerados de 0 a n-1.
Grafos são NÃO direcionados e SIMPLES (sem laços e sem arestas repetidas).
"""

from __future__ import annotations

from typing import Iterable, Iterator, List, Set, Tuple


class Grafo:
    """Grafo não direcionado simples com n vértices (0..n-1)."""

    def __init__(self, n: int) -> None:
        self.n: int = n                                   # número de vértices
        self.adj: List[Set[int]] = [set() for _ in range(n)]  # vizinhos de cada vértice
        self.m: int = 0                                   # número de arestas

    # ------------------------------------------------------------------
    # Construção
    # ------------------------------------------------------------------
    def adicionar_aresta(self, u: int, v: int) -> None:
        """Adiciona a aresta {u, v}. Ignora laços (u == v) e repetidas."""
        if u == v:
            return
        if v not in self.adj[u]:
            self.adj[u].add(v)
            self.adj[v].add(u)
            self.m += 1

    @classmethod
    def de_arestas(cls, n: int, arestas: Iterable[Tuple[int, int]]) -> "Grafo":
        """Cria um grafo com n vértices a partir de uma lista de arestas."""
        g = cls(n)
        for u, v in arestas:
            g.adicionar_aresta(u, v)
        return g

    # ------------------------------------------------------------------
    # Consultas
    # ------------------------------------------------------------------
    def tem_aresta(self, u: int, v: int) -> bool:
        return v in self.adj[u]

    def grau(self, v: int) -> int:
        return len(self.adj[v])

    def grau_maximo(self) -> int:
        return max((len(a) for a in self.adj), default=0)

    def densidade(self) -> float:
        """Fração das arestas possíveis que existem: m / C(n, 2)."""
        if self.n < 2:
            return 0.0
        return self.m / (self.n * (self.n - 1) / 2)

    def arestas(self) -> Iterator[Tuple[int, int]]:
        """Itera cada aresta uma única vez, como (u, v) com u < v."""
        for u in range(self.n):
            for v in self.adj[u]:
                if u < v:
                    yield (u, v)

    def __repr__(self) -> str:
        return f"Grafo(n={self.n}, m={self.m}, densidade={self.densidade():.2f})"

    # ------------------------------------------------------------------
    # Leitura / escrita no formato DIMACS (.col)
    # Formato padrão das instâncias de benchmark de coloração de grafos.
    #   c comentario
    #   p edge <n> <m>
    #   e <u> <v>      (vértices numerados a partir de 1)
    # ------------------------------------------------------------------
    @classmethod
    def ler_dimacs(cls, caminho: str) -> "Grafo":
        g = None
        with open(caminho, "r", encoding="utf-8") as f:
            for linha in f:
                partes = linha.split()
                if not partes or partes[0] == "c":
                    continue
                if partes[0] == "p":
                    g = cls(int(partes[2]))
                elif partes[0] == "e" and g is not None:
                    g.adicionar_aresta(int(partes[1]) - 1, int(partes[2]) - 1)
        if g is None:
            raise ValueError("Arquivo DIMACS sem linha 'p edge n m'.")
        return g

    def salvar_dimacs(self, caminho: str) -> None:
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(f"p edge {self.n} {self.m}\n")
            for u, v in self.arestas():
                f.write(f"e {u + 1} {v + 1}\n")
