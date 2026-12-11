# Ficha do módulo: PAGLIB

> Modelo que preencheu: exemplo-sintetico · Fonte: `extracao/PAGLIB/` · Fase 1: sem modelo-alvo, sem dados reais.

## Propósito

- Libera o pagamento de um pedido. [L1]

## Parágrafos

### (PRINCIPAL)

- Faz: lê o pedido, confere situação e valor, grava a liberação e avisa por MQ. [L10-25]
- Condição: `IF CD-SIT NE 'A'` então `#MSG := 'PEDIDO NAO ESTA EM ABERTO'` [L11-12]
- Grava campo: `CD-SIT := 'L'` [L19]
- Chama: `CALL 'MQPUT'` [L25]

### REGISTRA-LOG

- Chama: `CALLNAT 'PAGLOG'` [L28]

## Mudanças de situação

- `CD-SIT := 'L'` quando a situação é `'A'` [L11] [L19]

## Constantes e literais

- `#VL-MINIMO (N7.2) INIT <1000>` [L8]

## Dúvidas

- nenhum
