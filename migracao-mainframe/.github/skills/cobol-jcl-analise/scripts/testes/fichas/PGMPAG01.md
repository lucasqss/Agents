# Ficha do módulo: PGMPAG01

> Modelo que preencheu: qwen-teste · Fonte: `extracao/PGMPAG01/` · Fase 1: sem modelo-alvo, sem dados reais.

## Propósito

- Lê o arquivo de entrada e atualiza a situação dos pedidos em aberto. [L3] [L18-23]

## Parágrafos

### 0000-PRINCIPAL

- Faz: abre o arquivo, lê o primeiro registro e processa até o fim. [L18-23]
- Chama: `PERFORM 2000-PROCESSAR UNTIL WS-FIM = 'S'` [L21]

### 1000-LER

- Faz: lê um registro para `REG-PAG`; no fim marca `WS-FIM`. [L25-26]

### 2000-PROCESSAR

- Faz: só trata situação 'A'; depois grava COMMIT e lê o próximo. [L29-36]
- Condição: `EVALUATE PAG-CD-SIT` ... `WHEN 'A'` [L29-30]
- SQL: `EXEC SQL COMMIT END-EXEC` [L35]

### 3000-PAGAR

- Faz: decide a nova situação, soma um dia e grava TBPAG e TBPAG_HIST. [L38-59]
- Condição: `IF PAG-VL-DEST(1) > PAG-VL-CREDITO * WS-PERC-MAX AND PAG-QT-DEST > 0` [L38-39]
- Grava campo: `MOVE 'R' TO PAG-CD-SIT` [L40]
- Cálculo: `COMPUTE PAG-QT-DIAS = PAG-QT-DIAS + 1` [L44]
- SQL: `UPDATE TBPAG` grava CD_SIT, DT_PAGTO e QT_DIAS [L45-51]

## Mudanças de situação

- `MOVE 'R' TO PAG-CD-SIT` quando `IF PAG-VL-DEST(1) > PAG-VL-CREDITO * WS-PERC-MAX` [L38-40]
- `SET PAG-SIT-PAGO TO TRUE` no ELSE [L41-42]

## Constantes e literais

- `WS-PERC-MAX` `VALUE .10` usado na comparação [L13] [L38]

## Dúvidas

- Não está claro o que significa a situação 'R'.
