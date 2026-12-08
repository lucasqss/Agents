# Lendo JCL

O JCL diz **o que roda, em que ordem, com quais arquivos**. Isso revela quando cada dado é atualizado (on-line, diário, mensal) e quais programas formam uma cadeia.

## Elementos

| Elemento | Exemplo | O que registrar |
|---|---|---|
| Cartão `JOB` | `//PLTD010 JOB (…),'PAGTO DIARIO',CLASS=A` | Nome e descrição do job |
| Step | `//STEP010 EXEC PGM=PGM0123` | Programa executado |
| Procedure | `//STEP020 EXEC PROCPAG` | Abrir a PROC: os steps reais estão nela |
| Arquivo | `//ENTRADA DD DSN=PROD.PLT.MOVTO,DISP=SHR` | `ddname` (liga ao `SELECT … ASSIGN` do programa), dataset, disposição |
| Disposição | `DISP=(NEW,CATLG,DELETE)` | Arquivo criado pelo step; `SHR`/`OLD` = lido ou atualizado |
| Geração (GDG) | `DSN=PROD.PLT.EXTRATO(+1)` | Nova geração de um arquivo histórico; `(0)` = a mais recente |
| Parâmetros | `//SYSIN DD *` seguido de linhas | **Leia**: datas, percentuais e códigos de parâmetro costumam estar aqui |
| Condição | `COND=(4,LT)` ou `// IF (STEP010.RC = 0) THEN` | Quando um step é pulado |

## Programas Db2 em batch

Programas com SQL rodam por meio do TSO batch:

```
//STEP030 EXEC PGM=IKJEFT01
//SYSTSIN DD *
  DSN SYSTEM(DB2P)
  RUN PROGRAM(PGM0456) PLAN(PLNPAG)
```

O programa real é o do `RUN PROGRAM`, não o `IKJEFT01`.

## Utilitários que contêm regra

- **SORT (DFSORT/SyncSort)**: `INCLUDE COND=` e `OMIT COND=` são **filtros de negócio** ("só pedidos com situação P"); `SUM FIELDS` é agregação.
- **IDCAMS** `REPRO`: cópia de arquivo VSAM; `DELETE`/`DEFINE`: recriação.
- **DSNUTILB** `LOAD`/`UNLOAD`, **DSNTIAUL**: carga ou extração do Db2; o `UNLOAD` pode ter `WHEN` com filtro.
- **IEBGENER**: cópia simples.

## O que produzir

Para cada job:

```
Job: PLTD010 (pagamento diário)    Frequência: <perguntar ao agendamento>
STEP010  PGM0123   lê PROD.PLT.PEDIDOS (SHR)        grava PROD.PLT.LIBERAR(+1)
STEP020  SORT      INCLUDE situação = 'P'            ...
STEP030  PGM0456   (Db2, plano PLNPAG) atualiza TB_PLT_PGTO
```

E a **cadeia entre jobs**: qual job cria o arquivo que outro lê.

A frequência e a ordem entre jobs ficam no agendador (Control-M, CA-7, TWS), **não** no JCL. Peça essa informação à produção; sem ela, registre como pergunta.
