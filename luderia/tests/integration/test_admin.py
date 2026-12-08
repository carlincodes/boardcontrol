from django.core.management import call_command
from django.test import TestCase

from luderia.models import Emprestimo, Jogo, Mesa, Sessao


class AdminPorPapelTests(TestCase):
    def setUp(self):
        call_command("preparar_dados")
        self.sessoes_iniciais = Sessao.objects.count()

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

    def test_monitor_cadastra_sessao_pelo_admin(self):
        self.assertTrue(self.client.login(username="monitor", password="monitor123"))

        resposta = self.client.post(
            "/admin/luderia/sessao/add/",
            {
                "mesa": Mesa.objects.get(numero=1).pk,
                "responsavel": "Ana",
                "quantidade_pessoas": 3,
                "_save": "Salvar",
            },
        )

        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(Sessao.objects.count(), self.sessoes_iniciais + 1)

    def test_admin_recusa_sessao_acima_da_capacidade(self):
        self.assertTrue(self.client.login(username="monitor", password="monitor123"))

        resposta = self.client.post(
            "/admin/luderia/sessao/add/",
            {
                "mesa": Mesa.objects.get(numero=3).pk,
                "responsavel": "Ana",
                "quantidade_pessoas": 3,
                "_save": "Salvar",
            },
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Sessao.objects.count(), self.sessoes_iniciais)

    def test_monitor_encerra_sessao_pelo_admin(self):
        self.assertTrue(self.client.login(username="monitor", password="monitor123"))
        sessao = Sessao.objects.create(
            mesa=Mesa.objects.get(numero=1),
            responsavel="Ana",
            quantidade_pessoas=3,
        )

        resposta = self.client.post(
            "/admin/luderia/sessao/",
            {
                "action": "encerrar_sessoes",
                "_selected_action": [sessao.pk],
            },
        )

        self.assertEqual(resposta.status_code, 302)
        sessao.refresh_from_db()
        self.assertIsNotNone(sessao.encerrada_em)

    def test_monitor_registra_emprestimo_e_devolucao_pelo_admin(self):
        self.assertTrue(self.client.login(username="monitor", password="monitor123"))
        sessao = Sessao.objects.create(
            mesa=Mesa.objects.get(numero=1),
            responsavel="Ana",
            quantidade_pessoas=3,
        )

        resposta = self.client.post(
            "/admin/luderia/emprestimo/add/",
            {
                "sessao": sessao.pk,
                "jogo": Jogo.objects.get(nome="Catan").pk,
                "_save": "Salvar",
            },
        )

        self.assertEqual(resposta.status_code, 302)
        emprestimo = Emprestimo.objects.get(sessao=sessao)
        resposta = self.client.post(
            "/admin/luderia/emprestimo/",
            {
                "action": "registrar_devolucao",
                "_selected_action": [emprestimo.pk],
            },
        )

        self.assertEqual(resposta.status_code, 302)
        emprestimo.refresh_from_db()
        self.assertIsNotNone(emprestimo.devolvido_em)
