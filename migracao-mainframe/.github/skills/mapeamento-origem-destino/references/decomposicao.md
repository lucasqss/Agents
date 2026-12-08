# Decompondo tabelas largas no modelo de destino

Uma linha do legado raramente vira uma linha no destino. O modelo do as-is (grupos, coleções, subtipos) diz **como** cortar; o alvo revisado diz **para onde** vai cada pedaço.

## Passos

1. Para cada grupo do as-is, identifique a entidade ou valor de destino.
2. Para coleções (`_1.._n`, `OCCURS`): gere **uma instância por ocorrência preenchida**. Defina o critério de "ocorrência vazia" (todas as colunas do item vazias, com a regra de vazio útil do perfilamento).
3. Para subtipos (`REDEFINES`, colunas por modalidade): use o discriminador para decidir qual caracterização gerar.
4. Para entidades achatadas com histórico sobrescrito: o destino terá só a última ocorrência. Registre a perda e decida se o histórico existe em outra fonte (arquivo de movimento, log, GDG).
5. Gere a **chave de rastreio**: todo registro de destino guarda a chave de origem (tabela + chave + número da ocorrência), para auditoria e reconciliação.

O destino de cada pedaço vem **só** do alvo revisado que o usuário forneceu. Se um grupo do as-is não tiver destino nele, registre como hotspot; não sugira entidade nova.
