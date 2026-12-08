from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render

from luderia.forms import JogoForm, MesaForm
from luderia.models import Jogo, Mesa


def inicio(request):
    contexto = {
        "jogos": Jogo.objects.all(),
        "mesas": Mesa.objects.all(),
    }
    return render(request, "luderia/inicio.html", contexto)


def _so_monitor(view):
    @login_required
    def envolta(request, *args, **kwargs):
        if not request.user.groups.filter(name="Monitor").exists():
            return HttpResponseForbidden("Só o monitor cadastra jogos e mesas.")
        return view(request, *args, **kwargs)

    return envolta


def _salvar_formulario(request, form_class, template):
    form = form_class(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("inicio")
    return render(request, template, {"form": form})


@_so_monitor
def cadastrar_jogo(request):
    return _salvar_formulario(request, JogoForm, "luderia/cadastrar_jogo.html")


@_so_monitor
def cadastrar_mesa(request):
    return _salvar_formulario(request, MesaForm, "luderia/cadastrar_mesa.html")
