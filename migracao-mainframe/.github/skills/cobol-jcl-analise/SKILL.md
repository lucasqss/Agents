---
name: cobol-jcl-analise
description: "Análise de código legado de mainframe (Fase 1, análise do legado): copybooks COBOL, programas COBOL com SQL embutido (Db2) e JCL. Use para entender layouts (PIC, COMP-3, REDEFINES, OCCURS, níveis 88), montar a matriz CRUD programa × tabela × coluna, descobrir quais colunas cada programa ATUALIZA JUNTAS na mesma instrução ou unidade de trabalho, extrair regras de negócio, cálculos e valores padrão com localização no código, e mapear a cadeia de jobs. Não usa o modelo-alvo."
---

# Análise de COBOL, copybooks e JCL

Boa parte da regra de negócio do legado não está nos dados: está nos programas. Esta skill extrai, com localização exata no código, o que cada programa lê, grava, decide e calcula. É a subfase **1.2** (inventário técnico) e fornece regras para a **1.5** e evidências de atualização conjunta para a **1.6**.

## Regras obrigatórias

1. **Fase 1 é cega ao modelo-alvo.** Não consulte o modelo-alvo, onde quer que esteja, e não traduza nada para nomes do modelo novo. Use os nomes do código; hipóteses de significado usam o vocabulário do negócio.
2. **Só o que está no código.** Toda afirmação cita programa, parágrafo/seção e linha. O que não estiver no trecho recebido é **pergunta**, não conclusão. Se um `COPY`, `CALL` ou `PERFORM` aponta para algo que você não recebeu, liste como "dependência não analisada".
3. **Dados sensíveis.** Analise código e layout, nunca arquivos de dados com valores reais.
4. **Regra ≠ validação técnica.** Separe regra de negócio (ex.: "só paga se parcelas em dia") de controle técnico (ex.: tratamento de `SQLCODE`, checkpoint). Marque com **SIS** a regra que existe por limitação do sistema (ex.: "máximo 5 pagamentos porque o layout tem `OCCURS 5`").

## Fluxo em camadas (padrão para muitos módulos)

Com muitos módulos e modelos de capacidades diferentes, divida o trabalho em três camadas. O modelo forte (Claude) **não lê o COBOL inteiro**: lê fichas curtas e conferidas.

| Camada | Quem faz | O quê | Como |
|---|---|---|---|
| 0. Extração mecânica | script Python, sem LLM | Parágrafos com linhas, PERFORM/CALL/COPY, todo o SQL com tabela, colunas e operação (matriz CRUD), COMMIT/SYNCPOINT, MOVE de literal, níveis 88, constantes, condições e cálculos copiados; layout de copybook com bytes e posições; steps e cadeia de JCL; colunas do DDL | `python3 .github/skills/cobol-jcl-analise/scripts/extrair_cobol.py legado entregaveis/fase-1-analise-legado/1.2-inventario` |
| 1. Ficha por módulo | modelo menor (DeepSeek, Qwen) | Ficha **extrativa**: o que cada parágrafo faz, com trechos copiados e a linha citada; mudanças de situação; constantes; dúvidas. Sem interpretar | `/ficha-modulo`, um módulo por chat; `/ficha-copybook-jcl` para o que o script não reconheceu |
| 1b. Conferência | script Python, sem LLM | Toda citação existe, todo trecho copiado está na linha citada, toda linha cai dentro do parágrafo, todo parágrafo foi coberto, toda tabela/coluna existe. Marca `conferida` ou `refazer` na fila | `python3 .github/skills/cobol-jcl-analise/scripts/conferir_fichas.py legado entregaveis/fase-1-analise-legado/1.2-inventario` |
| 2. Análise | Claude | Unidades de trabalho, grupos de atualização (E1), regra de negócio × técnica × SIS, V, ciclo de vida observado, perguntas | `/sintetizar-modulos` por tabela, job ou conjunto de módulos |

Detalhes:
- **Pastas:** fontes em `legado/cobol/`, `legado/copybooks/`, `legado/jcl/`, `legado/ddl/` (texto, já convertido de EBCDIC). Saídas em `1.2-inventario/`: `extracao/<MODULO>/` (resumo mecânico, CRUD, `secoes/` com a linha original), `fichas-modulo/`, `fila-modulos.csv`, `matriz-crud.csv`, `layouts/`, `jobs/`, `cadeia-jobs.md`, `ddl-colunas.csv`, `inventario-extracao.md`, `conferencia-fichas.md`.
- **Fila:** `fila-modulos.csv` guarda o status de cada módulo (`pendente` → `conferida` ou `refazer`). Rodar a extração de novo preserva o status; se o fonte mudou, o módulo volta a `pendente`.
- **Dupla leitura (opcional):** rode `/ficha-modulo` com o segundo modelo e salve como `fichas-modulo/<MODULO>.<sufixo>.md`; `conferir_fichas.py … --comparar <sufixo>` lista as diferenças em `conferencia/`, para o Claude resolver.
- **Testes:** `python3 .github/skills/cobol-jcl-analise/scripts/testes/testar.py` roda tudo sobre fontes sintéticos.
- **Limites do script:** parsing por linhas e expressões regulares. PROCs de JCL não são expandidas, `COPY REPLACING` não é aplicado, SQL dinâmico não é resolvido. Tudo isso aparece em "Não reconhecido" ou em "Dependências não encontradas".

