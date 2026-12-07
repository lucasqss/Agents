# Perfilamento das tabelas legadas (mainframe) do pagamento do consórcio

Roteiro para descobrir o que as tabelas do mainframe guardam de fato antes de mapeá-las para o modelo v3 (`docs/v3/modelo-de-dominio.md` no repositório Claudio). O resultado alimenta os workshops com o negócio e a matriz de mapeamento coluna → v3.

**O que se busca:** entidades achatadas numa tabela larga, grupos repetidos, flags que na verdade são estados, colunas mortas ou que mudaram de sentido com o tempo, e as perguntas concretas a levar ao negócio.

**Dialetos:** a extração (passos 1 e 2) usa SQL do Db2. A análise pesada (passos 3 a 9) roda em **PostgreSQL**, sobre uma cópia carregada como texto. A carga como texto permite tratar qualquer tabela de forma genérica e evita processamento pesado no mainframe.

---

## 0. Antes de começar

| Item | Por quê |
|---|---|
| Autorização de acesso aos dados e ambiente aprovado pela segurança | Há CPF, nome, conta e valores. O perfilamento roda **dentro** de ambiente autorizado; só os resultados agregados saem de lá |
| Lista das colunas sensíveis (CPF/CNPJ, nome, conta, endereço, telefone, e-mail) | Essas colunas não entram na lista de valores mais frequentes (passo 4) |
| DDL ou copybook das tabelas, com o significado de cada coluna, se existir | Os `REMARKS` do catálogo e os comentários do copybook viram a primeira versão do dicionário |
| Um DBA ou sustentação do mainframe | Para extrair sem impacto (réplica, janela, `WITH UR`) e explicar convenções (valores vazios, datas sentinela) |
| Lista das tabelas envolvidas no pagamento e da coluna de data de criação de cada uma | É o recorte temporal dos passos 3 e 7 |

---

## 1. Inventário pelo catálogo do Db2

**Db2 for z/OS**: as estatísticas do `RUNSTATS` (`COLCARDF`, `LOW2KEY`, `HIGH2KEY`) dão uma primeira cardinalidade de graça. Elas podem estar desatualizadas; confira `STATSTIME`.

```sql
SELECT C.TBCREATOR, C.TBNAME, C.COLNO, C.NAME, C.COLTYPE, C.LENGTH, C.SCALE,
       C.NULLS, C.DEFAULT, C.COLCARDF, C.LOW2KEY, C.HIGH2KEY, C.STATSTIME, C.REMARKS
  FROM SYSIBM.SYSCOLUMNS C
 WHERE C.TBCREATOR = 'ESQUEMA'
   AND C.TBNAME IN ('TABELA_PLEITO', 'TABELA_PAGAMENTO')
 ORDER BY C.TBNAME, C.COLNO
  WITH UR;

-- Chaves e índices declarados (candidatos a identidade)
SELECT I.TBNAME, I.NAME AS INDICE, I.UNIQUERULE, K.COLSEQ, K.COLNAME
  FROM SYSIBM.SYSINDEXES I
  JOIN SYSIBM.SYSKEYS K ON K.IXCREATOR = I.CREATOR AND K.IXNAME = I.NAME
 WHERE I.TBCREATOR = 'ESQUEMA'
 ORDER BY I.TBNAME, I.NAME, K.COLSEQ
  WITH UR;

-- Relacionamentos declarados (no legado costumam ser raros)
SELECT CREATOR, TBNAME, RELNAME, REFTBCREATOR, REFTBNAME
  FROM SYSIBM.SYSRELS
 WHERE CREATOR = 'ESQUEMA'
  WITH UR;
```

**Db2 LUW**: o equivalente é `SYSCAT.COLUMNS` (`TABSCHEMA`, `TABNAME`, `COLNO`, `COLNAME`, `TYPENAME`, `LENGTH`, `SCALE`, `NULLS`, `COLCARD`, `REMARKS`), `SYSCAT.INDEXES` e `SYSCAT.REFERENCES`.

**Arquivo VSAM ou sequencial, sem Db2**: o inventário sai do copybook. Atenção a `REDEFINES` (a mesma área com dois significados, quase sempre um subtipo escondido), `OCCURS` (grupo repetido) e campos `COMP-3` (decimal compactado). Em Java, o JRecord lê arquivos pelo copybook.

