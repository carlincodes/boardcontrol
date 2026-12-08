from django import forms

from luderia.models import Emprestimo, Jogo, Mesa, Sessao


class FiltroCatalogoForm(forms.Form):
    DISPONIBILIDADE_CHOICES = (
        ("todos", "Todos os jogos"),
        ("disponiveis", "Disponíveis"),
        ("indisponiveis", "Indisponíveis"),
    )

    participantes = forms.IntegerField(
        label="Número de participantes",
        required=False,
        min_value=1,
    )
    disponibilidade = forms.ChoiceField(
        label="Disponibilidade",
        choices=DISPONIBILIDADE_CHOICES,
        required=False,
    )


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


class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ("sessao", "jogo")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["sessao"].queryset = Sessao.objects.filter(
            encerrada_em__isnull=True
        ).select_related("mesa")


class DevolucaoForm(forms.Form):
    emprestimo = forms.ModelChoiceField(
        queryset=Emprestimo.objects.none(),
        label="Jogo emprestado",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["emprestimo"].queryset = Emprestimo.objects.filter(
            devolvido_em__isnull=True
        ).select_related("jogo", "sessao__mesa")


class EncerrarSessaoForm(forms.Form):
    sessao = forms.ModelChoiceField(
        queryset=Sessao.objects.none(),
        label="Sessão",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["sessao"].queryset = Sessao.objects.filter(
            encerrada_em__isnull=True
        ).select_related("mesa")
