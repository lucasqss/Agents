---
name: requisitos-legado
description: "Especificação de requisitos do sistema ATUAL (as-is) a partir do legado de mainframe: Natural (online e batch, Adabas e Natural SQL), COBOL (batch e CICS, Db2), JCL e outras tecnologias descobertas durante a leitura. Use para tirar do legado casos de uso (cada opção de menu, transação ou job é candidata), ciclo de vida das entidades, regras de negócio por ID, catálogo de integrações externas, visão geral do sistema atual e diagramas PlantUML de sequência, de estados e de contexto. Fase 1, subfase 1.7: não usa o modelo-alvo."
---

# Requisitos do legado (especificação do as-is)

O legado não tem documentação confiável, mas tem pontos de entrada: cada opção de menu do Natural, cada transação CICS e cada job batch faz alguma coisa para alguém. Esta skill transforma esses pontos de entrada em **documentos de negócio do sistema atual**, com cada afirmação ligada ao objeto e à linha que a provam. É a subfase **1.7** e usa o que as subfases 1.2 (inventário), 1.4 (processo atual), 1.5 (regras) e 1.6 (domínios do as-is) produziram.

## Regras obrigatórias

1. **Fase 1 é cega ao modelo-alvo.** Descreva o sistema **como ele é**. Não consulte o modelo-alvo, não use seus nomes e não proponha o produto novo: documento de visão e casos de uso do sistema novo ficam para a Fase 2.
2. **Toda afirmação sobre o sistema cita `[OBJETO Lnnn]`** (ou `[OBJETO Lnnn-mmm]`), com o nome do objeto como está em `1.2-inventario/extracao/`. Código copiado vai entre crases, igual ao fonte. O que não tem citação é pergunta ou vem do negócio (event storming, questionário), e o texto diz de onde.
3. **Regra uma vez só.** Regras ficam em `1.5-regras/catalogo-regras.csv` com ID `RN-nnn`. Caso de uso e ciclo de vida **citam o ID**; não copiam a regra. Regra nova encontrada aqui entra no catálogo antes de ser citada.
4. **IDs estáveis:** caso de uso `UC-nn`, integração `INT-nnn`, regra `RN-nnn`. Candidatos gerados pelo script: `C-nnn` (caso de uso) e `I-nnn` (integração). Todo candidato termina em um caso de uso, numa fusão ou num descarte com motivo.
5. **Marcas:** **SIS** para o que existe por limitação do sistema (tela com 5 linhas, `OCCURS 5`, campo reaproveitado); **V** para o que varia pela versão do contrato do grupo. Passos feitos fora do sistema aparecem como tal, com a sessão do event storming.
6. **Sem dados reais.** Código, layouts e contagens agregadas. Nunca CPF, CNPJ, nome, conta ou endereço.

## Documentos produzidos

Em `entregaveis/fase-1-analise-legado/1.7-especificacao-as-is/`:

| Documento | Modelo | Conteúdo |
|---|---|---|
| `visao-geral-as-is.md` | [visao-geral-as-is.md](../../../modelos/visao-geral-as-is.md) | Propósito, atores, sistemas vizinhos, diagrama de contexto, mapa de funcionalidades (menus, transações, jobs → UC), tecnologias encontradas, o que não foi analisado |
| `catalogo-casos-uso.csv` | [catalogo-casos-uso.csv](../../../modelos/catalogo-casos-uso.csv) | Um caso de uso por linha: ator, gatilho, candidatos de origem, entidades, regras, integrações, status |
| `casos-uso/UC-nn-<nome>.md` | [caso-uso-as-is.md](../../../modelos/caso-uso-as-is.md) | Especificação completa: pré e pós-condições com estado, fluxo principal citado, alternativos, exceções, regras por ID, dados, integrações, diagrama de sequência, passos fora do sistema, perguntas |
| `ciclo-vida/<ENTIDADE>.md` | [ciclo-vida-as-is.md](../../../modelos/ciclo-vida-as-is.md) | Estados, transições (caso de uso, guarda, onde grava), diagrama de estados, combinações vistas nos dados, inconsistências |
| `catalogo-integracoes.csv` | [catalogo-integracoes.csv](../../../modelos/catalogo-integracoes.csv) | Cada interface externa: direção, meio, identificador, parceiro, layout, frequência, casos de uso |
| `conferencia-especificacoes.md` | gerado | Resultado do `conferir_especificacoes.py` |

## Fluxo em camadas

O Claude **não lê o código**: lê cadeias geradas por script, fichas conferidas e rascunhos conferidos.

