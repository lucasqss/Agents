# Visão geral do sistema atual (as-is)

> Fase 1: descreve o legado como ele é, sem modelo-alvo e sem dados reais.

## Propósito

O que o sistema atual faz, em poucas frases, com o vocabulário do negócio.

## Atores

| Ator | Quem é | Casos de uso |
|---|---|---|
| | | UC-nn |

## Sistemas vizinhos e integrações

| Sistema | Direção | Meio | Integrações |
|---|---|---|---|
| | entrada / saída | arquivo, MQ, CICS, web service, FTP/NDM | INT-nnn |

## Diagrama de contexto

```plantuml
@startuml
title Contexto do sistema atual
actor "Ator" as A
rectangle "Sistema atual" as S
rectangle "Sistema vizinho" as V
A --> S : casos de uso
S --> V : INT-nnn
@enduml
```

## Mapa de funcionalidades

Árvore de menus, transações e jobs, cada folha com o caso de uso (de `1.2-inventario/mapa-menus.md` e `candidatos-casos-uso.csv`).

- Menu … → opção … → UC-nn

## Tecnologias encontradas

| Tecnologia | Objetos | Como foi analisada | Observação |
|---|---|---|---|
| COBOL | | extrair_cobol.py | |
| Natural | | extrair_natural.py | |

## Ciclos de vida

- `ciclo-vida/NOME-DA-ENTIDADE.md` (um link por entidade)

## Não analisado

- Objetos sem fonte, objetos não alcançados, tecnologias sem extrator.

## Perguntas abertas

- Pergunta, para quem.
