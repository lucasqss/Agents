---
mode: agent
description: "Fase 1 · 1.2/1.5/1.6 · caminho manual (modelo forte, um módulo isolado). Para muitos módulos, use /ficha-modulo e /sintetizar-modulos. Analisa um programa COBOL: CRUD, colunas atualizadas juntas, regras, cálculos e constantes, com localização."
---
Use a skill [cobol-jcl-analise](../skills/cobol-jcl-analise/SKILL.md) e as referências [padrões de regra](../skills/cobol-jcl-analise/references/padroes-regra-cobol.md) e [SQL embutido](../skills/cobol-jcl-analise/references/db2-sql-embutido.md).

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Não use dados pessoais reais.

Programa: ${input:programa:nome do programa (abra o fonte ou cole o trecho)}

Preencha a [ficha do programa](../../modelos/ficha-programa.md). Toda afirmação cita parágrafo e linha. Programa grande: analise por seção e diga o que ainda falta.

Saídas:
- `entregaveis/fase-1-analise-legado/1.2-inventario/fichas-programa/<PROGRAMA>.md`
- linhas novas em `1.2-inventario/matriz-crud.csv` (modelo [matriz-crud](../../modelos/matriz-crud.csv))
- regras em `1.5-regras/catalogo-regras.csv` (modelo [catalogo-regras](../../modelos/catalogo-regras.csv)), origem CODIGO
- grupos de atualização em `1.6-dominios-as-is/evidencias/grupos-atualizacao.csv` (fonte = programa)
