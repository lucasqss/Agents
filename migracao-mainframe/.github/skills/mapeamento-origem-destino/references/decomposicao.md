# Decompondo tabelas largas no modelo de destino

Uma linha do legado raramente vira uma linha no destino. O modelo do as-is (grupos, coleções, subtipos) diz **como** cortar; o alvo revisado diz **para onde** vai cada pedaço.

## Passos

1. Para cada grupo do as-is, identifique a entidade ou valor de destino.
2. Para coleções (`_1.._n`, `OCCURS`): gere **uma instância por ocorrência preenchida**. Defina o critério de "ocorrência vazia" (todas as colunas do item vazias, com a regra de vazio útil do perfilamento).
3. Para subtipos (`REDEFINES`, colunas por modalidade): use o discriminador para decidir qual caracterização gerar.
4. Para entidades achatadas com histórico sobrescrito: o destino terá só a última ocorrência. Registre a perda e decida se o histórico existe em outra fonte (arquivo de movimento, log, GDG).
5. Gere a **chave de rastreio**: todo registro de destino guarda a chave de origem (tabela + chave + número da ocorrência), para auditoria e reconciliação.

## Pistas de destino no modelo v3 (`[INFERÊNCIA]`, só para a Fase 2)

Pistas iniciais. Confirme com o modelo do as-is e com o alvo **revisado** na 2.2:

| Bloco encontrado no legado | Destino provável no v3 |
|---|---|
| Banco, agência, conta, favorecido, data e valor pago | **Pagamento** (no v3, os dados bancários pertencem ao pagamento) |
| Etapas, percentuais e laudos de obra | **Plano de obra** e suas etapas |
| Matrícula, cartório, registro, gravame, alienação fiduciária | **Garantia** |
| Matrícula/endereço do imóvel, chassi/RENAVAM, nota fiscal | **Item** (objeto do crédito) da negociação |
| Valor e número de solicitação de FGTS | **Recurso externo** |
| CPF/CNPJ e nome de vendedor, IQ, fiador | **Participante** com papel |
| Cota, grupo, valor de crédito usado | **Uso de cota** |
| Códigos de situação e flags | **Estado** do processo ou do pagamento (ver `matriz-estados.md`) |
| Coluna preenchida só numa modalidade | Caracterização do item ou parâmetro do modelo de processo |
