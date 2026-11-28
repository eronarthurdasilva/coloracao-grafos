# Coloração de Grafos — Estudo de um Problema NP-Completo

Trabalho Prático de Projeto e Análise de Algoritmos (PUC Minas).
Implementação em Python 3.9+ de **algoritmos exatos** e **heurísticas** para o
problema da coloração de grafos, mais os experimentos que geram os dados do relatório.

## Estrutura

```
coloracao-grafos/
├── coloracao/                 # biblioteca (os algoritmos)
│   ├── grafo.py               # estrutura de dados (lista de adjacência)
│   ├── geradores.py           # geradores de instâncias (massas de teste)
│   ├── validacao.py           # verificador de coloração (prova de que está em NP)
│   ├── limites.py             # limites inferior (clique) e superior (grau+1)
│   ├── heuristicas.py         # Guloso, Welsh-Powell, DSATUR
│   ├── exatos.py              # Backtracking e DSATUR Branch-and-Bound
│   └── medicao.py             # cronômetro
├── experimentos/              # scripts que produzem os dados do relatório
│   ├── exp1_exatos.py         # até onde o exato chega? (tempo x n)
│   ├── exp2_qualidade.py      # heurística x ótimo (razão de cores)
│   ├── exp3_escalabilidade.py # heurísticas em grafos grandes
│   └── gerar_graficos.py      # CSV -> PNG + tabelas-resumo
├── testes/                    # testes de corretude e do resumo de qualidade
├── resultados/                # CSVs e gráficos gerados (saída)
│   └── completa-2026-11-26/   # rodada usada no artigo
├── relatorio/                 # artigo em LaTeX (modelo SBC) e PDF
├── main.py                    # demonstração com um grafo
└── requirements.txt
```

## Como rodar (VS Code)

Abra a pasta `coloracao-grafos` no VS Code (File > Open Folder) e use o terminal integrado.
Rode **sempre a partir da raiz do projeto**.

```bash
# 1. (opcional) ambiente virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux/Mac

# 2. dependências (só para os gráficos)
pip install -r requirements.txt

# 3. testes de corretude
python -m unittest discover -s testes -t . -v

# 4. demonstração com um grafo
python main.py --n 30 --p 0.5

# 5. experimentos (use --rapido para testar antes)
python -m experimentos.exp1_exatos
python -m experimentos.exp2_qualidade
python -m experimentos.exp3_escalabilidade

# 6. gráficos e tabelas-resumo
python -m experimentos.gerar_graficos
```

Tempo aproximado dos três experimentos completos: ~4 a 5 minutos no total (depende
do computador). Com `--rapido` levam menos de 1 minuto cada.

## Como isto se liga ao relatório

| Seção do relatório        | Onde está                                                         |
|---------------------------|-------------------------------------------------------------------|
| Fundamentação (verificação polinomial, pertinência a NP) | `validacao.py`                      |
| Metodologia (algoritmos)  | `heuristicas.py`, `exatos.py`, `limites.py`                       |
| Metodologia (massa de teste) | `geradores.py` + parâmetros no topo de cada `exp*.py`          |
| Resultados                | CSVs e figuras de `resultados/completa-2026-11-26/`                 |
| Anexo A (código-fonte)    | este repositório; o anexo resume a organização e os comandos      |

## Reprodutibilidade

Todos os grafos aleatórios usam sementes fixas: rodar de novo gera as mesmas
instâncias. Os **tempos** variam de máquina para máquina. O ambiente da rodada
usada no artigo está descrito em
[`resultados/completa-2026-11-26/README.md`](resultados/completa-2026-11-26/README.md).

## Artigo e resultados

O artigo está em [`relatorio/artigo.pdf`](relatorio/artigo.pdf), com fonte em [`relatorio/artigo.tex`](relatorio/artigo.tex). Para compilar, a partir de `relatorio/`, use `latexmk -pdf artigo.tex`.

As tabelas e figuras do artigo vêm da rodada completa arquivada em [`resultados/completa-2026-11-26/`](resultados/completa-2026-11-26/README.md). Esse README descreve a grade, o ambiente e como recalcular cada tabela a partir dos CSVs. Os scripts de experimento gravam na raiz de `resultados/`, de modo que uma nova execução não sobrescreve a rodada arquivada.

Cada experimento valida as soluções fora do trecho cronometrado: `coloracao/validacao.py` confere a coloração e, nos métodos exatos, o número de cores declarado. O resumo do experimento 2 calcula razões e acertos apenas sobre referências com ótimo certificado, comportamento verificado em `testes/test_qualidade.py`.
