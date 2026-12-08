-- 03-longo.sql
-- PostgreSQL. Funções de "vazio" e formato longo (linha, coluna, valor). Troque tabela_pleito pela tabela analisada.
-- Roteiro e interpretação: ../references/roteiro.md
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.

\set ON_ERROR_STOP 1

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
