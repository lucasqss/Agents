---
mode: agent
description: "Fase 2 · 2.2. Confronta o modelo do as-is com o modelo-alvo e propõe revisões do alvo."
---
Use a skill [mapeamento-origem-destino](../skills/mapeamento-origem-destino/SKILL.md), seção 2.2, e a referência [confronto](../skills/mapeamento-origem-destino/references/confronto-as-is-alvo.md).

Antes de começar, confirme que existe a ata do gate 1 aprovada em `entregaveis/fase-1-analise-legado/gate-1/`. Se não existir, pare.

Entradas: `entregaveis/fase-1-analise-legado/1.6-dominios-as-is/modelo-dominio-as-is.md` e `docs/fase-2-insumos/modelo-alvo-v3/`.

Escopo: ${input:escopo:domínio ou entidades}

Preencha o [modelo](../../modelos/confronto-as-is-alvo.csv). Para cada divergência, proponha: alterar o alvo, contorno do legado (SIS) ou hotspot, com a evidência do legado. Não altere o alvo sem decisão registrada. Salve em `entregaveis/fase-2-definicao-solucao/2.2-confronto/`.
