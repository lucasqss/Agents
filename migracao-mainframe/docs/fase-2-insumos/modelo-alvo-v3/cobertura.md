# Cobertura: cada segmento e modalidade no mesmo fluxo (v3)

Prova de que todas as combinações cabem nos mesmos estados (`processo`, `plano-obra` e os passos de liquidação). O que muda de uma linha para outra é só a configuração do **modelo de processo**, escolhido por segmento × modalidade × **enquadramento** × **condição** (DV3-27). Cada linha abaixo se desdobra nos enquadramentos e condições permitidos (ex.: aquisição de imóvel residencial urbano usado). O modelo define: documentos, contraparte, pagamentos acessórios, garantia, ordem dos passos e quem executa cada um (DV3-18). Nenhuma linha precisa de estado novo.

Siglas: IMV imóvel · VCL veículo · BEM demais bens móveis · SRV serviço · IQ interveniente quitante (credor da alienação anterior).

| Segmento | Modalidade | Plano | Contraparte principal | Acessórios | Liquidação, na ordem | Garantia: executor |
| --- | --- | --- | --- | --- | --- | --- |
| IMV | Aquisição (urbano, terreno, rural) | não | vendedor | IQ; FGTS (só urbano residencial) | [pagar IQ → termo de quitação] → garantia → [FGTS] → vendedor | back-office (cartório) |
| IMV | Ressarcimento | não | consorciado | — | garantia → consorciado | back-office |
| IMV | Quitação de financiamento | não | credor do financiamento | — | pagar credor → termo de quitação → garantia | back-office |
| IMV | Construção (1ª liberação) | sim | consorciado (DV3-15) | — | garantia → 1ª etapa | back-office |
| IMV | Reforma com ampliação (1ª liberação) | sim | consorciado | — | garantia → 1ª etapa | back-office |
| IMV | Liberação de etapa | sim | consorciado | — | etapa (garantia já no plano) | — |
| IMV | Reforma simples | não | consorciado | — | garantia → pagamento após laudo de conclusão (DV3-20) | back-office |
| IMV | Terreno + obra | — | — | — | dois processos: aquisição de terreno, depois construção com o saldo (DV3-14, DV3-16) | — |
| VCL | Aquisição (novo, usado) | não | vendedor ou concessionária | IQ (financiado) | [pagar IQ → termo de quitação] → gravame → vendedor | sistema, com queda para back-office |
| VCL | Quitação de financiamento | não | credor | — | pagar credor → termo de quitação → gravame | sistema, com queda para back-office |
| VCL | Ressarcimento | não | consorciado | — | gravame → consorciado | sistema, com queda para back-office |
| BEM | Aquisição (máquinas, eletro, energia solar, outros) | não | fornecedor | IQ, se houver | garantia (instrumento registrado) → fornecedor | back-office (ou sistema, se houver integração) |
| BEM | Ressarcimento (N itens, N lojas) | não | consorciado | — | garantia por instrumento (DV3-13) → consorciado | back-office |
| SRV | Pagamento de serviço | não | prestador PJ | — | pagamento (fiança já na contemplação) | — |
| SRV | Ressarcimento de serviço | não | consorciado | — | pagamento | — |

Regras que valem para todas as linhas:

- cota exclusiva; ao encerrar, livre com o saldo (DV3-12, DV3-16);
- itens do segmento da cota, com o enquadramento e a condição do processo (DV3-22, DV3-25, DV3-26);
- após o 1º pagamento confirmado, sem reprovação ou cancelamento (DV3-17);
- alçada por pagamento e devolução com novo pagamento (DV-02, DV-11).

Em aberto: órgão de registro de embarcação e aeronave (linha BEM); prazo da nota no ressarcimento; aceite do negócio para separar terreno e construção (DV3-14).
