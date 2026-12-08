---
name: mapeamento-origem-destino
description: "Definição da solução de dados da migração (Fase 2). Use DEPOIS do gate 1 para confrontar o modelo de domínio do as-is com o modelo-alvo e revisar o alvo (subfase 2.2), especificar o mapeamento origem → destino coluna a coluna, decompor tabelas largas, montar a matriz de estados legado → destino (incluindo pedidos em andamento na virada), definir tratamento de registros inválidos e conversões de dados do mainframe (EBCDIC, COMP-3, escala implícita, datas sentinela)."
---

# Mapeamento origem → destino (Fase 2)

Esta skill só é usada **depois do gate 1**, quando o diagnóstico do legado e o modelo de domínio do as-is estão aprovados. É aqui que o modelo-alvo entra.

## Pré-requisitos (verifique antes de começar)

- `entregaveis/fase-1-analise-legado/` completo e ata do gate 1 aprovada (`gate-1/ata.md`).
- `modelo-dominio-as-is.md`, `ficha-coluna.csv`, `grupos-atualizacao.csv`, `catalogo-regras.csv`, combinações de estado.
- Modelo-alvo: `docs/fase-2-insumos/modelo-alvo-v3/` (e o gabarito do questionário em `docs/fase-2-insumos/gabarito-questionario-v3.md`).

Se o gate 1 não foi aprovado, pare e diga o que falta.

## Protocolo

### 2.2 Confronto as-is × alvo (`references/confronto-as-is-alvo.md`)

1. Para cada domínio, entidade, coleção e ciclo de vida do as-is, procure o correspondente no alvo.
2. Classifique: **coincide**, **diverge**, **só no as-is**, **só no alvo**.
3. Para cada divergência, apresente a evidência do legado e proponha uma de três decisões:
   - **alterar o alvo** (o legado mostrou algo que o alvo não cobre ou cobre errado);
   - **contorno do legado** (o as-is faz assim por limitação: **SIS**; o alvo não precisa repetir);
   - **hotspot** (falta decisão do negócio).
4. Registre em `modelos/confronto-as-is-alvo.csv` e proponha as alterações no alvo como itens de decisão (no padrão das decisões `DV3-nn` do modelo).
5. **Não altere o alvo sem decisão registrada.**

Também aqui: confira os eventos do event storming contra os eventos do alvo (lista em `references/confronto-as-is-alvo.md`).

### 2.3 Especificação de mapeamento (`references/decomposicao.md`, `references/conversoes.md`)

Para cada coluna da ficha (modelo `modelos/especificacao-mapeamento.csv`):
- entidade e atributo de destino (do alvo **revisado**);
- transformação (conversão de tipo, escala, data, código);
- conversão de códigos (tabela de-para, a partir dos níveis 88 e dos valores encontrados);
- destino: **migra**, **descarta**, **histórico** (vai para área de consulta, não para o modelo), **dúvida**;
- regra de validação e tratamento de inválido;
- quem validou.

Decomponha a tabela larga: uma linha do legado pode gerar várias instâncias (ex.: um registro com dois grupos de pagamento → dois pagamentos). Use o modelo do as-is (grupos, coleções, subtipos) como guia da decomposição.

### Matriz de estados (`references/matriz-estados.md`)

Cada combinação de situação/flags encontrada nos dados → estado de destino de **cada** entidade. Atenção especial aos pedidos **em andamento** na data da virada.

### Registros inválidos

Para cada regra violada encontrada no perfilamento (`09-chaves-consistencia.sql`, combinações contraditórias): corrigir na origem, migrar com marca, migrar com valor padrão, ou rejeitar. **Quem decide é o negócio**; registre a decisão e o volume afetado.

### Regras que variam por versão do contrato

Viram **parâmetros versionados** (por data de inauguração do grupo), nunca constantes. A migração precisa levar para cada grupo a versão de contrato que se aplica.

## Saídas

Em `entregaveis/fase-2-definicao-solucao/`:
- `2.2-confronto/confronto-as-is-alvo.csv` e `decisoes-alvo.md`;
- `2.3-mapeamento/especificacao-mapeamento.csv`, `matriz-estados.csv`, `de-para-codigos.csv`, `tratamento-invalidos.md`.
