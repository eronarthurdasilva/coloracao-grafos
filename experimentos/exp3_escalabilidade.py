"""
exp3_escalabilidade.py
======================
EXPERIMENTO 3 — Como as HEURÍSTICAS escalam com o tamanho do grafo?

Pergunta: como o tempo (e o número de cores) das heurísticas cresce quando n
vai a centenas ou milhares de vértices — tamanhos onde o exato nem começa?

Como funciona:
  - Para n crescente e duas densidades (esparso p=0.1 e médio p=0.5), gera
    grafos aleatórios e roda as 3 heurísticas, medindo tempo e nº de cores.
  - Não há referência ótima aqui (grafos grandes demais para o exato);
    comparamos as heurísticas ENTRE SI e com o limite inferior (clique
    gulosa) e o limite superior (grau máximo + 1).

Uso (na raiz do projeto):
    python -m experimentos.exp3_escalabilidade
    python -m experimentos.exp3_escalabilidade --rapido

Saída: resultados/exp3_escalabilidade.csv
"""

from __future__ import annotations

import argparse

from coloracao import geradores
from coloracao.heuristicas import HEURISTICAS
from coloracao.limites import limite_inferior, limite_superior_grau
from coloracao.medicao import cronometrar
from coloracao.validacao import coloracao_valida

from ._comum import salvar_csv

COLUNAS = ["algoritmo", "n", "p", "semente", "arestas", "cores", "tempo_s",
           "limite_inf", "limite_sup"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rapido", action="store_true", help="parâmetros reduzidos (teste rápido)")
    args = ap.parse_args()

    if args.rapido:
        tamanhos, densidades, sementes = [100, 200, 400], [0.1, 0.5], range(2)
    else:
        tamanhos, densidades, sementes = [100, 200, 400, 600, 800, 1000], [0.1, 0.5], range(3)

    linhas = []
    for p in densidades:
        for n in tamanhos:
            for semente in sementes:
                g = geradores.aleatorio(n, p, semente)
                lb, ub = limite_inferior(g), limite_superior_grau(g)
                for nome, h in HEURISTICAS.items():
                    cores, t = cronometrar(h, g)
                    assert coloracao_valida(g, cores), f"{nome} gerou coloração inválida!"
                    linhas.append({
                        "algoritmo": nome, "n": n, "p": p, "semente": semente,
                        "arestas": g.m, "cores": len(set(cores)), "tempo_s": round(t, 6),
                        "limite_inf": lb, "limite_sup": ub,
                    })
            print(f"p={p} n={n:>4} ok", flush=True)

    caminho = salvar_csv("exp3_escalabilidade.csv", linhas, COLUNAS)
    print(f"\nSalvo em {caminho}")


if __name__ == "__main__":
    main()
