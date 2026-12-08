# Kit de análise da migração do mainframe: pagamento do consórcio

Kit autocontido para conduzir a **etapa de análise** da migração das tabelas legadas do mainframe (Db2, COBOL, JCL) do pagamento do consórcio BB para o novo sistema em Java. Ele foi feito para ser usado com o **GitHub Copilot** (modo agente) e funciona com outros agentes que leem `AGENTS.md`.

## O que tem aqui

| Caminho | O que é |
|---|---|
| [`docs/plano-analise-migracao.md`](docs/plano-analise-migracao.md) | **Comece aqui.** O plano: duas fases, subfases, tarefas, entregáveis, gates, riscos |
| [`AGENTS.md`](AGENTS.md) | Regras e mapa de skills e prompts para os agentes |
| [`.github/copilot-instructions.md`](.github/copilot-instructions.md) | Instruções curtas que o Copilot carrega sempre |
| [`.github/skills/`](.github/skills/) | Skills: método, COBOL/JCL, perfilamento Db2, domínios do as-is, mapeamento, e as três de domínio do consórcio |
| [`.github/prompts/`](.github/prompts/) | 13 prompts (`/nome` no chat), um por tarefa repetitiva |
| [`modelos/`](modelos/) | Modelos (md e csv) de todos os entregáveis |
| [`entregaveis/`](entregaveis/) | Onde os entregáveis de cada fase são salvos |
| [`docs/event-storming/`](docs/event-storming/) | Plano e guia de facilitação do event storming (subfase 1.4) |
| [`docs/entrevista-negocio/`](docs/entrevista-negocio/) | Questionário ao negócio (subfase 1.4) |

## Princípio: a Fase 1 é cega ao modelo-alvo

A análise do legado descreve o que existe **sem olhar para o modelo novo**. A partir das evidências, ela diz quais dados são atualizados juntos, quando nascem, quem os grava, e **propõe domínios do as-is**. O modelo-alvo só entra na Fase 2.

**O modelo-alvo não faz parte do kit, e o confronto as-is × alvo (2.2) é manual.** O responsável pela análise compara o modelo do as-is com o alvo, decide e revisa o alvo. Nenhuma skill ou prompt faz essa comparação. Depois, os prompts da Fase 2 (`/mapear-tabela`, `/matriz-estados`) partem do alvo revisado que você fornecer (por exemplo, em `entregaveis/fase-2-definicao-solucao/2.2-confronto/`).

A regra está no `AGENTS.md`, nas instruções do Copilot, em cada skill e em cada prompt da Fase 1. É uma regra por instrução, não um bloqueio técnico. Para garantia total, não coloque o modelo-alvo no repositório do projeto antes do gate 1.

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
| `dominios-as-is` | nova | 1 |
| `mapeamento-origem-destino` | nova | 2 |
| `consorcio-bb-especialista` | cópia da skill do repositório Claudio | 1 (regras) e 2 |
| `consorcio-regulatorio` | cópia da skill da organização | 1 e 2 |
| `consorcio-utilizacao-credito` | cópia da skill da organização | 1 (regras) e 2 |

As três skills de domínio são **cópias**. Quando a original mudar, atualize a cópia.

## Cuidados

- **Dados sensíveis:** os scripts de perfilamento rodam no ambiente autorizado. Só resultados agregados entram no chat e no repositório.
- **Modelos corporativos:** as skills foram escritas passo a passo, com formatos de saída fixos, para funcionar bem também com modelos menos capazes. Mesmo assim, revise as conclusões: toda afirmação deve trazer a evidência e a origem.
