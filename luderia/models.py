from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Jogo(models.Model):
    """Título do acervo. O empréstimo ainda não existe neste corte."""

    nome = models.CharField("nome", max_length=120)
    minimo_jogadores = models.PositiveIntegerField("mínimo de jogadores")
    maximo_jogadores = models.PositiveIntegerField("máximo de jogadores")
    idade_minima = models.PositiveIntegerField("idade mínima recomendada")
    quantidade_copias = models.PositiveIntegerField("quantidade de cópias")
    em_manutencao = models.BooleanField(
        "incompleto ou em manutenção",
        default=False,
    )

    class Meta:
        ordering = ["nome"]
        verbose_name = "jogo"
        verbose_name_plural = "jogos"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(minimo_jogadores__lte=models.F("maximo_jogadores")),
                name="jogo_minimo_nao_excede_maximo",
            ),
            models.CheckConstraint(
                condition=models.Q(quantidade_copias__gte=1),
                name="jogo_tem_ao_menos_uma_copia",
            ),
        ]

    def __str__(self):
        return self.nome

    def clean(self):
        erros = {}
        if self.minimo_jogadores < 1:
            erros["minimo_jogadores"] = "Informe ao menos um jogador."
        if self.maximo_jogadores < 1:
            erros["maximo_jogadores"] = "Informe ao menos um jogador."
        if (
            self.minimo_jogadores >= 1
            and self.maximo_jogadores >= 1
            and self.minimo_jogadores > self.maximo_jogadores
        ):
            erros["maximo_jogadores"] = (
                "O máximo de jogadores precisa ser maior ou igual ao mínimo."
            )
        if self.quantidade_copias < 1:
            erros["quantidade_copias"] = "O acervo precisa ter ao menos uma cópia."
        if erros:
            raise ValidationError(erros)


class Mesa(models.Model):
    """Mesa física do salão. A ocupação entra junto com a sessão."""

    numero = models.PositiveIntegerField("número", unique=True)
    capacidade = models.PositiveIntegerField("capacidade de cadeiras")

    class Meta:
        ordering = ["numero"]
        verbose_name = "mesa"
        verbose_name_plural = "mesas"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capacidade__gte=1),
                name="mesa_tem_ao_menos_uma_cadeira",
            ),
        ]

    def __str__(self):
        return f"Mesa {self.numero}"

    def clean(self):
        erros = {}
        if self.numero < 1:
            erros["numero"] = "O número da mesa começa em 1."
        if self.capacidade < 1:
            erros["capacidade"] = "A mesa precisa ter ao menos uma cadeira."
        if erros:
            raise ValidationError(erros)


class Sessao(models.Model):
    """Grupo atendido em uma mesa do salão."""

    mesa = models.ForeignKey(
        Mesa,
        on_delete=models.PROTECT,
        related_name="sessoes",
        verbose_name="mesa",
    )
    responsavel = models.CharField("jogador responsável", max_length=120)
    quantidade_pessoas = models.PositiveIntegerField("quantidade de pessoas")
    aberta_em = models.DateTimeField("aberta em", auto_now_add=True)
    encerrada_em = models.DateTimeField("encerrada em", null=True, blank=True)

    class Meta:
        ordering = ["-aberta_em"]
        verbose_name = "sessão"
        verbose_name_plural = "sessões"
        constraints = [
            models.UniqueConstraint(
                fields=["mesa"],
                condition=models.Q(encerrada_em__isnull=True),
                name="sessao_unica_aberta_por_mesa",
            ),
            models.CheckConstraint(
                condition=models.Q(quantidade_pessoas__gte=1),
                name="sessao_tem_ao_menos_uma_pessoa",
            ),
        ]

    def __str__(self):
        return f"Sessão da Mesa {self.mesa.numero}"

    def clean(self):
        erros = {}
        if self.quantidade_pessoas < 1:
            erros["quantidade_pessoas"] = "O grupo precisa ter ao menos uma pessoa."
        else:
            try:
                mesa = self.mesa
            except Mesa.DoesNotExist:
                mesa = None
            if mesa is not None and self.quantidade_pessoas > mesa.capacidade:
                erros["quantidade_pessoas"] = (
                    "A quantidade de pessoas excede a capacidade da mesa."
                )
            if mesa is not None and mesa.pk and self._mesa_ja_ocupada(mesa):
                erros["mesa"] = "Esta mesa já está ocupada."
        if erros:
            raise ValidationError(erros)

    def _mesa_ja_ocupada(self, mesa):
        abertas = Sessao.objects.filter(mesa=mesa, encerrada_em__isnull=True)
        if self.pk:
            abertas = abertas.exclude(pk=self.pk)
        return abertas.exists()

    def encerrar(self):
        if self.encerrada_em is None:
            self.encerrada_em = timezone.now()
            self.save(update_fields=["encerrada_em"])
