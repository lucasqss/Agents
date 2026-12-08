# Padrões de regra de negócio em COBOL

## Estrutura de um programa

- `IDENTIFICATION DIVISION`: `PROGRAM-ID`, às vezes comentários com histórico de alterações (datas e motivos: úteis para saber quando uma regra mudou).
- `ENVIRONMENT DIVISION`: arquivos (`SELECT … ASSIGN TO ddname`; o `ddname` liga ao JCL).
- `DATA DIVISION`: `FILE SECTION`, `WORKING-STORAGE` (constantes, contadores, áreas de trabalho), `LINKAGE SECTION` (parâmetros recebidos por `CALL` ou `COMMAREA` CICS).
- `PROCEDURE DIVISION`: a lógica, em parágrafos e seções chamados por `PERFORM`.

Comece pelo parágrafo principal (o primeiro da `PROCEDURE DIVISION`) e siga os `PERFORM`. Parágrafos nunca chamados (nem por `PERFORM` nem por `GO TO`) são **código morto**: registre, mas não extraia regra deles sem confirmar.

## Onde está a regra

| Padrão | Exemplo | O que extrair |
|---|---|---|
| Decisão com literal ou nível 88 | `IF SIT-APROVADO AND VL-SALDO > ZEROS` | Condição em linguagem de negócio + consequência |
| `EVALUATE` | `EVALUATE TP-BEM WHEN 'I' … WHEN 'V' …` | Uma regra por ramo; o `WHEN OTHER` diz o que acontece com valor inesperado |
| Mudança de situação | `MOVE 'G' TO CD-SITUACAO` | Transição de estado: de qual situação (condição acima) para qual |
| Cálculo | `COMPUTE VL-LIBERAVEL = FUNCTION MIN(VL-AVAL VL-CV)` | Fórmula, arredondamento (`ROUNDED`), estouro (`ON SIZE ERROR`) |
| Percentual ou limite fixo | `IF VL-SOBRA > VL-CREDITO * 0.10` | Constante de negócio: candidata a parâmetro; verifique se varia por algo (data, tipo) |
| Prazo | `COMPUTE WS-DIAS = FUNCTION INTEGER-OF-DATE(WS-HOJE) - FUNCTION INTEGER-OF-DATE(DT-EMISSAO)` e `IF WS-DIAS > 60` | Prazo, contado de quando, em dias corridos ou úteis (procure rotina de calendário) |
| Data de corte | `IF DT-INAUGURACAO-GRUPO < 20240701` | **Regra que varia pela versão do contrato**: registre a data e as duas regras |
| Valor padrão | `MOVE 'N' TO IN-PAGO` antes do `INSERT` | Default na criação |
| Filtro de cursor | `WHERE CD_SIT IN ('P','G') AND DT_LIB <= CURRENT DATE` | Quais registros entram no processamento |
| Rejeição | `MOVE 'DOC VENCIDO' TO WS-MSG` + desvio | Regra de bloqueio; a mensagem ajuda a nomear |
| Rotina externa | `CALL 'CALCDU01' USING …` | Dependência; a regra pode estar lá (peça o fonte) |

## Como escrever a regra extraída

Uma linha por regra no `catalogo-regras.csv`:

- **id**: `R-<PROGRAMA>-nnn`
- **condição** e **consequência** em linguagem de negócio, sem nomes de variáveis ("se o pedido está aprovado e o saldo é positivo, grava o pagamento")
- **expressão original**: o trecho do código, curto
- **localização**: programa, parágrafo, linha
- **origem**: `CODIGO` (e, se o negócio confirmar depois, a origem negocial: contrato, portal, formulário, política interna)
- **varia por versão**: S/N, com a data de corte se houver
- **SIS**: S se a regra existe por limitação técnica (tamanho de campo, `OCCURS`, formato)
- **confiança**: alta (código claro), média (depende de rotina não analisada), baixa (código ambíguo ou possivelmente morto)

## Armadilhas

- `GO TO` e `PERFORM THRU`: o fluxo pode pular parágrafos; siga com cuidado.
- `ALTER` (raro, antigo): muda o destino de um `GO TO` em tempo de execução. Marque a análise como de baixa confiança.
- Regra duplicada em vários programas com pequenas diferenças: registre todas e aponte a divergência. É comum e importante.
- Comentários desatualizados: o código manda.
- Literais mágicos (`IF CD-X = '7'`) sem nível 88: pergunte o significado; não adivinhe.
