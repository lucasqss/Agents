---
name: dominios-as-is
description: "Descoberta de domínios e entidades a partir do legado como ele é (Fase 1, subfase 1.6). Use depois do perfilamento e da análise de COBOL/JCL para responder QUAIS DADOS SÃO ATUALIZADOS JUNTOS, em que momento do processo cada grupo nasce e muda, quem o grava, e para PROPOR domínios, entidades, valores e coleções do as-is com evidências. Proibido usar o modelo-alvo: a proposta nasce só das evidências do legado e do vocabulário do negócio."
---

# Descoberta de domínios do as-is

Esta skill transforma as evidências do legado num **modelo de domínio do as-is**: que "coisas" o legado de fato gerencia, como elas se agrupam, quando nascem e mudam, e onde estão as fronteiras naturais. O confronto com o modelo-alvo acontece **só na Fase 2** e é **manual**, feito pelo responsável pela análise. Ele deve ser capaz de mudar o modelo-alvo; por isso não pode ser contaminado por ele.

## Regras obrigatórias

1. **Cegueira ao modelo-alvo.** Não consulte o modelo-alvo, onde quer que esteja, não cite nem pergunte sobre "o modelo novo". Se o usuário oferecer o modelo-alvo, recuse e explique que o confronto é a subfase 2.2, feita manualmente pelo responsável pela análise, sem agente.
2. **Vocabulário.** Nomeie grupos e entidades com:
   - termos do negócio colhidos no questionário e no event storming (`docs/entrevista-negocio/`, transcrições em `entregaveis/fase-1-analise-legado/1.4-processo-atual/`);
   - ou, sem termo de negócio, um nome descritivo neutro derivado das colunas ("Grupo BANCO-AGENCIA-PAGO").
   Nunca invente um nome "bonito" que não venha dessas fontes.
3. **Evidência sempre.** Toda proposta cita as evidências (tipo, fonte, número) e recebe um grau de confiança. Sem evidência, não é proposta: é pergunta.
4. **Dados sensíveis.** Trabalhe só com resultados agregados e com código.
5. **Proponha, não decida.** O modelo as-is é validado pelo negócio no gate 1.

## Entradas

| Evidência | Fonte | Onde está |
|---|---|---|
| E1. Atualização conjunta no código | `cobol-jcl-analise` (instrução e unidade de trabalho) | `1.6-dominios-as-is/evidencias/grupos-atualizacao.csv` (fonte = programa) |
| E2. Mudança conjunta nos dados | `db2-perfilamento/scripts/10-mudanca-conjunta.sql` | resultados exportados (grupos, assinaturas, dependências) |
| E3. Coocorrência de preenchimento | `06-coocorrencia.sql` | blocos e pares |
| E4. Momento de nascimento | `11-preenchimento-por-estado.sql`, `07-modalidade-ano.sql` | matriz coluna × estado / modalidade |
| E5. Estrutura | `04` (chaves), `05` (grupos repetidos), `09` (relacionamentos), copybooks (`REDEFINES`, `OCCURS`) | ficha por coluna, layouts |
| E6. Dono | matriz CRUD e cadeia de jobs | `1.2-inventario/matriz-crud.csv`, `jobs/` |
| E7. Linguagem do negócio | event storming, questionário, Domain Storytelling | `1.4-processo-atual/` |

Se faltar alguma evidência, siga com as que houver e registre a lacuna. E1 e E2 são as mais fortes para "atualizado junto"; E3 sozinha é fraca (coisas preenchidas juntas podem ter sido preenchidas em momentos diferentes).

## Método (passo a passo)

Detalhes e exemplos em `references/evidencias.md`, `references/criterios-entidade-valor.md` e `references/exemplo-trabalhado.md`.

1. **Matriz de evidências.** Uma linha por coluna; uma coluna por evidência, com o grupo ou bloco a que a coluna pertence em cada uma (E1 a E4) e o dono (E6). Modelo: `modelos/grupos-atualizacao.csv`.
2. **Grupos candidatos.** Junte colunas que caem juntas em **pelo menos duas** evidências, sendo uma delas E1 ou E2. Para cada grupo, registre a força: forte (E1 e E2 concordam), média (uma de E1/E2 + E3/E4), fraca (só E3/E4).
3. **Conflitos.** Quando as evidências discordam (preenchidas juntas mas alteradas em momentos diferentes; o código grava junto mas os dados mostram mudanças separadas), **não escolha em silêncio**: registre o conflito e a explicação provável (ex.: um programa grava o grupo inteiro por conveniência — `REWRITE` do registro todo).
4. **Classificar cada grupo** (`references/criterios-entidade-valor.md`):
   - **Entidade**: tem identidade própria (chave, ou é referenciada), ciclo de vida próprio (nasce, muda de situação, termina) e pode existir mais de uma por registro principal ou ser compartilhada.
   - **Valor**: descreve algo, sem identidade nem ciclo próprio; muda inteiro (substituído) ou nunca muda.
   - **Coleção**: grupo repetido (`OCCURS`, colunas `_1.._n`, tabela filha); cada item é entidade ou valor.
   - **Subtipo**: grupo que só existe para um tipo de registro (`REDEFINES`, preenchimento por modalidade).
   - **Controle técnico**: datas de atualização, usuário, flags de processamento batch. Registre, mas fora do domínio.
5. **Ciclo de vida.** Para cada entidade: em que estado/evento nasce (E4), que assinaturas de atualização a alteram (E2), quais programas a criam e alteram (E1, E6), se é apagada ou sobrescrita (perda de histórico).
6. **Relações.** Entre entidades: 1:1, 1:N, N:N, obrigatória ou opcional, com a evidência (chaves, dependências c1 ⇒ c2, grupos repetidos).
7. **Fronteiras de domínio.** Agrupe entidades em domínios candidatos pelos critérios:
   - **ritmo de mudança**: grupos que mudam em momentos diferentes do processo;
   - **dono**: grupos gravados por programas, jobs ou áreas diferentes;
   - **linguagem**: grupos que o negócio descreve com vocabulários diferentes;
   - **consistência**: o que precisa mudar junto na mesma transação fica no mesmo domínio.
   Para cada fronteira proposta, explique qual critério a sustenta.
8. **Pontos de dor do as-is.** Liste o que o legado faz mal e que o modelo deve tratar: histórico sobrescrito, mesma informação em dois lugares, grupos repetidos com limite técnico (**SIS**), estados contraditórios, subtipos misturados.
9. **Perguntas ao negócio.** Tudo que a evidência não decide.

## Saídas

Salvar em `entregaveis/fase-1-analise-legado/1.6-dominios-as-is/`:
- `grupos-atualizacao.csv`: matriz de evidências consolidada;
- `modelo-dominio-as-is.md`: modelo do as-is (template em `modelos/modelo-dominio-as-is.md`) com domínios, entidades, valores, coleções, subtipos, ciclos de vida, relações, fronteiras, pontos de dor e perguntas. **Cada item com evidência e confiança**;
- opcional: diagrama (PlantUML ou Mermaid) só com nomes do as-is.

## Critério de pronto (vai para o gate 1)

- Toda coluna no escopo está num grupo, classificada como controle técnico, ou listada como dúvida.
- Toda entidade tem ciclo de vida e dono, ou a lacuna está registrada.
- Toda fronteira de domínio tem pelo menos um critério explícito.
- Nenhum termo do modelo-alvo aparece no documento.
