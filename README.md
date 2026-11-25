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
├── testes/test_algoritmos.py  # testes de corretude
├── resultados/                # CSVs e gráficos gerados (saída)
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
| Fundamentação (verificação em P) | `validacao.py`                                             |
| Metodologia (algoritmos)  | `heuristicas.py`, `exatos.py`, `limites.py`                       |
| Metodologia (massa de teste) | `geradores.py` + parâmetros no topo de cada `exp*.py`          |
| Resultados                | `resultados/resumo_exp*.csv` e `resultados/*.png`                 |
| Anexos (código-fonte)     | toda a pasta `coloracao/`, `experimentos/`, `main.py`             |

## Reprodutibilidade

Todos os grafos aleatórios usam sementes fixas: rodar de novo gera as mesmas
instâncias. Os **tempos** variam de máquina para máquina — cite no relatório a
configuração do computador usado.
