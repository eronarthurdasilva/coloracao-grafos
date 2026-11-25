"""
main.py
=======
Demonstração interativa: gera UM grafo, roda todos os algoritmos e compara.
Serve para "ver funcionando" e para entender cada algoritmo antes dos
experimentos grandes.

Exemplos (na raiz do projeto):
    python main.py                          # aleatório n=30, p=0.5
    python main.py --n 40 --p 0.7 --semente 3
    python main.py --tipo petersen
    python main.py --tipo k-partido --n 40 --k 5
    python main.py --arquivo instancia.col  # instância no formato DIMACS
"""

from __future__ import annotations

import argparse

from coloracao import geradores
from coloracao.exatos import EXATOS
from coloracao.grafo import Grafo
from coloracao.heuristicas import HEURISTICAS
from coloracao.limites import limite_inferior, limite_superior_grau
from coloracao.medicao import cronometrar
from coloracao.validacao import coloracao_valida


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tipo", default="aleatorio",
                    choices=["aleatorio", "k-partido", "completo", "ciclo", "petersen"])
    ap.add_argument("--n", type=int, default=30, help="número de vértices")
    ap.add_argument("--p", type=float, default=0.5, help="densidade (probabilidade de aresta)")
    ap.add_argument("--k", type=int, default=4, help="nº de classes (tipo k-partido)")
    ap.add_argument("--semente", type=int, default=0, help="semente do gerador aleatório")
    ap.add_argument("--limite", type=float, default=10.0, help="limite de tempo dos exatos (s)")
    ap.add_argument("--arquivo", help="ler grafo de um arquivo DIMACS (.col)")
    args = ap.parse_args()

    # ---- monta o grafo -------------------------------------------------
    if args.arquivo:
        g = Grafo.ler_dimacs(args.arquivo)
    elif args.tipo == "aleatorio":
        g = geradores.aleatorio(args.n, args.p, args.semente)
    elif args.tipo == "k-partido":
        g = geradores.k_particionado(args.n, args.k, args.p, args.semente)
    elif args.tipo == "completo":
        g = geradores.completo(args.n)
    elif args.tipo == "ciclo":
        g = geradores.ciclo(args.n)
    else:
        g = geradores.petersen()

    print(f"\nGrafo: {g}")
    print(f"Limite inferior (clique gulosa): {limite_inferior(g)}   "
          f"Limite superior (grau máx + 1): {limite_superior_grau(g)}\n")

    # ---- roda os algoritmos -------------------------------------------
    print(f"{'Algoritmo':<14}{'Cores':>6}{'Tempo (s)':>12}{'Válida':>8}   Observação")
    print("-" * 64)
    for nome, h in HEURISTICAS.items():
        cores, t = cronometrar(h, g)
        print(f"{nome:<14}{len(set(cores)):>6}{t:>12.6f}{str(coloracao_valida(g, cores)):>8}   heurística")
    for nome, alg in EXATOS.items():
        r, t = cronometrar(alg, g, limite_tempo=args.limite)
        obs = f"ÓTIMO provado ({r.nos} nós)" if r.otimo else f"tempo esgotado ({r.nos} nós) — sem prova"
        print(f"{nome:<14}{r.num_cores:>6}{t:>12.6f}{str(coloracao_valida(g, r.cores)):>8}   {obs}")
    print()


if __name__ == "__main__":
    main()
