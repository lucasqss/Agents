# Plano da etapa de análise da migração do mainframe

Etapa de análise, em modelo cascata, da migração das tabelas legadas do mainframe (Db2, COBOL, JCL) do pagamento do consórcio para o novo sistema em Java. São **duas fases**, cada uma terminada por um **gate formal**:

- **Fase 1, Análise do legado:** o que existe hoje e como funciona.
- **Fase 2, Definição da solução:** como deve ficar e como os dados chegam lá.

"Definição da solução" é solução **de negócio e de dados**. Desenho técnico (entidades JPA, tabelas novas, programa de carga) fica na fase de Projeto, depois do gate 2.

## Princípio: a Fase 1 é cega ao modelo-alvo

Já existe um modelo-alvo (v3), mas a análise do legado **não pode ser enviesada por ele**. Na Fase 1:
- ninguém abre `docs/fase-2-insumos/`;
- nenhum entregável usa os nomes do modelo-alvo;
- os domínios são **propostos a partir do as-is**: quais dados são atualizados juntos, quando nascem, quem os grava, como o negócio os chama.

Na Fase 2, o modelo do as-is é **confrontado** com o alvo, e o alvo é **revisado**. Espera-se que ele mude.

Para garantia total, copie `docs/fase-2-insumos/` para o repositório do projeto só depois do gate 1.

## Sequência

```
FASE 1: ANÁLISE DO LEGADO                                 FASE 2: DEFINIÇÃO DA SOLUÇÃO
1.1 ──┬── 1.2 ── 1.3 ──┐                                  ┌── 2.1 ── 2.2 ──┐
      │                ├── 1.6 ── GATE 1 ─────────────────┤                ├── 2.3 ── 2.5 ── 2.6 ── GATE 2
      └── 1.4 ── 1.5 ──┘                                  └── 2.4 ─────────┘
```

- 1.2 e 1.3 (técnico) andam em paralelo com 1.4 e 1.5 (negócio). A 1.6 junta as duas frentes.
- A Fase 2 pode começar **por segmento** quando o diagnóstico daquele segmento passou no gate 1 (por exemplo, serviços antes de imóvel, na mesma ordem das passadas do event storming).
- Dentro de cada fase, trabalhe em ciclos curtos: num legado mal documentado, descobertas tardias são inevitáveis. A baseline formal só acontece no gate.

## Fase 1: Análise do legado

### 1.1 Planejamento
- **Tarefas:** escopo (tabelas, arquivos, segmentos, período de histórico); partes interessadas e quem decide cada assunto; acesso aos dados (ambiente autorizado, LGPD, mascaramento); datas das extrações, incluindo **dois snapshots** com intervalo de 15 a 30 dias para a análise de mudança conjunta; cronograma; ajustes nos critérios dos gates.
- **Responsáveis:** gerente do projeto, patrocinador, DBA, segurança.
- **Entregável:** plano da análise (`modelos/plano-analise.md`).

### 1.2 Inventário técnico
- **Tarefas:** catalogar tabelas e copybooks (volume, chaves, índices, relacionamentos); analisar **todos os programas que gravam** as tabelas do escopo (matriz CRUD, colunas gravadas juntas, regras, cálculos, constantes); analisar os JCL e a cadeia de jobs, com frequência do agendador; listar interfaces externas.
- **Responsáveis:** analistas de sistemas com apoio da sustentação do mainframe.
- **Ferramentas:** skill `cobol-jcl-analise`; prompts `/analisar-copybook`, `/analisar-programa-cobol`, `/analisar-jcl`; script `01-catalogo-db2.sql`.
- **Entregáveis:** inventário das fontes, fichas de programa, matriz CRUD, layouts, jobs.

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

### Gate 1: diagnóstico do legado aprovado
Checklist em `.github/skills/migracao-analise-metodo/references/gates.md`. Inclui a verificação de que **nenhum entregável da Fase 1 usa o vocabulário do modelo-alvo**. Prompt `/checar-gate`; ata em `modelos/ata-gate.md`.

## Fase 2: Definição da solução

### 2.1 Decisões de negócio
- **Tarefas:** resolver os hotspots; decidir que regras ficam, mudam ou caem (em especial as SIS); fazer o Example Mapping das regras principais.
- **Entregáveis:** regras do processo futuro com exemplos de aceite; hotspots resolvidos.

### 2.2 Confronto as-is × alvo e revisão do alvo
- **Tarefas:** comparar o modelo do as-is com o alvo (`docs/fase-2-insumos/modelo-alvo-v3/`); classificar cada diferença como "coincide", "diverge", "só no as-is" ou "só no alvo"; decidir, para cada divergência, entre alterar o alvo, tratar como contorno do legado ou abrir hotspot; registrar as decisões e atualizar o alvo; conferir os eventos do event storming contra os eventos do alvo; usar o gabarito do questionário (`docs/fase-2-insumos/gabarito-questionario-v3.md`) para marcar confirmações e divergências.
- **Ferramentas:** skill `mapeamento-origem-destino`; prompt `/confrontar-as-is-alvo`.
- **Entregáveis:** tabela de confronto, decisões sobre o alvo, alvo revisado.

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
