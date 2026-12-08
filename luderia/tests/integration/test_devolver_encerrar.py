from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from luderia.models import Emprestimo, Jogo, Mesa, Sessao


class DevolverEEncerrarTests(TestCase):
    def setUp(self):
        call_command("preparar_dados")
        self.sessao = Sessao.objects.create(
            mesa=Mesa.objects.get(numero=1),
            responsavel="Ana",
            quantidade_pessoas=3,
        )
        self.emprestimo = Emprestimo(
            sessao=self.sessao,
            jogo=Jogo.objects.get(nome="Catan"),
        )
        self.emprestimo.full_clean()
        self.emprestimo.save()

    def test_monitor_ve_o_jogo_emprestado_para_devolver(self):
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.get(reverse("devolver_jogo"))

        self.assertContains(resposta, "Catan")
        self.emprestimo.refresh_from_db()
        self.assertIsNone(self.emprestimo.devolvido_em)

    def test_monitor_devolve_e_a_copia_volta_ao_acervo(self):
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.post(
            reverse("devolver_jogo"),
            {"emprestimo": self.emprestimo.pk},
        )

        self.assertRedirects(resposta, reverse("inicio"))
        self.emprestimo.refresh_from_db()
        self.assertIsNotNone(self.emprestimo.devolvido_em)
        salao = self.client.get(reverse("inicio"))
        self.assertContains(salao, "2 de 2 cópias disponíveis")
        self.assertContains(salao, "Nenhum jogo em uso.")

    def test_jogador_nao_devolve(self):
        self.client.login(username="jogador", password="jogador123")
        resposta = self.client.post(
            reverse("devolver_jogo"),
            {"emprestimo": self.emprestimo.pk},
        )

        self.assertEqual(resposta.status_code, 403)
        self.emprestimo.refresh_from_db()
        self.assertIsNone(self.emprestimo.devolvido_em)

    def test_anonimo_nao_devolve(self):
        resposta = self.client.post(
            reverse("devolver_jogo"),
            {"emprestimo": self.emprestimo.pk},
        )

        self.assertRedirects(resposta, "/entrar/?next=/emprestimos/devolver/")
        self.emprestimo.refresh_from_db()
        self.assertIsNone(self.emprestimo.devolvido_em)

    def test_monitor_nao_encerra_com_jogo_emprestado(self):
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.post(
            reverse("encerrar_sessao"),
            {"sessao": self.sessao.pk},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Devolva os jogos")
        self.sessao.refresh_from_db()
        self.assertIsNone(self.sessao.encerrada_em)

    def test_monitor_encerra_depois_da_devolucao(self):
        self.emprestimo.devolver()
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.post(
            reverse("encerrar_sessao"),
            {"sessao": self.sessao.pk},
        )

        self.assertRedirects(resposta, reverse("inicio"))
        self.sessao.refresh_from_db()
        self.assertIsNotNone(self.sessao.encerrada_em)
        salao = self.client.get(reverse("inicio"))
        self.assertContains(salao, "livre")

    def test_jogador_nao_encerra(self):
        self.emprestimo.devolver()
        self.client.login(username="jogador", password="jogador123")
        resposta = self.client.post(
            reverse("encerrar_sessao"),
            {"sessao": self.sessao.pk},
        )

        self.assertEqual(resposta.status_code, 403)
        self.sessao.refresh_from_db()
        self.assertIsNone(self.sessao.encerrada_em)
