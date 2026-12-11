# Natural e Adabas para a especificação

O que o analista precisa saber do Natural (Software AG) para ler a extração e especificar casos de uso. Não é um manual da linguagem.

## Tipos de objeto

| Tipo | Extensão típica (exportação) | Papel no caso de uso |
|---|---|---|
| Programa | `.NSP` | Ponto de entrada: menu, tela, programa batch |
| Subprograma | `.NSN` | Chamado por `CALLNAT`, recebe `PARAMETER`; onde costuma estar a regra |
| Sub-rotina externa | `.NSS` | Chamada por `PERFORM` de nome externo |
| Helproutine | `.NSH` | Ajuda de campo (tecla de ajuda); raramente regra |
| Copycode | `.NSC` | Trecho incluído por `INCLUDE` |
| Mapa | `.NSM` | Tela; os literais dão o rótulo das opções e dos campos |
| LDA / PDA / GDA | `.NSL` / `.NSA` / `.NSG` | Áreas de dados (local, parâmetro, global); as views Adabas costumam estar aqui |
| DDM | `.NSD` | Definição do arquivo Adabas (campos, descritores) |

`extrair_natural.py` usa a extensão como pista (mapa configurável com `--extensoes`) e, sem extensão conhecida, o conteúdo. Mapas, áreas de dados e DDMs são **apoio**: não entram na fila de fichas.

## Navegação

- `INPUT USING MAP 'X'` mostra a tela; em seguida, `DECIDE ON FIRST VALUE OF #OPCAO … VALUE '1' …` escolhe o caminho. Cada `VALUE` é um candidato.
- `FETCH 'P'` passa o controle a outro programa e **não volta**; `FETCH RETURN 'P'` volta; `CALLNAT 'S'` chama subprograma e volta; `PERFORM R` chama sub-rotina (interna, `DEFINE SUBROUTINE`, ou externa).
- `STACK TOP COMMAND`, `*COM`, comandos digitados no campo de comando e direct commands também navegam: se a cadeia parecer incompleta, procure-os no fonte.
- `SET KEY PF3 = 'FIM'` e testes de `*PF-KEY` definem as teclas.
- `REINPUT` volta à tela com mensagem: é a exceção de validação.

## Acesso a dados

**Adabas** (pela view de uma DDM, declarada no `DEFINE DATA` ou numa LDA):

| Instrução | Operação | Observação |
|---|---|---|
| `FIND view WITH descritor = …` | R | filtro pelo descritor |
| `READ view BY/WITH …`, `READ PHYSICAL`, `HISTOGRAM`, `GET` | R | |
| `STORE view` | C | campos da view com valor |
| `UPDATE (rótulo.)` | U | campos da view **atribuídos** desde o `FIND`/`READ` do rótulo |
| `DELETE (rótulo.)` | D | |
| `END TRANSACTION` / `ET` | fim da unidade de trabalho | tudo desde o último ET é gravado junto |
| `BACKOUT TRANSACTION` / `BT` | desfaz a unidade de trabalho | |

Na matriz CRUD, o arquivo Adabas aparece como `DDM:<nome-da-DDM>` e os campos com o nome da DDM. Campos com sufixo de índice (`CAMPO(1)`), grupos periódicos (PE) e campos múltiplos (MU) são o equivalente do `OCCURS`: candidatos a SIS.

**Db2 pelo Natural SQL:** `SELECT`, `INSERT`, `UPDATE`, `DELETE` sem `EXEC SQL`; aparecem na matriz CRUD com a tabela Db2. `COMMIT` e `ROLLBACK` são os marcos.

O mesmo sistema pode gravar Adabas e Db2 no mesmo caso de uso: diga no fluxo onde cada um é gravado e se estão na mesma unidade de trabalho (em geral **não** estão).

## Natural batch

No JCL, o step executa `PGM=NATBATCH` (ou o nome local do Natural batch) e a lista de programas vem no `CMSYNIN` (instream ou dataset). `CMWKF01`…`CMWKFnn` são os work files (`READ/WRITE WORK FILE n`), `CMPRT01` é a impressora. `extrair_cobol.py` lê o `CMSYNIN` instream e liga o programa ao step; o `extrair_natural.py` liga `WORK FILE n` ao DD `CMWKFnn`.

Se o `CMSYNIN` vier de um dataset (não instream), registre a pergunta: qual programa o step roda?

## Exportar os fontes

- Um objeto por arquivo, em texto (não EBCDIC), nome do arquivo = nome do objeto, extensão pelo tipo (tabela acima). Ferramentas comuns: SYSOBJH (unload em formato texto), Natural for Eclipse / NaturalONE (exporta como arquivos), SYSMAIN, ou listagem `LIST` por objeto.
- Os números de linha do editor (`0010`, `0020`) podem ficar: o extrator remove. As citações usam a linha do arquivo.
- DDMs: exporte a listagem (`LIST DDM`) com nome do campo, nível, formato e descritor.
- Só código. Nada de arquivos de dados.
