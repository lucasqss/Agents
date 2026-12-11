---
mode: agent
description: "Fase 1 · 1.2/1.5/1.6 · camada 2 (Claude). Analisa fichas conferidas e a extração mecânica: grupos de atualização, regras e perguntas, sem ler o COBOL inteiro."
---
Use as skills [cobol-jcl-analise](../skills/cobol-jcl-analise/SKILL.md) (seção "Fluxo em camadas" e a referência [padrões de regra](../skills/cobol-jcl-analise/references/padroes-regra-cobol.md)) e [dominios-as-is](../skills/dominios-as-is/SKILL.md) (passos 1 a 3, evidência E1).

**Fase 1 (análise do legado): não consulte o modelo-alvo, onde quer que esteja, e não use seus nomes.** Não use dados pessoais reais.

Escopo: ${input:escopo:tabela, job ou lista de módulos}

## Entradas (em `entregaveis/fase-1-analise-legado/1.2-inventario/`)

- `fila-modulos.csv`: use só módulos com status `conferida`. Liste os do escopo que não estão conferidos e siga sem eles.
- `fichas-modulo/<MODULO>.md` e `extracao/<MODULO>/resumo-mecanico.md` de cada módulo do escopo.
- `matriz-crud.csv`, `cadeia-jobs.md`, `jobs/`, `layouts/`, `inventario-extracao.md`.
- Se houver, `conferencia/comparacao-<MODULO>.md` (diferenças entre dois modelos): resolva cada diferença.

**Não abra o fonte COBOL inteiro.** Abra só o trecho `[Lnnn]` de uma dúvida específica, em `extracao/<MODULO>/secoes/`, e diga qual abriu.

## Tarefas

1. **Unidades de trabalho.** Com os marcos (COMMIT, SYNCPOINT, RETURN), o grafo de PERFORM e a cadeia de jobs, diga o que é gravado junto por **registro de entrada** (batch: COMMIT em laço é checkpoint) ou por transação (CICS).
2. **Grupos de atualização (E1).** Uma linha por coluna gravada em [grupos-atualizacao.csv](../../modelos/grupos-atualizacao.csv), com `fonte = programa`, a instrução e a unidade de trabalho.
3. **Regras.** Para cada condição e mudança de situação das fichas: separe regra de negócio, controle técnico e SIS (limitação do sistema). Uma linha por regra de negócio em [catalogo-regras.csv](../../modelos/catalogo-regras.csv), com ID `RN-nnn` (próximo livre), origem `CODIGO`, localização `MODULO [Lnnn]`. Constante de negócio vira candidata a parâmetro; marque **V** se puder variar pela versão do contrato.
4. **Ciclo de vida observado.** Valores de situação, quem grava cada um e em que condição (sem nomes do alvo).
5. **Perguntas e hotspots** em [hotspots.csv](../../modelos/hotspots.csv): significado de código, dependência não encontrada, conflito entre módulos.

## Saídas

- `1.6-dominios-as-is/evidencias/grupos-atualizacao.csv` (acrescente; não apague linhas de outras fontes);
- `1.5-regras/catalogo-regras.csv` (acrescente);
- `1.2-inventario/sintese-<ESCOPO>.md`: unidades de trabalho, ciclo de vida observado, conflitos e trechos abertos;
- hotspots em `1.4-processo-atual/hotspots.csv` (acrescente, com fonte = código).
