from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse


class PaginaInicialTests(TestCase):
    def test_avisa_quando_ainda_nao_ha_cadastro(self):
        resposta = self.client.get(reverse("inicio"))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "BoardControl")
        self.assertContains(resposta, "Nenhum jogo cadastrado.")
        self.assertContains(resposta, "Nenhuma mesa cadastrada.")

    def test_lista_jogos_e_mesas_carregados(self):
        call_command("preparar_dados")
        resposta = self.client.get(reverse("inicio"))
        self.assertContains(resposta, "Catan")
        self.assertContains(resposta, "Carcassonne")
        self.assertContains(resposta, "em manutenção")
        self.assertContains(resposta, "Mesa 3")
        self.assertContains(resposta, "2 cadeiras")
