"""
exatos.py
=========
Algoritmos EXATOS: garantem encontrar o número cromático X(G) (o mínimo de
cores), mas têm tempo EXPONENCIAL no pior caso (o problema é NP-Difícil).

Como o tempo explode, os dois algoritmos aceitam um `limite_tempo` (segundos).
Se o tempo acaba, eles devolvem a MELHOR coloração achada até então e marcam
`otimo=False` — é assim que mostramos, nos experimentos, onde o método exato
deixa de ser viável.

Dois algoritmos, para comparar uma busca "ingênua" com uma busca "inteligente":

  1. backtracking_simples
        Responde "o grafo é k-colorível?" para k = 1, 2, 3, ... até a
        resposta ser SIM. Cada pergunta é resolvida por backtracking puro:
        tenta cores 0..k-1 em cada vértice, na ordem 0..n-1, e volta atrás
        quando há conflito.

  2. dsatur_branch_and_bound
        Backtracking com a heurística DSATUR para escolher o próximo vértice
        e com PODA (branch and bound):
          - começa com um limite superior (coloração do DSATUR heurístico);
          - fixa uma clique grande com cores distintas (limite inferior);
          - só explora ramos que podem usar MENOS cores que a melhor solução;
          - para assim que a melhor solução iguala o limite inferior.
"""

from __future__ import annotations

import sys
import time
from dataclasses import dataclass
from typing import List, Optional

from .grafo import Grafo
from .heuristicas import dsatur
from .limites import clique_gulosa

# A busca é recursiva com profundidade até n; aumentamos o limite do Python.
sys.setrecursionlimit(10000)


@dataclass
class ResultadoExato:
    """Resultado de um algoritmo exato."""
    cores: List[int]      # melhor coloração encontrada
    num_cores: int        # quantidade de cores dessa coloração
    otimo: bool           # True = provadamente ótima; False = estourou o tempo
    nos: int              # nº de nós da árvore de busca visitados (custo)


class _TempoEsgotado(Exception):
    """Exceção interna usada para abortar a recursão quando o tempo acaba."""


class _Relogio:
    """
    Conta os nós visitados e confere o tempo de vez em quando.
    Chamar time.perf_counter() a cada nó seria caro; conferimos a cada 1024.
    """

    def __init__(self, limite_tempo: Optional[float]) -> None:
        self.nos = 0
        self.prazo = None if limite_tempo is None else time.perf_counter() + limite_tempo

    def tick(self) -> None:
        self.nos += 1
        if self.prazo is not None and (self.nos & 1023) == 0:
            if time.perf_counter() > self.prazo:
                raise _TempoEsgotado()


# ======================================================================
# 1) BACKTRACKING SIMPLES
# ======================================================================
def _k_colorivel(g: Grafo, k: int, anteriores: List[List[int]],
                 relogio: _Relogio) -> Optional[List[int]]:
    """
    Decide se g pode ser colorido com no máximo k cores.
    Devolve uma coloração se sim, ou None se não.

    Vértices são coloridos na ordem 0, 1, ..., n-1. Ao colorir o vértice v,
    só precisamos olhar os vizinhos u < v (os únicos já coloridos):
    `anteriores[v]` guarda exatamente esses vizinhos.

    Quebra de simetria: as cores são intercambiáveis (trocar "azul" por
    "verde" em todo o grafo gera outra coloração equivalente). Para não
    explorar permutações repetidas, v só pode usar uma cor NOVA se for a
    próxima da sequência: cores permitidas = 0 .. min(k-1, usadas).
    """
    n = g.n
    cores = [-1] * n

    def colorir(v: int, usadas: int) -> bool:
        relogio.tick()
        if v == n:
            return True  # todos coloridos sem conflito
        for c in range(min(k, usadas + 1)):
            # a cor c serve se nenhum vizinho anterior já a usa
            if all(cores[u] != c for u in anteriores[v]):
                cores[v] = c
                if colorir(v + 1, max(usadas, c + 1)):
                    return True
                cores[v] = -1  # desfaz (backtrack)
        return False

    return cores if colorir(0, 0) else None


def backtracking_simples(g: Grafo, limite_tempo: Optional[float] = None) -> ResultadoExato:
    """
    Número cromático por backtracking puro: testa k = 1, 2, 3, ... e devolve
    a primeira coloração encontrada (que é ótima, pois k-1 falhou).

    Se o tempo esgota, devolve a coloração gulosa como "melhor conhecida"
    (válida, mas sem prova de otimalidade).
    """
    relogio = _Relogio(limite_tempo)
    anteriores = [[u for u in g.adj[v] if u < v] for v in range(g.n)]
    try:
        for k in range(1, g.n + 1):
            solucao = _k_colorivel(g, k, anteriores, relogio)
            if solucao is not None:
                return ResultadoExato(solucao, len(set(solucao)), True, relogio.nos)
    except _TempoEsgotado:
        # fallback: heurística, para sempre devolvermos algo válido
        fallback = dsatur(g)
        return ResultadoExato(fallback, len(set(fallback)), False, relogio.nos)
    # (grafo vazio, n = 0)
    return ResultadoExato([], 0, True, relogio.nos)


