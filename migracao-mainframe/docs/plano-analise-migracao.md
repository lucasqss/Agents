# Plano da etapa de análise da migração do mainframe

Etapa de análise, em modelo cascata, da migração das tabelas legadas do mainframe (Db2, Adabas, COBOL, Natural, JCL) do pagamento do consórcio para o novo sistema em Java. São **duas fases**, cada uma terminada por um **gate formal**:

- **Fase 1, Análise do legado:** o que existe hoje e como funciona.
- **Fase 2, Definição da solução:** como deve ficar e como os dados chegam lá.

"Definição da solução" é solução **de negócio e de dados**. Desenho técnico (entidades JPA, tabelas novas, programa de carga) fica na fase de Projeto, depois do gate 2.

## Princípio: a Fase 1 é cega ao modelo-alvo

Já existe um modelo-alvo (v3), mas a análise do legado **não pode ser enviesada por ele**. Na Fase 1:
- ninguém consulta o modelo-alvo;
- nenhum entregável usa os nomes do modelo-alvo;
- os domínios são **propostos a partir do as-is**: quais dados são atualizados juntos, quando nascem, quem os grava, como o negócio os chama.

Na Fase 2, o responsável pela análise **confronta manualmente** o modelo do as-is com o alvo e **revisa** o alvo. Espera-se que ele mude.

O modelo-alvo fica **fora do kit**. Para garantia total, não o coloque no repositório do projeto antes do gate 1.

## Sequência

```
FASE 1: ANÁLISE DO LEGADO                                 FASE 2: DEFINIÇÃO DA SOLUÇÃO
1.1 ──┬── 1.2 ── 1.3 ──┐                                         ┌── 2.1 ── 2.2 ──┐
      │                ├── 1.6 ── 1.7 ── GATE 1 ─────────────────┤                ├── 2.3 ── 2.5 ── 2.6 ── GATE 2
      └── 1.4 ── 1.5 ──┘                                         └── 2.4 ─────────┘
```

- 1.2 e 1.3 (técnico) andam em paralelo com 1.4 e 1.5 (negócio). A 1.6 junta as duas frentes. A 1.7 descreve o sistema atual em casos de uso; os rascunhos podem começar logo que as fichas da 1.2 estiverem conferidas.
- A Fase 2 pode começar **por segmento** quando o diagnóstico daquele segmento passou no gate 1 (por exemplo, serviços antes de imóvel, na mesma ordem das passadas do event storming).
- Dentro de cada fase, trabalhe em ciclos curtos: num legado mal documentado, descobertas tardias são inevitáveis. A baseline formal só acontece no gate.

## Fase 1: Análise do legado

### 1.1 Planejamento
- **Tarefas:** escopo (tabelas, arquivos, segmentos, período de histórico); partes interessadas e quem decide cada assunto; acesso aos dados (ambiente autorizado, LGPD, mascaramento); datas das extrações, incluindo **dois snapshots** com intervalo de 15 a 30 dias para a análise de mudança conjunta; cronograma; ajustes nos critérios dos gates.
- **Responsáveis:** gerente do projeto, patrocinador, DBA, segurança.
- **Entregável:** plano da análise (`modelos/plano-analise.md`).

### 1.2 Inventário técnico
- **Tarefas:** catalogar tabelas, arquivos Adabas (DDM) e copybooks (volume, chaves, índices, relacionamentos); analisar **todos os programas e objetos Natural que gravam** as tabelas do escopo (matriz CRUD, colunas gravadas juntas, regras, cálculos, constantes); analisar os JCL e a cadeia de jobs, com frequência do agendador; listar interfaces externas.
- **Responsáveis:** analistas de sistemas com apoio da sustentação do mainframe.
- **Fluxo em camadas** (skill `cobol-jcl-analise`):
  1. scripts sem LLM: `extrair_cobol.py` (COBOL, JCL, DDL: matriz CRUD, layouts, jobs, cadeia de jobs, resumo mecânico e seções de cada módulo), `extrair_natural.py` (Natural, Adabas e Natural SQL) e `extrair_generico.py` (tecnologia sem extrator próprio, descoberta durante a leitura);
  2. `/ficha-modulo`, com modelo menor: uma ficha extrativa por módulo, com linha citada;
  3. script `conferir_fichas.py`: confere as fichas e devolve as erradas;
  4. `/sintetizar-modulos`, com Claude: unidades de trabalho, grupos de atualização, regras, perguntas.
