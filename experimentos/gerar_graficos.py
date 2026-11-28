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
from matplotlib.ticker import FuncFormatter

from ._comum import PASTA_RESULTADOS

CORES_ALG = {
    "Backtracking": "#d62728", "DSATUR-B&B": "#1f77b4",
    "Guloso": "#ff7f0e", "Welsh-Powell": "#2ca02c", "DSATUR": "#9467bd",
}

# Marcador e traço por algoritmo: as curvas continuam distinguíveis em escala de cinza.
ESTILO_ALG = {
    "Backtracking": dict(marker="o", linestyle="-"), "DSATUR-B&B": dict(marker="s", linestyle="--"),
    "Guloso": dict(marker="s", linestyle="--"), "Welsh-Powell": dict(marker="^", linestyle=":"),
    "DSATUR": dict(marker="o", linestyle="-"),
}


def _dec(valor) -> str:
    """Número com vírgula decimal, como no texto do artigo."""
    return f"{valor:g}".replace(".", ",")


VIRGULA = FuncFormatter(lambda valor, _: _dec(valor))


def _ler(nome: str):
    caminho = os.path.join(PASTA_RESULTADOS, nome)
    if not os.path.exists(caminho):
        print(f"[aviso] {nome} não encontrado; pulando.")
        return None
    return pd.read_csv(caminho)


def _salvar(fig, nome: str) -> None:
    for eixo in fig.axes:  # o nome no CSV usa hífen; o texto do artigo usa travessão
        legenda = eixo.get_legend()
        if legenda is not None:
            for texto in legenda.get_texts():
                texto.set_text(texto.get_text().replace("Welsh-Powell", "Welsh–Powell"))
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
        ("nos", "Nós visitados (média)", False, "exp1_nos.png"),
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
                eixo.plot(serie.index, serie.values, label=alg, color=CORES_ALG.get(alg), **ESTILO_ALG.get(alg, {"marker": "o"}))
                if coluna != "otimo":
                    # marca com "X" os pontos em que ALGUMA execução estourou o
                    # limite de tempo (a média está "achatada" pelo limite)
                    prova = sub.groupby("n")["otimo"].mean()
                    estouro = prova[prova < 1.0].index
                    eixo.scatter(estouro, serie.loc[estouro], marker="X", s=130,
                                 color="black", zorder=5,
                                 label="estourou o limite de tempo" if alg == "Backtracking" else None)
            eixo.set_title(f"Densidade p = {_dec(p)}")
            eixo.set_xlabel("Número de vértices (n)")
            if coluna == "nos":
                # Os limites iniciais podem certificar o ótimo com zero nós.
                eixo.set_yscale("symlog", linthresh=1)
            elif log:
                eixo.set_yscale("log")
            eixo.grid(alpha=0.3)
        eixos[0][0].set_ylabel(rotulo)
        eixos[0][-1].legend()
        _salvar(fig, arquivo)


# ----------------------------------------------------------------------
def graficos_exp2(df: pd.DataFrame) -> None:
    """Qualidade das heurísticas: razão cores/referência."""
    heur = df[df["algoritmo"].isin(["Guloso", "Welsh-Powell", "DSATUR"])].copy()

    certificada = heur["ref_otima"].eq(1)
    heur["razao_otimo"] = (heur["cores"] / heur["referencia"]).where(certificada)
    heur["acerto"] = certificada & heur["cores"].eq(heur["referencia"])
    resumo = (heur.groupby(["familia", "n", "p", "algoritmo"])
                  .agg(instancias=("cores", "size"), certificadas=("razao_otimo", "count"),
                       otimos_atingidos=("acerto", "sum"), razao_media=("razao_otimo", "mean"),
                       razao_max=("razao_otimo", "max"), cores_media=("cores", "mean"),
                       ref_media=("referencia", "mean"), tempo_medio_s=("tempo_s", "mean")))
    resumo["sem_prova"] = resumo["instancias"] - resumo["certificadas"]
    denominador = resumo["certificadas"].where(resumo["certificadas"] > 0)
    resumo["pct_otimo"] = 100 * resumo["otimos_atingidos"] / denominador
    resumo.round(6).to_csv(os.path.join(PASTA_RESULTADOS, "resumo_exp2.csv"))

    provadas = heur[certificada]
    aleatorias = provadas[provadas["familia"] == "aleatorio"]
    for dados, grupo, metrica, arquivo in (
        (aleatorias, "p", "razao_otimo", "exp2_razao_densidade.png"),
        (provadas, "familia", "razao_otimo", "exp2_razao_familia.png"),
        (provadas, "familia", "acerto", "exp2_pct_otimo.png"),
    ):
        fig, eixo = plt.subplots(figsize=(7, 4.2))
        if dados.empty:
            eixo.set_axis_off()
            eixo.text(0.5, 0.5, "Sem referências certificadas neste recorte",
                      ha="center", va="center", transform=eixo.transAxes)
        else:
            tabela = dados.groupby([grupo, "algoritmo"])[metrica].mean().unstack()
            if grupo == "p":
                tabela.index = [_dec(p) for p in tabela.index]
            if metrica == "acerto":
                tabela *= 100
                eixo.set_ylabel("Ótimos atingidos nas instâncias certificadas (%)")
                eixo.set_ylim(0, 105)
            else:
                eixo.set_ylabel("Média de cores / ótimo certificado")
                eixo.axhline(1, color="black", lw=1, ls="--")
            tabela.plot.bar(ax=eixo, color=[CORES_ALG[c] for c in tabela], rot=0)
            eixo.set_xlabel("Probabilidade de aresta p" if grupo == "p" else "Família de grafos")
            eixo.yaxis.set_major_formatter(VIRGULA)
            eixo.grid(axis="y", alpha=0.3)
        _salvar(fig, arquivo)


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
            eixo.plot(serie.index, serie.values, label=alg, color=CORES_ALG.get(alg), **ESTILO_ALG.get(alg, {"marker": "o"}))
        eixo.set_xscale("log"); eixo.set_yscale("log")
        eixo.set_title(f"Densidade p = {_dec(p)}")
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
            eixo.plot(serie.index, serie.values, label=alg, color=CORES_ALG.get(alg), **ESTILO_ALG.get(alg, {"marker": "o"}))
        eixo.set_title(f"Densidade p = {_dec(p)}")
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
