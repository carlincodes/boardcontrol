from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from luderia.models import Emprestimo, Jogo, Mesa, Sessao


class EmprestarJogoTests(TestCase):
    def setUp(self):
        call_command("preparar_dados")
        self.sessao = Sessao.objects.create(
            mesa=Mesa.objects.get(numero=1),
            responsavel="Ana",
            quantidade_pessoas=3,
        )
        self.emprestimos_iniciais = Emprestimo.objects.count()

    def test_monitor_empresta_e_o_salao_mostra_o_jogo(self):
        self.client.login(username="monitor", password="monitor123")
        catan = Jogo.objects.get(nome="Catan")
        resposta = self.client.post(
            reverse("emprestar_jogo"),
            {"sessao": self.sessao.pk, "jogo": catan.pk},
        )

        self.assertRedirects(resposta, reverse("inicio"))
        self.assertEqual(
            Emprestimo.objects.filter(devolvido_em__isnull=True).count(), 1
        )
        salao = self.client.get(reverse("inicio"))
        self.assertContains(salao, "ocupada por Ana")
        self.assertContains(salao, "1 de 2 cópias disponíveis")

    def test_recusa_jogo_em_manutencao_sem_gravar(self):
        self.client.login(username="monitor", password="monitor123")
        carcassonne = Jogo.objects.get(nome="Carcassonne")
        carcassonne.em_manutencao = True
        carcassonne.save(update_fields=["em_manutencao"])
        resposta = self.client.post(
            reverse("emprestar_jogo"),
            {"sessao": self.sessao.pk, "jogo": carcassonne.pk},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "em manutenção")
        self.assertEqual(Emprestimo.objects.count(), self.emprestimos_iniciais)

    def test_recusa_quando_nao_ha_copia_livre(self):
        self.client.login(username="monitor", password="monitor123")
        dixit = Jogo.objects.get(nome="Dixit")
        self.client.post(
            reverse("emprestar_jogo"),
            {"sessao": self.sessao.pk, "jogo": dixit.pk},
        )
        resposta = self.client.post(
            reverse("emprestar_jogo"),
            {"sessao": self.sessao.pk, "jogo": dixit.pk},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Não há cópias disponíveis")
        self.assertEqual(Emprestimo.objects.count(), self.emprestimos_iniciais + 1)

    def test_recusa_jogo_incompativel_com_o_grupo(self):
        self.client.login(username="monitor", password="monitor123")
        xadrez = Jogo.objects.get(nome="Xadrez")
        resposta = self.client.post(
            reverse("emprestar_jogo"),
            {"sessao": self.sessao.pk, "jogo": xadrez.pk},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "não é compatível")
        self.assertEqual(Emprestimo.objects.count(), self.emprestimos_iniciais)

    def test_jogador_nao_empresta(self):
        self.client.login(username="jogador", password="jogador123")
        catan = Jogo.objects.get(nome="Catan")
        resposta = self.client.post(
            reverse("emprestar_jogo"),
            {"sessao": self.sessao.pk, "jogo": catan.pk},
        )

        self.assertEqual(resposta.status_code, 403)
        self.assertEqual(Emprestimo.objects.count(), self.emprestimos_iniciais)

    def test_anonimo_e_enviado_ao_login(self):
        catan = Jogo.objects.get(nome="Catan")
        resposta = self.client.post(
            reverse("emprestar_jogo"),
            {"sessao": self.sessao.pk, "jogo": catan.pk},
        )

        self.assertRedirects(resposta, "/entrar/?next=/emprestimos/novo/")
        self.assertEqual(Emprestimo.objects.count(), self.emprestimos_iniciais)
