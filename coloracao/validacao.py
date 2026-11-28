"""
validacao.py
============
Verificador de soluções.

Esta é a parte que mostra, na prática, por que o problema está em NP:
  - ENCONTRAR uma coloração com k cores é difícil (NP-Completo);
  - VERIFICAR se uma coloração dada é válida é fácil: O(n + m).

Uma coloração é representada por uma lista `cores`, onde cores[v] é a cor
(inteiro >= 0) atribuída ao vértice v.
"""

from __future__ import annotations

from typing import List, Optional

from .grafo import Grafo


def coloracao_valida(g: Grafo, cores: List[int]) -> bool:
    """
    Retorna True se TODOS os vértices têm cor >= 0 e nenhuma aresta liga dois
    vértices de mesma cor. Custo: O(n + m).
    """
    if len(cores) != g.n:
        return False
    if any(type(c) is not int or c < 0 for c in cores):
        return False
    for u, v in g.arestas():
        if cores[u] == cores[v]:
            return False
    return True


def contar_cores(cores: List[int]) -> int:
    """Quantidade de cores DISTINTAS usadas na coloração."""
    return len(set(cores))


def validar_e_contar(g: Grafo, cores: List[int], contexto: str,
                     informado: Optional[int] = None) -> int:
    """Valida a solução e confere a contagem declarada pelo método exato."""
    if not coloracao_valida(g, cores):
        raise ValueError(f"{contexto}: coloração inválida")
    total = contar_cores(cores)
    if informado is not None and total != informado:
        raise ValueError(f"{contexto}: {informado} cores informadas, {total} usadas")
    return total
