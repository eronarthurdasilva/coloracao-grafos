"""Regressões da validação e da distinção entre referência e ótimo."""
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from coloracao.grafo import Grafo
from coloracao.validacao import validar_e_contar


class TestValidacaoExperimental(unittest.TestCase):
    def test_rejeita_coloracao_invalida_e_contagem_incoerente(self):
        grafo = Grafo.de_arestas(3, [(0, 1)])
        for cores, informado in [([0, 0, 1], 2), ([0, 1], 2), ([0, 1, -1], 3),
                                 ([0, 1, 0.5], 3), ([0, 1, 1], 3)]:
            with self.subTest(cores=cores, informado=informado):
                with self.assertRaisesRegex(ValueError, "semente=7"):
                    validar_e_contar(grafo, cores, "DSATUR, semente=7", informado)


@unittest.skipUnless(find_spec("matplotlib") and find_spec("pandas"),
                     "requer dependências do gerador de resumos")
class TestResumoQualidade(unittest.TestCase):
    def test_otimo_usa_apenas_referencias_certificadas(self):
        import pandas as pd
        from experimentos import gerar_graficos

        linhas = []
        for familia, pares in [("aleatorio", [(3, 3, 1), (4, 3, 1), (3, 3, 0), (2, 3, 0)]),
                               ("5-partido", [(3, 3, 0)])]:
            for semente, (cores, referencia, prova) in enumerate(pares):
                linhas.append(dict(familia=familia, n=30, p=0.5, algoritmo="DSATUR",
                                   semente=semente, cores=cores, referencia=referencia,
                                   ref_otima=prova, tempo_s=0.001))
        with TemporaryDirectory() as pasta, patch.object(gerar_graficos, "PASTA_RESULTADOS", pasta):
            dados = pd.DataFrame(linhas)
            for recorte in (dados, dados[dados.ref_otima == 0]):
                gerar_graficos.graficos_exp2(recorte)
                resumo = pd.read_csv(Path(pasta) / "resumo_exp2.csv").set_index("familia")
                sem_prova = resumo.loc["5-partido"]
                self.assertEqual(sem_prova.sem_prova, 1)
                self.assertTrue(pd.isna(sem_prova.pct_otimo))
                self.assertTrue(pd.isna(sem_prova.razao_media))
                if recorte is dados:
                    r = resumo.loc["aleatorio"]
                    self.assertEqual((r.instancias, r.certificadas, r.sem_prova), (4, 2, 2))
                    self.assertEqual((r.otimos_atingidos, r.pct_otimo), (1, 50))
                    self.assertAlmostEqual(r.razao_media, (1 + 4 / 3) / 2, places=6)
