"""
medicao.py
==========
Utilitário de medição de tempo usado pelos experimentos.

Usamos time.perf_counter(), o relógio de maior resolução do Python para medir
intervalos (não é afetado por mudanças de horário do sistema).
"""

from __future__ import annotations

import time
from typing import Any, Callable, Tuple


def cronometrar(funcao: Callable[..., Any], *args: Any, **kwargs: Any) -> Tuple[Any, float]:
    """
    Executa funcao(*args, **kwargs) e devolve (resultado, tempo_em_segundos).

    Exemplo:
        cores, t = cronometrar(dsatur, grafo)
    """
    inicio = time.perf_counter()
    resultado = funcao(*args, **kwargs)
    return resultado, time.perf_counter() - inicio