# ======================================================================
# 2) DSATUR + BRANCH AND BOUND
# ======================================================================
def dsatur_branch_and_bound(g: Grafo, limite_tempo: Optional[float] = None) -> ResultadoExato:
    """
    Coloração exata por branch and bound guiado pelo DSATUR.

    Passo a passo:
      1. LIMITE SUPERIOR: roda o DSATUR heurístico -> `melhor` cores.
      2. LIMITE INFERIOR: acha uma clique gulosa de tamanho L. Se L == melhor,
         já provamos que a heurística é ótima e terminamos.
      3. Fixa as cores 0..L-1 nos vértices da clique. Isso é "de graça":
         qualquer coloração pode ter suas cores renomeadas para isso acontecer.
      4. BUSCA: a cada nó da árvore, escolhe o vértice não colorido de maior
         saturação (o mais restrito => falha cedo => poda cedo) e tenta cada
         cor possível (as já usadas + no máximo uma nova).
      5. PODA: só interessa colorir com ESTRITAMENTE menos cores que `melhor`.
         Se `usadas >= melhor`, o ramo não pode melhorar nada: corta.
      6. Ao completar uma coloração melhor, atualiza `melhor`. Se `melhor`
         chegar a L, é ótimo: para tudo.

    Estruturas auxiliares (para a busca ser rápida):
      cont[v][c] = quantos vizinhos de v têm a cor c agora
      sat[v]     = quantas cores distintas aparecem na vizinhança de v
    """
    n = g.n
    if n == 0:
        return ResultadoExato([], 0, True, 0)

    # --- 1) limite superior -------------------------------------------
    melhor_cores = dsatur(g)
    melhor = len(set(melhor_cores))

    # --- 2) limite inferior -------------------------------------------
    clique = clique_gulosa(g)
    lb = len(clique)
    if melhor <= lb:
        return ResultadoExato(melhor_cores, melhor, True, 0)

    relogio = _Relogio(limite_tempo)
    cores = [-1] * n
    cont = [[0] * melhor for _ in range(n)]  # cores só vão de 0 a melhor-1
    sat = [0] * n
    grau = [g.grau(v) for v in range(n)]

    def atribuir(v: int, c: int) -> None:
        """Colore v com c e atualiza os contadores dos vizinhos."""
        cores[v] = c
        for u in g.adj[v]:
            if cont[u][c] == 0:
                sat[u] += 1  # primeira vez que c aparece perto de u
            cont[u][c] += 1

    def desfazer(v: int, c: int) -> None:
        """Operação inversa de atribuir (usada ao voltar na recursão)."""
        cores[v] = -1
        for u in g.adj[v]:
            cont[u][c] -= 1
            if cont[u][c] == 0:
                sat[u] -= 1

    # --- 3) fixa a clique com cores distintas -------------------------
    for i, v in enumerate(clique):
        atribuir(v, i)

    # --- 4) a busca ----------------------------------------------------
    def busca(coloridos: int, usadas: int) -> None:
        nonlocal melhor, melhor_cores
        relogio.tick()

        if melhor <= lb:   # já provamos o ótimo em outro ramo
            return
        if usadas >= melhor:   # --- 5) PODA: não dá pra melhorar
            return
        if coloridos == n:     # coloração completa e melhor que a anterior
            melhor = usadas
            melhor_cores = cores[:]
            return

        # vértice não colorido de maior saturação (desempate: maior grau)
        v = -1
        for x in range(n):
            if cores[x] == -1 and (
                v == -1 or sat[x] > sat[v] or (sat[x] == sat[v] and grau[x] > grau[v])
            ):
                v = x

        # tenta as cores já usadas e, no máximo, UMA cor nova (= usadas).
        # c < melhor - 1 garante que terminaremos com menos cores que `melhor`.
        for c in range(min(usadas + 1, melhor - 1)):
            if cont[v][c] == 0:  # nenhum vizinho usa c
                atribuir(v, c)
                busca(coloridos + 1, max(usadas, c + 1))
                desfazer(v, c)
                if melhor <= lb:  # ótimo provado: pode parar de vez
                    return

    try:
        busca(lb, lb)
        otimo = True  # a busca terminou sozinha -> `melhor` é provadamente ótimo
    except _TempoEsgotado:
        otimo = False  # `melhor` é o melhor encontrado, sem prova

    return ResultadoExato(melhor_cores, melhor, otimo, relogio.nos)


# Dicionário usado pelos experimentos: nome -> função(grafo, limite_tempo)
EXATOS = {
    "Backtracking": backtracking_simples,
    "DSATUR-B&B": dsatur_branch_and_bound,
}
