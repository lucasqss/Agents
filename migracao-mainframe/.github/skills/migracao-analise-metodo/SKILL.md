---
name: migracao-analise-metodo
description: "Método da etapa de análise da migração do mainframe para o novo sistema Java, em modelo cascata com duas fases e gates formais: Fase 1, Análise do legado (planejamento, inventário de COBOL/Natural/JCL/Db2/Adabas, perfilamento, processo atual com o negócio, catálogo de regras, domínios do as-is, especificação do as-is com casos de uso, ciclo de vida e integrações) e Fase 2, Definição da solução (decisões de negócio, confronto manual as-is × alvo, mapeamento origem → destino, requisitos da migração, critérios de aceite, rastreabilidade e baseline). Use para saber o que fazer, em que ordem, com qual skill, prompt e template, onde salvar cada entregável e como checar um gate."
---

# Método da análise da migração

Ponto de entrada do kit. Diz **o que fazer, em que ordem, com que ferramenta e onde salvar**. O plano completo, para leitura humana, está em `docs/plano-analise-migracao.md`.

## Princípios

1. **Fase 1 é cega ao modelo-alvo.** Na Fase 1 ninguém (pessoa ou agente) consulta o modelo-alvo nem usa nomes do modelo novo. O legado é descrito como é, e os domínios do as-is nascem das evidências. O alvo só entra na Fase 2, quando o responsável pela análise o **confronta e revisa manualmente**; nenhuma skill ou prompt do kit faz esse confronto.
2. **Toda afirmação tem origem.** Rótulos: `[CONTRATO]`, `[PORTAL]`, `[FORMULÁRIO]`, `[POLÍTICA INTERNA]` (a confirmar com o negócio), `[CODIGO]` (extraída de programa, com localização), `[DADO]` (evidência do perfilamento), `[NEGÓCIO]` (dita em entrevista ou workshop, com quem e quando), `[INFERÊNCIA]`.
3. **Marcas:** **V** = varia pela versão do contrato do grupo (data de inauguração); **SIS** = existe por limitação do sistema atual.
4. **Dados sensíveis.** Nenhum valor real de CPF, CNPJ, nome, conta ou endereço no chat, nos entregáveis ou no repositório. Só layout, código e agregados.
5. **Não invente.** Lacuna vira pergunta ou hotspot, com dono.

## Fases, subfases e ferramentas

### Fase 1: Análise do legado (pergunta: o que existe hoje e como funciona?)

| Subfase | Tarefas | Skill | Prompts | Templates | Pasta de saída |
|---|---|---|---|---|---|
| 1.1 Planejamento | Escopo (tabelas, segmentos, período), partes interessadas e quem decide, acesso aos dados e LGPD, cronograma, critérios dos gates | esta | — | `plano-analise.md` | `1.1-planejamento/` |
| 1.2 Inventário técnico | Tabelas, copybooks, programas e JCL, matriz CRUD, cadeia de jobs, interfaces | `cobol-jcl-analise` (fluxo em camadas), `db2-perfilamento` (script 01) | scripts `extrair_cobol.py` e `conferir_fichas.py`; `ficha-modulo` e `ficha-copybook-jcl` (modelo menor); `sintetizar-modulos` (Claude); manual: `analisar-copybook`, `analisar-programa-cobol`, `analisar-jcl` | `inventario-extracao.md`, `fichas-modulo/`, `matriz-crud.csv`, `sintese-<escopo>.md` | `1.2-inventario/` |
| 1.3 Perfilamento e qualidade | Scripts 02–09, ficha por coluna, relatório de qualidade, pauta de perguntas | `db2-perfilamento` | `gerar-scripts-perfilamento`, `interpretar-perfil`, `ficha-coluna` | `ficha-coluna.csv`, `relatorio-qualidade.md` | `1.3-perfilamento/` |
| 1.4 Processo atual | Questionário, event storming, Domain Storytelling | `consorcio-bb-especialista` (só referências de regra) | `transcrever-event-storming` | `hotspots.csv` | `1.4-processo-atual/` |
| 1.5 Regras atuais | Catálogo com origem, V, SIS; regras do código; divergências entre fontes | `cobol-jcl-analise`, `consorcio-bb-especialista`, `consorcio-regulatorio` | `catalogar-regras` | `catalogo-regras.csv` | `1.5-regras/` |
| 1.6 Domínios do as-is | Scripts 10–11, grupos de atualização, ciclo de vida, entidades, fronteiras | `dominios-as-is`, `db2-perfilamento` | `grupos-atualizacao`, `propor-dominios-as-is` | `grupos-atualizacao.csv`, `modelo-dominio-as-is.md` | `1.6-dominios-as-is/` |
| 1.7 Especificação do as-is | Casos de uso (cada opção de menu, transação ou job é candidata), ciclo de vida das entidades, integrações externas, visão geral, diagramas PlantUML de sequência, estados e contexto; validação com o negócio | `requisitos-legado` | scripts `extrair_natural.py`, `extrair_generico.py`, `montar_candidatos.py`, `conferir_especificacoes.py`; `rascunhar-caso-uso` (modelo menor); `especificar-caso-uso`, `especificar-ciclo-vida`, `catalogar-integracoes`, `visao-geral-as-is` (Claude) | `caso-uso-as-is.md`, `ciclo-vida-as-is.md`, `catalogo-casos-uso.csv`, `catalogo-integracoes.csv`, `visao-geral-as-is.md` | `1.7-especificacao-as-is/` |
| **Gate 1** | Diagnóstico e modelo do as-is aprovados | esta (`references/gates.md`) | `checar-gate` | `ata-gate.md` | `gate-1/` |