Exporte o resultado para CSV (`catalogo.csv`): ele é carregado no passo 2.

---

## 2. Extração e carga no PostgreSQL de análise

### 2.1 Volume e recorte no Db2

```sql
SELECT YEAR(DT_CRIACAO) AS ANO, COUNT(*) AS QTD
  FROM ESQUEMA.TABELA_PLEITO
 GROUP BY YEAR(DT_CRIACAO)
 ORDER BY 1
  WITH UR;
```

Se o volume for grande, extraia todos os registros dos últimos anos e uma amostra dos anos anteriores. Uma amostra de **100 mil a 500 mil linhas** basta para o perfil. Para regras que mudam com a versão do contrato, não deixe nenhum ano de fora, mesmo com poucas linhas.

```sql
-- Amostra aleatória aproximada de 10%
SELECT * FROM ESQUEMA.TABELA_PLEITO
 WHERE RAND() < 0.10
  WITH UR;
```

### 2.2 Descarga

Use o utilitário `UNLOAD` com formato `DELIMITED` (ou `DSNTIAUL`), com conversão de EBCDIC para UTF-8. Combine com o DBA o delimitador e o tratamento de decimais e datas. **Não aplique `TRIM` nem conversão de tipo na extração**: espaços, zeros e datas sentinela são justamente o que se quer medir.

### 2.3 Carga como texto

```sql
CREATE SCHEMA IF NOT EXISTS perfil;
CREATE SCHEMA IF NOT EXISTS staging;

CREATE TABLE perfil.catalogo (
  tbcreator text, tbname text, colno int, name text, coltype text,
  length int, scale int, nulls text, "default" text, colcardf numeric,
  low2key text, high2key text, statstime text, remarks text,
  sensivel boolean NOT NULL DEFAULT false
);
-- \copy perfil.catalogo (tbcreator, ..., remarks) FROM 'catalogo.csv' WITH (FORMAT csv, HEADER true)

-- Marque as colunas sensíveis
UPDATE perfil.catalogo SET sensivel = true
 WHERE name IN ('NR_CPF_CNPJ', 'NM_CONSORCIADO', 'NR_CONTA' /* ... */);

-- Gera um CREATE TABLE por tabela, com todas as colunas como text
SELECT format('CREATE TABLE staging.%I (%s);',
              lower(tbname),
              string_agg(format('%I text', lower(name)), ', ' ORDER BY colno))
  FROM perfil.catalogo
 GROUP BY tbname
\gexec

-- \copy staging.tabela_pleito FROM 'tabela_pleito.csv' WITH (FORMAT csv, DELIMITER ';')
```

---

## 3. Preparação: linha numerada e formato "longo"

Cada linha da tabela vira várias linhas `(linha, coluna, valor)`. Com isso, as mesmas consultas servem para qualquer tabela, seja qual for o número de colunas.

```sql
-- Defina o que conta como "não preenchido".
-- Há dois níveis: vazio bruto (null ou só espaços) e vazio útil (inclui valores sentinela).
-- Zero pode ser valor legítimo (ex.: valor pago 0): por isso entra só no nível útil
-- e as duas contagens são guardadas lado a lado.
CREATE OR REPLACE FUNCTION perfil.vazio_bruto(v text) RETURNS boolean
LANGUAGE sql IMMUTABLE AS $$
  SELECT v IS NULL OR btrim(v) = ''
$$;

CREATE OR REPLACE FUNCTION perfil.vazio_util(v text) RETURNS boolean
LANGUAGE sql IMMUTABLE AS $$
  SELECT perfil.vazio_bruto(v)
      OR btrim(v) ~ '^[0]+([.,][0]+)?$'                       -- zeros
      OR btrim(v) IN ('0001-01-01', '00010101', '01.01.0001',
                      '9999-12-31', '99991231', '31.12.9999') -- datas sentinela
      OR v ~ '^\x00+$'                                         -- LOW-VALUES
$$;
-- Ajuste as sentinelas às convenções do seu mainframe (pergunte ao DBA).

-- Troque "tabela_pleito" pela tabela analisada; repita para cada uma.
DROP TABLE IF EXISTS perfil.longo;
CREATE TABLE perfil.longo AS
SELECT 'tabela_pleito'::text AS tabela, l.linha, e.key AS coluna, e.value AS valor
  FROM (SELECT row_number() OVER () AS linha, to_jsonb(t) AS j
          FROM staging.tabela_pleito t) l,
       jsonb_each_text(l.j) e;

CREATE INDEX ON perfil.longo (coluna);
CREATE INDEX ON perfil.longo (linha);

CREATE OR REPLACE VIEW perfil.ordem AS
SELECT table_name AS tabela, column_name AS coluna, ordinal_position AS ordinal
  FROM information_schema.columns
 WHERE table_schema = 'staging';
```

