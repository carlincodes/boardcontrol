# BoardControl

Sistema da luderia do IFPB para o monitor controlar o acervo, as mesas e os empréstimos de jogos de tabuleiro. O jogador consulta o salão. O monitor cadastra, abre sessão, empresta, devolve, encerra e vê o ranking do dia.

Trabalho final de RAD 2026.2. A proposta está no documento da disciplina no Google Classroom (não há URL pública). O resumo do que foi entregue está em [docs/plano.md](docs/plano.md).

## Equipe

- Carlos Silvio Romano da Silva — [carlincodes](https://github.com/carlincodes)
- Matheus Barbosa Firmino de Souza — [themattery](https://github.com/themattery)

## Como subir

Docker, em uma máquina limpa, a partir da raiz do repositório:

```bash
docker compose up --build
```

A aplicação fica em `http://localhost:8000`. O contêiner aplica as migrações e carrega os dados iniciais antes de subir o servidor.

Sem Docker, com [uv](https://docs.astral.sh/uv/) e Python 3.12:

```bash
uv sync --locked
uv run manage.py migrate
uv run manage.py preparar_dados
uv run manage.py runserver
```

`preparar_dados` pode rodar de novo: não duplica contas, jogos, mesas nem o cenário do dia.

## Contas de demonstração

| Usuário | Senha | Papel |
| --- | --- | --- |
| monitor | monitor123 | Monitor (staff e superusuário) |
| jogador | jogador123 | Jogador |

## Dados iniciais

Jogos: Catan (3–4, 2 cópias), Dixit (3–6, 1 cópia), Xadrez (2–2, 3 cópias) e Carcassonne (2–5, 1 cópia). Nenhum começa em manutenção. Mesas 1, 2 e 3 com 4, 6 e 2 lugares. Uma sessão de hoje, já encerrada, da responsável Lia na mesa 2, com dois empréstimos de Catan e um de Dixit já devolvidos. O ranking abre com esses números.

## O que o sistema faz

As dez histórias da proposta estão nas telas. As três recusas ficam nos modelos e voltam como erro de validação na tela e no admin:

1. Sessão sem grupo, grupo maior que a mesa, ou segunda sessão aberta na mesma mesa (`Sessao.clean`).
2. Empréstimo de jogo em manutenção ou sem cópia livre (`Emprestimo.clean`).
3. Grupo fora do mínimo ou do máximo do jogo (`Emprestimo.clean`).

A sessão só encerra depois que todos os jogos daquela sessão foram devolvidos.

## Histórias para demonstrar

1. Filtrar o salão por número de pessoas e por disponibilidade.
2. Abrir uma sessão e ver a mesa ocupada; tentar ocupar a mesma mesa de novo.
3. Marcar um jogo como em manutenção e tentar emprestá-lo; emprestar um jogo cujo grupo não cabe.
4. Ver as cópias ao vivo no salão, devolver e encerrar.
5. Abrir o ranking: Catan à frente de Dixit e uma sessão realizada hoje.

## Testes e cobertura

```bash
uv run manage.py test --shuffle
uv run coverage run manage.py test
uv run coverage report
```

Testes de unidade em `luderia/tests/unit` e de integração em `luderia/tests/integration`. O `pyproject.toml` exige no mínimo 95% de cobertura, com a lista de omissão da disciplina. A suíte atual tem 72 testes e fica em 98% de cobertura.

## Commits e esteira

Mensagens no padrão Conventional Commits, com os tipos `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore` e `revert`. O hook e o GitHub Actions usam `conventional-pre-commit --strict`: um merge commit comum não passa. Em pull request, o script `scripts/validar_commits.sh` olha os commits da branch. Se a mensagem de um commit antigo estiver fora do padrão, use squash ou rebase antes de abrir o PR. O commit `Initial commit`, se ainda existir no histórico remoto, não segue o padrão e precisa ser reescrito ou isolado fora do intervalo que a esteira valida.

A esteira (`.github/workflows/ci.yml`) sincroniza o lock, roda o pre-commit, valida as mensagens e executa os testes com cobertura. Consulte o [GitHub Actions](https://github.com/carlincodes/boardcontrol/actions) para ver o resultado das execuções e o histórico do repositório para conferir os selos de assinatura dos commits. O projeto sobe localmente com `docker compose up --build` e fica disponível em `http://localhost:8000`.
