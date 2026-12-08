from django.contrib import admin
from django.utils import timezone

from luderia.models import Jogo, Mesa, Sessao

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
        quantidade = queryset.filter(encerrada_em__isnull=True).update(
            encerrada_em=timezone.now()
        )
        self.message_user(request, f"{quantidade} sessão(ões) encerrada(s).")
