from django.shortcuts import render

from luderia.models import Jogo, Mesa


def inicio(request):
    contexto = {
        "jogos": Jogo.objects.all(),
        "mesas": Mesa.objects.all(),
    }
    return render(request, "luderia/inicio.html", contexto)
