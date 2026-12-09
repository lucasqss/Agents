---
mode: agent
description: "Fase 1 · 1.2 · caminho manual. O extrair_cobol.py já gera o layout em layouts/; use este prompt só para interpretar um copybook. Analisa um copybook COBOL: layout, tipos, COMP-3, REDEFINES, OCCURS e níveis 88."
---
Use a skill [cobol-jcl-analise](../skills/cobol-jcl-analise/SKILL.md) e a referência [copybook](../skills/cobol-jcl-analise/references/copybook.md).

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Não use dados pessoais reais.

Copybook: ${input:copybook:nome do copybook ou cole o conteúdo}

1. Monte a tabela de campos (nível, campo, PIC, uso, bytes, posição, observação).
2. Liste todos os níveis 88 como domínio de códigos.
3. Explique cada REDEFINES (qual campo decide a visão, se estiver no material) e cada OCCURS (máximo, contador).
4. Registre tipo, sinal, escala implícita e formato de data dos campos numéricos e de data.
5. Liste perguntas e dependências não analisadas.

Salve em `entregaveis/fase-1-analise-legado/1.2-inventario/layouts/<COPYBOOK>.md`.
