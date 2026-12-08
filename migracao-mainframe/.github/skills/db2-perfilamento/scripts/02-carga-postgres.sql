-- 02-carga-postgres.sql
-- PostgreSQL. Cria esquemas perfil/staging, carrega o catálogo e gera um CREATE TABLE (tudo text) por tabela. Rodar no psql (usa \gexec).
-- Roteiro e interpretação: ../references/roteiro.md
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.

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