- **Ferramentas:** além do fluxo, script `01-catalogo-db2.sql`; para um módulo isolado, os prompts manuais `/analisar-copybook`, `/analisar-programa-cobol`, `/analisar-jcl`.
- **Entregáveis:** inventário da extração, fichas de módulo conferidas, sínteses, matriz CRUD, layouts, jobs.

### 1.3 Perfilamento e qualidade dos dados
- **Tarefas:** descarregar e carregar em PostgreSQL de análise; rodar os scripts 02 a 09; montar a ficha por coluna; classificar e quantificar anomalias; montar a pauta de perguntas.
- **Responsáveis:** analista de dados, DBA.
- **Ferramentas:** skill `db2-perfilamento`; prompts `/gerar-scripts-perfilamento`, `/interpretar-perfil`, `/ficha-coluna`.
- **Entregáveis:** ficha por coluna, relatório de qualidade, resultados agregados, perguntas.

### 1.4 Processo atual com o negócio
- **Tarefas:** consolidar o questionário (`docs/entrevista-negocio/`); conduzir o event storming em seis passadas, de serviços até obra (`docs/event-storming/`); Domain Storytelling com casos reais do legado; transcrever as sessões.
- **Responsáveis:** facilitador, negócio, operação, técnico.
- **Ferramentas:** skill `consorcio-bb-especialista` (só as referências de regra); prompt `/transcrever-event-storming`.
- **Entregáveis:** linha do tempo do processo atual, tabela evento → coluna do legado, glossário, hotspots.

### 1.5 Catálogo de regras atuais
- **Tarefas:** catalogar as regras de todas as fontes (questionário, workshops, código, contrato, portal, formulários) com origem, marca V (varia por versão do contrato) e marca SIS (limitação do sistema); registrar divergências entre fontes.
- **Ferramentas:** skills `cobol-jcl-analise`, `consorcio-bb-especialista`, `consorcio-regulatorio`; prompt `/catalogar-regras`.
- **Entregável:** catálogo de regras atuais.

### 1.6 Descoberta de domínios do as-is
- **Tarefas:**
  - capturar o segundo snapshot e rodar `10-mudanca-conjunta.sql` e `11-preenchimento-por-estado.sql`;
  - consolidar as evidências de **atualização conjunta** (código, snapshots, preenchimento, estados);
  - propor entidades, valores, coleções e subtipos, com ciclo de vida, dono, relações e **fronteiras de domínio**;
  - listar os pontos de dor do legado;
  - validar com o negócio.
- **Responsáveis:** arquiteto/analista de domínio, com negócio e sustentação.
- **Ferramentas:** skill `dominios-as-is`; prompts `/grupos-atualizacao`, `/propor-dominios-as-is`.
- **Entregáveis:** matriz de evidências (`grupos-atualizacao.csv`) e **modelo de domínio do as-is**.

### 1.7 Especificação do as-is
- **Objetivo:** documentos de negócio do sistema **atual**, com cada afirmação ligada ao código: o que cada menu, transação e job faz, para quem, com que regras, que dados grava e que sistemas externos chama. Não é a especificação do sistema novo.
- **Tarefas:**
  - gerar os candidatos (`montar_candidatos.py`): cada opção de menu, transação online, job e integração vira candidato, com cadeia de chamadas, eventos em ordem de execução e esqueleto de diagrama de sequência;
  - rascunhar um caso de uso por candidato (modelo menor, só cópia) e conferir (`conferir_especificacoes.py`);
  - fechar os casos de uso (Claude): granularidade, nome no vocabulário do negócio, fluxos alternativos e de exceção, regras por ID do catálogo, SIS e V, passos fora do sistema, diagrama de sequência;
  - especificar o ciclo de vida de cada entidade do as-is (estados, transições, guardas, diagrama de estados, combinações vistas nos dados);
  - catalogar as integrações externas e escrever a visão geral do sistema atual (atores, contexto, mapa de funcionalidades, tecnologias);
  - validar cada caso de uso e cada ciclo de vida com o negócio, em walkthrough.
- **Responsáveis:** analista de requisitos, com negócio e sustentação.
- **Ferramentas:** skill `requisitos-legado`; prompts `/rascunhar-caso-uso`, `/especificar-caso-uso`, `/especificar-ciclo-vida`, `/catalogar-integracoes`, `/visao-geral-as-is`.
- **Entregáveis:** catálogo e especificações de casos de uso, ciclos de vida, catálogo de integrações, visão geral do as-is, todos com diagramas PlantUML.

