---
mode: agent
description: "Fase 1 · 1.3. Adapta os scripts SQL de perfilamento (01 a 11) para uma tabela real."
---
Use a skill [db2-perfilamento](../skills/db2-perfilamento/SKILL.md), protocolo A.

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Não use dados pessoais reais.

Tabela: ${input:tabela:nome da tabela e onde está o DDL/catálogo}

1. A partir do DDL ou do resultado de `01-catalogo-db2.sql`, identifique chave, data de criação, situação, modalidade e colunas sensíveis. Pergunte o que não for possível identificar.
2. Gere cópias dos scripts 02 a 11 com os nomes reais em `entregaveis/fase-1-analise-legado/1.3-perfilamento/scripts/<tabela>/`, sem alterar a lógica.
3. Liste os marcadores trocados e as convenções de vazio a confirmar com o DBA.
4. Lembre: os scripts rodam no ambiente autorizado; só resultados agregados voltam.
