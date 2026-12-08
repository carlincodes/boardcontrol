from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Prefetch
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render

from luderia.forms import (
    DevolucaoForm,
    EmprestimoForm,
    EncerrarSessaoForm,
    FiltroCatalogoForm,
    JogoForm,
    MesaForm,
    SessaoForm,
)
from luderia.models import Emprestimo, Jogo, Mesa, Sessao
from luderia.ranking import jogos_mais_emprestados, total_sessoes_do_dia


def inicio(request):
    dados_filtro = request.GET.copy()
    dados_filtro.setdefault("disponibilidade", "todos")
    filtros = FiltroCatalogoForm(dados_filtro)
    jogos = Jogo.objects.all()
    if filtros.is_valid():
        participantes = filtros.cleaned_data["participantes"]
        disponibilidade = filtros.cleaned_data["disponibilidade"]
        if participantes:
            jogos = jogos.filter(
                minimo_jogadores__lte=participantes,
                maximo_jogadores__gte=participantes,
            )
        if disponibilidade == "disponiveis":
            jogos = [jogo for jogo in jogos if jogo.copias_disponiveis > 0]
        elif disponibilidade == "indisponiveis":
            jogos = [jogo for jogo in jogos if jogo.copias_disponiveis == 0]

    sessoes_abertas = (
        Sessao.objects.filter(encerrada_em__isnull=True)
        .select_related("mesa")
        .prefetch_related(
            Prefetch(
                "emprestimos",
                queryset=Emprestimo.objects.filter(
                    devolvido_em__isnull=True
                ).select_related("jogo"),
                to_attr="emprestimos_ativos",
            )
        )
    )
    sessoes_por_mesa = {sessao.mesa_id: sessao for sessao in sessoes_abertas}
    ocupacao = [
        {"mesa": mesa, "sessao": sessoes_por_mesa.get(mesa.pk)}
        for mesa in Mesa.objects.all()
    ]
    contexto = {
        "jogos": jogos,
        "filtros": filtros,
        "ocupacao": ocupacao,
    }
    return render(request, "luderia/inicio.html", contexto)


def _so_monitor(view):
    @login_required
    def envolta(request, *args, **kwargs):
        if not request.user.groups.filter(name="Monitor").exists():
            return HttpResponseForbidden("Só o monitor pode fazer isso.")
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


@_so_monitor
def abrir_sessao(request):
    return _salvar_formulario(request, SessaoForm, "luderia/abrir_sessao.html")


@_so_monitor
def emprestar_jogo(request):
    return _salvar_formulario(request, EmprestimoForm, "luderia/emprestar_jogo.html")


@_so_monitor
def devolver_jogo(request):
    form = DevolucaoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.cleaned_data["emprestimo"].devolver()
        return redirect("inicio")
    return render(request, "luderia/devolver_jogo.html", {"form": form})


@_so_monitor
def encerrar_sessao(request):
    form = EncerrarSessaoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        sessao = form.cleaned_data["sessao"]
        try:
            sessao.encerrar()
        except ValidationError as erro:
            form.add_error("sessao", erro)
        else:
            return redirect("inicio")
    return render(request, "luderia/encerrar_sessao.html", {"form": form})


@_so_monitor
def ranking(request):
    contexto = {
        "jogos": jogos_mais_emprestados(),
        "total_sessoes": total_sessoes_do_dia(),
    }
    return render(request, "luderia/ranking.html", contexto)
