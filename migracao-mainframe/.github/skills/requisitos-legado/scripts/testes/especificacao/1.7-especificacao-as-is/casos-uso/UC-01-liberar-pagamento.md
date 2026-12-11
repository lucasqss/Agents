# UC-01: Liberar pagamento do pedido

> Exemplo sintético usado pelo `testar.py`. Especificação do sistema atual (as-is).

## Identificação

| Item | Valor |
|---|---|
| Ator principal | Usuário |
| Outros atores e sistemas | sistema de pagamentos, por MQ (INT-001) |
| Gatilho | menu MENUPAG, opção 2 [MENUPAG L13-14] |
| Objetos de entrada | PAGLIB |
| Candidatos de origem | C-002 |
| Frequência e volume | não sei |

## Objetivo

O usuário libera o pagamento de um pedido em aberto.

## Pré-condições

- O pedido está em aberto: `CD-SIT NE 'A'` recusa os demais (RN-001) [PAGLIB L11]

## Pós-condições

- **Sucesso:** `CD-SIT := 'L'` e a data de liberação gravada [PAGLIB L19-21]; aviso por MQ (INT-001) [PAGLIB L25]
- **Falha:** nada é gravado; a mensagem volta para a tela [MENUPAG L15-16]

## Fluxo principal

1. O usuário escolhe a opção 2 e informa o pedido [MENUPAG L9-14]
2. O sistema lê o pedido: `FIND PEDIDO WITH NR-PEDIDO` [PAGLIB L10]
3. O sistema confere a situação (RN-001) e o valor mínimo (RN-002) [PAGLIB L11-18]
4. O sistema grava a liberação: `UPDATE (F1.)` [PAGLIB L19-21]
5. O sistema registra o log: `CALLNAT 'PAGLOG'` [PAGLIB L28]
6. O sistema confirma a transação: `END TRANSACTION` [PAGLIB L24]
7. O sistema avisa o sistema de pagamentos (INT-001): `CALL 'MQPUT'` [PAGLIB L25]

## Fluxos alternativos

- Nenhum.

## Fluxos de exceção

- **E1 (no passo 3):** `PEDIDO NAO ESTA EM ABERTO` [PAGLIB L12] → a mensagem volta à tela [MENUPAG L16]
- **E2 (no passo 3):** `VALOR ABAIXO DO MINIMO` [PAGLIB L16] → a mensagem volta à tela [MENUPAG L16]

## Regras de negócio

| Regra | Resumo | Passo | Marcas |
|---|---|---|---|
| RN-001 | só pedido em aberto | 3 | |
| RN-002 | valor mínimo | 3 | SIS |

## Dados

| Tabela, DDM ou arquivo | Operação | Campos | Passo |
|---|---|---|---|
| DDM PAG-PEDIDO | R | NR-PEDIDO, CD-SIT, VL-CREDITO | 2 |
| DDM PAG-PEDIDO | U | CD-SIT, DT-LIBERACAO | 4 |

## Integrações

| Integração | Direção | Passo |
|---|---|---|
| INT-001 | saída | 7 |

## Diagrama de sequência

```plantuml
@startuml
title UC-01 Liberar pagamento do pedido
autonumber
actor "Usuário" as ATOR
participant "MENUPAG\n(natural programa)" as MENUPAG
participant "PAGLIB\n(natural subprograma)" as PAGLIB
database "PAG-PEDIDO\n(Adabas)" as DB
queue "MQ\n(sistema de pagamentos)" as MQ
ATOR -> MENUPAG : opção 2 [MENUPAG L9]
MENUPAG -> PAGLIB : CALLNAT [MENUPAG L14]
PAGLIB -> DB : FIND [PAGLIB L10]
alt situação ou valor inválido (RN-001, RN-002)
  PAGLIB --> MENUPAG : mensagem
  MENUPAG --> ATOR : REINPUT [MENUPAG L16]
else válido
  PAGLIB -> DB : UPDATE CD-SIT, DT-LIBERACAO [PAGLIB L21]
  PAGLIB -> DB : END TRANSACTION [PAGLIB L24]
  PAGLIB -> MQ : MQPUT (INT-001) [PAGLIB L25]
end
@enduml
```

## Passos fora do sistema

- Nenhum.

## Perguntas abertas

- Qual sistema consome a fila MQ? (negócio)

## Rastreabilidade

- Cadeia: `1.2-inventario/cadeias/C-002.md`
