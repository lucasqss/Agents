---
mode: agent
description: "Fase 1 · 1.7 · camada 2 (Claude). Especifica o ciclo de vida de uma entidade do as-is: estados, transições ligadas a casos de uso e regras, diagrama de estados e conflitos com os dados."
---
Use a skill [requisitos-legado](../skills/requisitos-legado/SKILL.md) e as referências [ciclo de vida](../skills/requisitos-legado/references/ciclo-vida.md) e [plantuml](../skills/requisitos-legado/references/plantuml.md).

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes de estado.** Só contagens agregadas; nenhum dado pessoal real.

Entidade: ${input:entidade:entidade do modelo de domínio do as-is (1.6)}

## Entradas

- `1.6-dominios-as-is/modelo-dominio-as-is.md` (a entidade e onde ela mora: tabelas, DDMs);
- `1.2-inventario/`: fichas conferidas (seção "Mudanças de situação"), `resumo-mecanico.md` (atribuições e níveis 88), `matriz-crud.csv`, `layouts/`, `ddm-campos.csv`;
- `1.3-perfilamento/`: resultados do `08-estados.sql` (só contagens);
- `1.7-especificacao-as-is/catalogo-casos-uso.csv` e `casos-uso/`; `1.5-regras/catalogo-regras.csv`.

## Tarefas

1. Copie [o modelo](../../modelos/ciclo-vida-as-is.md) para `1.7-especificacao-as-is/ciclo-vida/<ENTIDADE>.md`.
2. **Onde o estado fica:** campos, domínio declarado, estado implícito (data preenchida, registro em outra tabela).
3. **Estados:** cada código com nome no negócio, significado, onde é declarado ou gravado `[OBJETO Lnnn]` e se aparece nos dados.
4. **Transições:** de, para, UC ou job, guarda (`RN-nnn`; crie a regra que faltar), onde grava. Transição sem UC = pergunta.
5. **Diagrama de estados** com `!pragma layout smetana`.
6. **Combinações vistas nos dados** e a transição que explica cada uma; **inconsistências** (estado nunca gravado, combinação sem explicação, transição só nos dados).
7. **Perguntas abertas.**

Rode o `conferir_especificacoes.py` (mesmos argumentos do `/especificar-caso-uso`) e corrija os erros. Responda com os estados, as transições sem explicação e as perguntas.
