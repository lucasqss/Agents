---
name: db2-perfilamento
description: "Perfilamento de tabelas legadas Db2/mainframe (Fase 1, análise do legado). Use para inventariar tabelas pelo catálogo do Db2, gerar e adaptar os scripts SQL de perfilamento (preenchimento, cardinalidade, tipos, grupos repetidos, coocorrência, estados, chaves), descobrir QUAIS COLUNAS SÃO ATUALIZADAS JUNTAS comparando snapshots, em que estado cada coluna passa a ser preenchida, e interpretar os resultados em perguntas ao negócio. Não usa o modelo-alvo."
---

# Perfilamento de tabelas Db2 do legado

Descobre o que as tabelas do mainframe guardam **de fato**: o que é preenchido, com que valores, junto com o quê, em que momento e o que muda junto. É a subfase **1.3** do plano e fornece evidências para a **1.6** (skill `dominios-as-is`).

## Regras obrigatórias

1. **Fase 1 é cega ao modelo-alvo.** Não consulte o modelo-alvo, onde quer que esteja, e não use nomes do modelo novo. Descreva o legado com os nomes do legado. Hipóteses de significado usam o vocabulário do negócio (questionário, event storming).
2. **Dados sensíveis.** Nunca peça nem aceite no chat valores reais de CPF, CNPJ, nome, conta, endereço. Trabalhe com DDL, copybook, catálogo e **resultados agregados** (percentuais, contagens, valores de códigos). Os scripts rodam no ambiente autorizado; só o resultado agregado sai.
3. **Não invente significado.** Se o significado de uma coluna ou código não estiver no catálogo, no copybook, num programa ou numa resposta do negócio, registre como **pergunta**, não como fato.
4. **Toda conclusão cita a evidência**: script e resultado (ex.: "06-coocorrencia: Jaccard 0,97 com `NR_AGENCIA`").

## Scripts (`scripts/`)

| Script | Onde roda | O que faz | Quando |
|---|---|---|---|
| `01-catalogo-db2.sql` | Db2 | Colunas, índices, relacionamentos, volume por ano, amostra | Primeiro, com o DBA |
| `02-carga-postgres.sql` | PostgreSQL (psql) | Esquemas, catálogo, `CREATE TABLE` em texto | Depois da descarga |
| `03-longo.sql` | PostgreSQL | Funções de vazio + formato longo | Uma vez por tabela |
| `04-perfil-coluna.sql` | PostgreSQL | Perfil por coluna, tipo inferido, valores frequentes, formato de documento | Sempre |
| `05-grupos-repetidos.sql` | PostgreSQL | `_1.._n` pelo nome | Sempre |
| `06-coocorrencia.sql` | PostgreSQL | Colunas **preenchidas** juntas, blocos, padrões por linha | Sempre |
| `07-modalidade-ano.sql` | PostgreSQL | Preenchimento por modalidade e por ano | Quando houver coluna de tipo/modalidade e de data |
| `08-estados.sql` | PostgreSQL | Combinações de flags e códigos de situação | Sempre |
| `09-chaves-consistencia.sql` | PostgreSQL | Chaves candidatas, órfãos, regras violadas | Sempre |
| `10-mudanca-conjunta.sql` | PostgreSQL | Colunas **atualizadas** juntas entre dois snapshots; assinaturas de atualização; grupos; dependências | Quando houver 2 extrações em datas diferentes (ou tabela de histórico) |
| `11-preenchimento-por-estado.sql` | PostgreSQL | Em que estado cada coluna passa a ser preenchida | Quando houver coluna de situação |

Os scripts 02 a 11 foram testados em PostgreSQL 16 com dados sintéticos. Os nomes `tabela_pleito`, `cd_modalidade`, `dt_criacao`, `cd_situacao`, `nr_pedido` e as colunas dos exemplos são **marcadores**: troque pelos nomes reais antes de rodar.

O roteiro completo, com explicação de cada passo, está em `references/roteiro.md`.

## Protocolo

### A. Gerar ou adaptar scripts

1. Peça o DDL, o copybook ou o resultado de `01-catalogo-db2.sql` (sem dados).
2. Identifique: chave do registro, coluna de data de criação, coluna(s) de situação, coluna(s) de tipo/modalidade, colunas sensíveis.
3. Gere cópias dos scripts com os nomes reais e diga quais marcadores foram trocados.
4. Liste as convenções de vazio a confirmar com o DBA (datas sentinela, zeros, LOW-VALUES).

### B. Interpretar resultados

Para cada resultado colado pelo usuário, produza:

1. **Achados**: uma linha por achado, com a evidência.
2. **Hipóteses**: o que o achado sugere, com confiança (alta, média, baixa).
3. **Perguntas ao negócio ou ao DBA**: concretas, com números ("`CD_SIT` tem 7 códigos; 2 sem uso desde 2019: o que significam?").
4. **Atualizações na ficha por coluna** (`modelos/ficha-coluna.csv`).

Tabela de leitura:

| Sinal | Hipótese | Pergunta típica |
|---|---|---|
| `pct_util` < 1% | Caso raro, coluna abandonada ou erro | "Em que situação isso é preenchido? Ainda acontece?" |
| `MORTA` ou `CONSTANTE` | Sem uso | "Podemos considerar sem uso?" (confirme com o histórico por ano) |
| `FLAG` ou `CODIGO` | Estado, classificação ou parâmetro | "O que significa cada código? Quais ainda valem?" |
| Bloco de coocorrência (Jaccard ≥ 0,95) | Colunas do mesmo "assunto" | "Esse conjunto de dados descreve o quê?" |
| **Grupo de mudança conjunta** (10) | Colunas atualizadas pelo mesmo evento ou transação | "Que acontecimento faz esses dados mudarem juntos?" |
| **Assinatura de atualização** frequente (10) | Um tipo de atualização do processo | "Quando um pedido sofre exatamente essa mudança?" |
| Dependência c1 ⇒ c2 | c1 só muda/existe quando c2 muda/existe | "Quando isso é obrigatório?" |
| Grupo repetido | Coleção achatada | "Qual o máximo real? O que acontece quando passa?" |
| Coluna que nasce em um estado (11) | Dado produzido naquela fase | "O que acontece no processo quando o pedido chega nesse estado?" |
| Coluna que nasce ou morre num ano (07) | Mudança de regra ou versão do contrato | "O que mudou nessa data? Vale para grupos antigos?" |
| Combinação contraditória de flags (08) | Inconsistência ou estado não documentado | "Como isso aconteceu?" |

Diferença importante: **coocorrência** (06) diz o que está preenchido junto **numa foto**; **mudança conjunta** (10) diz o que é **alterado junto ao longo do tempo**. Colunas preenchidas juntas mas alteradas em momentos diferentes provavelmente pertencem a momentos (ou entidades) diferentes. A skill `dominios-as-is` combina as duas.

## Saídas

Salvar em `entregaveis/fase-1-analise-legado/1.3-perfilamento/`:
- `ficha-coluna.csv` (modelo em `modelos/ficha-coluna.csv`);
- `relatorio-qualidade.md` (modelo em `modelos/relatorio-qualidade.md`);
- resultados exportados dos scripts (CSV), sem dados sensíveis;
- `perguntas.md`: pauta para o negócio, agrupada por bloco.

Os resultados de 06, 07, 10 e 11 também vão para `entregaveis/fase-1-analise-legado/1.6-dominios-as-is/evidencias/`.
