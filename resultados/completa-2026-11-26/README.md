# Rodada completa de coloração de grafos — 26/11/2026

Os experimentos foram executados em sequência no mesmo computador (Intel Core i5-1335U, Fedora 44 x86-64, kernel 7.2.13-200.fc44.x86_64). Ambiente local com Python 3.14.8, pandas 3.1.1 e matplotlib 3.11.2. Cada tempo mede uma chamada por grafo. A geração da instância e a verificação da solução ficam fora do intervalo medido.

A partir da raiz do repositório:

```sh
python -m unittest discover -s testes -t . -v
python -m experimentos.exp1_exatos
python -m experimentos.exp2_qualidade
python -m experimentos.exp3_escalabilidade
python -m experimentos.gerar_graficos
```

| Arquivo bruto | Grade completa e leitura |
|---|---|
| `exp1_exatos.csv` | G(n,p), n de 10 a 100 em passos de 10, p de 0,3, 0,5 e 0,7, sementes 0 a 4, prazo nominal de 5 s. Para cada par método/densidade, cinco buscas sem prova no mesmo tamanho encerram a série. As linhas ausentes depois desse ponto são tamanhos não executados. |
| `exp2_qualidade.csv` | n de 30 e 50, sementes 0 a 9, cinco probabilidades nos grafos G(n,p) e duas partições plantadas (5 ou 10 classes, p entre classes de 0,5). Cada grafo recebe quatro métodos. O exato dispõe de 10 s. A coluna bruta `razao` usa a referência encontrada. Para inferir qualidade relativa ao ótimo é necessário `ref_otima=1`. |
| `exp3_escalabilidade.csv` | n de 100, 200, 400, 600, 800 e 1.000, p de 0,1 e 0,5, sementes 0 a 2. As três heurísticas usam o mesmo grafo em cada comparação. |

Os resumos e os PNG são derivados dos CSVs. Em 28/11/2026, os PNG foram regenerados a partir dos mesmos CSVs com vírgula decimal nos rótulos; os resumos regenerados são idênticos aos originais. Na mesma data, uma nova regeneração trocou o hífen de “Welsh-Powell” pelo travessão nas legendas e deu a cada algoritmo marcador e traço próprios, legíveis em escala de cinza, sem alterar os resumos. A figura de nós visitados usa escala linear de zero a um e logarítmica acima desse intervalo. Zero significa que os limites iniciais já certificaram a solução. Os tempos absolutos e o ponto em que o prazo é atingido podem mudar ao repetir a rodada.

## Conferência das tabelas do artigo

- **Busca exata.** Agrupar por probabilidade e método. O numerador é a soma de `otimo`, o denominador é o número de linhas e o tamanho máximo é o maior `n` executado. Para a última coluna, restringir o DSATUR-B&B às chaves `(n, p, semente)` também presentes no backtracking.
- **Qualidade.** Contar os certificados nas linhas do DSATUR-B&B, uma por grafo. Para cada heurística, filtrar `ref_otima=1`, calcular `cores/referencia` com os inteiros originais e tirar a média por família e tamanho. Os acertos contam igualdades entre esses inteiros.
- **Escalabilidade.** Para n=1.000, agrupar por probabilidade e heurística. Calcular média e extremos de `cores`, e mediana e extremos de `1000 * tempo_s`. A figura de tempo utiliza a média aritmética nas três sementes para cada tamanho.
