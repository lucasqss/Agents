---
name: mapeamento-origem-destino
description: "Definição da solução de dados da migração (Fase 2). Use DEPOIS do gate 1 e do confronto manual com o modelo-alvo, partindo do alvo já revisado pelo responsável pela análise, para especificar o mapeamento origem → destino coluna a coluna, decompor tabelas largas, montar a matriz de estados legado → destino (incluindo pedidos em andamento na virada), definir tratamento de registros inválidos e conversões de dados do mainframe (EBCDIC, COMP-3, escala implícita, datas sentinela). Não compara o as-is com o alvo."
---

# Mapeamento origem → destino (Fase 2)

Esta skill só é usada **depois do gate 1** e **depois do confronto manual** (subfase 2.2). O confronto entre o modelo do as-is e o modelo-alvo é feito **à mão** pelo responsável pela análise, e não por esta skill nem por nenhum prompt do kit.

## Pré-requisitos (verifique antes de começar)

- `entregaveis/fase-1-analise-legado/` completo e ata do gate 1 aprovada (`gate-1/ata.md`).
- `modelo-dominio-as-is.md`, `ficha-coluna.csv`, `grupos-atualizacao.csv`, `catalogo-regras.csv`, combinações de estado.
- **Modelo-alvo revisado**, fornecido pelo usuário: em `entregaveis/fase-2-definicao-solucao/2.2-confronto/` ou no caminho que ele indicar.

Se o gate 1 não foi aprovado, ou se o alvo revisado não foi fornecido, **pare** e peça o que falta. Não procure o modelo-alvo em outro lugar.

## Regras

1. **Não compare o as-is com o alvo** e não proponha mudanças no alvo. Use o alvo revisado como está.
2. Se uma coluna, grupo ou combinação de estados do legado não couber no alvo revisado, registre como **hotspot** ("não cabe no alvo revisado"), com a evidência. A decisão volta para o responsável pela análise.
3. Não invente destino: atributo de destino que não existe no alvo revisado é hotspot, não sugestão.

## Protocolo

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

Em `entregaveis/fase-2-definicao-solucao/2.3-mapeamento/`: `especificacao-mapeamento.csv`, `matriz-estados.csv`, `de-para-codigos.csv`, `tratamento-invalidos.md` e a lista de hotspots "não cabe no alvo revisado".
