from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase

from luderia.models import Jogo, Mesa, Sessao


class JogoCleanTests(SimpleTestCase):
    def test_aceita_faixa_coerente(self):
        jogo = self._jogo()
        jogo.clean()

    def test_recusa_minimo_zero(self):
        jogo = self._jogo(minimo_jogadores=0)
        with self.assertRaises(ValidationError) as contexto:
            jogo.clean()
        self.assertIn("minimo_jogadores", contexto.exception.message_dict)

    def test_recusa_maximo_zero(self):
        jogo = self._jogo(maximo_jogadores=0)
        with self.assertRaises(ValidationError) as contexto:
            jogo.clean()
        self.assertIn("maximo_jogadores", contexto.exception.message_dict)

    def test_recusa_maximo_menor_que_o_minimo(self):
        jogo = self._jogo(minimo_jogadores=4, maximo_jogadores=2)
        with self.assertRaises(ValidationError) as contexto:
            jogo.clean()
        self.assertIn("maximo_jogadores", contexto.exception.message_dict)

    def test_recusa_acervo_sem_copia(self):
        jogo = self._jogo(quantidade_copias=0)
        with self.assertRaises(ValidationError) as contexto:
            jogo.clean()
        self.assertIn("quantidade_copias", contexto.exception.message_dict)

    def test_nome_aparece_na_representacao(self):
        self.assertEqual(str(self._jogo()), "Catan")

    def _jogo(self, **ajustes):
        dados = {
            "nome": "Catan",
            "minimo_jogadores": 3,
            "maximo_jogadores": 4,
            "idade_minima": 10,
            "quantidade_copias": 2,
        }
        dados.update(ajustes)
        return Jogo(**dados)


class MesaCleanTests(SimpleTestCase):
    def test_aceita_mesa_com_cadeiras(self):
        mesa = Mesa(numero=1, capacidade=4)
        mesa.clean()
        self.assertEqual(str(mesa), "Mesa 1")

    def test_recusa_numero_zero(self):
        mesa = Mesa(numero=0, capacidade=4)
        with self.assertRaises(ValidationError) as contexto:
            mesa.clean()
        self.assertIn("numero", contexto.exception.message_dict)

    def test_recusa_mesa_sem_cadeira(self):
        mesa = Mesa(numero=1, capacidade=0)
        with self.assertRaises(ValidationError) as contexto:
            mesa.clean()
        self.assertIn("capacidade", contexto.exception.message_dict)


class SessaoCleanTests(SimpleTestCase):
    def test_aceita_grupo_dentro_da_capacidade(self):
        sessao = self._sessao(quantidade_pessoas=4)
        sessao.clean()

    def test_recusa_grupo_acima_da_capacidade(self):
        sessao = self._sessao(quantidade_pessoas=5)
        with self.assertRaises(ValidationError) as contexto:
            sessao.clean()
        self.assertIn("quantidade_pessoas", contexto.exception.message_dict)

    def test_recusa_grupo_sem_pessoas(self):
        sessao = self._sessao(quantidade_pessoas=0)
        with self.assertRaises(ValidationError) as contexto:
            sessao.clean()
        self.assertIn("quantidade_pessoas", contexto.exception.message_dict)

    def _sessao(self, **ajustes):
        dados = {
            "mesa": Mesa(numero=1, capacidade=4),
            "responsavel": "Ana",
            "quantidade_pessoas": 3,
        }
        dados.update(ajustes)
        return Sessao(**dados)


class SessaoMesaOcupadaTests(TestCase):
    def test_recusa_mesa_que_ja_tem_sessao_aberta(self):
        mesa = Mesa.objects.create(numero=1, capacidade=4)
        Sessao.objects.create(mesa=mesa, responsavel="Ana", quantidade_pessoas=2)
        outra = Sessao(mesa=mesa, responsavel="Bruno", quantidade_pessoas=2)

        with self.assertRaises(ValidationError) as contexto:
            outra.clean()

        self.assertIn("mesa", contexto.exception.message_dict)
        self.assertEqual(Sessao.objects.count(), 1)

    def test_aceita_a_mesa_depois_que_a_sessao_anterior_encerra(self):
        mesa = Mesa.objects.create(numero=1, capacidade=4)
        aberta = Sessao.objects.create(
            mesa=mesa, responsavel="Ana", quantidade_pessoas=2
        )
        aberta.encerrar()
        outra = Sessao(mesa=mesa, responsavel="Bruno", quantidade_pessoas=2)

        outra.clean()
