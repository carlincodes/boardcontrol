from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from luderia.models import Mesa, Sessao


class RankingTelaTests(TestCase):
    def setUp(self):
        call_command("preparar_dados")

    def test_monitor_ve_o_ranking_do_dia(self):
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.get(reverse("ranking"))
        texto = resposta.content.decode()

        self.assertEqual(resposta.status_code, 200)
        self.assertLess(texto.index("Catan"), texto.index("Dixit"))
        self.assertContains(resposta, "2")
        self.assertContains(resposta, "1 sessão realizada hoje")

    def test_plural_das_sessoes_do_dia(self):
        Sessao.objects.create(
            mesa=Mesa.objects.get(numero=1),
            responsavel="Ana",
            quantidade_pessoas=2,
        )
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.get(reverse("ranking"))

        self.assertContains(resposta, "2 sessões realizadas hoje")

    def test_jogador_nao_ve_o_ranking(self):
        self.client.login(username="jogador", password="jogador123")
        resposta = self.client.get(reverse("ranking"))

        self.assertEqual(resposta.status_code, 403)

    def test_anonimo_e_enviado_ao_login(self):
        resposta = self.client.get(reverse("ranking"))

        self.assertRedirects(resposta, "/entrar/?next=/ranking/")
