"""
_comum.py
=========
Funções compartilhadas pelos scripts de experimento.
"""

from __future__ import annotations

import csv
import os
from typing import Dict, List

# Pasta onde os CSVs e gráficos são salvos: <raiz do projeto>/resultados
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_RESULTADOS = os.path.join(RAIZ, "resultados")


def salvar_csv(nome_arquivo: str, linhas: List[Dict], colunas: List[str]) -> str:
    """Grava `linhas` (lista de dicionários) em resultados/<nome_arquivo>."""
    os.makedirs(PASTA_RESULTADOS, exist_ok=True)
    caminho = os.path.join(PASTA_RESULTADOS, nome_arquivo)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(linhas)
    return caminho
