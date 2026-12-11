---
mode: agent
description: "Fase 1 · 1.7 · camada 2 (Claude). Escreve a visão geral do sistema atual: propósito, atores, sistemas vizinhos, diagrama de contexto, mapa de funcionalidades e tecnologias encontradas."
---
Use a skill [requisitos-legado](../skills/requisitos-legado/SKILL.md) e a referência [plantuml](../skills/requisitos-legado/references/plantuml.md).

**Fase 1 (análise do legado): descreva o sistema atual. Não é o documento de visão do produto novo: não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.**

## Entradas

- `1.7-especificacao-as-is/`: `catalogo-casos-uso.csv`, `catalogo-integracoes.csv`, `ciclo-vida/`;
- `1.2-inventario/`: `mapa-menus.md`, `visao-mecanica.md`, `fila-modulos.csv` (tecnologias), `inventario-natural.md`, `inventario-extracao.md`;
- `1.1-escopo/`, `1.4-processo-atual/`.

## Tarefas

Copie [o modelo](../../modelos/visao-geral-as-is.md) para `1.7-especificacao-as-is/visao-geral-as-is.md` e preencha:

1. **Propósito** em poucas frases, no vocabulário do negócio.
2. **Atores** com os UCs de cada um.
3. **Sistemas vizinhos e integrações** (do catálogo), com o **diagrama de contexto**.
4. **Mapa de funcionalidades:** a árvore de menus, transações e jobs, cada folha com o UC (ou "descartado: motivo").
5. **Tecnologias encontradas** e como cada uma foi analisada.
6. **Ciclos de vida** (links) e **não analisado** (sem fonte, não alcançado, sem extrator).
7. **Perguntas abertas.**

Rode o `conferir_especificacoes.py` (mesmos argumentos do `/especificar-caso-uso`) e corrija os erros.
