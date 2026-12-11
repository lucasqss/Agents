# Ciclo de vida do as-is

O ciclo de vida de uma entidade do sistema atual é o conjunto de estados que o código grava e das transições entre eles. Ele liga os casos de uso (quem muda o estado) às regras (quando pode mudar).

## 1. Onde está o estado

- Campo de situação ou código (`CD-SIT`, `IN-STATUS`, `TP-FASE`), às vezes vários campos juntos (situação + flag + data preenchida).
- Domínio declarado: níveis 88 no copybook, `CHECK` no DDL, comentário na DDM, tabela de códigos.
- Estado **implícito**: data preenchida (`DT-LIBERACAO` diferente de zero) ou registro existente em outra tabela. Diga quando o estado é implícito.

## 2. Estados

Fontes, nesta ordem:

1. Atribuições de literal ao campo: `MOVE 'L' TO CD-SIT`, `SET SIT-PAGO TO TRUE`, `CD-SIT := 'L'`, `UPDATE … SET CD_SIT = 'L'` (seção "Mudanças de situação" das fichas e o resumo mecânico).
2. Comparações: `IF CD-SIT NE 'A'`, `DECIDE ON VALUE OF CD-SIT`, `WHERE CD_SIT IN (…)`.
3. Dados: `08-estados.sql` (só contagens) mostra os valores que existem de fato.

Cruze as três: estado declarado e nunca gravado, estado gravado e nunca lido, estado nos dados sem código que o grave (carga, correção manual, outro sistema).

## 3. Transições

Uma linha por par (de, para): quem grava (UC ou job), a guarda (regra `RN-nnn`, com a condição copiada na regra), onde grava (`[OBJETO Lnnn]`). Se o mesmo par é gravado em dois lugares com guardas diferentes, são duas linhas e provavelmente uma pergunta.

Atenção:
- O "de" vem da condição que antecede a atribuição (`IF CD-SIT = 'A'` … `CD-SIT := 'L'`). Sem condição, o "de" é "qualquer": diga isso.
- `STORE`/`INSERT` com situação inicial = transição de `[*]`.
- `DELETE` ou expurgo = transição para `[*]`.
- Estorno ou reabertura (volta a um estado anterior) costuma ser exceção ou correção manual: confirme com o negócio.

## 4. Diagrama

Diagrama de estados em PlantUML com `!pragma layout smetana` (não precisa do Graphviz). Rótulo da transição: `UC-nn [RN-nnn]`. Veja [plantuml.md](plantuml.md).

## 5. Combinações e inconsistências

Com o `08-estados.sql` (perfilamento, 1.3): combinações de situação e flags e quantos registros estão em cada uma. Para cada combinação, diga qual transição a explica. As que nada explica são achados: vão para "Inconsistências" e para as perguntas.

## 6. Vocabulário

Nome do estado no vocabulário do negócio (event storming, questionário) ao lado do código. Não use nomes de estado do modelo-alvo.
