# SQL embutido (Db2) em COBOL: CRUD e atualização conjunta

## Onde procurar

Todo acesso ao Db2 está entre `EXEC SQL` e `END-EXEC`. Leia todos e classifique:

| Instrução | CRUD | O que registrar |
|---|---|---|
| `SELECT … INTO :hv FROM t WHERE …` | R | Colunas lidas, filtro (o `WHERE` costuma ser regra) |
| `DECLARE c CURSOR FOR SELECT …` + `OPEN` / `FETCH` / `CLOSE` | R | Idem; o cursor define **quais registros** o programa processa |
| `DECLARE c CURSOR … FOR UPDATE OF col1, col2` | R + U | As colunas listadas serão atualizadas |
| `INSERT INTO t (col…) VALUES (:hv…)` | C | **Todas as colunas gravadas juntas**; valores constantes (defaults) |
| `UPDATE t SET col1 = …, col2 = … WHERE …` | U | **Colunas atualizadas juntas**; filtro; valores constantes |
| `UPDATE … WHERE CURRENT OF c` | U | Idem, no registro do cursor |
| `DELETE FROM t WHERE …` | D | Filtro (quando um registro deixa de existir) |
| `COMMIT` / `ROLLBACK` | — | Fronteira da unidade de trabalho |

Após cada instrução, o programa testa `SQLCODE`: `0` = ok; `+100` = não encontrado/fim de cursor; negativo = erro. O tratamento de `+100` às vezes é regra de negócio ("se não achou o pagamento, cria um novo"); o de negativo quase sempre é técnico.

## Traduzir variáveis para colunas

Use o copybook do DCLGEN da tabela: `:DCLTB-PLT.VL-PGTO` → coluna `VL_PGTO`. Quando o programa monta valores em variáveis de trabalho antes do `INSERT`/`UPDATE`, siga os `MOVE` para trás até a origem: isso revela de onde vem cada dado gravado (entrada da tela, arquivo, cálculo, constante).

## Grupos de atualização no código

Objetivo: saber quais colunas o código **sempre grava juntas**. É uma das evidências mais fortes de que formam um mesmo "assunto" ou momento do processo.

1. **Nível instrução:** as colunas de um mesmo `INSERT` ou `UPDATE … SET`. Uma linha por instrução em `grupos-atualizacao.csv`:
   `fonte=programa; origem=PGM0123 2300-REGISTRA-PAGTO linha 812; colunas=NR_BANCO,NR_AGENCIA,IN_PAGO,DT_PAGTO; operacao=UPDATE; gatilho=<condição que leva até ali>`.
2. **Nível unidade de trabalho:** instruções executadas no mesmo caminho lógico até o `COMMIT`. Em **CICS**, cada transação (até `SYNCPOINT` ou fim da tarefa) é uma unidade. Em **batch**, cuidado: o `COMMIT` costuma ser de **checkpoint** (a cada N registros, para reinício) e não de negócio. Nesse caso, a unidade relevante é o **processamento de um registro de entrada** (uma volta do laço principal), não o intervalo entre `COMMIT`s.
3. **Gatilho:** registre a condição que leva à atualização (o `IF`/`EVALUATE` acima). Mesmo conjunto de colunas com gatilhos diferentes = eventos diferentes que gravam o mesmo dado.
4. **Sobrescrita:** se um `UPDATE` grava uma coluna que já tinha valor (ex.: data de pagamento regravada numa reemissão), registre: o legado pode estar perdendo histórico.

## Arquivos (VSAM e sequenciais)

O mesmo raciocínio vale para arquivos: `READ` (R), `WRITE` (C), `REWRITE` (U), `DELETE` (D); em CICS, `EXEC CICS READ … UPDATE` + `REWRITE`. Um `REWRITE` grava o **registro inteiro**: para saber o que mudou, veja quais campos foram alterados (`MOVE`) entre o `READ` e o `REWRITE`.

## SQL dinâmico

`EXECUTE IMMEDIATE` ou `PREPARE` com texto montado em variável: o SQL não está visível no código. Reconstrua o texto a partir dos `STRING`/`MOVE` e marque a análise como **parcial**.