---

## 4. Perfil por coluna

```sql
DROP TABLE IF EXISTS perfil.coluna;
CREATE TABLE perfil.coluna AS
WITH base AS (
  SELECT tabela, coluna, valor, btrim(valor) AS v,
         perfil.vazio_bruto(valor) AS vb, perfil.vazio_util(valor) AS vu
    FROM perfil.longo
)
SELECT b.tabela, b.coluna, o.ordinal,
       count(*)                                                   AS total,
       count(*) FILTER (WHERE NOT vb)                             AS preench_bruto,
       count(*) FILTER (WHERE NOT vu)                             AS preench_util,
       round(100.0 * count(*) FILTER (WHERE NOT vu) / count(*), 2) AS pct_util,
       count(DISTINCT v) FILTER (WHERE NOT vu)                    AS distintos,
       min(length(v)) FILTER (WHERE NOT vu)                       AS tam_min,
       max(length(v)) FILTER (WHERE NOT vu)                       AS tam_max,
       min(v) FILTER (WHERE NOT vu)                               AS menor,
       max(v) FILTER (WHERE NOT vu)                               AS maior,
       bool_and(v ~ '^-?[0-9]+([.,][0-9]+)?$') FILTER (WHERE NOT vu) AS so_numeros,
       bool_and(v ~ '^((19|20)[0-9]{2}-?(0[1-9]|1[0-2])-?(0[1-9]|[12][0-9]|3[01])|(0[1-9]|[12][0-9]|3[01])[./](0[1-9]|1[0-2])[./](19|20)[0-9]{2})$')
                FILTER (WHERE NOT vu)                             AS parece_data
  FROM base b
  JOIN perfil.ordem o ON o.tabela = b.tabela AND o.coluna = b.coluna
 GROUP BY b.tabela, b.coluna, o.ordinal;

ALTER TABLE perfil.coluna ADD COLUMN tipo_inferido text;
UPDATE perfil.coluna SET tipo_inferido = CASE
  WHEN preench_util = 0                       THEN 'MORTA'
  WHEN distintos = 1                          THEN 'CONSTANTE'
  WHEN distintos <= 3                         THEN 'FLAG'
  WHEN parece_data                            THEN 'DATA'
  WHEN distintos <= 50                        THEN 'CODIGO'
  WHEN distintos = total AND preench_util = total THEN 'CHAVE?'
  WHEN so_numeros                             THEN 'NUMERO/VALOR'
  WHEN tam_max > 60                           THEN 'TEXTO LIVRE'
  ELSE 'TEXTO'
END;

SELECT * FROM perfil.coluna ORDER BY tabela, ordinal;
```

**Valores mais frequentes** das colunas de código e flag. Colunas sensíveis ficam de fora:

```sql
DROP TABLE IF EXISTS perfil.valor;
CREATE TABLE perfil.valor AS
SELECT tabela, coluna, valor, qtd, rk
  FROM (SELECT l.tabela, l.coluna, btrim(l.valor) AS valor, count(*) AS qtd,
               row_number() OVER (PARTITION BY l.tabela, l.coluna ORDER BY count(*) DESC) AS rk
          FROM perfil.longo l
         GROUP BY l.tabela, l.coluna, btrim(l.valor)) x
 WHERE rk <= 30
   AND (tabela, coluna) IN (SELECT tabela, coluna FROM perfil.coluna
                             WHERE tipo_inferido IN ('FLAG', 'CODIGO', 'CONSTANTE'))
   AND upper(coluna) NOT IN (SELECT name FROM perfil.catalogo WHERE sensivel);
```

**Validação de formato** das colunas de documento. Só a contagem sai do ambiente seguro:

