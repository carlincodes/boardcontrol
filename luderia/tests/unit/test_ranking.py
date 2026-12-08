from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from luderia.models import Emprestimo, Jogo, Mesa, Sessao
from luderia.ranking import jogos_mais_emprestados, total_sessoes_do_dia


class RankingCalculoTests(TestCase):
    def test_ordena_os_jogos_mais_emprestados(self):
        mesa = Mesa.objects.create(numero=1, capacidade=6)
        sessao = Sessao.objects.create(
            mesa=mesa, responsavel="Ana", quantidade_pessoas=4
        )
        dixit = Jogo.objects.create(
            nome="Dixit",
            minimo_jogadores=3,
            maximo_jogadores=6,
            idade_minima=8,
            quantidade_copias=1,
        )
        catan = Jogo.objects.create(
            nome="Catan",
            minimo_jogadores=3,
            maximo_jogadores=4,
            idade_minima=10,
            quantidade_copias=2,
        )
        self._emprestar(sessao, catan)
        self._emprestar(sessao, catan)
        self._emprestar(sessao, dixit)

        ranking = list(jogos_mais_emprestados())

        self.assertEqual([jogo.nome for jogo in ranking], ["Catan", "Dixit"])
        self.assertEqual(ranking[0].vezes_emprestado, 2)

    def test_conta_somente_as_sessoes_de_hoje(self):
        mesa = Mesa.objects.create(numero=1, capacidade=4)
        Sessao.objects.create(mesa=mesa, responsavel="Ana", quantidade_pessoas=2)
        ontem = Sessao.objects.create(
            mesa=Mesa.objects.create(numero=2, capacidade=4),
            responsavel="Bruno",
            quantidade_pessoas=2,
        )
        ontem.encerrar()
        Sessao.objects.filter(pk=ontem.pk).update(
            aberta_em=timezone.now() - timedelta(days=1),
            encerrada_em=timezone.now() - timedelta(days=1),
        )

        self.assertEqual(total_sessoes_do_dia(), 1)

    def _emprestar(self, sessao, jogo):
        emprestimo = Emprestimo(sessao=sessao, jogo=jogo)
        emprestimo.full_clean()
        emprestimo.save()
        emprestimo.devolver()
