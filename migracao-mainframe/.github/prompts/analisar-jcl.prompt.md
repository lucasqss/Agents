---
mode: agent
description: "Fase 1 · 1.2 · caminho manual. O extrair_cobol.py já gera jobs/ e cadeia-jobs.md; use este prompt só para interpretar um JCL. Analisa um JCL: steps, programas, datasets, parâmetros, condições e cadeia de jobs."
---
Use a skill [cobol-jcl-analise](../skills/cobol-jcl-analise/SKILL.md) e a referência [jcl](../skills/cobol-jcl-analise/references/jcl.md).

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Não use dados pessoais reais.

Job: ${input:job:nome do job (abra o JCL ou cole)}

1. Liste os steps em ordem, com programa real (inclusive o de `RUN PROGRAM` em IKJEFT01), datasets de entrada e saída e disposição.
2. Transcreva os parâmetros de SYSIN e os filtros de SORT (INCLUDE/OMIT) como possíveis regras.
3. Indique de que jobs vêm os arquivos lidos e para quais vão os gravados, se souber; senão, pergunte.
4. Pergunte a frequência ao agendamento se ela não estiver no material.

Salve em `entregaveis/fase-1-analise-legado/1.2-inventario/jobs/<JOB>.md` e atualize o [inventário](../../modelos/inventario-fontes.md).
