---
mode: agent
description: "Fase 2 · 2.3. Especifica o mapeamento origem → destino de uma tabela legada, coluna a coluna."
---
Use a skill [mapeamento-origem-destino](../skills/mapeamento-origem-destino/SKILL.md) e as referências [decomposição](../skills/mapeamento-origem-destino/references/decomposicao.md) e [conversões](../skills/mapeamento-origem-destino/references/conversoes.md).

Pré-requisito: gate 1 aprovado e confronto (2.2) feito para as entidades envolvidas.

Tabela: ${input:tabela}

Para cada coluna da ficha: destino (migra, descarta, histórico, dúvida), entidade e atributo do alvo revisado, transformação, de-para de códigos, validação e tratamento de inválido. Decomponha grupos repetidos e subtipos. Use o [modelo](../../modelos/especificacao-mapeamento.csv) e salve em `entregaveis/fase-2-definicao-solucao/2.3-mapeamento/`.
