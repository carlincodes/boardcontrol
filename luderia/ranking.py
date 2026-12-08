from django.db.models import Count
from django.utils import timezone

from luderia.models import Jogo, Sessao


def jogos_mais_emprestados():
    return (
        Jogo.objects.annotate(vezes_emprestado=Count("emprestimos"))
        .filter(vezes_emprestado__gt=0)
        .order_by("-vezes_emprestado", "nome")
    )


def total_sessoes_do_dia(dia=None):
    dia = dia or timezone.localdate()
    return Sessao.objects.filter(aberta_em__date=dia).count()
