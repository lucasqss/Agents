# PlantUML: convenções e esqueletos

Todos os diagramas da especificação são PlantUML dentro de bloco de código ` ```plantuml `. Texto puro, revisável em diff, renderizável no VS Code (extensão PlantUML), no GitLab/GitHub com servidor PlantUML ou com `java -jar plantuml.jar`.

## Convenções

| Elemento | Notação | Rótulo |
|---|---|---|
| Ator humano | `actor` | papel: "Usuário da agência", "Analista" |
| Agendador | `actor "Agendador" as AG` | |
| Tela (mapa Natural, BMS) | `boundary` | `"MPAG00\n(tela)"` |
| Programa, subprograma | `participant` | `"PAGLIB\n(natural subprograma)"` (nome do objeto **igual** ao inventário) |
| Arquivo Adabas | `database` | `"PAG-PEDIDO\n(Adabas)"` |
| Tabela Db2 | `database` | `"TBPAG\n(Db2)"` |
| Dataset sequencial | `collections` | `"PRD.PAG.REMESSA\n(arquivo)"` (sem dados reais) |
| Fila MQ | `queue` | `"MQ\n(sistema de pagamentos)"` |
| Sistema externo | `participant … #lightgray` ou `node` | nome do sistema |

- Mensagem com a citação no fim: `PAGLIB -> DB : UPDATE CD-SIT [PAGLIB L21]`.
- Integração: cite o ID: `PAGLIB -> MQ : MQPUT (INT-001) [PAGLIB L25]`.
- Unidade de trabalho: `note right of PAGLIB : END TRANSACTION [PAGLIB L24]` ou um `group unidade de trabalho … end`.
- Decisão: `alt condição (RN-nnn) … else … end`; laço batch: `loop para cada registro … end`.
- `autonumber` para casar com os passos do fluxo principal.
- Nada de dados reais nas mensagens.

## Sequência online (menu)

```plantuml
@startuml
title UC-nn Nome do caso de uso
autonumber
actor "Usuário" as ATOR
boundary "MAPA\n(tela)" as TELA
participant "MENU\n(natural programa)" as MENU
participant "SUBPROG\n(natural subprograma)" as SUB
database "ARQUIVO\n(Adabas)" as ADA
database "TABELA\n(Db2)" as DB2
queue "MQ\n(sistema X)" as MQ
MENU -> TELA : INPUT [MENU Lnnn]
ATOR -> TELA : escolhe a opção e informa os dados
TELA --> MENU : opção
MENU -> SUB : CALLNAT [MENU Lnnn]
SUB -> ADA : FIND [SUB Lnnn]
alt inválido (RN-nnn)
  SUB --> MENU : mensagem
  MENU --> ATOR : REINPUT [MENU Lnnn]
else válido
  SUB -> ADA : UPDATE [SUB Lnnn]
  note right of SUB : END TRANSACTION [SUB Lnnn]
  SUB -> MQ : MQPUT (INT-nnn) [SUB Lnnn]
end
@enduml
```

## Sequência batch (job)

```plantuml
@startuml
title UC-nn Nome do processamento
autonumber
actor "Agendador" as AG
participant "JOB\n(JCL)" as JOB
collections "ENTRADA\n(arquivo)" as ENT
participant "PROGRAMA\n(cobol batch)" as PGM
database "TABELA\n(Db2)" as DB2
collections "SAIDA\n(arquivo)" as SAI
AG -> JOB : dispara (horário)
JOB -> PGM : STEP01 [JOB Lnnn]
loop para cada registro de ENTRADA
  PGM -> ENT : READ [PGM Lnnn]
  PGM -> DB2 : UPDATE [PGM Lnnn]
  note right of PGM : COMMIT a cada n registros [PGM Lnnn]
end
PGM -> SAI : WRITE [PGM Lnnn]
@enduml
```

## Estados

```plantuml
@startuml
!pragma layout smetana
title Ciclo de vida: ENTIDADE (as-is)
[*] --> A : UC-nn
A --> B : UC-nn [RN-nnn]
B --> [*] : job de expurgo
@enduml
```

`!pragma layout smetana` usa o motor interno do PlantUML: não precisa do Graphviz instalado.

## Contexto

```plantuml
@startuml
title Contexto do sistema atual
actor "Usuário" as U
actor "Agendador" as AG
rectangle "Sistema atual" as S
rectangle "Sistema vizinho A" as A
queue "MQ" as MQ
U --> S : UC-01, UC-02
AG --> S : UC-05
S --> MQ : INT-001
A --> S : INT-002 (arquivo diário)
@enduml
```

## Conferir

`conferir_especificacoes.py` confere o balanceamento de `@startuml`/`@enduml`, e com `--plantuml plantuml.jar` (e Java instalado) roda `-checkonly` em cada bloco.
