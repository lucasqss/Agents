---
mode: agent
description: "Fase 1 · 1.6. Consolida as evidências de QUAIS COLUNAS SÃO ATUALIZADAS JUNTAS (código, snapshots, preenchimento, estados)."
---
Use a skill [dominios-as-is](../skills/dominios-as-is/SKILL.md), passos 1 a 3, e a referência [evidências](../skills/dominios-as-is/references/evidencias.md).

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Não use dados pessoais reais.

Tabela: ${input:tabela}

1. Junte E1 (grupos do código: `1.6-dominios-as-is/evidencias/grupos-atualizacao.csv` gerado pelo `/sintetizar-modulos`, ou as fichas de programa), E2 (`10-mudanca-conjunta.sql`), E3 (`06-coocorrencia.sql`), E4 (`07`, `11`), E5 e E6 numa linha por coluna, no [modelo](../../modelos/grupos-atualizacao.csv).
2. Forme os grupos candidatos e dê a força de cada um.
3. Liste os conflitos entre evidências, com a explicação provável e a pergunta.
4. Diga quais evidências faltam e como obtê-las.

Salve em `entregaveis/fase-1-analise-legado/1.6-dominios-as-is/grupos-atualizacao.csv` e um resumo em `grupos-atualizacao.md`.
