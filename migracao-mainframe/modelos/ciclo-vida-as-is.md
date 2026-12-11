# Ciclo de vida: NOME-DA-ENTIDADE

> Ciclo de vida observado no sistema **atual** (as-is), Fase 1: sem modelo-alvo, sem dados reais.
> Transição sem caso de uso que a explique vira pergunta. Quantidades só agregadas.

<!--
COMO PREENCHER
- Entidade: do modelo de domínio do as-is (1.6), com o nome do legado ou do negócio.
- Estados: valores de código encontrados no código (níveis 88, constantes, MOVE/SET/:=) e nos dados (08-estados.sql).
- Transição: de → para, quem grava (caso de uso), guarda (regra) e onde (objeto e linha).
- Apague este comentário.
-->

## Onde o estado fica

| Tabela ou DDM | Coluna ou campo | Domínio declarado (88, CHECK, DDM) |
|---|---|---|
| | | |

## Estados

| Código | Nome no negócio | Significado | Declarado em | Visto nos dados? |
|---|---|---|---|---|
| | | | [OBJETO Lnnn] | sim / não |

## Transições

| # | De | Para | Caso de uso ou job | Guarda | Onde grava |
|---|---|---|---|---|---|
| T1 | (início) | | UC-nn | RN-nnn | [OBJETO Lnnn] |

## Diagrama de estados

```plantuml
@startuml
!pragma layout smetana
title Ciclo de vida: NOME-DA-ENTIDADE (as-is)
[*] --> A : UC-nn
A --> B : UC-nn [RN-nnn]
B --> [*]
@enduml
```

## Combinações vistas nos dados

Do `08-estados.sql` (só contagens): combinações de situação e flags, e quantas estão em andamento.

| Combinação | Quantidade | Explicada por |
|---|---|---|
| | | T1 / sem explicação |

## Inconsistências

- Estado declarado e nunca gravado; estado nos dados sem transição no código; transição que só aparece nos dados (correção manual?).

## Perguntas abertas

- Pergunta, para quem.
