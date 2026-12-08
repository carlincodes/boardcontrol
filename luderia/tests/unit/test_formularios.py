from django.test import TestCase

from luderia.forms import JogoForm, MesaForm
from luderia.models import Jogo, Mesa


class JogoFormTests(TestCase):
    def test_recusa_faixa_invertida_sem_gravar(self):
        form = JogoForm(
            data={
                "nome": "Catan",
                "minimo_jogadores": 4,
                "maximo_jogadores": 2,
                "idade_minima": 10,
                "quantidade_copias": 1,
                "em_manutencao": False,
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("maximo_jogadores", form.errors)
        self.assertEqual(Jogo.objects.count(), 0)


class MesaFormTests(TestCase):
    def test_recusa_mesa_sem_cadeira_sem_gravar(self):
        form = MesaForm(data={"numero": 1, "capacidade": 0})

        self.assertFalse(form.is_valid())
        self.assertIn("capacidade", form.errors)
        self.assertEqual(Mesa.objects.count(), 0)
