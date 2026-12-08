from django import forms

from luderia.models import Jogo, Mesa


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
