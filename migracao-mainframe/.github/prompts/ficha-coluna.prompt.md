---
mode: agent
description: "Fase 1 · 1.3. Consolida a ficha por coluna de uma tabela com todas as fontes disponíveis."
---
Use as skills [db2-perfilamento](../skills/db2-perfilamento/SKILL.md) e [cobol-jcl-analise](../skills/cobol-jcl-analise/SKILL.md).

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Não use dados pessoais reais.

Tabela: ${input:tabela}

Para cada coluna, preencha o [modelo](../../modelos/ficha-coluna.csv) juntando: catálogo/copybook (descrição, tipo, níveis 88), perfil (04 a 11), programas que gravam (matriz CRUD) e respostas do negócio já registradas. Coluna sem significado comprovado fica com situação "duvida" e uma pergunta. Salve em `entregaveis/fase-1-analise-legado/1.3-perfilamento/ficha-coluna.csv`.
