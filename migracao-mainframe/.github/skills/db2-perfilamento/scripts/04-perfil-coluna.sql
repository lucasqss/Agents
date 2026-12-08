-- 04-perfil-coluna.sql
-- PostgreSQL. Perfil por coluna, tipo inferido, valores mais frequentes (sem colunas sensíveis) e validação de formato de CPF/CNPJ.
-- Roteiro e interpretação: ../references/roteiro.md
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.

\set ON_ERROR_STOP 1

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

SELECT coluna,
       count(*) FILTER (WHERE length(regexp_replace(valor, '\D', '', 'g')) = 11) AS parece_cpf,
       count(*) FILTER (WHERE length(regexp_replace(valor, '\D', '', 'g')) = 14) AS parece_cnpj,
       count(*) FILTER (WHERE NOT perfil.vazio_util(valor)
                          AND length(regexp_replace(valor, '\D', '', 'g')) NOT IN (11, 14)) AS fora_do_padrao
  FROM perfil.longo
 WHERE coluna IN ('nr_cpf_cnpj_vendedor', 'nr_cpf_cnpj_consorciado')
 GROUP BY coluna;