Pastas relativas a `entregaveis/fase-1-analise-legado/`.

Paralelismo: 1.2→1.3 (técnico) em paralelo com 1.4→1.5 (negócio). 1.6 precisa de 1.2, 1.3 e 1.4. 1.7 precisa de 1.2, 1.5 e 1.6 (os rascunhos de caso de uso podem começar logo depois das fichas da 1.2).

### Fase 2: Definição da solução (pergunta: como deve ficar e como os dados chegam lá?)

| Subfase | Tarefas | Skill | Prompts | Templates | Pasta de saída |
|---|---|---|---|---|---|
| 2.1 Decisões de negócio | Resolver hotspots, decidir regras que ficam, mudam ou caem (SIS), Example Mapping | `consorcio-bb-especialista` (todas as referências) | — | `hotspots.csv`, `catalogo-regras.csv` | `2.1-decisoes/` |
| 2.2 Confronto as-is × alvo (**manual**) | O responsável pela análise compara o modelo do as-is com o alvo, registra decisões e revisa o alvo | — (sem agente) | — | alvo revisado, `decisoes-alvo.md` (apoio opcional: `modelos/confronto-as-is-alvo.csv`) | `2.2-confronto/` |
| 2.3 Mapeamento | Especificação coluna a coluna, de-para de códigos, decomposição, matriz de estados, inválidos | `mapeamento-origem-destino` | `mapear-tabela`, `matriz-estados` | `especificacao-mapeamento.csv`, `matriz-estados.csv` | `2.3-mapeamento/` |
| 2.4 Requisitos da migração | Escopo de dados e histórico, estratégia de virada, pedidos em andamento, rastreio, não funcionais, LGPD, compliance | esta, `consorcio-regulatorio` | — | `requisitos-migracao.md` | `2.4-requisitos/` |
| 2.5 Critérios de aceite | Reconciliação, amostra de referência, casos de teste | esta | — | `criterios-reconciliacao.md` | `2.5-aceite/` |
| 2.6 Rastreabilidade e baseline | RTM, revisão formal, baseline | esta (`references/rastreabilidade.md`) | `checar-gate` | `rtm.csv`, `ata-gate.md` | `2.6-baseline/` |
| **Gate 2** | Solução definida | esta (`references/gates.md`) | `checar-gate` | `ata-gate.md` | `gate-2/` |

Pastas relativas a `entregaveis/fase-2-definicao-solucao/`.

A Fase 2 pode começar **por segmento** (ex.: serviços) quando o diagnóstico daquele segmento passou no gate 1.

## Como responder a pedidos

- "O que faço agora?": verifique o que já existe em `entregaveis/` e indique a próxima tarefa, com skill, prompt e template.
- "Posso passar no gate?": use `references/gates.md` e liste item a item o que está ok, o que falta e onde.
- Pedido de Fase 2 sem gate 1 aprovado: avise e liste o que falta. Exceção explícita do usuário deve ser registrada na ata.
- Riscos e como mitigá-los: `references/riscos.md`.
