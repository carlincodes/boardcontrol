from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase

from luderia.models import Emprestimo, Jogo, Mesa, Sessao


class PrepararDadosTests(TestCase):
    def test_cria_contas_acervo_e_pode_rodar_de_novo(self):
        call_command("preparar_dados")
        call_command("preparar_dados")

        self.assertEqual(User.objects.filter(username="monitor").count(), 1)
        self.assertEqual(Jogo.objects.count(), 4)
        self.assertEqual(Mesa.objects.count(), 3)
        self.assertEqual(Sessao.objects.filter(responsavel="Lia").count(), 1)
        self.assertEqual(Emprestimo.objects.count(), 3)
        self.assertIsNotNone(Sessao.objects.get(responsavel="Lia").encerrada_em)

        monitor = User.objects.get(username="monitor")
        jogador = User.objects.get(username="jogador")
        self.assertTrue(monitor.is_staff)
        self.assertTrue(monitor.is_superuser)
        self.assertTrue(monitor.check_password("monitor123"))
        self.assertTrue(monitor.groups.filter(name="Monitor").exists())
        self.assertFalse(jogador.is_staff)
        self.assertFalse(jogador.is_superuser)
        self.assertTrue(jogador.check_password("jogador123"))
        self.assertTrue(jogador.groups.filter(name="Jogador").exists())
        self.assertFalse(Jogo.objects.get(nome="Carcassonne").em_manutencao)
