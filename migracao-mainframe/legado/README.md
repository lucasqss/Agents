# Fontes do mainframe

Coloque aqui os fontes que a análise vai ler. Os extratores (`extrair_cobol.py`, `extrair_natural.py`, `extrair_generico.py`) procuram nestas subpastas:

| Pasta | O que colocar | Extensão |
|---|---|---|
| `cobol/` | Programas COBOL (batch e CICS) | qualquer (`.cbl`, `.cob`, `.txt` ou sem extensão); o nome do arquivo é o nome do módulo |
| `copybooks/` | Copybooks e DCLGEN | qualquer; o nome do arquivo é o nome usado no `COPY` |
| `jcl/` | Jobs e PROCs | qualquer |
| `ddl/` | `CREATE TABLE` do Db2 (do catálogo ou do DB2LOOK) | qualquer |
| `natural/` | Objetos Natural: programas, subprogramas, sub-rotinas, mapas, copycodes, LDA/PDA/GDA, DDMs | `.NSP`, `.NSN`, `.NSS`, `.NSH`, `.NSC`, `.NSM`, `.NSL`, `.NSA`, `.NSG`, `.NSD` (sem extensão conhecida, o tipo vem do conteúdo); o nome do arquivo é o nome do objeto |
| `outros/<tecnologia>/` | Qualquer outra tecnologia encontrada (Easytrieve, REXX, PL/I, Assembler…), uma pasta por tecnologia | qualquer |

Cuidados:

- **Só código, nunca dados.** Não coloque arquivos de dados, extrações de tabela ou relatórios com CPF, CNPJ, nomes, contas ou endereços.
- **Texto, não EBCDIC.** Baixe os membros já convertidos para texto (transferência em modo texto/ASCII). O script aceita UTF-8 e Latin-1, formato fixo (colunas 1–6 de sequência, 7 indicador, 8–72 código) e, por detecção, fontes sem área de sequência.
- **Um membro por arquivo.** No Natural, um objeto por arquivo, exportado em texto (SYSOBJH, NaturalONE ou listagem); os números de linha do editor (`0010`) podem ficar. Veja `.github/skills/requisitos-legado/references/natural.md`.
- **Versionar ou não:** se a política da empresa não permitir código do mainframe no repositório, acrescente ao `.gitignore` do projeto:

  ```
  legado/*
  !legado/README.md
  ```

Depois, da raiz do kit (o `extrair_cobol.py` sempre primeiro, porque é ele que lê os JCLs):

```bash
I=entregaveis/fase-1-analise-legado/1.2-inventario
python3 .github/skills/cobol-jcl-analise/scripts/extrair_cobol.py legado $I
python3 .github/skills/requisitos-legado/scripts/extrair_natural.py legado $I
python3 .github/skills/requisitos-legado/scripts/extrair_generico.py legado $I --tecnologia easytrieve   # uma vez por pasta de outros/
python3 .github/skills/requisitos-legado/scripts/montar_candidatos.py $I
```
