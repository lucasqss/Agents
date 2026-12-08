-- 01-catalogo-db2.sql
-- Db2 (z/OS; equivalentes LUW no roteiro). Inventário pelo catálogo, volume por ano e amostra. Rodar com o DBA, em réplica ou janela, sempre WITH UR.
-- Roteiro e interpretação: ../references/roteiro.md
-- Fase 1 (análise do legado). Não usar nomes nem conceitos do modelo-alvo.

SELECT C.TBCREATOR, C.TBNAME, C.COLNO, C.NAME, C.COLTYPE, C.LENGTH, C.SCALE,
       C.NULLS, C.DEFAULT, C.COLCARDF, C.LOW2KEY, C.HIGH2KEY, C.STATSTIME, C.REMARKS
  FROM SYSIBM.SYSCOLUMNS C
 WHERE C.TBCREATOR = 'ESQUEMA'
   AND C.TBNAME IN ('TABELA_PLEITO', 'TABELA_PAGAMENTO')
 ORDER BY C.TBNAME, C.COLNO
  WITH UR;

-- Chaves e índices declarados (candidatos a identidade)
SELECT I.TBNAME, I.NAME AS INDICE, I.UNIQUERULE, K.COLSEQ, K.COLNAME
  FROM SYSIBM.SYSINDEXES I
  JOIN SYSIBM.SYSKEYS K ON K.IXCREATOR = I.CREATOR AND K.IXNAME = I.NAME
 WHERE I.TBCREATOR = 'ESQUEMA'
 ORDER BY I.TBNAME, I.NAME, K.COLSEQ
  WITH UR;

-- Relacionamentos declarados (no legado costumam ser raros)
SELECT CREATOR, TBNAME, RELNAME, REFTBCREATOR, REFTBNAME
  FROM SYSIBM.SYSRELS
 WHERE CREATOR = 'ESQUEMA'
  WITH UR;

SELECT YEAR(DT_CRIACAO) AS ANO, COUNT(*) AS QTD
  FROM ESQUEMA.TABELA_PLEITO
 GROUP BY YEAR(DT_CRIACAO)
 ORDER BY 1
  WITH UR;

-- Amostra aleatória aproximada de 10%
SELECT * FROM ESQUEMA.TABELA_PLEITO
 WHERE RAND() < 0.10
  WITH UR;
