# Rastreabilidade (RTM)

A matriz de rastreabilidade liga cada requisito à sua origem e ao teste que o verifica. Na migração, ela tem duas cadeias.

## Cadeia de regras

```
origem (contrato | portal | formulário | política | código | negócio)
  → regra (catalogo-regras.csv, id R-…)
    → decisão (2.1: mantém | muda | cai; id da decisão)
      → atributo / estado / parâmetro de destino
        → caso de teste (Example Mapping, amostra de referência)
```

## Cadeia de dados

```
coluna de origem (ficha-coluna.csv)
  → grupo do as-is (grupos-atualizacao.csv) → entidade do as-is
    → decisão de confronto (confronto-as-is-alvo.csv)
      → atributo de destino (especificacao-mapeamento.csv)
        → regra de reconciliação (criterios-reconciliacao.md)
```

## Formato (`modelos/rtm.csv`)

```
id_requisito;tipo(regra|dado|estado|nao_funcional);descricao;origem;origem_ref;id_regra;id_coluna;id_grupo_as_is;id_decisao;destino;id_teste;situacao;observacao
```

## Verificações automáticas possíveis (peça ao agente)

- Toda linha do `catalogo-regras.csv` aparece na RTM.
- Toda coluna da `ficha-coluna.csv` com destino "migra" tem linha na RTM e atributo de destino.
- Todo atributo de destino tem pelo menos uma origem.
- Todo requisito tem pelo menos um teste.
