from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from luderia.models import Mesa, Sessao


class SessaoPorMesaTests(TestCase):
    def setUp(self):
        self.mesa = Mesa.objects.create(numero=1, capacidade=4)

    def test_cria_sessao_aberta(self):
        sessao = Sessao.objects.create(
            mesa=self.mesa,
            responsavel="Ana",
            quantidade_pessoas=3,
        )

        self.assertIsNone(sessao.encerrada_em)

    def test_recusa_outra_sessao_aberta_na_mesa(self):
        Sessao.objects.create(
            mesa=self.mesa,
            responsavel="Ana",
            quantidade_pessoas=3,
        )

        with self.assertRaises(IntegrityError), transaction.atomic():
            Sessao.objects.create(
                mesa=self.mesa,
                responsavel="Bruno",
                quantidade_pessoas=2,
            )

    def test_permite_nova_sessao_apos_encerramento(self):
        sessao = Sessao.objects.create(
            mesa=self.mesa,
            responsavel="Ana",
            quantidade_pessoas=3,
        )
        sessao.encerrada_em = timezone.now()
        sessao.save(update_fields=["encerrada_em"])

        nova_sessao = Sessao.objects.create(
            mesa=self.mesa,
            responsavel="Bruno",
            quantidade_pessoas=2,
        )

        self.assertIsNone(nova_sessao.encerrada_em)
