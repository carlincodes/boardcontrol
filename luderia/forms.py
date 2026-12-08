from django import forms

from luderia.models import Jogo, Mesa, Sessao


class JogoForm(forms.ModelForm):
    class Meta:
        model = Jogo
        fields = (
            "nome",
            "minimo_jogadores",
            "maximo_jogadores",
            "idade_minima",
            "quantidade_copias",
            "em_manutencao",
        )


class MesaForm(forms.ModelForm):
    class Meta:
        model = Mesa
        fields = ("numero", "capacidade")


class SessaoForm(forms.ModelForm):
    class Meta:
        model = Sessao
        fields = ("mesa", "responsavel", "quantidade_pessoas")
