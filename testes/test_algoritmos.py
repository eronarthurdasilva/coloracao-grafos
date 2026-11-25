"""
test_algoritmos.py
==================
Testes automatizados de corretude. Rode na raiz do projeto com:

    python -m unittest discover -s testes -t . -v

O que verificamos:
  1. Toda coloração devolvida é VÁLIDA (nenhuma aresta monocromática).
  2. Os algoritmos exatos acertam o número cromático em grafos de resposta
     conhecida (completo, ciclos, bipartido, Petersen).
  3. Os dois algoritmos exatos CONCORDAM entre si em grafos aleatórios.
  4. Nenhuma heurística usa MENOS cores que o ótimo (seria impossível) e
     todas respeitam o limite grau máximo + 1.
"""

import unittest

from coloracao import geradores
from coloracao.exatos import backtracking_simples, dsatur_branch_and_bound
from coloracao.grafo import Grafo
from coloracao.heuristicas import HEURISTICAS
from coloracao.limites import clique_gulosa, limite_superior_grau
from coloracao.validacao import coloracao_valida, contar_cores


class TestValidacao(unittest.TestCase):
    def test_detecta_conflito(self):
        g = Grafo.de_arestas(3, [(0, 1), (1, 2)])
        self.assertTrue(coloracao_valida(g, [0, 1, 0]))
        self.assertFalse(coloracao_valida(g, [0, 0, 1]))   # aresta 0-1 monocromática
        self.assertFalse(coloracao_valida(g, [0, 1]))      # tamanho errado
        self.assertFalse(coloracao_valida(g, [0, -1, 0]))  # vértice sem cor


class TestGrafosConhecidos(unittest.TestCase):
    """Grafos com número cromático conhecido."""

    CASOS = [
        ("K5", geradores.completo(5), 5),
        ("C6 (par)", geradores.ciclo(6), 2),
        ("C7 (ímpar)", geradores.ciclo(7), 3),
        ("Petersen", geradores.petersen(), 3),
        ("Sem arestas", Grafo(6), 1),
    ]

    def test_exatos_acertam(self):
        for nome, g, esperado in self.CASOS:
            for alg in (backtracking_simples, dsatur_branch_and_bound):
                with self.subTest(grafo=nome, algoritmo=alg.__name__):
                    r = alg(g)
                    self.assertTrue(coloracao_valida(g, r.cores))
                    self.assertTrue(r.otimo)
                    self.assertEqual(r.num_cores, esperado)

    def test_clique_gulosa_e_clique(self):
        g = geradores.completo(6)
        clique = clique_gulosa(g)
        self.assertEqual(len(clique), 6)


class TestAleatorios(unittest.TestCase):
    def test_exatos_concordam_e_heuristicas_validas(self):
        for semente in range(15):
            for p in (0.2, 0.5, 0.8):
                g = geradores.aleatorio(14, p, semente)
                with self.subTest(semente=semente, p=p):
                    r1 = backtracking_simples(g)
                    r2 = dsatur_branch_and_bound(g)
                    self.assertEqual(r1.num_cores, r2.num_cores)
                    self.assertTrue(coloracao_valida(g, r1.cores))
                    self.assertTrue(coloracao_valida(g, r2.cores))
                    for nome, h in HEURISTICAS.items():
                        cores = h(g)
                        self.assertTrue(coloracao_valida(g, cores), nome)
                        self.assertGreaterEqual(contar_cores(cores), r1.num_cores, nome)
                        self.assertLessEqual(contar_cores(cores), limite_superior_grau(g), nome)

    def test_k_particionado_tem_limite_k(self):
        g = geradores.k_particionado(24, 4, 0.6, semente=3)
        r = dsatur_branch_and_bound(g)
        self.assertLessEqual(r.num_cores, 4)


class TestLimiteDeTempo(unittest.TestCase):
    def test_estouro_devolve_solucao_valida(self):
        g = geradores.aleatorio(80, 0.5, 1)
        for alg in (backtracking_simples, dsatur_branch_and_bound):
            with self.subTest(algoritmo=alg.__name__):
                r = alg(g, limite_tempo=0.2)
                self.assertTrue(coloracao_valida(g, r.cores))


if __name__ == "__main__":
    unittest.main()
