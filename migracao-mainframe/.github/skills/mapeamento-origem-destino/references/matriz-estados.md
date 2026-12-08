# Matriz de estados: legado → destino

## Por que é a parte mais difícil

No legado, o "estado" de um pedido costuma ser uma **combinação** de código de situação, flags e datas preenchidas. No destino, cada entidade (pedido, pagamento, garantia…) tem estado próprio. Além disso, os pedidos **em andamento** na data da virada precisam cair num estado válido e conseguir continuar o fluxo no sistema novo.

## Passos

1. Parta das combinações reais encontradas (`08-estados.sql`) e do ciclo de vida do as-is (`modelo-dominio-as-is.md`).
2. Para cada combinação, uma linha (modelo `modelos/matriz-estados.csv`):

```
combinacao_legado;qtd_registros;qtd_em_andamento;estado_pedido_destino;estado_pagamento_destino;estado_garantia_destino;...;acao_na_virada;regra_de_derivacao;decisao_ref;observacao
```

3. **Ação na virada** para pedidos em andamento:
   - **migrar e continuar** no sistema novo (o estado de destino precisa aceitar as transições seguintes);
   - **concluir no legado** antes da virada (congelamento de entrada);
   - **migrar como encerrado/histórico**;
   - **tratamento manual** (volume pequeno e caso complexo).
4. Combinações contraditórias: decisão do negócio (corrigir, marcar, tratar manualmente).
5. Combinações que o destino não consegue representar: vira hotspot "não cabe no alvo revisado", com a evidência. Quem decide se o alvo muda é o responsável pela análise, no confronto manual.

## Verificações

- Toda combinação com registros tem linha na matriz.
- Toda linha com pedidos em andamento tem ação na virada.
- Nenhum estado de destino viola as guardas do alvo (ex.: pagamento confirmado sem garantia constituída quando a regra exige).
