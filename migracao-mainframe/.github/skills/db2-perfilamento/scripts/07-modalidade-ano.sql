-- 07-modalidade-ano.sql
-- PostgreSQL. Preenchimento por modalidade e por ano de criação. Troque cd_modalidade e dt_criacao.
-- Roteiro e interpretação: ../references/roteiro.md
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.

\set ON_ERROR_STOP 1

SELECT m.valor AS modalidade, l.coluna, o.ordinal,
       round(100.0 * count(*) FILTER (WHERE NOT perfil.vazio_util(l.valor)) / count(*), 1) AS pct
  FROM perfil.longo l
  JOIN perfil.longo m ON m.linha = l.linha AND m.coluna = 'cd_modalidade'
  JOIN perfil.ordem o ON o.tabela = l.tabela AND o.coluna = l.coluna
 GROUP BY m.valor, l.coluna, o.ordinal
 ORDER BY o.ordinal, m.valor;

SELECT left(regexp_replace(d.valor, '\D', '', 'g'), 4) AS ano, l.coluna,
       round(100.0 * count(*) FILTER (WHERE NOT perfil.vazio_util(l.valor)) / count(*), 1) AS pct
  FROM perfil.longo l
  JOIN perfil.longo d ON d.linha = l.linha AND d.coluna = 'dt_criacao'
 GROUP BY 1, l.coluna
 ORDER BY l.coluna, ano;
