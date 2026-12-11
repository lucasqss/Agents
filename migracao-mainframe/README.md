# Kit de análise da migração do mainframe: pagamento do consórcio

Kit autocontido para conduzir a **etapa de análise** da migração das tabelas legadas do mainframe (Db2, Adabas, COBOL, Natural, JCL) do pagamento do consórcio BB para o novo sistema em Java. Ele foi feito para ser usado com o **GitHub Copilot** (modo agente) e funciona com outros agentes que leem `AGENTS.md`.

## O que tem aqui

| Caminho | O que é |
|---|---|
| [`docs/plano-analise-migracao.md`](docs/plano-analise-migracao.md) | **Comece aqui.** O plano: duas fases, subfases, tarefas, entregáveis, gates, riscos |
| [`AGENTS.md`](AGENTS.md) | Regras e mapa de skills e prompts para os agentes |
| [`.github/copilot-instructions.md`](.github/copilot-instructions.md) | Instruções curtas que o Copilot carrega sempre |
| [`.github/skills/`](.github/skills/) | Skills: método, COBOL/JCL, requisitos do legado (Natural e outras tecnologias, casos de uso), perfilamento Db2, domínios do as-is, mapeamento, e as três de domínio do consórcio |
| [`.github/prompts/`](.github/prompts/) | 21 prompts (`/nome` no chat), um por tarefa repetitiva |
| [`legado/`](legado/) | Onde colocar os fontes do mainframe (COBOL, copybooks, JCL, DDL, Natural, outras tecnologias) |
| [`modelos/`](modelos/) | Modelos (md e csv) de todos os entregáveis |
| [`entregaveis/`](entregaveis/) | Onde os entregáveis de cada fase são salvos |
| [`docs/event-storming/`](docs/event-storming/) | Plano e guia de facilitação do event storming (subfase 1.4) |
| [`docs/entrevista-negocio/`](docs/entrevista-negocio/) | Questionário ao negócio (subfase 1.4) |

## Princípio: a Fase 1 é cega ao modelo-alvo

A análise do legado descreve o que existe **sem olhar para o modelo novo**. A partir das evidências, ela diz quais dados são atualizados juntos, quando nascem, quem os grava, e **propõe domínios do as-is**. O modelo-alvo só entra na Fase 2.

**O modelo-alvo não faz parte do kit, e o confronto as-is × alvo (2.2) é manual.** O responsável pela análise compara o modelo do as-is com o alvo, decide e revisa o alvo. Nenhuma skill ou prompt faz essa comparação. Depois, os prompts da Fase 2 (`/mapear-tabela`, `/matriz-estados`) partem do alvo revisado que você fornecer (por exemplo, em `entregaveis/fase-2-definicao-solucao/2.2-confronto/`).

A regra está no `AGENTS.md`, nas instruções do Copilot, em cada skill e em cada prompt da Fase 1. É uma regra por instrução, não um bloqueio técnico. Para garantia total, não coloque o modelo-alvo no repositório do projeto antes do gate 1.

## Qual modelo usa cada etapa

O trabalho pesado e repetitivo fica com scripts e modelos menores; o modelo forte só analisa. Veja a seção "Fluxo em camadas" das skills `cobol-jcl-analise` e `requisitos-legado`.

| Etapa | Quem faz | Ferramenta |
|---|---|---|
| Extração mecânica do COBOL, copybooks, JCL e DDL | script Python (sem LLM) | `extrair_cobol.py` |
| Extração mecânica do Natural (Adabas e Natural SQL) e de outras tecnologias | script Python (sem LLM) | `extrair_natural.py`, `extrair_generico.py` |
| Candidatos a caso de uso e integração, cadeias de chamadas, esqueletos de sequência | script Python (sem LLM) | `montar_candidatos.py` |
| Ficha extrativa de cada módulo | modelo menor (ex.: DeepSeek, Qwen) | `/ficha-modulo`, `/ficha-copybook-jcl` |
| Conferência das fichas | script Python (sem LLM) | `conferir_fichas.py` |
| Rascunho de caso de uso (cópia da cadeia e das fichas) | modelo menor | `/rascunhar-caso-uso` |
| Conferência da especificação | script Python (sem LLM) | `conferir_especificacoes.py` |
| Especificação do as-is: casos de uso, ciclo de vida, integrações, visão geral | modelo forte (Claude) | `/especificar-caso-uso`, `/especificar-ciclo-vida`, `/catalogar-integracoes`, `/visao-geral-as-is` |
| Análise: unidades de trabalho, grupos, regras, domínios, perguntas | modelo forte (Claude) | `/sintetizar-modulos`, `/grupos-atualizacao`, `/catalogar-regras`, `/propor-dominios-as-is`, `/checar-gate` |
| Interpretação de perfilamento, transcrição de workshop | modelo forte ou menor, com revisão | `/interpretar-perfil`, `/ficha-coluna`, `/transcrever-event-storming` |

