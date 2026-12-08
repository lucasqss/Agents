-- 11-preenchimento-por-estado.sql
-- PostgreSQL. Em que fase do processo cada coluna passa a ser preenchida.
-- Percentual preenchido de cada coluna por código de situação.
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.
--
-- Pré-requisito: perfil.longo (03-longo.sql) e perfil.ordem.
-- Troque cd_situacao pela coluna de situação da tabela. Se a situação for uma
-- combinação de flags (ver 08-estados.sql), concatene as flags numa expressão.
-- Leitura: coluna com 0% nos primeiros estados e ~100% a partir de um estado
-- "nasce" naquele estado; grupos que nascem juntos tendem a ser a mesma entidade
-- ou o mesmo momento do processo.

\set ON_ERROR_STOP 1

DROP TABLE IF EXISTS perfil.preenchimento_estado;
CREATE TABLE perfil.preenchimento_estado AS
SELECT btrim(s.valor) AS estado, l.coluna, o.ordinal,
       count(*) AS linhas,
       round(100.0 * count(*) FILTER (WHERE NOT perfil.vazio_util(l.valor)) / count(*), 1) AS pct
  FROM perfil.longo l
  JOIN perfil.longo s ON s.linha = l.linha AND s.coluna = 'cd_situacao'
  JOIN perfil.ordem o ON o.tabela = l.tabela AND o.coluna = l.coluna
 GROUP BY btrim(s.valor), l.coluna, o.ordinal;

-- Matriz para planilha (coluna × estado)
SELECT coluna, ordinal, estado, pct
  FROM perfil.preenchimento_estado
 ORDER BY ordinal, estado;

-- Estado em que cada coluna "nasce": o primeiro estado (na ordem dos códigos)
-- com preenchimento >= 90%. A ordem dos códigos NÃO é necessariamente a ordem do
-- processo: confirme a sequência real dos estados com o negócio e com 08-estados.sql.
SELECT coluna, min(estado) FILTER (WHERE pct >= 90) AS nasce_em,
       string_agg(estado || ':' || pct, '  ' ORDER BY estado) AS perfil
  FROM perfil.preenchimento_estado
 GROUP BY coluna
 ORDER BY nasce_em NULLS LAST, coluna;
