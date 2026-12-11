---
mode: agent
description: "Fase 1 · 1.7 · camada 2 (Claude). Fecha a especificação de casos de uso do as-is: nome, fusão ou divisão de candidatos, fluxos, regras por ID, SIS e V, passos fora do sistema e diagrama de sequência."
---
Use a skill [requisitos-legado](../skills/requisitos-legado/SKILL.md) e a referência [casos de uso](../skills/requisitos-legado/references/casos-uso.md) (e [plantuml](../skills/requisitos-legado/references/plantuml.md) para o diagrama).

**Fase 1 (análise do legado): descreva o sistema atual como ele é. Não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Não use dados pessoais reais.

Escopo: ${input:escopo:UC-nn, lista de candidatos C-nnn ou um menu inteiro}

## Entradas

- `entregaveis/fase-1-analise-legado/1.7-especificacao-as-is/`: `catalogo-casos-uso.csv`, rascunhos em `casos-uso/`, `conferencia-especificacoes.md`.
- `1.2-inventario/`: `candidatos-casos-uso.csv`, `cadeias/`, `mapa-menus.md`, `fichas-modulo/` (só conferidas), `matriz-crud.csv`, `candidatos-integracoes.csv`.
- `1.5-regras/catalogo-regras.csv`, `1.4-processo-atual/` (event storming, linha do tempo, hotspots), `1.6-dominios-as-is/modelo-dominio-as-is.md`.

**Não abra o fonte inteiro.** Abra só o trecho de uma dúvida em `1.2-inventario/extracao/<OBJETO>/secoes/` e diga qual abriu.

## Tarefas

1. **Granularidade.** Para os candidatos do escopo, decida: um UC, fusão, divisão, navegação (submenu) ou descarte. Atualize o catálogo (`candidatos`, status `descartado` com o motivo em `observacao`).
2. **Nome e objetivo** no vocabulário do negócio (event storming, questionário) ou do legado.
3. **Fluxo principal** limpo: passos com significado para o ator; eventos técnicos agrupados; cada passo do sistema com `[OBJETO Lnnn]`; passos fora do sistema com a fonte.
4. **Alternativos e exceções** a partir de `IF`/`DECIDE`, `REINPUT`, teclas, `ON ERROR`, `BACKOUT`/`ROLLBACK`.
5. **Regras.** Cite `RN-nnn` do catálogo; crie no catálogo (origem `CODIGO`, localização `OBJETO [Lnnn]`) a regra que faltar. Marque **SIS** e **V**.
6. **Pré e pós-condições** com o estado da entidade (código e nome) e o que é desfeito na falha.
7. **Dados e integrações.** Tabelas e DDMs com operação e campos; integrações por `INT-nnn` (se o catálogo de integrações ainda não existe, rode antes `/catalogar-integracoes` ou deixe a pergunta).
8. **Diagrama de sequência** final (convenções da referência), com `autonumber` casando com os passos, unidade de trabalho e integrações visíveis.
9. **Perguntas abertas** para o negócio e para a TI, e status `rascunho` (o conferidor muda).

Depois, rode `python3 .github/skills/requisitos-legado/scripts/conferir_especificacoes.py legado entregaveis/fase-1-analise-legado/1.2-inventario entregaveis/fase-1-analise-legado/1.7-especificacao-as-is` e corrija os erros. Responda com os UCs fechados, as decisões de granularidade e as perguntas para a validação com o negócio.
