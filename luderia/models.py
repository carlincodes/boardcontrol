from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Jogo(models.Model):
    """Título do acervo da luderia."""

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

    @property
    def copias_disponiveis(self):
        if self.em_manutencao:
            return 0
        emprestadas = self.emprestimos.filter(devolvido_em__isnull=True).count()
        return max(0, self.quantidade_copias - emprestadas)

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
            if self.emprestimos.filter(devolvido_em__isnull=True).exists():
                raise ValidationError("Devolva os jogos antes de encerrar a sessão.")
            self.encerrada_em = timezone.now()
            self.save(update_fields=["encerrada_em"])


class Emprestimo(models.Model):
    """Uma cópia de jogo emprestada durante uma sessão."""

    sessao = models.ForeignKey(
        Sessao,
        on_delete=models.PROTECT,
        related_name="emprestimos",
        verbose_name="sessão",
    )
    jogo = models.ForeignKey(
        Jogo,
        on_delete=models.PROTECT,
        related_name="emprestimos",
        verbose_name="jogo",
    )
    emprestado_em = models.DateTimeField("emprestado em", auto_now_add=True)
    devolvido_em = models.DateTimeField("devolvido em", null=True, blank=True)

    class Meta:
        ordering = ["-emprestado_em"]
        verbose_name = "empréstimo"
        verbose_name_plural = "empréstimos"

    def __str__(self):
        return f"{self.jogo.nome} — Mesa {self.sessao.mesa.numero}"

    def clean(self):
        if self.devolvido_em is not None or not self.jogo_id:
            return

        erros = {}
        jogo = self.jogo

        if jogo.em_manutencao:
            erros["jogo"] = "Este jogo está incompleto ou em manutenção."
        else:
            emprestimos_ativos = jogo.emprestimos.filter(
                devolvido_em__isnull=True
            ).exclude(pk=self.pk)
            if emprestimos_ativos.count() >= jogo.quantidade_copias:
                erros["jogo"] = "Não há cópias disponíveis deste jogo."

        if self.sessao_id:
            if self.sessao.encerrada_em is not None:
                erros["sessao"] = "A sessão já foi encerrada."
            quantidade = self.sessao.quantidade_pessoas
            if quantidade < jogo.minimo_jogadores or quantidade > jogo.maximo_jogadores:
                erros.setdefault(
                    "jogo", "O jogo não é compatível com o tamanho do grupo."
                )

        if erros:
            raise ValidationError(erros)

    def devolver(self):
        if self.devolvido_em is None:
            self.devolvido_em = timezone.now()
            self.save(update_fields=["devolvido_em"])
