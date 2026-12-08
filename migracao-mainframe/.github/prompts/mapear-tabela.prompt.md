---
mode: agent
description: "Fase 2 · 2.3. Especifica o mapeamento origem → destino de uma tabela legada, coluna a coluna."
---
Use a skill [mapeamento-origem-destino](../skills/mapeamento-origem-destino/SKILL.md) e as referências [decomposição](../skills/mapeamento-origem-destino/references/decomposicao.md) e [conversões](../skills/mapeamento-origem-destino/references/conversoes.md).

Pré-requisito: gate 1 aprovado e modelo-alvo revisado fornecido pelo usuário (em `entregaveis/fase-2-definicao-solucao/2.2-confronto/` ou no caminho que ele indicar). Sem ele, pare e peça. Não compare o as-is com o alvo nem proponha mudanças no alvo: o que não couber vira hotspot.

Alvo revisado: ${input:alvo:caminho do modelo-alvo revisado}

Tabela: ${input:tabela}

Para cada coluna da ficha: destino (migra, descarta, histórico, dúvida), entidade e atributo do alvo revisado, transformação, de-para de códigos, validação e tratamento de inválido. Decomponha grupos repetidos e subtipos. Use o [modelo](../../modelos/especificacao-mapeamento.csv) e salve em `entregaveis/fase-2-definicao-solucao/2.3-mapeamento/`.
