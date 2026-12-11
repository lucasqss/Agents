---
mode: agent
description: "Fase 1 · 1.5. Cataloga regras do processo atual com origem, versão do contrato (V) e limitação do sistema (SIS)."
---
Use as skills [consorcio-bb-especialista](../skills/consorcio-bb-especialista/SKILL.md) (só as referências de regra: pagamento-liberacao, imoveis, moveis-servicos, contrato-clausulas-gerais, formularios; **não** use modelagem-dominio.md nesta fase), [consorcio-regulatorio](../skills/consorcio-regulatorio/SKILL.md) e [cobol-jcl-analise](../skills/cobol-jcl-analise/SKILL.md).

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Não use dados pessoais reais.

Fonte: ${input:fonte:questionário respondido, transcrição de workshop, ficha de programa…}

Para regras do código com muitos módulos, use `/sintetizar-modulos`, que já grava no catálogo a partir das fichas conferidas. Aqui, não abra o COBOL inteiro: use as fichas de `1.2-inventario/fichas-modulo/` e o `resumo-mecanico.md`.

Para cada regra: condição, consequência, origem com referência, segmento/modalidade, V (com data de corte), SIS, confiança. Quando código, contrato, portal e prática divergirem, registre a divergência; não escolha. Cada regra tem ID `RN-nnn` (três dígitos, sequencial, nunca reaproveitado): os casos de uso e os ciclos de vida da subfase 1.7 citam a regra por esse ID. Use o [modelo](../../modelos/catalogo-regras.csv) e salve em `entregaveis/fase-1-analise-legado/1.5-regras/catalogo-regras.csv`.
