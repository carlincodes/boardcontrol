from django.core.management import call_command
from django.test import TestCase

from luderia.models import Jogo


class AdminPorPapelTests(TestCase):
    def setUp(self):
        call_command("preparar_dados")

    def test_monitor_abre_a_lista_de_jogos(self):
        self.assertTrue(self.client.login(username="monitor", password="monitor123"))
        resposta = self.client.get("/admin/luderia/jogo/")
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Catan")
        self.assertEqual(Jogo.objects.count(), 4)

    def test_jogador_nao_abre_o_admin(self):
        self.assertTrue(self.client.login(username="jogador", password="jogador123"))
        resposta = self.client.get("/admin/luderia/jogo/")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/admin/login/", resposta.url)
        self.assertEqual(Jogo.objects.count(), 4)
