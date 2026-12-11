# UC-nn: NOME DO CASO DE USO

> Especificação do sistema **atual** (as-is), Fase 1: sem modelo-alvo, sem dados reais.
> Status no `catalogo-casos-uso.csv`. Toda afirmação sobre o sistema cita `[OBJETO Lnnn]`; regra por `RN-nnn`; integração por `INT-nnn`.

<!--
COMO PREENCHER
- Nome: verbo + objeto, no vocabulário do negócio (questionário, event storming) ou do legado. Nunca nomes do modelo-alvo.
- Passos do sistema citam o objeto e a linha: [PAGLIB L21]. Passos fora do sistema vêm do event storming e dizem a sessão.
- Regras não são copiadas aqui: cite o ID do 1.5-regras/catalogo-regras.csv (crie lá a que faltar).
- Marque SIS (existe por limitação do sistema) e V (varia pela versão do contrato do grupo).
- Apague este comentário.
-->

## Identificação

| Item | Valor |
|---|---|
| Ator principal | |
| Outros atores e sistemas | |
| Gatilho | menu / transação / job / mensagem de outro sistema, com o caminho exato |
| Objetos de entrada | |
| Candidatos de origem | C-nnn |
| Frequência e volume | (do agendador, do perfilamento ou do negócio) |

## Objetivo

Uma ou duas frases: o que o ator consegue ao final.

## Pré-condições

- Estado e dados necessários antes do início, com o estado no ciclo de vida. [OBJETO Lnnn]

## Pós-condições

- **Sucesso:** o que foi gravado e o novo estado. [OBJETO Lnnn]
- **Falha:** o que fica como estava; o que é desfeito (BACKOUT, ROLLBACK).

## Fluxo principal

1. O ator … [OBJETO Lnnn]
2. O sistema valida … (RN-nnn) [OBJETO Lnnn]
3. O sistema grava … [OBJETO Lnnn]

## Fluxos alternativos

- **A1 (no passo n):** condição `copiada do código` [OBJETO Lnnn] → o que muda.

## Fluxos de exceção

- **E1 (no passo n):** mensagem `TEXTO DA MENSAGEM` [OBJETO Lnnn] → o que o ator faz.

## Regras de negócio

| Regra | Resumo | Passo | Marcas |
|---|---|---|---|
| RN-nnn | | | SIS / V |

## Dados

| Tabela, DDM ou arquivo | Operação | Campos | Passo |
|---|---|---|---|
| | C / R / U / D | | |

## Integrações

| Integração | Direção | Passo |
|---|---|---|
| INT-nnn | entrada / saída | |

## Diagrama de sequência

```plantuml
@startuml
title UC-nn NOME DO CASO DE USO
autonumber
actor "Ator" as ATOR
participant "OBJETO\n(tecnologia tipo)" as OBJ
database "TABELA\n(Db2)" as DB
ATOR -> OBJ : ação [OBJETO Lnnn]
OBJ -> DB : operação [OBJETO Lnnn]
@enduml
```

## Passos fora do sistema

- O que o negócio faz à mão antes, durante ou depois (sessão de event storming, pergunta do questionário).

## Perguntas abertas

- Pergunta, para quem, desde quando.

## Rastreabilidade

- Cadeia: `1.2-inventario/cadeias/C-nnn.md` · Fichas: `1.2-inventario/fichas-modulo/…` · Event storming: sessão n · Questionário: pergunta n.
