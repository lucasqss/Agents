# Lendo copybooks COBOL

Um copybook descreve o layout de um registro: de arquivo (VSAM, sequencial), de área de comunicação ou de variáveis de host do Db2 (DCLGEN).

## Níveis

- `01`: o registro inteiro.
- `05`, `10`, `15`…: subdivisões. Um item com filhos é **grupo** (alfanumérico, sem `PIC`); um item sem filhos é **elementar** (tem `PIC`).
- `66`: `RENAMES` (raro).
- `77`: item isolado de `WORKING-STORAGE`.
- `88`: **nome de condição**. Não ocupa espaço; dá nome a valores do campo acima.

```cobol
       05  CD-SITUACAO          PIC X(01).
           88  SIT-ABERTO       VALUE 'A'.
           88  SIT-APROVADO     VALUE 'P'.
           88  SIT-PAGO         VALUE 'G'.
           88  SIT-ENCERRADO    VALUE 'E' 'C'.
```

Leitura: o domínio de `CD-SITUACAO` é A, P, G, E, C. `E` e `C` compartilham o mesmo nome de condição: pergunte se são a mesma situação com códigos antigos e novos ou se há diferença. **Copie todos os níveis 88 para o catálogo de códigos**: é a documentação mais confiável dos valores.

## PIC e tamanho em bytes

| Declaração | Significado | Bytes |
|---|---|---|
| `PIC X(n)` | Alfanumérico | n |
| `PIC 9(n)` | Numérico em zoned decimal (um dígito por byte) | n |
| `PIC S9(n)` | Idem, com sinal no último byte (overpunch) | n |
| `PIC 9(n)V99` | `V` = vírgula **implícita**; não ocupa byte | n + 2 |
| `PIC S9(n) COMP-3` | Decimal compactado: 2 dígitos por byte + meio byte de sinal | ⌊n/2⌋ + 1 |
| `PIC S9(n) COMP` / `BINARY` / `COMP-4` | Binário | n ≤ 4: 2; n ≤ 9: 4; n ≤ 18: 8 |
| `PIC S9(n) COMP-5` | Binário nativo (sem truncar por dígitos) | idem |
| `COMP-1` / `COMP-2` | Ponto flutuante (raro em negócio) | 4 / 8 |

Exemplos:
- `PIC S9(13)V99 COMP-3` → 15 dígitos, 8 bytes, 2 casas decimais implícitas. Conteúdo em hexadecimal `000000000012345C` (15 dígitos + nibble de sinal `C`) = +123,45.
- `PIC 9(08)` com conteúdo `20260315` → provavelmente data AAAAMMDD; confirme com o nome e com o uso no programa.

Para a extração e a migração, registre sempre: **tipo, sinal, escala implícita e formato de data**. Erro de escala implícita é a causa mais comum de valores migrados 100 vezes maiores ou menores.

## REDEFINES: a mesma área, dois significados

```cobol
       05  TP-REGISTRO          PIC X(01).
       05  DADOS-VARIAVEIS      PIC X(60).
       05  DADOS-IMOVEL REDEFINES DADOS-VARIAVEIS.
           10  NR-MATRICULA     PIC X(20).
           10  CD-CARTORIO      PIC 9(06).
           10  FILLER           PIC X(34).
       05  DADOS-VEICULO REDEFINES DADOS-VARIAVEIS.
           10  NR-CHASSI        PIC X(17).
           10  NR-RENAVAM       PIC 9(11).
           10  FILLER           PIC X(32).
```

Leitura: a área de 60 bytes guarda dados de imóvel **ou** de veículo. Algum campo decide qual vale, quase sempre um tipo de registro ou de bem (`TP-REGISTRO`). Procure no programa o `IF`/`EVALUATE` que escolhe a visão e registre a regra ("se `TP-REGISTRO = 'I'`, vale `DADOS-IMOVEL`"). Cada visão é um **subtipo** escondido.

## OCCURS: grupo repetido

```cobol
       05  QT-PAGAMENTOS        PIC 9(02).
       05  PAGAMENTO OCCURS 1 TO 5 TIMES
                     DEPENDING ON QT-PAGAMENTOS.
           10  DT-PAGTO         PIC 9(08).
           10  VL-PAGTO         PIC S9(13)V99 COMP-3.
           10  NR-BANCO-FAV     PIC 9(03).
```

Leitura: até 5 pagamentos por registro; o número real está em `QT-PAGAMENTOS`. Registre:
- o máximo do layout (5) e o máximo encontrado nos dados (perfilamento);
- se existe regra de negócio "no máximo N" ou se é só limite do layout (marque **SIS**);
- que é uma **coleção**: cada ocorrência é um item com vida própria ou um valor dentro do registro?

Em Db2 o equivalente aparece como colunas numeradas (`VL_PGTO_1` … `VL_PGTO_5`).

## DCLGEN (variáveis de host do Db2)

Copybooks gerados pelo DCLGEN trazem um `EXEC SQL DECLARE tabela TABLE (...)` e a estrutura COBOL correspondente. Use-os para traduzir o nome da variável de host (`:DCL-PLT-VL-PGTO`) para o nome da coluna (`VL_PGTO`) ao montar a matriz CRUD.

Colunas que aceitam nulo usam **variável indicadora** (`PIC S9(4) COMP`): valor −1 = nulo.

## Sinais de alerta

- `FILLER` grande no fim do registro: espaço reservado para crescimento.
- Campo com nome genérico (`CAMPO-LIVRE`, `OBS-1`, `RESERVA`) preenchido nos dados: uso informal; pergunte.
- O mesmo dado em dois lugares (ex.: valor em `PIC 9` e em `COMP-3`): verifique se são sempre iguais.
- Datas em formatos diferentes no mesmo layout (`AAAAMMDD`, `DDMMAAAA`, `AAMMDD`).