```sql
SELECT coluna,
       count(*) FILTER (WHERE length(regexp_replace(valor, '\D', '', 'g')) = 11) AS parece_cpf,
       count(*) FILTER (WHERE length(regexp_replace(valor, '\D', '', 'g')) = 14) AS parece_cnpj,
       count(*) FILTER (WHERE NOT perfil.vazio_util(valor)
                          AND length(regexp_replace(valor, '\D', '', 'g')) NOT IN (11, 14)) AS fora_do_padrao
  FROM perfil.longo
 WHERE coluna IN ('nr_cpf_cnpj_vendedor', 'nr_cpf_cnpj_consorciado')
 GROUP BY coluna;
```

---

## 5. Grupos repetidos pelo nome

Colunas como `VL_PGTO_1 … VL_PGTO_5` ou `DT_ETAPA1 … DT_ETAPA3` indicam uma **coleção** achatada: pagamentos, etapas de obra, participantes.

```sql
SELECT tabela,
       regexp_replace(coluna, '_?[0-9]+$', '') AS raiz,
       count(*) AS ocorrencias,
       string_agg(coluna, ', ' ORDER BY ordinal) AS colunas
  FROM perfil.ordem
 WHERE coluna ~ '[0-9]+$'
 GROUP BY tabela, regexp_replace(coluna, '_?[0-9]+$', '')
HAVING count(*) > 1
 ORDER BY tabela, raiz;

-- Quantas posições do grupo são usadas de fato?
-- Se a 4ª e a 5ª nunca se preenchem, a coleção real é menor que o layout.
SELECT c.coluna, c.pct_util
  FROM perfil.coluna c
 WHERE c.coluna ~ '^vl_pgto_?[0-9]+$'
 ORDER BY c.ordinal;
```

---

## 6. Coocorrência: quais colunas se preenchem juntas

É o passo que mais revela entidades escondidas. Rode numa amostra de até ~20 mil linhas, porque o autojoin cresce rápido.

```sql
DROP TABLE IF EXISTS perfil.par;
CREATE TABLE perfil.par AS
WITH p AS (
  SELECT linha, coluna FROM perfil.longo
   WHERE NOT perfil.vazio_util(valor) AND linha <= 20000
), n AS (
  SELECT coluna, count(*) AS qtd FROM p GROUP BY coluna
)
SELECT a.coluna AS c1, b.coluna AS c2,
       count(*)                                                     AS juntos,
       round(count(*)::numeric / (na.qtd + nb.qtd - count(*)), 3)   AS jaccard,
       round(count(*)::numeric / na.qtd, 3)                         AS p_c2_dado_c1,
       round(count(*)::numeric / nb.qtd, 3)                         AS p_c1_dado_c2
  FROM p a
  JOIN p b  ON b.linha = a.linha AND a.coluna < b.coluna
  JOIN n na ON na.coluna = a.coluna
  JOIN n nb ON nb.coluna = b.coluna
 GROUP BY a.coluna, b.coluna, na.qtd, nb.qtd;
```

Como ler:

- **Jaccard ≥ 0,95**: as duas colunas aparecem praticamente sempre juntas. Formam um **bloco**, forte candidato a entidade ou a objeto de valor.
- **`p_c2_dado_c1` ≥ 0,99 e Jaccard baixo**: quando c1 está preenchida, c2 também está, mas não o contrário. Há uma **dependência**: c1 descreve algo que só existe quando c2 existe, como dados do interveniente quitante que só existem quando há vendedor.

Os **blocos** saem como componentes conexos do grafo de pares com Jaccard alto. As colunas sempre preenchidas (o "núcleo" do registro) ficam de fora, porque coocorrem com tudo:

```sql
DROP TABLE IF EXISTS perfil.bloco;
CREATE TABLE perfil.bloco AS
WITH RECURSIVE opcionais AS (
  -- colunas sempre preenchidas formam o "núcleo" e se juntariam todas num bloco só
  SELECT coluna FROM perfil.coluna WHERE pct_util BETWEEN 0.01 AND 99
), arestas AS (
  SELECT c1, c2 FROM perfil.par
   WHERE jaccard >= 0.95
     AND c1 IN (SELECT coluna FROM opcionais) AND c2 IN (SELECT coluna FROM opcionais)
  UNION
  SELECT c2, c1 FROM perfil.par
   WHERE jaccard >= 0.95
     AND c1 IN (SELECT coluna FROM opcionais) AND c2 IN (SELECT coluna FROM opcionais)
), comp(coluna, raiz) AS (
  SELECT coluna, coluna FROM opcionais
  UNION
  SELECT a.c2, comp.raiz FROM comp JOIN arestas a ON a.c1 = comp.coluna
)
SELECT coluna, min(raiz) AS bloco FROM comp GROUP BY coluna;

SELECT bloco, count(*) AS colunas, string_agg(coluna, ', ' ORDER BY coluna) AS membros
  FROM perfil.bloco
 GROUP BY bloco
HAVING count(*) > 1
 ORDER BY colunas DESC;
```

