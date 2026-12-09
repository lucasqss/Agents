# Ficha do módulo: NOME-DO-MODULO

> Modelo que preencheu: NOME-DO-MODELO · Fonte: `extracao/NOME-DO-MODULO/` · Fase 1: sem modelo-alvo, sem dados reais.

<!--
COMO PREENCHER (camada 1, /ficha-modulo):
- Copie, não interprete. Código copiado vai entre crases, exatamente como está no arquivo da seção.
- Toda linha que começa com "- " termina com a linha citada: [L123] ou [L123-130].
- Se não souber, escreva "não sei". Se não houver item, escreva "- nenhum".
- Um título "### " para CADA parágrafo listado no resumo-mecanico.md, com o nome exato.
- Não diga se a regra é de negócio ou técnica. Não proponha entidade, domínio nem nome novo.
- Apague este comentário e troque NOME-DO-MODULO e NOME-DO-MODELO.
-->

## Propósito

- Uma frase sobre o que o módulo faz, baseada nos comentários e no fluxo principal. [L1-20]

## Parágrafos

### 0000-EXEMPLO

- Faz: até 3 frases, só com o que está no código. [L18-23]
- Condição: `IF PAG-VL-DEST(1) > PAG-VL-CREDITO * WS-PERC-MAX` então `MOVE 'R' TO PAG-CD-SIT` [L38-40]
- Grava campo: `MOVE 'P' TO PAG-CD-SIT` [L41]
- Cálculo: `COMPUTE PAG-QT-DIAS = PAG-QT-DIAS + 1` [L44]
- SQL: `UPDATE TBPAG` (colunas já estão no resumo mecânico) [L45-51]
- Chama: `PERFORM 3000-PAGAR` [L31]

## Mudanças de situação

Toda atribuição de literal a campo de situação ou código (MOVE literal, SET … TO TRUE), com a condição que leva a ela.

- `MOVE 'R' TO PAG-CD-SIT` quando `IF PAG-VL-DEST(1) > PAG-VL-CREDITO * WS-PERC-MAX` [L38-40]

## Constantes e literais

Valores fixos que o código usa para decidir ou calcular (prazos, percentuais, limites, códigos).

- `WS-PERC-MAX` `VALUE .10` usado na comparação [L13] [L38]

## Dúvidas

- O que o módulo não deixa claro, com a linha. [L54]
