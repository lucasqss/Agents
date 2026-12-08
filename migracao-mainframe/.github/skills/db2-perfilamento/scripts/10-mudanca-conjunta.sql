-- 10-mudanca-conjunta.sql
-- PostgreSQL. Quais colunas são ATUALIZADAS JUNTAS.
-- Compara dois snapshots da mesma tabela, extraídos em datas diferentes
-- (ex.: hoje e daqui a 15 ou 30 dias), cruzados pela chave do registro.
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.
--
-- Pré-requisitos:
--   staging.tabela_pleito_s1  (snapshot 1, carregado como em 02-carga-postgres.sql)
--   staging.tabela_pleito_s2  (snapshot 2, mesmo layout)
--   chave: nr_pedido  (troque pela chave real; se for composta, concatene as colunas)
-- Quanto maior o intervalo entre os snapshots, mais mudanças e mais evidência;
-- intervalo longo demais junta mudanças de momentos diferentes na mesma linha.
-- Se existir tabela de histórico ou auditoria, cada par de versões consecutivas
-- de um registro pode substituir os dois snapshots.

\set ON_ERROR_STOP 1

-- 1. Uma linha por (registro, coluna que mudou). Espaços nas pontas não contam como mudança.
DROP TABLE IF EXISTS perfil.mudanca;
CREATE TABLE perfil.mudanca AS
SELECT a.k AS chave, e.key AS coluna
  FROM (SELECT btrim(nr_pedido) AS k, to_jsonb(t) AS j FROM staging.tabela_pleito_s1 t) a
  JOIN (SELECT btrim(nr_pedido) AS k, to_jsonb(t) AS j FROM staging.tabela_pleito_s2 t) b
    ON b.k = a.k
 CROSS JOIN LATERAL jsonb_each_text(a.j) e
 WHERE coalesce(btrim(e.value), '') IS DISTINCT FROM coalesce(btrim(b.j ->> e.key), '');

-- 2. Resumo: registros comparados, alterados, novos e removidos
SELECT (SELECT count(*) FROM staging.tabela_pleito_s1)                          AS linhas_s1,
       (SELECT count(*) FROM staging.tabela_pleito_s2)                          AS linhas_s2,
       (SELECT count(DISTINCT chave) FROM perfil.mudanca)                        AS alteradas,
       (SELECT count(*) FROM staging.tabela_pleito_s2 b
         WHERE NOT EXISTS (SELECT 1 FROM staging.tabela_pleito_s1 a
                            WHERE btrim(a.nr_pedido) = btrim(b.nr_pedido)))     AS novas,
       (SELECT count(*) FROM staging.tabela_pleito_s1 a
         WHERE NOT EXISTS (SELECT 1 FROM staging.tabela_pleito_s2 b
                            WHERE btrim(a.nr_pedido) = btrim(b.nr_pedido)))     AS removidas;

-- 3. Quantas vezes cada coluna mudou (colunas que nunca mudam são estáveis ou mortas)
SELECT coluna, count(*) AS mudancas
  FROM perfil.mudanca
 GROUP BY coluna
 ORDER BY mudancas DESC;

-- 4. Assinaturas de atualização: o conjunto de colunas que mudou em cada registro.
--    Poucas assinaturas dominantes = poucos "tipos de atualização" (cada um tende a ser
--    um evento do processo ou uma transação de um programa).
SELECT assinatura, count(*) AS registros,
       round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS pct
  FROM (SELECT chave, string_agg(coluna, ' + ' ORDER BY coluna) AS assinatura
          FROM perfil.mudanca GROUP BY chave) x
 GROUP BY assinatura
 ORDER BY registros DESC
 LIMIT 40;

-- 5. Pares de colunas que mudam juntas
DROP TABLE IF EXISTS perfil.par_mudanca;
CREATE TABLE perfil.par_mudanca AS
WITH n AS (SELECT coluna, count(*) AS qtd FROM perfil.mudanca GROUP BY coluna)
SELECT a.coluna AS c1, b.coluna AS c2,
       count(*)                                                     AS juntas,
       round(count(*)::numeric / (na.qtd + nb.qtd - count(*)), 3)   AS jaccard,
       round(count(*)::numeric / na.qtd, 3)                         AS p_c2_dado_c1,
       round(count(*)::numeric / nb.qtd, 3)                         AS p_c1_dado_c2
  FROM perfil.mudanca a
  JOIN perfil.mudanca b ON b.chave = a.chave AND a.coluna < b.coluna
  JOIN n na ON na.coluna = a.coluna
  JOIN n nb ON nb.coluna = b.coluna
 GROUP BY a.coluna, b.coluna, na.qtd, nb.qtd;

-- 6. Grupos de atualização: componentes conexos dos pares com Jaccard >= 0,8.
--    Ajuste o limiar: 0,8 é ponto de partida; teste 0,7 e 0,9 e veja se os grupos mudam.
DROP TABLE IF EXISTS perfil.grupo_mudanca;
CREATE TABLE perfil.grupo_mudanca AS
WITH RECURSIVE arestas AS (
  SELECT c1, c2 FROM perfil.par_mudanca WHERE jaccard >= 0.8
  UNION
  SELECT c2, c1 FROM perfil.par_mudanca WHERE jaccard >= 0.8
), comp(coluna, raiz) AS (
  SELECT DISTINCT coluna, coluna FROM perfil.mudanca
  UNION
  SELECT a.c2, comp.raiz FROM comp JOIN arestas a ON a.c1 = comp.coluna
)
SELECT coluna, min(raiz) AS grupo FROM comp GROUP BY coluna;

SELECT grupo, count(*) AS colunas, string_agg(coluna, ', ' ORDER BY coluna) AS membros
  FROM perfil.grupo_mudanca
 GROUP BY grupo
 ORDER BY colunas DESC, grupo;

-- 7. Dependências: quando c1 muda, c2 quase sempre muda junto (mas não o contrário).
SELECT c1, c2, juntas, p_c2_dado_c1, p_c1_dado_c2
  FROM perfil.par_mudanca
 WHERE p_c2_dado_c1 >= 0.95 AND p_c1_dado_c2 < 0.8
 ORDER BY juntas DESC;
