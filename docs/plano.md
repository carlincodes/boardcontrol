# Plano do BoardControl

Luderia: o monitor opera o acervo e o salão; o jogador só consulta. Papéis são grupos do Django (`Monitor` e `Jogador`), criados por `preparar_dados`.

## Histórias

| História | Onde |
| --- | --- |
| Consultar o salão | `/` |
| Cadastrar jogo | `/jogos/novo/` |
| Cadastrar mesa | `/mesas/nova/` |
| Abrir sessão | `/sessoes/nova/` |
| Emprestar jogo | `/emprestimos/novo/` |
| Recusar sessão inválida | `Sessao.clean` |
| Recusar empréstimo sem cópia ou em manutenção | `Emprestimo.clean` |
| Recusar grupo fora da faixa do jogo | `Emprestimo.clean` |
| Devolver jogo | `/emprestimos/devolver/` |
| Encerrar sessão | `/sessoes/encerrar/` |
| Ver ocupação ao vivo | `/`, atualização a cada 10 segundos |
| Ranking do dia | `/ranking/` |

Nenhuma história da proposta ficou só no admin. O admin repete as mesmas regras para o monitor.

## Recusas

- Sessão: grupo vazio, grupo maior que a capacidade da mesa, ou mesa que já tem sessão aberta.
- Empréstimo: jogo em manutenção, sem cópia livre, ou grupo fora do mínimo e do máximo do jogo. Manutenção é avaliada antes da faixa de jogadores.
- Encerramento: a sessão permanece aberta enquanto existir empréstimo sem `devolvido_em`.

## Relatório

`luderia/ranking.py` conta todos os empréstimos de cada jogo, do maior para o menor, e conta as sessões cuja abertura cai no dia local (`America/Fortaleza`). A tela `/ranking/` é só do monitor. O comando `preparar_dados` grava um dia já encerrado (Lia, Catan duas vezes, Dixit uma vez) para o relatório não abrir vazio.
