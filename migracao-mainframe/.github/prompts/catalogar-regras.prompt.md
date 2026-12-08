---
mode: agent
description: "Fase 1 · 1.5. Cataloga regras do processo atual com origem, versão do contrato (V) e limitação do sistema (SIS)."
---
Use as skills [consorcio-bb-especialista](../skills/consorcio-bb-especialista/SKILL.md) (só as referências de regra: pagamento-liberacao, imoveis, moveis-servicos, contrato-clausulas-gerais, formularios; **não** use modelagem-dominio.md nesta fase), [consorcio-regulatorio](../skills/consorcio-regulatorio/SKILL.md) e [cobol-jcl-analise](../skills/cobol-jcl-analise/SKILL.md).

**Fase 1 (análise do legado): não abra `docs/fase-2-insumos/` e não use nomes do modelo-alvo.** Não use dados pessoais reais.

Fonte: ${input:fonte:questionário respondido, transcrição de workshop, ficha de programa…}

Para cada regra: condição, consequência, origem com referência, segmento/modalidade, V (com data de corte), SIS, confiança. Quando código, contrato, portal e prática divergirem, registre a divergência; não escolha. Use o [modelo](../../modelos/catalogo-regras.csv) e salve em `entregaveis/fase-1-analise-legado/1.5-regras/catalogo-regras.csv`.
