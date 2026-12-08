---
mode: agent
description: "Fase 2 · 2.3. Monta a matriz de estados legado → destino, com ação na virada para pedidos em andamento."
---
Use a skill [mapeamento-origem-destino](../skills/mapeamento-origem-destino/SKILL.md) e a referência [matriz de estados](../skills/mapeamento-origem-destino/references/matriz-estados.md).

Entradas: combinações de `08-estados.sql` (com quantidades), ciclo de vida do as-is, estados e guardas do alvo revisado.

Escopo: ${input:escopo:tabela ou segmento}

Uma linha por combinação com registros, no [modelo](../../modelos/matriz-estados.csv). Toda combinação com pedidos em andamento precisa de ação na virada. Combinações que o alvo não representa voltam para a 2.2 ou viram hotspot. Salve em `entregaveis/fase-2-definicao-solucao/2.3-mapeamento/matriz-estados.csv`.
