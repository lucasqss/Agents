# Fontes do mainframe

Coloque aqui os fontes que a análise vai ler. O script `extrair_cobol.py` procura nestas subpastas:

| Pasta | O que colocar | Extensão |
|---|---|---|
| `cobol/` | Programas COBOL (batch e CICS) | qualquer (`.cbl`, `.cob`, `.txt` ou sem extensão); o nome do arquivo é o nome do módulo |
| `copybooks/` | Copybooks e DCLGEN | qualquer; o nome do arquivo é o nome usado no `COPY` |
| `jcl/` | Jobs e PROCs | qualquer |
| `ddl/` | `CREATE TABLE` do Db2 (do catálogo ou do DB2LOOK) | qualquer |

Cuidados:

- **Só código, nunca dados.** Não coloque arquivos de dados, extrações de tabela ou relatórios com CPF, CNPJ, nomes, contas ou endereços.
- **Texto, não EBCDIC.** Baixe os membros já convertidos para texto (transferência em modo texto/ASCII). O script aceita UTF-8 e Latin-1, formato fixo (colunas 1–6 de sequência, 7 indicador, 8–72 código) e, por detecção, fontes sem área de sequência.
- **Um membro por arquivo.**
- **Versionar ou não:** se a política da empresa não permitir código do mainframe no repositório, acrescente ao `.gitignore` do projeto:

  ```
  legado/*
  !legado/README.md
  ```

Depois: `python3 .github/skills/cobol-jcl-analise/scripts/extrair_cobol.py legado entregaveis/fase-1-analise-legado/1.2-inventario`.
