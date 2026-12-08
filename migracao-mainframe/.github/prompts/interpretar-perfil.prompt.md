---
mode: agent
description: "Fase 1 · 1.3. Interpreta resultados agregados do perfilamento em achados, hipóteses e perguntas."
---
Use a skill [db2-perfilamento](../skills/db2-perfilamento/SKILL.md), protocolo B.

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Não use dados pessoais reais. Se o resultado colado tiver valores pessoais, pare e peça a versão agregada.

Resultado: ${input:resultado:arquivo exportado ou resultado colado, e de qual script}

Produza: achados (com evidência), hipóteses (com confiança), perguntas ao negócio ou ao DBA (com números), e as atualizações para a [ficha por coluna](../../modelos/ficha-coluna.csv). Acrescente as anomalias ao [relatório de qualidade](../../modelos/relatorio-qualidade.md) em `entregaveis/fase-1-analise-legado/1.3-perfilamento/`.
