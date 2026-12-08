-- 09-chaves-consistencia.sql
-- PostgreSQL. Chaves candidatas, órfãos entre tabelas e regras violadas.
-- Roteiro e interpretação: ../references/roteiro.md
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.

\set ON_ERROR_STOP 1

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