Sequência para os fontes:

1. Coloque os fontes em `legado/` (ver [`legado/README.md`](legado/README.md)).
2. Extração, da raiz do kit (com `I=entregaveis/fase-1-analise-legado/1.2-inventario`):
   - `python3 .github/skills/cobol-jcl-analise/scripts/extrair_cobol.py legado $I` (sempre primeiro: lê os JCLs);
   - `python3 .github/skills/requisitos-legado/scripts/extrair_natural.py legado $I` (se houver `legado/natural/`);
   - `python3 .github/skills/requisitos-legado/scripts/extrair_generico.py legado $I --tecnologia <nome>` (uma vez por pasta de `legado/outros/`);
   - `python3 .github/skills/requisitos-legado/scripts/montar_candidatos.py $I`.
3. Com o modelo menor, `/ficha-modulo` em chats novos até a `fila-modulos.csv` não ter mais `pendente`.
4. `python3 .github/skills/cobol-jcl-analise/scripts/conferir_fichas.py legado entregaveis/fase-1-analise-legado/1.2-inventario` e refaça (`/ficha-modulo`) as que ficarem `refazer`.
5. Com o Claude, `/sintetizar-modulos` por tabela, job ou grupo de módulos.
6. Especificação do as-is (1.7): `/rascunhar-caso-uso` com o modelo menor, um candidato por chat; `python3 .github/skills/requisitos-legado/scripts/conferir_especificacoes.py legado $I entregaveis/fase-1-analise-legado/1.7-especificacao-as-is`; com o Claude, `/especificar-caso-uso`, `/especificar-ciclo-vida`, `/catalogar-integracoes`, `/visao-geral-as-is`; depois, validação com o negócio.

Requisito: Python 3, só biblioteca padrão.

## Como usar no projeto

1. **Copie o conteúdo desta pasta para a raiz do repositório do projeto**, incluindo `.github/` e `AGENTS.md`. O Copilot só lê `.github/` e `AGENTS.md` na raiz. Se o repositório já tiver `AGENTS.md` ou `.github/copilot-instructions.md`, junte os conteúdos.
2. Confirme que o Copilot reconhece as skills e os prompts:
   - **skills:** o Copilot descobre `.github/skills/<nome>/SKILL.md` (agent skills). Se a versão do ambiente corporativo não suportar skills, o `AGENTS.md` aponta os caminhos e o agente lê os arquivos quando a tarefa pedir;
   - **prompts:** no VS Code, os arquivos `.github/prompts/*.prompt.md` aparecem com `/` no chat (pode ser preciso habilitar prompt files nas configurações). O frontmatter usa `mode: agent`; se a sua versão usar outro nome de campo, ajuste.
3. Abra o chat em modo agente e peça: "Use a skill migracao-analise-metodo: o que faço primeiro?".
4. Siga o plano. Cada prompt indica a skill e o modelo de saída.

## Skills

| Skill | Origem | Fase |
|---|---|---|
| `migracao-analise-metodo` | nova | 1 e 2 |
| `cobol-jcl-analise` | nova | 1 |
| `db2-perfilamento` | nova (roteiro de perfilamento + scripts testados em PostgreSQL 16) | 1 |
| `requisitos-legado` | nova | 1 |
| `dominios-as-is` | nova | 1 |
| `mapeamento-origem-destino` | nova | 2 |
| `consorcio-bb-especialista` | cópia da skill do repositório Claudio | 1 (regras) e 2 |
| `consorcio-regulatorio` | cópia da skill da organização | 1 e 2 |
| `consorcio-utilizacao-credito` | cópia da skill da organização | 1 (regras) e 2 |

As três skills de domínio são **cópias**. Quando a original mudar, atualize a cópia.

## Cuidados

- **Dados sensíveis:** os scripts de perfilamento rodam no ambiente autorizado. Só resultados agregados entram no chat e no repositório.
- **Modelos corporativos:** as skills foram escritas passo a passo, com formatos de saída fixos, para funcionar bem também com modelos menos capazes. Mesmo assim, revise as conclusões: toda afirmação deve trazer a evidência e a origem.
