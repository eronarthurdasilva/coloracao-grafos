"""
exp1_exatos.py
==============
EXPERIMENTO 1 — Até onde os algoritmos EXATOS conseguem chegar?

Pergunta: como o tempo dos algoritmos exatos cresce com o tamanho da entrada
(n) e com a densidade (p)? Onde eles deixam de ser viáveis?

Como funciona:
  - Para cada densidade p, cada n (crescente) e cada semente, gera um grafo
    aleatório G(n, p) e roda os dois algoritmos exatos com um LIMITE DE TEMPO.
  - Registra tempo, nós visitados e se a solução foi provada ótima.
  - Quando um algoritmo estoura o tempo em TODAS as sementes de um dado n,
    paramos de testá-lo para n maiores (não adianta insistir: só vai piorar).

Uso (na raiz do projeto):
    python -m experimentos.exp1_exatos                 # completo
    python -m experimentos.exp1_exatos --rapido        # versão curta (teste)
    python -m experimentos.exp1_exatos --limite 10     # 10 s por execução

Saída: resultados/exp1_exatos.csv
"""

from __future__ import annotations

import argparse

from coloracao import geradores
from coloracao.exatos import EXATOS
from coloracao.medicao import cronometrar

from coloracao.validacao import validar_e_contar

from ._comum import salvar_csv

COLUNAS = ["algoritmo", "n", "p", "semente", "arestas", "cores", "otimo", "nos", "tempo_s"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rapido", action="store_true", help="parâmetros reduzidos (teste rápido)")
    ap.add_argument("--limite", type=float, default=None, help="limite de tempo por execução (s)")
    args = ap.parse_args()

    if args.rapido:
        densidades, tamanhos, sementes, limite = [0.3, 0.5], list(range(10, 51, 10)), range(3), 2.0
    else:
        densidades, tamanhos, sementes, limite = [0.3, 0.5, 0.7], list(range(10, 101, 10)), range(5), 5.0
    if args.limite is not None:
        limite = args.limite

    linhas = []
    for p in densidades:
        ativos = set(EXATOS)  # algoritmos que ainda "valem a pena" testar
        for n in tamanhos:
            if not ativos:
                break
            for nome in sorted(ativos):
                estouros = 0
                for semente in sementes:
                    g = geradores.aleatorio(n, p, semente)
                    r, t = cronometrar(EXATOS[nome], g, limite_tempo=limite)
                    validar_e_contar(g, r.cores, f"{nome}, n={n}, p={p}, semente={semente}", r.num_cores)
                    estouros += (not r.otimo)
                    linhas.append({
                        "algoritmo": nome, "n": n, "p": p, "semente": semente,
                        "arestas": g.m, "cores": r.num_cores, "otimo": int(r.otimo),
                        "nos": r.nos, "tempo_s": round(t, 6),
                    })
                print(f"p={p} n={n:>3} {nome:<13} estouros={estouros}/{len(sementes)}", flush=True)
                if estouros == len(sementes):
                    ativos.discard(nome)  # não testa n maiores para este algoritmo

    caminho = salvar_csv("exp1_exatos.csv", linhas, COLUNAS)
    print(f"\nSalvo em {caminho}")


if __name__ == "__main__":
    main()
