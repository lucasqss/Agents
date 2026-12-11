---
mode: agent
description: "Fase 1 · 1.7 · camada 2 (Claude). Classifica os candidatos a integração do legado (arquivos, MQ, CICS, FTP/NDM, CALL externo) e monta o catálogo de integrações ligado aos casos de uso."
---
Use a skill [requisitos-legado](../skills/requisitos-legado/SKILL.md).

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Só código, layouts e nomes de dataset; nenhum dado real.

## Entradas

- `1.2-inventario/candidatos-integracoes.csv` (`I-nnn`), `jobs.json`, `jobs/`, `cadeia-jobs.md`, `layouts/`, `cadeias/`;
- `1.7-especificacao-as-is/catalogo-casos-uso.csv` e `casos-uso/`;
- `1.4-processo-atual/` (sistemas citados no event storming), `1.1-escopo/` (sistemas vizinhos).

## Tarefas

1. Copie [o modelo](../../modelos/catalogo-integracoes.csv) para `1.7-especificacao-as-is/catalogo-integracoes.csv` se ainda não existe.
2. Para cada `I-nnn`, decida: integração real (direção, meio, parceiro provável), falso positivo (arquivo temporário de outro job que não foi recebido, utilitário interno) ou pergunta. A direção com `?` do script é palpite: confirme pelo `DISP` e pelos programas.
3. Uma linha por integração real (`INT-nnn`), juntando candidatos do mesmo fluxo (arquivo gerado e o step que o transmite). Layout: copybook ou campos; frequência: do job ou do agendador. Falso positivo vai numa linha `descartado` com o motivo.
4. Ligue cada integração aos casos de uso (`casos_uso`) e acrescente o `INT-nnn` nos UCs (seção Integrações e diagrama).
5. Perguntas: dono do sistema parceiro, layout oficial, contingência, volume.

Rode o `conferir_especificacoes.py` (mesmos argumentos do `/especificar-caso-uso`): todo `I-nnn` precisa estar em alguma linha. Responda com o número de integrações por meio e direção e as perguntas.
