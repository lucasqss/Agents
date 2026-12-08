-- 05-grupos-repetidos.sql
-- PostgreSQL. Grupos repetidos pelo nome da coluna (_1.._n).
-- Roteiro e interpretação: ../references/roteiro.md
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.

\set ON_ERROR_STOP 1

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
