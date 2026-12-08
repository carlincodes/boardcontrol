from django.contrib import admin
from django.core.exceptions import ValidationError
from django.utils import timezone

from luderia.models import Emprestimo, Jogo, Mesa, Sessao

admin.site.site_header = "BoardControl"
admin.site.site_title = "BoardControl"
admin.site.index_title = "Acervo e salão"


@admin.register(Jogo)
class JogoAdmin(admin.ModelAdmin):
    list_display = (
        "nome",
        "minimo_jogadores",
        "maximo_jogadores",
        "idade_minima",
        "quantidade_copias",
        "em_manutencao",
    )
    search_fields = ("nome",)


@admin.register(Mesa)
class MesaAdmin(admin.ModelAdmin):
    list_display = ("numero", "capacidade")


@admin.register(Sessao)
class SessaoAdmin(admin.ModelAdmin):
    list_display = (
        "mesa",
        "responsavel",
        "quantidade_pessoas",
        "aberta_em",
        "encerrada_em",
    )
    list_filter = ("encerrada_em",)
    readonly_fields = ("aberta_em", "encerrada_em")
    actions = ("encerrar_sessoes",)

    @admin.action(description="Encerrar sessões selecionadas")
    def encerrar_sessoes(self, request, queryset):
        encerradas = 0
        pendentes = 0
        for sessao in queryset.filter(encerrada_em__isnull=True):
            try:
                sessao.encerrar()
                encerradas += 1
            except ValidationError:
                pendentes += 1
        self.message_user(
            request,
            f"{encerradas} sessão(ões) encerrada(s); "
            f"{pendentes} ainda têm jogos emprestados.",
        )


@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = ("jogo", "sessao", "emprestado_em", "devolvido_em")
    list_filter = ("devolvido_em",)
    readonly_fields = ("emprestado_em", "devolvido_em")
    actions = ("registrar_devolucao",)

    @admin.action(description="Registrar devolução dos jogos selecionados")
    def registrar_devolucao(self, request, queryset):
        quantidade = queryset.filter(devolvido_em__isnull=True).update(
            devolvido_em=timezone.now()
        )
        self.message_user(request, f"{quantidade} jogo(s) devolvido(s).")