**Natural, outras tecnologias e especificação:** objetos Natural (Adabas e Natural SQL) e tecnologias sem extrator próprio são extraídos pelos scripts da skill [requisitos-legado](../requisitos-legado/SKILL.md), no mesmo formato (fila, `meta.json`, `crud.csv`, `secoes/`), e as fichas e a conferência funcionam igual. Para transformar a análise em casos de uso, ciclo de vida, integrações e diagramas de sequência do as-is (subfase 1.7), use essa skill.

O protocolo abaixo (A, B, C) continua valendo como **caminho manual**, para um módulo isolado analisado direto por um modelo forte, e como referência do que a camada 2 deve concluir.

## Protocolo

### A. Copybook

Leia `references/copybook.md`. Para cada campo, preencha uma linha:

| Nível | Campo | PIC | Uso | Bytes | Posição | Observação |
|---|---|---|---|---|---|---|

E destaque:
- **Níveis 88**: viram o domínio de valores do campo ("`88 SIT-PAGO VALUE '4'`" → código 4 = pago). Copie todos para o catálogo de códigos.
- **`REDEFINES`**: a mesma área com dois significados. Quase sempre há um campo que decide qual vale (tipo de registro, modalidade). Ache o campo e registre a regra.
- **`OCCURS`**: grupo repetido. Registre o máximo e o campo contador (`DEPENDING ON`).
- **`COMP-3`, `COMP`, `PIC S9(n)V99`**: tipo, sinal e escala implícita, necessários para converter na extração.
- `FILLER` grandes: espaço reservado ou campo desativado.

### B. Programa COBOL

Leia `references/padroes-regra-cobol.md` e `references/db2-sql-embutido.md`. Produza a **ficha do programa** (`modelos/ficha-programa.md`):

1. **Identificação**: `PROGRAM-ID`, propósito provável (com base nos comentários e no fluxo), batch ou online (CICS).
2. **Entradas e saídas**: arquivos (`SELECT … ASSIGN`), tabelas (`EXEC SQL`), `CALL`s, mapas CICS.
3. **Matriz CRUD**: uma linha por (tabela, coluna, operação C/R/U/D, parágrafo, linha). Modelo: `modelos/matriz-crud.csv`.
4. **Grupos de atualização no código**: para cada `INSERT` e cada `UPDATE … SET`, liste as colunas gravadas **juntas**. Depois, junte as instruções executadas na **mesma unidade de trabalho** (entre dois `COMMIT`, ou na mesma transação CICS). Cada grupo vira uma linha em `modelos/grupos-atualizacao.csv` com `fonte = programa`.
5. **Regras de negócio**: cada `IF`/`EVALUATE` que decide algo de negócio vira uma linha em `modelos/catalogo-regras.csv`, com condição, consequência, localização e origem `CODIGO`. Inclua mudanças de situação (`MOVE 'x' TO CD-SIT`): elas descrevem o ciclo de vida.
6. **Cálculos**: `COMPUTE`, `ADD`, `MULTIPLY`… com a fórmula em linguagem natural e a localização.
7. **Valores padrão e constantes**: `MOVE` de literal para coluna gravada; `VALUE` em `WORKING-STORAGE` usados em regra (prazos, percentuais, limites). Constante de negócio no código é candidata a parâmetro: registre.
8. **Dependências não analisadas** e **perguntas**.

Programas grandes: peça um trecho por vez (`PROCEDURE DIVISION` por seção) e acumule a ficha. Não resuma o que não leu.

### C. JCL

Leia `references/jcl.md`. Para cada job: steps em ordem, programa (`EXEC PGM=`), datasets de entrada e saída (`DD`, `DISP`), condições (`COND`, `IF/THEN`), utilitários (`SORT`, `IDCAMS`, `DSNUTILB`, `UNLOAD`). Desenhe a cadeia: qual job produz o arquivo que outro consome. Isso mostra **quando** (diário, mensal, por evento) cada grupo de colunas é atualizado.

## Saídas

Salvar em `entregaveis/fase-1-analise-legado/1.2-inventario/`:
- `inventario-fontes.md` (modelo `modelos/inventario-fontes.md`);
- `fichas-programa/<PROGRAMA>.md`;
- `matriz-crud.csv` consolidada;
- `layouts/<COPYBOOK>.md`;
- `jobs/<JOB>.md` e a cadeia de jobs.

E acrescentar em:
- `entregaveis/fase-1-analise-legado/1.5-regras/catalogo-regras.csv`;
- `entregaveis/fase-1-analise-legado/1.6-dominios-as-is/evidencias/grupos-atualizacao.csv`.
