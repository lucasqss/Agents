-- 08-estados.sql
-- PostgreSQL. Combinações de flags e códigos de situação. Troque pelas colunas da tabela.
-- Roteiro e interpretação: ../references/roteiro.md
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.

\set ON_ERROR_STOP 1

-- Troque pelas colunas de tipo FLAG/CODIGO que parecem situação
SELECT cd_situacao, in_pago, in_garantia_registrada, in_cancelado,
       count(*) AS qtd
  FROM staging.tabela_pleito
 GROUP BY cd_situacao, in_pago, in_garantia_registrada, in_cancelado
 ORDER BY qtd DESC;
