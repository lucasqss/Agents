# Tecnologia nova encontrada durante a leitura

O inventário quase sempre revela mais do que COBOL e Natural: Easytrieve, REXX, CLIST, PL/I, Assembler, SAS, DYL-280, SORT com regra (INCLUDE/OUTREC), procedures do Db2, utilitários de terceiros. Este é o roteiro para não deixar nada de fora.

## 1. Registrar

1. Ponha os fontes em `legado/outros/<tecnologia>/` (um membro por arquivo, texto).
2. Rode `extrair_generico.py legado <inventario> --tecnologia <tecnologia>`. Ele corta cada arquivo em blocos e lista as linhas que mencionam chamadas, SQL, arquivos e condições. O objeto entra na fila com a tecnologia.
3. Anote em `visao-geral-as-is.md`, seção "Tecnologias encontradas": tecnologia, quantos objetos, quem chama (job, programa), como foi analisada.

## 2. O que procurar

| Pergunta | Onde costuma estar |
|---|---|
| Como começa? | Step de JCL (`PGM=EZTPA00`, `IKJEFT01` com REXX/CLIST, `PGM=` do programa PL/I ou Assembler), `CALL` de um COBOL, transação CICS |
| Que dados lê e grava? | `FILE`/`DD` (Easytrieve), `EXECIO` e `ALLOC` (REXX), `DCL … FILE` (PL/I), `DCB` (Assembler), SQL embutido |
| Que decisões toma? | `IF`, `SELECT`/`WHEN`, `CASE`, tabelas de decisão, `INCLUDE COND` do SORT |
| Chama o quê? | `CALL`, `LINK`, `ADDRESS TSO`, `ADDRESS ISPEXEC`, `EXEC CICS` |
| Tem tela? | ISPF panels (`DISPLAY PANEL`), BMS, mapas próprios |

## 3. Analisar

- `/ficha-modulo` funciona com os blocos (`### BLOCO-nn`): o modelo menor copia o que cada bloco faz com a linha.
- O conferidor de fichas aceita qualquer tecnologia.
- Se a tecnologia tiver muitos objetos ou regras importantes, vale escrever um extrator próprio, no padrão de `extrair_natural.py` (mesmo `meta.json`, `crud.csv` e fila).

## 4. Ligar aos casos de uso

O objeto da tecnologia nova aparece no caso de uso como participante da sequência, com a tecnologia no rótulo (`"RELPAG\n(easytrieve)"`). Se nenhum menu, transação ou job o alcança, ele está em "não alcançados" da `visao-mecanica.md`: pergunte quem o executa.