**Padrões de preenchimento por linha**: cada linha vira uma "assinatura" com X para preenchido e ponto para vazio. Poucas assinaturas dominantes indicam subtipos, geralmente a modalidade ou o segmento.

```sql
SELECT padrao, count(*) AS qtd,
       round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS pct
  FROM (SELECT l.linha,
               string_agg(CASE WHEN perfil.vazio_util(l.valor) THEN '.' ELSE 'X' END,
                          '' ORDER BY o.ordinal) AS padrao
          FROM perfil.longo l
          JOIN perfil.ordem o ON o.tabela = l.tabela AND o.coluna = l.coluna
         GROUP BY l.linha) x
 GROUP BY padrao
 ORDER BY qtd DESC
 LIMIT 40;
```

---

## 7. Preenchimento por modalidade e por ano

**Por modalidade**: troque `cd_modalidade` pela coluna que classifica o pedido (modalidade, segmento, tipo de bem). Exporte o resultado para planilha como mapa de calor, com colunas nas linhas e modalidades nas colunas.

```sql
SELECT m.valor AS modalidade, l.coluna, o.ordinal,
       round(100.0 * count(*) FILTER (WHERE NOT perfil.vazio_util(l.valor)) / count(*), 1) AS pct
  FROM perfil.longo l
  JOIN perfil.longo m ON m.linha = l.linha AND m.coluna = 'cd_modalidade'
  JOIN perfil.ordem o ON o.tabela = l.tabela AND o.coluna = l.coluna
 GROUP BY m.valor, l.coluna, o.ordinal
 ORDER BY o.ordinal, m.valor;
```

Uma coluna 100% preenchida numa modalidade e 0% nas outras pertence àquela modalidade: no v3 ela tende a virar caracterização do item ou parâmetro do modelo de processo, e não um campo do processo.

**Por ano de criação**: mostra colunas que nasceram ou morreram. Isso costuma coincidir com mudança de regra ou de versão de contrato (por exemplo, dez/2023, jun/2024, dez/2024).

```sql
SELECT left(regexp_replace(d.valor, '\D', '', 'g'), 4) AS ano, l.coluna,
       round(100.0 * count(*) FILTER (WHERE NOT perfil.vazio_util(l.valor)) / count(*), 1) AS pct
  FROM perfil.longo l
  JOIN perfil.longo d ON d.linha = l.linha AND d.coluna = 'dt_criacao'
 GROUP BY 1, l.coluna
 ORDER BY l.coluna, ano;
```

Confira o formato de `dt_criacao` antes de usar: se vier `DD.MM.AAAA`, troque `left(..., 4)` por `right(..., 4)`.

---

## 8. Estados implícitos

Flags e códigos de situação, combinados, formam o **estado real** do pedido. A tabela de combinações é a base para mapear estados do legado para os estados do v3, inclusive dos processos **em andamento** na data da virada.

```sql
-- Troque pelas colunas de tipo FLAG/CODIGO que parecem situação
SELECT cd_situacao, in_pago, in_garantia_registrada, in_cancelado,
       count(*) AS qtd
  FROM staging.tabela_pleito
 GROUP BY cd_situacao, in_pago, in_garantia_registrada, in_cancelado
 ORDER BY qtd DESC;
```

Combinações raras ou contraditórias (por exemplo, pago e cancelado ao mesmo tempo) viram pergunta ao negócio e caso de teste da migração.

---

## 9. Chaves, relacionamentos e consistência

