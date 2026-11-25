"""
gerar_graficos.py
=================
Lê os CSVs gerados pelos experimentos 1, 2 e 3 e produz:
  - gráficos PNG (para colocar no relatório);
  - tabelas-resumo em CSV (médias por grupo, prontas para virar tabelas LaTeX).

Uso (na raiz do projeto, DEPOIS de rodar os experimentos):
    python -m experimentos.gerar_graficos

Saída: resultados/*.png e resultados/resumo_*.csv
Cada gráfico é gerado só se o CSV correspondente existir.
"""

from __future__ import annotations

import os

import matplotlib
matplotlib.use("Agg")  # backend sem janela: salva direto em arquivo
import matplotlib.pyplot as plt
import pandas as pd

from ._comum import PASTA_RESULTADOS

CORES_ALG = {
    "Backtracking": "#d62728", "DSATUR-B&B": "#1f77b4",
    "Guloso": "#ff7f0e", "Welsh-Powell": "#2ca02c", "DSATUR": "#9467bd",
}


def _ler(nome: str):
    caminho = os.path.join(PASTA_RESULTADOS, nome)
    if not os.path.exists(caminho):
        print(f"[aviso] {nome} não encontrado; pulando.")
        return None
    return pd.read_csv(caminho)


def _salvar(fig, nome: str) -> None:
    fig.tight_layout()
    fig.savefig(os.path.join(PASTA_RESULTADOS, nome), dpi=160)
    plt.close(fig)
    print(f"  gerado {nome}")


# ----------------------------------------------------------------------
def graficos_exp1(df: pd.DataFrame) -> None:
    """Algoritmos exatos: tempo, nós visitados e % resolvido."""
    densidades = sorted(df["p"].unique())

    # --- resumo em tabela ---
    resumo = (df.groupby(["algoritmo", "p", "n"])
                .agg(tempo_medio_s=("tempo_s", "mean"), nos_medio=("nos", "mean"),
                     pct_otimo=("otimo", lambda s: 100 * s.mean()),
                     cores_medio=("cores", "mean"))
                .round(4).reset_index())
    resumo.to_csv(os.path.join(PASTA_RESULTADOS, "resumo_exp1.csv"), index=False)

    # métricas -> (coluna, rótulo do eixo y, escala log?, nome do arquivo)
    painel = [
        ("tempo_s", "Tempo médio (s)", True, "exp1_tempo.png"),
        ("nos", "Nós visitados (média)", True, "exp1_nos.png"),
        ("otimo", "Instâncias resolvidas com prova de ótimo (%)", False, "exp1_resolvidas.png"),
    ]
    for coluna, rotulo, log, arquivo in painel:
        fig, eixos = plt.subplots(1, len(densidades), figsize=(5 * len(densidades), 4), sharey=True,
                                  squeeze=False)
        for eixo, p in zip(eixos[0], densidades):
            for alg, sub in df[df["p"] == p].groupby("algoritmo"):
                serie = sub.groupby("n")[coluna].mean()
                if coluna == "otimo":
                    serie = serie * 100
                eixo.plot(serie.index, serie.values, marker="o", label=alg, color=CORES_ALG.get(alg))
                if coluna != "otimo":
                    # marca com "X" os pontos em que ALGUMA execução estourou o
                    # limite de tempo (a média está "achatada" pelo limite)
                    prova = sub.groupby("n")["otimo"].mean()
                    estouro = prova[prova < 1.0].index
                    eixo.scatter(estouro, serie.loc[estouro], marker="X", s=130,
                                 color="black", zorder=5,
                                 label="estourou o limite de tempo" if alg == "Backtracking" else None)
            eixo.set_title(f"Densidade p = {p}")
            eixo.set_xlabel("Número de vértices (n)")
            if log:
                eixo.set_yscale("log")
            eixo.grid(alpha=0.3)
        eixos[0][0].set_ylabel(rotulo)
        eixos[0][-1].legend()
        _salvar(fig, arquivo)


