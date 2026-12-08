# Conversões típicas de dados do mainframe

| Situação na origem | Como identificar | Conversão |
|---|---|---|
| **EBCDIC** | Arquivo binário do mainframe; acentos "quebrados" se lido como ASCII | Converter para UTF-8 **na descarga** (utilitário do Db2 ou ferramenta de transferência). Confirme a code page (ex.: 037, 500, 1047) com o DBA; acentos do português dependem dela |
| **COMP-3** (decimal compactado) | `PIC … COMP-3` no copybook; bytes não imprimíveis | Descompactar: 2 dígitos por byte, último nibble = sinal (`C`/`F` positivo, `D` negativo). Em Db2 `DECIMAL` o `UNLOAD` já entrega texto |
| **Escala implícita** (`V99`) | `PIC 9(n)V99`; valores "inteiros" grandes | Dividir por 10^casas. Confirme com 3 a 5 valores conhecidos (ex.: um pagamento conferido no extrato) |
| **Sinal em overpunch** | `PIC S9(n)` em display; último caractere é letra ou `{`/`}` | `{`=+0, `A`–`I`=+1..+9, `}`=−0, `J`–`R`=−1..−9 |
| **Datas numéricas** | `PIC 9(8)` AAAAMMDD, `9(6)` AAMMDD, DDMMAAAA | Converter para data; definir janela de século para AAMMDD |
| **Datas sentinela** | `00000000`, `00010101`, `99991231`, `0001-01-01` | **Nulo** no destino (ou "sem data"), nunca a data literal. Lista confirmada no perfilamento |
| **Espaços e LOW-VALUES** | `X(n)` só com espaços; `x'00'` | Nulo ou vazio, conforme o atributo de destino. Aplicar `trim` à direita |
| **Zeros como "não informado"** | Valor 0 em coluna que, pelo negócio, não pode ser zero | Decidir com o negócio: nulo ou zero legítimo. Nunca generalizar |
| **Códigos** | Níveis 88, valores do perfilamento | Tabela de-para (`de-para-codigos.csv`) com **todos** os valores encontrados, inclusive os sem significado conhecido (tratamento explícito) |
| **Flags S/N, 1/0, X/espaço** | `FLAG` no perfilamento | Booleano, ou parte de um estado (ver matriz de estados) |
| **Texto livre com dado estruturado** | Padrões recorrentes no conteúdo | Extração por padrão só com regra aprovada; senão, vai para observação/histórico |
| **Documento (CPF/CNPJ)** | Comprimento 11/14 após remover não dígitos | Normalizar só dígitos, validar dígito verificador, marcar inválidos (não descartar sem decisão) |
