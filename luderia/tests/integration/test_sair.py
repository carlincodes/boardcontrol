from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse


class SairTests(TestCase):
    def setUp(self):
        call_command("preparar_dados")

    def test_monitor_sai_e_volta_para_o_login(self):
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.post(reverse("sair"))

        self.assertRedirects(resposta, reverse("entrar"))
        self.assertRedirects(
            self.client.get(reverse("ranking")),
            "/entrar/?next=/ranking/",
        )

    def test_jogador_sai_e_volta_para_o_login(self):
        self.client.login(username="jogador", password="jogador123")
        salao = self.client.get(reverse("inicio"))
        self.assertContains(salao, "Sair")

        resposta = self.client.post(reverse("sair"))

        self.assertRedirects(resposta, reverse("entrar"))
        self.assertNotContains(self.client.get(reverse("inicio")), "Sair")

    def test_abrir_o_endereco_de_saida_nao_encerra_a_sessao(self):
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.get(reverse("sair"))

        self.assertEqual(resposta.status_code, 405)
        self.assertEqual(self.client.get(reverse("ranking")).status_code, 200)
