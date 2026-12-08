---
mode: agent
description: "Fase 2 · 2.3. Monta a matriz de estados legado → destino, com ação na virada para pedidos em andamento."
---
Use a skill [mapeamento-origem-destino](../skills/mapeamento-origem-destino/SKILL.md) e a referência [matriz de estados](../skills/mapeamento-origem-destino/references/matriz-estados.md).

Pré-requisito: gate 1 aprovado e modelo-alvo revisado fornecido pelo usuário. Sem ele, pare e peça. Não compare o as-is com o alvo.

Entradas: combinações de `08-estados.sql` (com quantidades), ciclo de vida do as-is, estados e guardas do alvo revisado (${input:alvo:caminho do modelo-alvo revisado}).

Escopo: ${input:escopo:tabela ou segmento}

Uma linha por combinação com registros, no [modelo](../../modelos/matriz-estados.csv). Toda combinação com pedidos em andamento precisa de ação na virada. Combinações que o alvo revisado não representa viram hotspot "não cabe no alvo revisado". Salve em `entregaveis/fase-2-definicao-solucao/2.3-mapeamento/matriz-estados.csv`.
