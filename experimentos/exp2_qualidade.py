"""
exp2_qualidade.py
=================
EXPERIMENTO 2 — Qual a QUALIDADE das heurísticas em relação ao ótimo?

Pergunta: quantas cores a mais (em relação ao mínimo) cada heurística usa?
Isso depende do tipo e da densidade do grafo?

Como funciona:
  - Para cada família de grafo (aleatório com várias densidades; k-partido
    com coloração plantada), gera várias instâncias de tamanho moderado.
  - Roda o exato (DSATUR-B&B) para obter a REFERÊNCIA:
        * se terminou no tempo -> referência = número cromático X(G);
        * se estourou          -> referência = melhor solução encontrada
                                  (então a razão pode estar subestimada;
                                  guardamos esse fato na coluna ref_otima).
  - Roda as 3 heurísticas e calcula a razão  cores_heurística / referência.
    Com referência certificada, razão 1 indica ótimo e 1.20 indica 20% de excesso.

Uso (na raiz do projeto):
    python -m experimentos.exp2_qualidade
    python -m experimentos.exp2_qualidade --rapido

Saída: resultados/exp2_qualidade.csv
"""

from __future__ import annotations

import argparse

from coloracao import geradores
from coloracao.exatos import dsatur_branch_and_bound
from coloracao.heuristicas import HEURISTICAS
from coloracao.medicao import cronometrar

from coloracao.validacao import validar_e_contar

from ._comum import salvar_csv

COLUNAS = ["familia", "n", "p", "semente", "algoritmo", "cores", "tempo_s",
           "referencia", "ref_otima", "razao"]


def instancias(rapido: bool):
    """Gera (familia, n, p, semente, grafo) para todas as instâncias do experimento."""
    sementes = range(3) if rapido else range(10)
    tamanhos = [30] if rapido else [30, 50]
    densidades = [0.1, 0.5, 0.9] if rapido else [0.1, 0.3, 0.5, 0.7, 0.9]

    # Família 1: aleatório G(n, p)
    for n in tamanhos:
        for p in densidades:
            for s in sementes:
                yield "aleatorio", n, p, s, geradores.aleatorio(n, p, s)

    # Família 2: k-partido (X <= k plantado). Aqui "p" é a prob. entre classes.
    for n in tamanhos:
        for k in ([5] if rapido else [5, 10]):
            for s in sementes:
                yield f"{k}-partido", n, 0.5, s, geradores.k_particionado(n, k, 0.5, s)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rapido", action="store_true", help="parâmetros reduzidos (teste rápido)")
    ap.add_argument("--limite", type=float, default=None, help="limite de tempo do exato (s)")
    args = ap.parse_args()
    limite = args.limite if args.limite is not None else (2.0 if args.rapido else 10.0)

    linhas = []
    for familia, n, p, semente, g in instancias(args.rapido):
        # referência: algoritmo exato (com limite de tempo)
        ref, t_ref = cronometrar(dsatur_branch_and_bound, g, limite_tempo=limite)
        contexto = f"{familia}, n={n}, p={p}, semente={semente}"
        validar_e_contar(g, ref.cores, f"DSATUR-B&B, {contexto}", ref.num_cores)
        linhas.append({
            "familia": familia, "n": n, "p": p, "semente": semente,
            "algoritmo": "DSATUR-B&B", "cores": ref.num_cores, "tempo_s": round(t_ref, 6),
            "referencia": ref.num_cores, "ref_otima": int(ref.otimo), "razao": 1.0,
        })
        # heurísticas
        for nome, h in HEURISTICAS.items():
            cores, t = cronometrar(h, g)
            k = validar_e_contar(g, cores, f"{nome}, {contexto}")
            if ref.otimo and k < ref.num_cores:
                raise ValueError(f"{nome}, {contexto}: solução abaixo do ótimo declarado")
            linhas.append({
                "familia": familia, "n": n, "p": p, "semente": semente,
                "algoritmo": nome, "cores": k, "tempo_s": round(t, 6),
                "referencia": ref.num_cores, "ref_otima": int(ref.otimo),
                "razao": round(k / ref.num_cores, 4),
            })
        print(f"{familia:<10} n={n:>3} p={p} semente={semente} -> ref={ref.num_cores}"
              f"{'' if ref.otimo else ' (sem prova)'}", flush=True)

    caminho = salvar_csv("exp2_qualidade.csv", linhas, COLUNAS)
    print(f"\nSalvo em {caminho}")


if __name__ == "__main__":
    main()
