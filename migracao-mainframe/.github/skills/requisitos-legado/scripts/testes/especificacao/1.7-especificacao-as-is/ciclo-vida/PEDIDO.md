# Ciclo de vida: PEDIDO

> Exemplo sintético usado pelo `testar.py`.

## Onde o estado fica

| Tabela ou DDM | Coluna ou campo | Domínio declarado (88, CHECK, DDM) |
|---|---|---|
| DDM PAG-PEDIDO | CD-SIT | não declarado |

## Estados

| Código | Nome no negócio | Significado | Declarado em | Visto nos dados? |
|---|---|---|---|---|
| A | Em aberto | aguardando liberação | `CD-SIT NE 'A'` [PAGLIB L11] | não sei |
| L | Liberado | pagamento liberado | `CD-SIT := 'L'` [PAGLIB L19] | não sei |

## Transições

| # | De | Para | Caso de uso ou job | Guarda | Onde grava |
|---|---|---|---|---|---|
| T1 | A | L | UC-01 | RN-001, RN-002 | [PAGLIB L19-21] |

## Diagrama de estados

```plantuml
@startuml
!pragma layout smetana
title Ciclo de vida: PEDIDO (as-is)
[*] --> A : quem cria? (pergunta)
A --> L : UC-01 [RN-001, RN-002]
L --> [*]
@enduml
```

## Perguntas abertas

- Quem grava a situação A? Nenhum objeto analisado faz isso.