```plantuml
@startuml
title Subfase 1.7: quem faz o quê
autonumber
participant "Scripts\n(sem LLM)" as S
participant "Modelo menor" as M
participant "Claude" as C
actor "Negócio" as N
S -> S : extrair_cobol / extrair_natural / extrair_generico
S -> S : montar_candidatos (candidatos, cadeias, esqueletos)
S -> M : cadeia C-nnn + fichas conferidas
M -> S : rascunho UC-nn (só cópia, com linha citada)
S -> C : conferir_especificacoes (rascunho conferido)
C -> C : especificar caso de uso, ciclo de vida, integrações, visão geral
C -> S : conferir_especificacoes
S -> N : documentos conferidos
N -> C : walkthrough: correções e perguntas respondidas
N -> N : status validado
@enduml
```

### Gate 1: diagnóstico do legado aprovado
Checklist em `.github/skills/migracao-analise-metodo/references/gates.md`. Inclui a verificação de que **nenhum entregável da Fase 1 usa o vocabulário do modelo-alvo**. Prompt `/checar-gate`; ata em `modelos/ata-gate.md`.

## Fase 2: Definição da solução

### 2.1 Decisões de negócio
- **Tarefas:** resolver os hotspots; decidir que regras ficam, mudam ou caem (em especial as SIS); fazer o Example Mapping das regras principais.
- **Entregáveis:** regras do processo futuro com exemplos de aceite; hotspots resolvidos.

### 2.2 Confronto as-is × alvo e revisão do alvo
- **Execução: manual**, pelo responsável pela análise. Nenhuma skill ou prompt do kit faz o confronto.
- **Tarefas:** comparar o modelo do as-is com o alvo; decidir, para cada divergência, entre alterar o alvo, tratar como contorno do legado ou abrir hotspot; registrar as decisões e atualizar o alvo; conferir os eventos do event storming contra os eventos do alvo.
- **Apoio opcional:** planilha `modelos/confronto-as-is-alvo.csv`.
- **Entregáveis:** alvo revisado e decisões sobre o alvo, salvos em `entregaveis/fase-2-definicao-solucao/2.2-confronto/`. São a entrada da 2.3.

### 2.3 Mapeamento origem → destino
- **Tarefas:** especificação coluna a coluna; de-para de códigos; decomposição das tabelas largas; matriz de estados com ação na virada para pedidos em andamento; tratamento de registros inválidos decidido pelo negócio; parâmetros que variam por versão do contrato.
- **Ferramentas:** skill `mapeamento-origem-destino`; prompts `/mapear-tabela`, `/matriz-estados`.
- **Entregáveis:** especificação de mapeamento, de-para de códigos, matriz de estados, tratamento de inválidos.

### 2.4 Requisitos da migração
- **Tarefas:** escopo de dados e de histórico; estratégia de virada (tudo de uma vez, por segmento ou com convivência dos dois sistemas); pedidos em andamento; chave de origem para auditoria; requisitos não funcionais (volume, janela, reexecução, rollback); LGPD; exigências de compliance.
- **Entregável:** especificação de requisitos da migração (`modelos/requisitos-migracao.md`).

### 2.5 Critérios de aceite e reconciliação
- **Tarefas:** regras de reconciliação (contagens, somas por cota e por período, quantidade por estado); amostra de referência de casos reais com resultado validado; casos de teste vindos do Example Mapping.
- **Entregável:** critérios de reconciliação (`modelos/criterios-reconciliacao.md`).

### 2.6 Rastreabilidade e baseline
- **Tarefas:** matriz de rastreabilidade (RTM) das regras e dos dados; revisão formal; baseline.
- **Entregáveis:** RTM, ata do gate 2.

### Gate 2: solução definida
Checklist em `gates.md`; prompt `/checar-gate`.

## Riscos

Ver `.github/skills/migracao-analise-metodo/references/riscos.md`. Os principais:
- regra escondida em programa;
- viés do modelo-alvo na Fase 1;
- pedidos em andamento na virada;
- dado inconsistente sem dono para decidir;
- regra que varia pela versão do contrato tratada como regra única;
- histórico sobrescrito no legado.
