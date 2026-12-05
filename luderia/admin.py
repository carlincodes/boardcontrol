from django.contrib import admin

from luderia.models import Jogo, Mesa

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
