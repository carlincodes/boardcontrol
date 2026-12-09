from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from luderia.models import Emprestimo, Jogo, Mesa, Sessao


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
        self.assertNotContains(resposta, "em manutenção")
        self.assertContains(resposta, "Mesa 3")
        self.assertContains(resposta, "2 cadeiras")

    def test_mostra_ocupacao_e_jogos_em_uso(self):
        call_command("preparar_dados")
        mesa = Mesa.objects.get(numero=1)
        sessao = Sessao.objects.create(
            mesa=mesa,
            responsavel="Ana",
            quantidade_pessoas=3,
        )
        emprestimo = Emprestimo(
            sessao=sessao,
            jogo=Jogo.objects.get(nome="Catan"),
        )
        emprestimo.full_clean()
        emprestimo.save()

        resposta = self.client.get(reverse("inicio"))

        self.assertContains(resposta, "ocupada por Ana")
        self.assertContains(resposta, "livre")
        self.assertContains(resposta, "Catan")
        self.assertContains(resposta, "1 de 2 cópias disponíveis")

    def test_filtra_jogos_por_participantes_e_disponibilidade(self):
        call_command("preparar_dados")

        resposta = self.client.get(
            reverse("inicio"),
            {"participantes": 4, "disponibilidade": "disponiveis"},
        )

        self.assertContains(resposta, "Catan")
        self.assertContains(resposta, "Dixit")
        self.assertContains(resposta, "Carcassonne")
        self.assertNotContains(resposta, "Xadrez")

    def test_filtra_jogos_sem_copias_disponiveis(self):
        call_command("preparar_dados")
        carcassonne = Jogo.objects.get(nome="Carcassonne")
        carcassonne.em_manutencao = True
        carcassonne.save(update_fields=["em_manutencao"])

        resposta = self.client.get(
            reverse("inicio"),
            {"disponibilidade": "indisponiveis"},
        )

        self.assertContains(resposta, "Carcassonne")
        self.assertNotContains(resposta, "Catan")
