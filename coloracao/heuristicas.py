"""
heuristicas.py
==============
Heurísticas de coloração: rápidas (polinomiais), mas SEM garantia de ótimo.

Todas devolvem uma lista `cores` com cores[v] = cor do vértice v, e todas
sempre produzem uma coloração VÁLIDA (só a quantidade de cores pode ser maior
que o mínimo possível X(G)).

Três estratégias, da mais simples à mais "inteligente":

  1. guloso_sequencial : percorre os vértices numa ordem dada e dá a cada um a
                         MENOR cor ainda livre entre seus vizinhos.
                         Custo: O(n + m).

  2. welsh_powell      : é o guloso, mas processando os vértices por GRAU
                         DECRESCENTE. Ideia: vértices com muitos vizinhos são
                         os mais restritos; melhor colori-los primeiro, quando
                         ainda há muitas cores livres.
                         Custo: O(n log n + m).

  3. dsatur            : (Brélaz, 1979) escolhe DINAMICAMENTE o próximo vértice:
                         o de maior "grau de saturação" (número de cores
                         DIFERENTES já presentes na vizinhança). Desempate pelo
                         maior grau. Ideia: colorir primeiro o vértice que tem
                         MENOS opções de cor sobrando.
                         Custo: O(n^2 + m) com esta implementação simples.

Garantia teórica de todas: usam no máximo (grau máximo + 1) cores.
"""

from __future__ import annotations

from typing import List, Optional, Sequence, Set

from .grafo import Grafo


def _menor_cor_livre(cores_vizinhos: Set[int]) -> int:
    """Menor inteiro >= 0 que NÃO está no conjunto dado."""
    c = 0
    while c in cores_vizinhos:
        c += 1
    return c


def guloso_sequencial(g: Grafo, ordem: Optional[Sequence[int]] = None) -> List[int]:
    """
    Coloração gulosa (first-fit).

    Para cada vértice v, na ordem dada:
      1. junta as cores dos vizinhos que JÁ foram coloridos;
      2. atribui a v a menor cor que não aparece nesse conjunto.
    Se `ordem` for None, usa a ordem natural 0, 1, ..., n-1.

    A qualidade depende muito da ordem escolhida: a mesma instância pode usar
    poucas ou muitas cores conforme a ordem (veja welsh_powell).
    """
    if ordem is None:
        ordem = range(g.n)
    cores = [-1] * g.n  # -1 significa "ainda não colorido"
    for v in ordem:
        usadas = {cores[u] for u in g.adj[v] if cores[u] != -1}
        cores[v] = _menor_cor_livre(usadas)
    return cores


def welsh_powell(g: Grafo) -> List[int]:
    """
    Welsh–Powell: guloso com os vértices ordenados por grau decrescente.

    (A versão "clássica" pinta uma classe de cor por vez; ela produz
    exatamente o mesmo resultado que o guloso nesta ordem, então
    implementamos reaproveitando guloso_sequencial.)
    """
    ordem = sorted(range(g.n), key=lambda v: g.grau(v), reverse=True)
    return guloso_sequencial(g, ordem)


def dsatur(g: Grafo) -> List[int]:
    """
    DSATUR (Brélaz): escolhe sempre o vértice não colorido com MAIOR
    saturação (nº de cores distintas entre os vizinhos já coloridos);
    empate -> maior grau. Depois dá a ele a menor cor livre.

    Estruturas:
      - sat[v]    : conjunto de cores presentes na vizinhança de v;
      - restantes : vértices ainda não coloridos.
    """
    n = g.n
    cores = [-1] * n
    sat: List[Set[int]] = [set() for _ in range(n)]
    restantes = set(range(n))

    while restantes:
        # vértice mais "apertado": maior saturação, depois maior grau
        v = max(restantes, key=lambda x: (len(sat[x]), g.grau(x)))
        c = _menor_cor_livre(sat[v])
        cores[v] = c
        restantes.remove(v)
        # avisa os vizinhos de que a cor c agora aparece na vizinhança deles
        for u in g.adj[v]:
            sat[u].add(c)
    return cores


# Dicionário usado pelos experimentos: nome -> função(grafo) -> cores
HEURISTICAS = {
    "Guloso": guloso_sequencial,
    "Welsh-Powell": welsh_powell,
    "DSATUR": dsatur,
}
