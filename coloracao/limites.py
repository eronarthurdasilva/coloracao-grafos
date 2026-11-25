"""
limites.py
==========
Limites inferior e superior para o número cromático X(G).

Por que isso importa?
  - Um LIMITE INFERIOR L diz: "nenhuma coloração usa menos que L cores".
  - Um LIMITE SUPERIOR U diz: "existe coloração com U cores".
  - Se L == U, achamos o ótimo SEM busca exaustiva.
  - O algoritmo exato usa esses limites para PODAR a busca (branch and bound).

Limite inferior: tamanho de uma clique.
  Uma clique de tamanho k é um conjunto de k vértices todos ligados entre si;
  eles precisam de k cores diferentes. Então X(G) >= tamanho de qualquer clique.
  (Achar a clique MÁXIMA é outro problema NP-Completo — o 4º da lista do
  enunciado — por isso aqui usamos uma clique GULOSA, que é rápida mas não
  garante ser a maior.)

Limite superior simples: grau máximo + 1.
  O algoritmo guloso nunca precisa de mais de Δ + 1 cores, pois um vértice
  tem no máximo Δ vizinhos já coloridos.
"""

from __future__ import annotations

from typing import List

from .grafo import Grafo


def clique_gulosa(g: Grafo, tentativas: int = 10) -> List[int]:
    """
    Heurística para achar uma clique grande (limite inferior para X(G)).

    Para cada um dos `tentativas` vértices de maior grau:
      1. começa com a clique {v} e candidatos = vizinhos de v;
      2. repetidamente escolhe o candidato com mais vizinhos entre os
         candidatos, adiciona à clique e restringe os candidatos aos
         vizinhos dele;
      3. para quando não há mais candidatos.
    Devolve a maior clique encontrada.
    """
    if g.n == 0:
        return []

    # vértices ordenados por grau decrescente (os "mais conectados" primeiro)
    ordem = sorted(range(g.n), key=lambda v: g.grau(v), reverse=True)
    melhor: List[int] = []

    for inicio in ordem[:tentativas]:
        clique = [inicio]
        candidatos = set(g.adj[inicio])
        while candidatos:
            # candidato que mais "conversa" com os outros candidatos
            u = max(candidatos, key=lambda x: len(g.adj[x] & candidatos))
            clique.append(u)
            candidatos &= g.adj[u]  # só sobram os vizinhos de TODOS da clique
        if len(clique) > len(melhor):
            melhor = clique
    return melhor


def limite_inferior(g: Grafo) -> int:
    """Limite inferior para X(G): tamanho da clique gulosa."""
    return len(clique_gulosa(g))


def limite_superior_grau(g: Grafo) -> int:
    """Limite superior para X(G): grau máximo + 1."""
    return g.grau_maximo() + 1