| Camada | Quem faz | O quê | Como |
|---|---|---|---|
| 0. Extração | script, sem LLM | COBOL, JCL e DDL (já existia); Natural (tipos de objeto, mapas, `DECIDE`, `CALLNAT`/`FETCH`, Adabas e Natural SQL, `END TRANSACTION`, `REINPUT`); tecnologia sem extrator (blocos e linhas de interesse) | `extrair_cobol.py` → `extrair_natural.py` → `extrair_generico.py --tecnologia X` (um por tecnologia) |
| 0. Candidatos | script, sem LLM | Árvore de menus com rótulo do mapa, candidatos a caso de uso, cadeia de chamadas e eventos em ordem de execução, esqueleto PlantUML de sequência, candidatos a integração | `montar_candidatos.py` |
| 1. Fichas | modelo menor | Ficha extrativa por objeto (qualquer tecnologia) | `/ficha-modulo`, conferida por `conferir_fichas.py` |
| 1. Rascunho de caso de uso | modelo menor | Preenche o modelo copiando a cadeia e as fichas: gatilho, passos citados, exceções de `REINPUT`, dados, esqueleto de sequência | `/rascunhar-caso-uso`, um candidato por chat |
| 1b. Conferência | script, sem LLM | Citações e trechos, IDs de regra/UC/integração/candidato, cobertura dos candidatos, títulos, PlantUML, sobras do modelo; atualiza o status | `conferir_especificacoes.py` |
| 2. Especificação | Claude | Nome, fusão ou divisão, fluxos alternativos, regras por ID, SIS e V, passos fora do sistema, sequência final; ciclo de vida; integrações; visão geral | `/especificar-caso-uso`, `/especificar-ciclo-vida`, `/catalogar-integracoes`, `/visao-geral-as-is` |
| 3. Validação | negócio | Walkthrough de cada caso de uso e ciclo de vida; Example Mapping nas regras duvidosas; status `validado` | sessão com o negócio |

Comandos (da raiz do kit):

```bash
L=legado; I=entregaveis/fase-1-analise-legado/1.2-inventario
python3 .github/skills/cobol-jcl-analise/scripts/extrair_cobol.py $L $I       # COBOL, JCL, DDL (sempre primeiro)
python3 .github/skills/requisitos-legado/scripts/extrair_natural.py $L $I     # legado/natural/
python3 .github/skills/requisitos-legado/scripts/extrair_generico.py $L $I --tecnologia easytrieve   # legado/outros/easytrieve/
python3 .github/skills/requisitos-legado/scripts/montar_candidatos.py $I
python3 .github/skills/cobol-jcl-analise/scripts/conferir_fichas.py $L $I
python3 .github/skills/requisitos-legado/scripts/conferir_especificacoes.py $L $I entregaveis/fase-1-analise-legado/1.7-especificacao-as-is [--plantuml plantuml.jar]
python3 .github/skills/requisitos-legado/scripts/testes/testar.py              # teste com fontes sintéticos
```

Ordem de produção: inventário e fichas (1.2) → regras (1.5) e domínios do as-is (1.6) → rascunhos de caso de uso → especificação dos casos de uso → ciclos de vida → integrações → visão geral → conferência → validação → gate 1.

## Granularidade dos casos de uso

Leia [references/casos-uso.md](references/casos-uso.md). Em resumo:

- **Opção de menu = candidata.** Um caso de uso é um objetivo do ator, não uma tela.
- Opções que são variantes do mesmo fluxo (consulta por CPF e por número) → **um** caso de uso com fluxos alternativos.
- Uma opção que serve vários objetivos (`DECIDE ON` por código de função, tela de "manutenção") → "Manter X" com subfluxos incluir, alterar, excluir, ou vários casos de uso se os objetivos forem de atores diferentes.
- Submenu é navegação, não caso de uso.
- Cada job batch (ou cadeia de jobs com um só objetivo) → caso de uso com ator **Agendador**.
- Integração de entrada que dispara processamento → caso de uso com ator **sistema externo**.
- Objeto não alcançado por nenhum menu, transação ou job → pergunta (código morto? chamado por fora?).

## Referências

| Arquivo | Quando abrir |
|---|---|
| [references/casos-uso.md](references/casos-uso.md) | Ler menus, transações e jobs e virar casos de uso; fluxos alternativos e exceções; exemplo |
| [references/natural.md](references/natural.md) | Objetos Natural, mapas, `CALLNAT`/`FETCH`, Adabas × Db2, `END TRANSACTION`, Natural batch, exportação dos fontes |
| [references/ciclo-vida.md](references/ciclo-vida.md) | Estados, transições, guardas, cruzamento com os dados |
| [references/plantuml.md](references/plantuml.md) | Convenções e esqueletos de sequência (online e batch), estados e contexto |
| [references/stacks-desconhecidas.md](references/stacks-desconhecidas.md) | Tecnologia nova encontrada na leitura: o que procurar e como registrar |

## Limites dos scripts

Parsing por linhas e expressões regulares, testado só com fontes sintéticos. No Natural: o tipo do objeto vem da extensão ou do conteúdo; o rótulo da opção vem do texto do mapa que começa com o valor (melhor esforço); `DECIDE`/`IF` não são resolvidos (a cadeia mostra todos os ramos); `CALLNAT` com nome em variável vira dependência não encontrada. Na extração genérica nada é interpretado. Na dúvida, o fonte manda: abra o trecho citado.