# ----------------------------------------------------------------------
def graficos_exp2(df: pd.DataFrame) -> None:
    """Qualidade das heurísticas: razão cores/referência."""
    heur = df[df["algoritmo"].isin(["Guloso", "Welsh-Powell", "DSATUR"])].copy()

    # --- resumo em tabela ---
    resumo = (heur.groupby(["familia", "n", "p", "algoritmo"])
                  .agg(razao_media=("razao", "mean"), razao_max=("razao", "max"),
                       cores_media=("cores", "mean"), ref_media=("referencia", "mean"),
                       pct_otimo=("razao", lambda s: 100 * (s <= 1.0).mean()),
                       tempo_medio_s=("tempo_s", "mean"))
                  .round(4).reset_index())
    resumo.to_csv(os.path.join(PASTA_RESULTADOS, "resumo_exp2.csv"), index=False)

    # --- gráfico 1: razão média por densidade (grafos aleatórios) ---
    alea = heur[heur["familia"] == "aleatorio"]
    if not alea.empty:
        tabela = alea.groupby(["p", "algoritmo"])["razao"].mean().unstack("algoritmo")
        fig, eixo = plt.subplots(figsize=(7, 4.2))
        tabela.plot(kind="bar", ax=eixo, color=[CORES_ALG[c] for c in tabela.columns])
        eixo.axhline(1.0, color="black", lw=1, ls="--")
        eixo.set_ylabel("Razão  cores / referência  (1.0 = ótimo)")
        eixo.set_xlabel("Densidade p (grafos aleatórios)")
        eixo.set_ylim(0.9, max(1.1, tabela.values.max() * 1.05))
        eixo.set_xticklabels([str(p) for p in tabela.index], rotation=0)
        eixo.grid(axis="y", alpha=0.3)
        _salvar(fig, "exp2_razao_densidade.png")

    # --- gráfico 2: razão média por família (todas) ---
    tabela = heur.groupby(["familia", "algoritmo"])["razao"].mean().unstack("algoritmo")
    fig, eixo = plt.subplots(figsize=(7, 4.2))
    tabela.plot(kind="bar", ax=eixo, color=[CORES_ALG[c] for c in tabela.columns])
    eixo.axhline(1.0, color="black", lw=1, ls="--")
    eixo.set_ylabel("Razão  cores / referência  (1.0 = ótimo)")
    eixo.set_xlabel("Família de grafos")
    eixo.set_ylim(0.9, max(1.1, tabela.values.max() * 1.05))
    eixo.set_xticklabels(tabela.index, rotation=0)
    eixo.grid(axis="y", alpha=0.3)
    _salvar(fig, "exp2_razao_familia.png")

    # --- gráfico 3: % de instâncias em que a heurística acertou o ótimo ---
    pct = heur.groupby(["familia", "algoritmo"])["razao"].apply(lambda s: 100 * (s <= 1.0).mean())
    pct = pct.unstack("algoritmo")
    fig, eixo = plt.subplots(figsize=(7, 4.2))
    pct.plot(kind="bar", ax=eixo, color=[CORES_ALG[c] for c in pct.columns])
    eixo.set_ylabel("Instâncias em que atingiu a referência (%)")
    eixo.set_xlabel("Família de grafos")
    eixo.set_xticklabels(pct.index, rotation=0)
    eixo.grid(axis="y", alpha=0.3)
    _salvar(fig, "exp2_pct_otimo.png")


# ----------------------------------------------------------------------
def graficos_exp3(df: pd.DataFrame) -> None:
    """Escalabilidade das heurísticas: tempo e número de cores."""
    densidades = sorted(df["p"].unique())

    resumo = (df.groupby(["algoritmo", "p", "n"])
                .agg(tempo_medio_s=("tempo_s", "mean"), cores_medio=("cores", "mean"),
                     limite_inf=("limite_inf", "mean"), limite_sup=("limite_sup", "mean"))
                .round(4).reset_index())
    resumo.to_csv(os.path.join(PASTA_RESULTADOS, "resumo_exp3.csv"), index=False)

    # tempo vs n (log-log: a inclinação da reta indica o expoente do polinômio)
    fig, eixos = plt.subplots(1, len(densidades), figsize=(5.5 * len(densidades), 4), squeeze=False)
    for eixo, p in zip(eixos[0], densidades):
        for alg, sub in df[df["p"] == p].groupby("algoritmo"):
            serie = sub.groupby("n")["tempo_s"].mean()
            eixo.plot(serie.index, serie.values, marker="o", label=alg, color=CORES_ALG.get(alg))
        eixo.set_xscale("log"); eixo.set_yscale("log")
        eixo.set_title(f"Densidade p = {p}")
        eixo.set_xlabel("n (escala log)"); eixo.grid(alpha=0.3, which="both")
    eixos[0][0].set_ylabel("Tempo médio (s, escala log)")
    eixos[0][-1].legend()
    _salvar(fig, "exp3_tempo.png")

    # cores vs n, com faixa entre limite inferior (clique) e superior (grau+1)
    fig, eixos = plt.subplots(1, len(densidades), figsize=(5.5 * len(densidades), 4), squeeze=False)
    for eixo, p in zip(eixos[0], densidades):
        sub_p = df[df["p"] == p]
        lim = sub_p.groupby("n")[["limite_inf", "limite_sup"]].mean()
        eixo.fill_between(lim.index, lim["limite_inf"], lim["limite_sup"], color="gray", alpha=0.12,
                          label="faixa [clique, Δ+1]")
        for alg, sub in sub_p.groupby("algoritmo"):
            serie = sub.groupby("n")["cores"].mean()
            eixo.plot(serie.index, serie.values, marker="o", label=alg, color=CORES_ALG.get(alg))
        eixo.set_title(f"Densidade p = {p}")
        eixo.set_xlabel("Número de vértices (n)"); eixo.grid(alpha=0.3)
    eixos[0][0].set_ylabel("Cores usadas (média)")
    eixos[0][-1].legend()
    _salvar(fig, "exp3_cores.png")


# ----------------------------------------------------------------------
def main() -> None:
    os.makedirs(PASTA_RESULTADOS, exist_ok=True)
    print("Gerando gráficos...")
    for nome_csv, funcao in (("exp1_exatos.csv", graficos_exp1),
                             ("exp2_qualidade.csv", graficos_exp2),
                             ("exp3_escalabilidade.csv", graficos_exp3)):
        df = _ler(nome_csv)
        if df is not None:
            funcao(df)
    print(f"Pronto. Arquivos em: {PASTA_RESULTADOS}")


if __name__ == "__main__":
    main()