```sql
-- Candidatas a chave: um valor distinto por linha
SELECT tabela, coluna FROM perfil.coluna
 WHERE preench_util = total AND distintos = total;

-- Relacionamento entre tabelas: o valor da tabela A existe na B?
SELECT count(*) AS total,
       count(*) FILTER (WHERE NOT EXISTS (
         SELECT 1 FROM staging.tabela_cota c WHERE btrim(c.nr_cota) = btrim(p.nr_cota)
       )) AS orfaos
  FROM staging.tabela_pleito p;

-- Regras que deveriam valer: as violações viram perguntas e testes.
-- Exemplo: a soma das fontes deveria fechar com o valor do pedido.
SELECT count(*) AS total,
       count(*) FILTER (WHERE
         coalesce(nullif(btrim(vl_credito), '')::numeric, 0)
       + coalesce(nullif(btrim(vl_fgts), '')::numeric, 0)
       + coalesce(nullif(btrim(vl_recursos_proprios), '')::numeric, 0)
      <> coalesce(nullif(btrim(vl_compra_venda), '')::numeric, 0)) AS nao_fecha
  FROM staging.tabela_pleito;
```

Se os valores vierem com vírgula decimal ou com escala implícita (comum em `COMP-3` descarregado, como `0000012345` para 123,45), normalize antes do `::numeric`.

---

## 10. Como interpretar

| Sinal no perfil | Hipótese | Pergunta ao negócio |
|---|---|---|
| `pct_util` < 1% | Caso raro, coluna abandonada ou preenchimento errado | "Em que situação isso é preenchido? Ainda acontece?" |
| `MORTA` ou `CONSTANTE` | Coluna sem uso | "Podemos descartar?" (confirme com o histórico do passo 7) |
| `FLAG` ou `CODIGO` com poucos valores | Estado, classificação ou parâmetro | "O que significa cada código? Quais ainda valem?" |
| Bloco com Jaccard alto | Entidade ou objeto de valor escondido | "Esse conjunto de dados é de quê? Pode existir mais de um por pedido?" |
| Dependência (c1 ⇒ c2) | Sub-entidade ou dado opcional de um papel | "Quando isso é obrigatório?" |
| Grupo repetido (`_1`…`_n`) | Coleção: pagamentos, etapas, participantes | "Qual o máximo real? O que acontece quando passa?" |
| Coluna que nasce ou morre num ano | Mudança de regra ou de versão do contrato | "O que mudou nessa data? Vale para grupos antigos?" |
| Combinação contraditória de flags | Dado inconsistente ou estado não documentado | "Como isso aconteceu? Como deve ser migrado?" |
| Texto livre com padrões recorrentes | Dado estruturado escondido em observação | "Esse campo é usado para registrar o quê?" |

**Pistas para o v3** (`[INFERÊNCIA]`, a confirmar com o perfil e com o negócio):

| Bloco encontrado no legado | Destino provável no v3 |
|---|---|
| Banco, agência, conta, favorecido, data e valor pago | **Pagamento** (no v3, os dados bancários pertencem ao pagamento) |
| Etapas, percentuais e laudos de obra | **Plano de obra** e suas etapas |
| Matrícula, cartório, registro, gravame, alienação fiduciária | **Garantia** |
| Matrícula/endereço do imóvel, chassi/RENAVAM, nota fiscal | **Item** (objeto do crédito) da negociação |
| Valor e número de solicitação de FGTS | **Recurso externo** |
| CPF/CNPJ e nome de vendedor, IQ, fiador | **Participante** com papel |
| Cota, grupo, valor de crédito usado | **Uso de cota** |
| Códigos de situação e flags | **Estado** do processo ou do pagamento (passo 8) |

---

## 11. Entregáveis

1. **Ficha por coluna** (planilha), uma linha por coluna, com:
   - tabela, coluna, descrição (do catálogo ou copybook) e tipo inferido;
   - `% preenchido`, distintos e bloco;
   - pergunta ao negócio;
   - destino: migra, descarta, histórico ou dúvida;
   - conceito v3 de destino e quem validou.
2. **Mapa de calor** de preenchimento por modalidade e por ano (passo 7).
3. **Lista de blocos e dependências** (passo 6), com a hipótese de entidade de cada um.
4. **Tabela de combinações de estado** (passo 8), base para mapear estados legado → v3.
5. **Lista de violações de regra** (passo 9), que viram casos de teste da migração.
6. **Pauta de perguntas** para os workshops, agrupada por bloco. Leve só o que o perfil não respondeu sozinho.

Na sessão com o negócio, mostre os números ("esta coluna tem 7 códigos; 2 não aparecem desde 2019") em vez de perguntar no abstrato. Isso encurta muito a conversa.
