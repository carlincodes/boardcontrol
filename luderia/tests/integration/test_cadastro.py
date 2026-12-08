from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from luderia.models import Jogo, Mesa


class CadastroTests(TestCase):
    def setUp(self):
        call_command("preparar_dados")
        self.jogos_iniciais = Jogo.objects.count()
        self.mesas_iniciais = Mesa.objects.count()

    def test_monitor_cadastra_jogo(self):
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.post(
            reverse("cadastrar_jogo"),
            {
                "nome": "Azul",
                "minimo_jogadores": 2,
                "maximo_jogadores": 4,
                "idade_minima": 8,
                "quantidade_copias": 1,
            },
        )

        self.assertRedirects(resposta, reverse("inicio"))
        self.assertTrue(Jogo.objects.filter(nome="Azul").exists())

    def test_monitor_nao_grava_jogo_invalido(self):
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.post(
            reverse("cadastrar_jogo"),
            {
                "nome": "Azul",
                "minimo_jogadores": 5,
                "maximo_jogadores": 2,
                "idade_minima": 8,
                "quantidade_copias": 1,
            },
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "maior ou igual ao mínimo")
        self.assertEqual(Jogo.objects.count(), self.jogos_iniciais)

    def test_jogador_nao_cadastra_jogo(self):
        self.client.login(username="jogador", password="jogador123")
        resposta = self.client.post(
            reverse("cadastrar_jogo"),
            {
                "nome": "Azul",
                "minimo_jogadores": 2,
                "maximo_jogadores": 4,
                "idade_minima": 8,
                "quantidade_copias": 1,
            },
        )

        self.assertEqual(resposta.status_code, 403)
        self.assertEqual(Jogo.objects.count(), self.jogos_iniciais)

    def test_anonimo_e_enviado_ao_login_no_jogo(self):
        resposta = self.client.post(reverse("cadastrar_jogo"), {"nome": "Azul"})

        self.assertRedirects(resposta, "/entrar/?next=/jogos/novo/")
        self.assertEqual(Jogo.objects.count(), self.jogos_iniciais)

    def test_monitor_cadastra_mesa(self):
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.post(
            reverse("cadastrar_mesa"),
            {"numero": 8, "capacidade": 5},
        )

        self.assertRedirects(resposta, reverse("inicio"))
        self.assertTrue(Mesa.objects.filter(numero=8, capacidade=5).exists())

    def test_monitor_nao_grava_mesa_repetida(self):
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.post(
            reverse("cadastrar_mesa"),
            {"numero": 1, "capacidade": 4},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "já existe")
        self.assertEqual(Mesa.objects.count(), self.mesas_iniciais)

    def test_jogador_nao_cadastra_mesa(self):
        self.client.login(username="jogador", password="jogador123")
        resposta = self.client.post(
            reverse("cadastrar_mesa"),
            {"numero": 8, "capacidade": 5},
        )

        self.assertEqual(resposta.status_code, 403)
        self.assertEqual(Mesa.objects.count(), self.mesas_iniciais)

    def test_anonimo_e_enviado_ao_login_na_mesa(self):
        resposta = self.client.post(
            reverse("cadastrar_mesa"),
            {"numero": 8, "capacidade": 5},
        )

        self.assertRedirects(resposta, "/entrar/?next=/mesas/nova/")
        self.assertEqual(Mesa.objects.count(), self.mesas_iniciais)
