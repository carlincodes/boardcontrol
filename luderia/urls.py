from django.contrib.auth.views import LoginView
from django.urls import path

from luderia.views import (
    abrir_sessao,
    cadastrar_jogo,
    cadastrar_mesa,
    emprestar_jogo,
    inicio,
)

urlpatterns = [
    path("", inicio, name="inicio"),
    path(
        "entrar/",
        LoginView.as_view(template_name="luderia/entrar.html"),
        name="entrar",
    ),
    path("jogos/novo/", cadastrar_jogo, name="cadastrar_jogo"),
    path("mesas/nova/", cadastrar_mesa, name="cadastrar_mesa"),
    path("sessoes/nova/", abrir_sessao, name="abrir_sessao"),
    path("emprestimos/novo/", emprestar_jogo, name="emprestar_jogo"),
]
