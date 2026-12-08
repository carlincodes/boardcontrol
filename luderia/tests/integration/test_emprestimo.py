from django.core.exceptions import ValidationError
from django.test import TestCase

from luderia.models import Emprestimo, Jogo, Mesa, Sessao


class EmprestimoTests(TestCase):
    def setUp(self):
        mesa = Mesa.objects.create(numero=1, capacidade=4)
        self.sessao = Sessao.objects.create(
            mesa=mesa,
            responsavel="Ana",
            quantidade_pessoas=3,
        )
        self.jogo = Jogo.objects.create(
            nome="Catan",
            minimo_jogadores=3,
            maximo_jogadores=4,
            idade_minima=10,
            quantidade_copias=1,
        )

    def test_emprestimo_reduz_copias_disponiveis(self):
        self._emprestar()

        self.assertEqual(self.jogo.copias_disponiveis, 0)

    def test_recusa_emprestimo_sem_copias_disponiveis(self):
        self._emprestar()
        outro_emprestimo = Emprestimo(sessao=self.sessao, jogo=self.jogo)

        with self.assertRaises(ValidationError):
            outro_emprestimo.full_clean()

    def test_recusa_jogo_em_manutencao(self):
        self.jogo.em_manutencao = True
        self.jogo.save(update_fields=["em_manutencao"])

        with self.assertRaises(ValidationError):
            Emprestimo(sessao=self.sessao, jogo=self.jogo).full_clean()

    def test_recusa_jogo_incompativel_com_grupo(self):
        self.jogo.minimo_jogadores = 4
        self.jogo.save(update_fields=["minimo_jogadores"])

        with self.assertRaises(ValidationError):
            Emprestimo(sessao=self.sessao, jogo=self.jogo).full_clean()

    def test_devolucao_libera_copia(self):
        emprestimo = self._emprestar()
        emprestimo.devolver()
        emprestimo.devolver()

        self.jogo.refresh_from_db()
        emprestimo.refresh_from_db()
        self.assertIsNotNone(emprestimo.devolvido_em)
        self.assertEqual(self.jogo.copias_disponiveis, 1)

    def test_sessao_nao_pode_encerrar_com_jogo_emprestado(self):
        self._emprestar()

        with self.assertRaises(ValidationError):
            self.sessao.encerrar()

        self.sessao.refresh_from_db()
        self.assertIsNone(self.sessao.encerrada_em)

    def _emprestar(self):
        emprestimo = Emprestimo(sessao=self.sessao, jogo=self.jogo)
        emprestimo.full_clean()
        emprestimo.save()
        return emprestimo
