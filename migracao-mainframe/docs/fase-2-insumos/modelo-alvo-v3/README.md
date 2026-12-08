# Documentação v3 — processo único e Plano de obra

A v3 parte da v2 e muda só a obra: **cada liberação é um processo independente**, como já acontece hoje na operação (pedido novo, analista aleatório), e um **Plano de obra** liga as liberações. O nível "fase" deixa de existir. Decisões em [`decisoes-v3.md`](decisoes-v3.md); v2 e v1 ficam como histórico.

## Como ler

1. **Processo de pagamento:** um pedido, um ciclo, uma negociação (uma contraparte principal e um ou mais itens) — documentos, análise e liquidação.
2. **Liquidação:** dentro do processo, os pagamentos a cada beneficiário, o registro da garantia e os recursos externos, na ordem dos pré-requisitos.
3. **Plano de obra** (só construção e reforma com ampliação): agrupa os processos de cada liberação e guarda reserva das cotas, plano e saldo, garantia e interrupção.

## Arquivos

| Arquivo | Para quem | Conteúdo |
| --- | --- | --- |
| [`visao-de-negocio.md`](visao-de-negocio.md) | negócio | o caminho do pedido e da obra, sem diagramas |
| [`modelo-de-dominio.md`](modelo-de-dominio.md) | técnico | agregados, conceitos, regras e diferenças para a v2 |
| [`transicoes-e-guardas.md`](transicoes-e-guardas.md) | técnico | quem age e quais guardas valem em cada transição |
| [`decisoes-v3.md`](decisoes-v3.md) | todos | decisões DV3-nn |
| [`cobertura.md`](cobertura.md) | todos | caminho de cada segmento e modalidade no mesmo fluxo |
| [`entrevista-negocio/`](../../entrevista-negocio/) (gabarito em [`../gabarito-questionario-v3.md`](../gabarito-questionario-v3.md)) | negócio | pauta de validação por segmento × modalidade, com gabarito separado |
| [`diagramas/`](diagramas/) | todos | `processo`, `plano-obra`, `pagamento`, `garantia`, `recurso-externo`, `proposta-alteracao`, `documento` (imagens em `diagramas/svg/`) |

Convenções dos diagramas iguais às da v2: ⟨ação, ator⟩ nas setas (<&person> consorciado, <&briefcase> backoffice, <&cog> sistema); lilás = detalhado em outro diagrama; âmbar = imóvel, veículo e bens móveis; azul = imóvel; verde e vermelho = desfechos. `docs/modelos/gerar.sh` gera as imagens.
