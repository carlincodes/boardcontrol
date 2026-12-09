from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from luderia.views import (
    abrir_sessao,
    cadastrar_jogo,
    cadastrar_mesa,
    devolver_jogo,
    emprestar_jogo,
    encerrar_sessao,
    inicio,
    ranking,
)

urlpatterns = [
    path("", inicio, name="inicio"),
    path(
        "entrar/",
        LoginView.as_view(template_name="luderia/entrar.html"),
        name="entrar",
    ),
    path("sair/", LogoutView.as_view(), name="sair"),
    path("jogos/novo/", cadastrar_jogo, name="cadastrar_jogo"),
    path("mesas/nova/", cadastrar_mesa, name="cadastrar_mesa"),
    path("sessoes/nova/", abrir_sessao, name="abrir_sessao"),
    path("emprestimos/novo/", emprestar_jogo, name="emprestar_jogo"),
    path("emprestimos/devolver/", devolver_jogo, name="devolver_jogo"),
    path("sessoes/encerrar/", encerrar_sessao, name="encerrar_sessao"),
    path("ranking/", ranking, name="ranking"),
]
