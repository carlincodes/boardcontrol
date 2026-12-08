from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from luderia.models import Mesa, Sessao


class AbrirSessaoTests(TestCase):
    def setUp(self):
        call_command("preparar_dados")
        self.sessoes_iniciais = Sessao.objects.count()

    def test_monitor_abre_sessao_e_a_mesa_fica_ocupada(self):
        self.client.login(username="monitor", password="monitor123")
        mesa = Mesa.objects.get(numero=1)
        resposta = self.client.post(
            reverse("abrir_sessao"),
            {"mesa": mesa.pk, "responsavel": "Ana", "quantidade_pessoas": 3},
        )

        self.assertRedirects(resposta, reverse("inicio"))
        self.assertEqual(Sessao.objects.filter(encerrada_em__isnull=True).count(), 1)
        salao = self.client.get(reverse("inicio"))
        self.assertContains(salao, "ocupada por Ana")

    def test_recusa_mesa_ocupada_sem_gravar_outra(self):
        mesa = Mesa.objects.get(numero=1)
        Sessao.objects.create(mesa=mesa, responsavel="Ana", quantidade_pessoas=2)
        self.client.login(username="monitor", password="monitor123")
        resposta = self.client.post(
            reverse("abrir_sessao"),
            {"mesa": mesa.pk, "responsavel": "Bruno", "quantidade_pessoas": 2},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "já está ocupada")
        self.assertEqual(Sessao.objects.count(), self.sessoes_iniciais + 1)

    def test_recusa_grupo_maior_que_a_mesa_sem_gravar(self):
        self.client.login(username="monitor", password="monitor123")
        mesa = Mesa.objects.get(numero=3)
        resposta = self.client.post(
            reverse("abrir_sessao"),
            {"mesa": mesa.pk, "responsavel": "Ana", "quantidade_pessoas": 4},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "excede a capacidade")
        self.assertEqual(Sessao.objects.count(), self.sessoes_iniciais)

    def test_jogador_nao_abre_sessao(self):
        self.client.login(username="jogador", password="jogador123")
        mesa = Mesa.objects.get(numero=1)
        resposta = self.client.post(
            reverse("abrir_sessao"),
            {"mesa": mesa.pk, "responsavel": "Ana", "quantidade_pessoas": 2},
        )

        self.assertEqual(resposta.status_code, 403)
        self.assertEqual(Sessao.objects.count(), self.sessoes_iniciais)

    def test_anonimo_e_enviado_ao_login(self):
        mesa = Mesa.objects.get(numero=1)
        resposta = self.client.post(
            reverse("abrir_sessao"),
            {"mesa": mesa.pk, "responsavel": "Ana", "quantidade_pessoas": 2},
        )

        self.assertRedirects(resposta, "/entrar/?next=/sessoes/nova/")
        self.assertEqual(Sessao.objects.count(), self.sessoes_iniciais)
