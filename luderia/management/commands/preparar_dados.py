from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from luderia.models import Emprestimo, Jogo, Mesa, Sessao

JOGOS = (
    {
        "nome": "Catan",
        "minimo_jogadores": 3,
        "maximo_jogadores": 4,
        "idade_minima": 10,
        "quantidade_copias": 2,
        "em_manutencao": False,
    },
    {
        "nome": "Dixit",
        "minimo_jogadores": 3,
        "maximo_jogadores": 6,
        "idade_minima": 8,
        "quantidade_copias": 1,
        "em_manutencao": False,
    },
    {
        "nome": "Xadrez",
        "minimo_jogadores": 2,
        "maximo_jogadores": 2,
        "idade_minima": 6,
        "quantidade_copias": 3,
        "em_manutencao": False,
    },
    {
        "nome": "Carcassonne",
        "minimo_jogadores": 2,
        "maximo_jogadores": 5,
        "idade_minima": 7,
        "quantidade_copias": 1,
        "em_manutencao": False,
    },
)

MESAS = (
    {"numero": 1, "capacidade": 4},
    {"numero": 2, "capacidade": 6},
    {"numero": 3, "capacidade": 2},
)


class Command(BaseCommand):
    help = "Cria as contas de teste, os jogos e as mesas iniciais."

    def handle(self, *args, **options):
        grupo_monitor, _ = Group.objects.get_or_create(name="Monitor")
        grupo_jogador, _ = Group.objects.get_or_create(name="Jogador")
        monitor = self._usuario("monitor", "monitor123", staff=True)
        jogador = self._usuario("jogador", "jogador123", staff=False)
        monitor.groups.add(grupo_monitor)
        jogador.groups.add(grupo_jogador)

        for dados in JOGOS:
            nome = dados["nome"]
            Jogo.objects.update_or_create(
                nome=nome,
                defaults={
                    campo: valor for campo, valor in dados.items() if campo != "nome"
                },
            )
        for dados in MESAS:
            Mesa.objects.update_or_create(
                numero=dados["numero"],
                defaults={"capacidade": dados["capacidade"]},
            )
        self._cenario_do_dia()
        self.stdout.write(self.style.SUCCESS("Dados iniciais do BoardControl prontos."))

    def _usuario(self, username, senha, *, staff):
        usuario, _ = User.objects.get_or_create(username=username)
        usuario.email = f"{username}@boardcontrol.local"
        usuario.is_staff = staff
        usuario.is_superuser = staff
        usuario.set_password(senha)
        usuario.save()
        return usuario

    def _cenario_do_dia(self):
        if Sessao.objects.filter(responsavel="Lia").exists():
            return
        sessao = Sessao.objects.create(
            mesa=Mesa.objects.get(numero=2),
            responsavel="Lia",
            quantidade_pessoas=4,
        )
        for nome in ("Catan", "Catan", "Dixit"):
            emprestimo = Emprestimo(sessao=sessao, jogo=Jogo.objects.get(nome=nome))
            emprestimo.full_clean()
            emprestimo.save()
        for emprestimo in sessao.emprestimos.all():
            emprestimo.devolver()
        sessao.encerrar()
