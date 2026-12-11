# Instruções para agentes de código

Este arquivo vale para qualquer agente (GitHub Copilot, Claude Code, Codex, Cursor etc.). Ele descreve o **kit de análise da migração do mainframe** do pagamento do consórcio BB.

## Contexto

O projeto migra tabelas legadas do mainframe (Db2, Adabas, COBOL, Natural, JCL), largas e mal modeladas, para um novo sistema em Java. A análise segue um modelo cascata com duas fases e gates formais (`docs/plano-analise-migracao.md`):

- **Fase 1, Análise do legado:** inventário, perfilamento, processo atual, regras, **domínios propostos a partir do as-is** e **especificação do as-is** (casos de uso, ciclo de vida, integrações, diagramas PlantUML).
- **Fase 2, Definição da solução:** confronto as-is × alvo e revisão do alvo (**manuais**, feitos pelo responsável pela análise), mapeamento a partir do alvo revisado, requisitos da migração, aceite e baseline.

## Regras obrigatórias

1. **Fase 1 é cega ao modelo-alvo.** Em qualquer tarefa da Fase 1:
   - não consulte o modelo-alvo, onde quer que esteja;
   - não use nomes do modelo-alvo (ex.: "Processo de pagamento", "Plano de obra", "Uso de cota", "Recurso externo", "Modelo de processo");
   - não use `consorcio-bb-especialista/references/modelagem-dominio.md`, que é proposta de alvo;
   - nomeie com os nomes do legado ou com o vocabulário do negócio (questionário, event storming).
   Se o pedido não disser a fase, pergunte ou deduza pela pasta de saída (`entregaveis/fase-1-…` ou `fase-2-…`).
2. **Dados sensíveis.** Nunca peça, aceite, grave ou repita valores reais de CPF, CNPJ, nome, conta bancária ou endereço. Trabalhe com DDL, copybook, código e resultados agregados.
3. **Toda afirmação tem origem:** `[CONTRATO]`, `[PORTAL]`, `[FORMULÁRIO]`, `[POLÍTICA INTERNA]`, `[CODIGO]` (com programa e linha), `[DADO]` (com script e resultado), `[NEGÓCIO]`, `[INFERÊNCIA]`. Marque **V** quando a regra varia pela versão do contrato do grupo e **SIS** quando existe por limitação do sistema atual.
4. **Não invente** significado de coluna, código, percentual, prazo ou cláusula. Lacuna vira pergunta ou hotspot.
5. **Salve os entregáveis** nas pastas de `entregaveis/`, usando os modelos de `modelos/`.
6. **Nenhum agente faz o confronto as-is × alvo** (2.2) nem propõe mudanças no alvo. O responsável pela análise faz isso à mão. Na Fase 2, use o alvo revisado que o usuário fornecer, como está; o que não couber nele vira hotspot.
7. **Modelo forte não lê o fonte inteiro** (COBOL, Natural ou outro) quando há fichas conferidas: trabalhe sobre `1.2-inventario/` (resumo mecânico, fichas, CRUD, cadeias) e abra só o trecho `[Lnnn]` de uma dúvida. **Modelo menor**, ao rodar `/ficha-modulo` ou `/rascunhar-caso-uso`, segue só o prompt: copia com a linha citada, não interpreta.
9. **Especificação do as-is (1.7):** toda afirmação sobre o sistema cita `[OBJETO Lnnn]`; regras são citadas pelo ID `RN-nnn` do catálogo, nunca copiadas; casos de uso `UC-nn`, integrações `INT-nnn`; todo candidato `C-nnn`/`I-nnn` termina coberto ou descartado com motivo; diagramas em PlantUML.
8. Regras contratuais variam pela versão do contrato do grupo (data de inauguração). No código e no mapeamento, trate-as como **parâmetros versionados**, nunca como constantes.

## Skills

As skills ficam em `.github/skills/<nome>/SKILL.md`. Leia o `SKILL.md` **antes** de executar a tarefa; ele indica qual referência abrir. Não leia todas as referências de uma vez.

| Skill | Fase | Quando usar |
|---|---|---|
| `migracao-analise-metodo` | 1 e 2 | Ponto de entrada: o que fazer, em que ordem, com que skill, prompt e template; checagem de gates |
| `cobol-jcl-analise` | 1 | Copybooks, programas COBOL com SQL embutido, JCL: matriz CRUD, colunas gravadas juntas, regras, cálculos, cadeia de jobs. Tem o **fluxo em camadas** (script → ficha por modelo menor → conferência → síntese pelo modelo forte) e os scripts `extrair_cobol.py` e `conferir_fichas.py` |
| `requisitos-legado` | 1 | Especificação do sistema atual a partir do legado (Natural, COBOL, JCL e outras tecnologias; Adabas e Db2): candidatos a caso de uso por menu, transação e job, casos de uso, ciclo de vida, regras por ID, integrações, visão geral, diagramas PlantUML. Scripts `extrair_natural.py`, `extrair_generico.py`, `montar_candidatos.py`, `conferir_especificacoes.py` |
| `db2-perfilamento` | 1 | Catálogo Db2, scripts de perfilamento, mudança conjunta entre snapshots, preenchimento por estado, interpretação |
| `dominios-as-is` | 1 | Juntar as evidências de atualização conjunta e propor domínios, entidades e ciclos de vida do as-is |
| `consorcio-bb-especialista` | 1 (só referências de regra) e 2 | Regras do pagamento e da liberação do consórcio BB: modalidades, finalidades, documentos, garantias, FGTS, versões de contrato |
| `consorcio-regulatorio` | 1 e 2 | Lei 11.795, Res. BCB 285, normas do Bacen, compliance, LGPD |
| `consorcio-utilizacao-credito` | 1 (só regras) e 2 | Utilização do crédito pós-contemplação: regras, garantias. Seus modelos de estados e BPMN são genéricos; na Fase 1, não os use como molde do as-is |
| `mapeamento-origem-destino` | 2 | A partir do alvo revisado fornecido pelo usuário: especificação de mapeamento, matriz de estados, conversões de dados do mainframe. Não faz confronto |

## Prompts

Os prompts ficam em `.github/prompts/` e são chamados com `/nome` no chat. Cada um indica a fase, a skill e o modelo de saída.

- **Fase 1, legado em camadas:** `ficha-modulo` e `ficha-copybook-jcl` (modelo menor, depois dos extratores), `sintetizar-modulos` (modelo forte, depois do script `conferir_fichas.py`). Ver "Fluxo em camadas" em `cobol-jcl-analise`.
- **Fase 1, especificação do as-is (1.7):** `rascunhar-caso-uso` (modelo menor, depois do `montar_candidatos.py`), `especificar-caso-uso`, `especificar-ciclo-vida`, `catalogar-integracoes`, `visao-geral-as-is` (modelo forte, conferidos pelo `conferir_especificacoes.py`). Ver a skill `requisitos-legado`.
- **Fase 1:** `analisar-copybook`, `analisar-programa-cobol`, `analisar-jcl` (caminho manual, um módulo isolado), `gerar-scripts-perfilamento`, `interpretar-perfil`, `ficha-coluna`, `grupos-atualizacao`, `propor-dominios-as-is`, `catalogar-regras`, `transcrever-event-storming`.
- **Fase 2:** `mapear-tabela`, `matriz-estados` (ambos exigem o alvo revisado).
- **Gates:** `checar-gate`.

## Para incluir uma skill nova

Crie `.github/skills/<nome>/SKILL.md` com frontmatter `name` (igual ao nome da pasta) e `description` (quando usar), e acrescente uma linha na tabela acima, com a fase.
