-- 06-coocorrencia.sql
-- PostgreSQL. Coocorrência de preenchimento: pares, blocos (componentes conexos) e padrões por linha.
-- Roteiro e interpretação: ../references/roteiro.md
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.

\set ON_ERROR_STOP 1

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
