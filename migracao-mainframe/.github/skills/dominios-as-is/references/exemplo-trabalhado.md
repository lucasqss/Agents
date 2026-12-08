# Exemplo trabalhado (sintético)

Tabela fictícia `TB_PEDIDO`, com nomes neutros. Os números são ilustrativos e foram gerados com dados sintéticos ao testar `10-mudanca-conjunta.sql`. Use como modelo de raciocínio, não como fato sobre o legado real.

## Evidências

**E2 (mudança conjunta, dois snapshots com 30 dias):**

| Assinatura de atualização | Registros |
|---|---|
| `DT_ETAPA1 + IN_GARANTIA_REG` | 100 |
| `CD_SITUACAO` | 100 |
| `NR_AGENCIA + NR_BANCO + VL_PGTO_2` | 67 |
| `IN_PAGO + NR_AGENCIA + NR_BANCO + VL_PGTO_2` | 33 |

Grupos (Jaccard ≥ 0,8): {`NR_BANCO`, `NR_AGENCIA`, `VL_PGTO_2`}, {`DT_ETAPA1`, `IN_GARANTIA_REG`}, {`CD_SITUACAO`}, {`IN_PAGO`}.
Dependência: quando `IN_PAGO` muda, `NR_BANCO`, `NR_AGENCIA` e `VL_PGTO_2` sempre mudam (1,00); o contrário em 33%.

**E1 (código):** `PGM0456`, parágrafo `2300-REGISTRA-PAGTO`, linha 812: `UPDATE TB_PEDIDO SET NR_BANCO, NR_AGENCIA, VL_PGTO_2, IN_PAGO` dentro de `IF WS-CONFIRMADO = 'S'`; sem a confirmação, o mesmo parágrafo grava só `NR_BANCO`, `NR_AGENCIA`, `VL_PGTO_2`.

**E3:** `NR_BANCO` e `NR_AGENCIA` em bloco (Jaccard 1,0); `VL_PGTO_2` fora do bloco (preenchido em só 20% das linhas).

**E5:** `VL_PGTO_1` e `VL_PGTO_2` são grupo repetido (`_1`, `_2`).

**E7 (event storming):** o negócio fala em "dados bancários do favorecido informados" e "pagamento confirmado" como eventos distintos.

## Raciocínio

1. {`NR_BANCO`, `NR_AGENCIA`, `VL_PGTO_2`} mudam juntos (E2) e são gravados na mesma instrução (E1): **grupo forte**.
2. `IN_PAGO` muda só com esse grupo, mas o grupo muda sem ele (dependência E2, `IF` em E1): é um **segundo momento** do mesmo assunto. O negócio confirma (E7: dois eventos).
3. `VL_PGTO_1`/`VL_PGTO_2` formam coleção (E5), e `VL_PGTO_2` muda junto com os dados bancários: cada pagamento parece ter dados bancários próprios, mas o legado guarda **uma** conta por pedido. Conflito → pergunta: "Com dois pagamentos, a conta é sempre a mesma?". Se não for, há perda de informação no legado (ponto de dor).
4. Proposta: **entidade "Pagamento"** (termo do negócio em E7), em coleção no pedido, com valor e dados bancários próprios e ciclo "dados informados → confirmado". Confiança: média (falta responder a pergunta do passo 3).
5. {`DT_ETAPA1`, `IN_GARANTIA_REG`} mudam juntos e em outro momento: outro grupo, possivelmente outro domínio (registro de garantia). Procurar o programa que grava (E1) e o dono (E6) antes de propor.
6. `CD_SITUACAO` muda sozinho em 100 registros: há transições de situação sem nenhum dado novo. Pergunta: "O que faz um pedido mudar de situação sem que nada mais mude?".

## Como fica no `modelo-dominio-as-is.md`

```
### Entidade: Pagamento   (confiança: média)
- Colunas: VL_PGTO_n, NR_BANCO, NR_AGENCIA, IN_PAGO
- Evidências: E2 assinaturas 2 e 3, grupo Jaccard 1,0; E1 PGM0456 2300-REGISTRA-PAGTO l.812;
  E5 grupo repetido _1/_2; E7 eventos "dados bancários informados", "pagamento confirmado"
- Ciclo de vida: dados informados → confirmado (IN_PAGO = 'S')
- Dono: PGM0456 (job PLTD010, diário)
- Relação: N por pedido (máximo do layout: 2 — SIS?)
- Pontos de dor: dados bancários únicos por pedido para N pagamentos (perda de informação?)
- Perguntas: conta é sempre a mesma em todos os pagamentos de um pedido?
```
