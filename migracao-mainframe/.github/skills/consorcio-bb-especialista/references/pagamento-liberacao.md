# Pagamento do consórcio BB — liberação do crédito e utilização dos recursos

O núcleo da skill. Cobre de onde sai o dinheiro, quando ele pode sair, quanto, para quem, por qual meio, em uma ou várias vezes, e o que acontece depois. Regras do BB com rótulo de origem (ver SKILL.md §1); a base normativa (Res. BCB 285, Circ. 3.432, Lei 11.795) está na skill `consorcio-utilizacao-credito` — indicada aqui como `→ norma: art. X`.

## Sumário
1. De onde sai o dinheiro
2. Linha do tempo do crédito
3. Portões de liberação (pré-condições)
4. Quanto liberar — algoritmo
5. Para quem e por qual meio
6. Liberação em etapas (obra)
7. FGTS no pagamento
8. Quando o dinheiro vai para o consorciado
9. Depois do pagamento
10. Prazos e SLAs
11. Diferenças entre versões de contrato
12. Móveis e serviços — particularidades do pagamento
13. Casos de borda
14. Exemplos resolvidos
15. Divergências e pontos em aberto

---

## 1. De onde sai o dinheiro

- Os recursos do grupo ficam **obrigatoriamente em conta vinculada no Banco do Brasil**, aplicados desde a disponibilidade numa modalidade da BB DTVM escolhida na 1ª AGO `[CONTRATO-BB imóveis cl. 28.1; móveis cl. 16.1]`.
- A BB Consórcios faz **controle diário** das disponibilidades, conciliando recebimentos e pagamentos, com identificação analítica por grupo e por consorciado (cl. 28.2). Valores recebidos e não utilizados ficam aplicados com o fundo comum (cl. 28.3).
- **Todo pagamento exige identificação da finalidade** e só pode ter um destes quatro favorecidos (cl. 28.4; móveis 16.4):
  1. **vendedor** do bem indicado pelo contemplado, conforme documentos da operação;
  2. **consorciados** ativos ou suspensos, nos termos do contrato (ressarcimento, sobra, espécie, restituição);
  3. **credor fiduciário** — quitação de financiamento do titular **ou aquisição com interveniente quitante**;
  4. **BB Consórcios** — demais pagamentos previstos (tarifas, multas, taxa).
  `→ norma: Res. 285 art. 18; Circ. 3.432 art. 13 (identificação da finalidade)`.
- O crédito da cota contemplada é o **valor do bem de referência vigente na AGO da contemplação**, com os acréscimos do contrato (cl. 2.13). Rendimentos líquidos entre a disponibilização e a utilização são do contemplado (cl. 22.1).
- Não se transfere crédito a terceiro que não seja vendedor, consorciado (casos previstos) ou credor fiduciário (cl. 26.6; móveis 23.16; serviços 23.15).

Implicação de sistema `[INFERÊNCIA]`: cada ordem de pagamento precisa carregar **cota(s) de origem, finalidade (um dos 4 tipos), favorecido com CPF/CNPJ e conta de titularidade dele, e documento que atesta a operação** — é o que a conciliação diária e a fiscalização vão cobrar.

## 2. Linha do tempo do crédito

```
AGO (sorteio/lance)
 └─ lance: pagamento em até 5 d.u. → homologação     (sorteio: homologa direto)
     └─ até o 3º dia útil após a homologação: crédito disponível em conta vinculada, rendendo
         └─ confirmação da contemplação (cadastro, adimplência, política de crédito, capacidade)
             └─ pleito de utilização (proposta + tarifas + documentos)
                 └─ análise documental/jurídica + avaliação do bem
                     └─ instrumento emitido → assinado → registrado (garantia constituída)
                         └─ conferência do registro + portões (§3)
                             └─ PAGAMENTO em até 3 d.u. (único ou 1ª etapa)
                                 └─ etapas seguintes (obra) / sobra / pós-utilização
```

- **Versões até 15/12/2023**: o D+3 conta da **contemplação**; a partir da de 27/06/2024, da **homologação** (alinhado à Res. 285 art. 16). Ver §11.
- O crédito rende "até o último dia útil anterior ao de sua utilização" (cl. 22.1) — o rendimento é apurado até a véspera de cada desembolso.
- Imóvel: **não há reserva de carta** `[PORTAL-BB]` — o crédito não fica "travado" num pleito; mas não se incluem novas cotas num processo de obra em andamento.
- Sorteado que não atende aos requisitos **mantém a contemplação** e utiliza quando regularizar (cl. 22.3, 22.6); lance que não atende em 5 d.u. é desclassificado (cl. 22.4).

## 3. Portões de liberação (pré-condições cumulativas)

| # | Portão | Origem |
|---|---|---|
| P1 | Cota contemplada, homologada e confirmada | cl. 22.2 |
| P2 | Cadastro atualizado; prestações **rigorosamente em dia**; sem débitos com a BB (inclusive coobrigação); sem protestos/restrições | cl. 22.2, 22.5, 26.4 |
| P3 | Capacidade de pagamento das vincendas aprovada na política de crédito | cl. 22.5 III `[POLÍTICA INTERNA]` |
| P4 | **Todas as obrigações em atraso pagas** antes da liberação | cl. 26.7; móveis 23.17; serviços 23.16 |
| P5 | Documentos completos e válidos; certidões com **≤ 60 dias na data da liberação** | cl. 26.1 XI |
| P6 | Avaliação técnica aprovada; valor de avaliação ≥ saldo devedor das cotas envolvidas | cl. 25.3, 26.3; `[PORTAL-BB]` |
| P7 | Instrumento assinado e **registrado** no CRI, com CV (se houver) e AF à BB Consórcios na matrícula; matrícula atualizada entregue e conferida | cl. 25.2; `[FORMULÁRIO-BB]` |
| P8 | Seguros: MIP aceito (quando exigido); DFI contratado — exigido "no momento da liberação do crédito ao vendedor" | cl. 36.1, 36.12 |
| P9 | Tarifas de avaliação e análise jurídica pagas (cobradas na assinatura da proposta) | `[FORMULÁRIO-BB]` |
| P10 | Comunicação formal da opção: consorciado e vendedor/fornecedor com CPF/CNPJ, características do bem e condições de pagamento; dados bancários do favorecido | cl. 26.1 III; móveis 23.3; serviços 23.2 `→ norma: Res. 285 art. 18 §2º` |
| P11 | FGTS (se houver): recurso liberado pela CEF; contrato registrado verificado pelo BB (agente SFH) | cl. 20.16; `[FORMULÁRIO-BB]` |
| P12 | Obra: etapa anterior comprovada por laudo; última etapa com matrícula averbando a obra | cl. 26.2; `[PORTAL-BB]` |

Quando um portão falha depois de aprovado o pleito (ex.: parcela vence e não é paga antes do desembolso, certidão expira) a liberação **para** até regularizar; não há base para liberar "com pendência".

## 4. Quanto liberar — algoritmo

**Passo 1 — Crédito disponível.** Σ cartas contempladas do mesmo segmento incluídas no pleito (valor vigente na AGO + rendimentos líquidos até a véspera), já deduzido o **lance embutido** (até 30%, cl. 20.8.2) e o **lance FGTS** (deduzido da carta, cl. 20.15). Saldos de obrigações em atraso precisam ser quitados (P4) — alternativa contratual para contemplado inadimplente: descontar atrasos do crédito (cl. 21.2).

**Passo 2 — Teto da modalidade** `[CONTRATO-BB cl. 24.6, 26.3.2]` `[PORTAL-BB guia]` `[FORMULÁRIO-BB]`

| Modalidade | Teto |
|---|---|
| Aquisição urbana ou rural | menor entre avaliação técnica e valor de compra e venda |
| Aquisição + obra | terreno/imóvel: menor entre avaliação e CV; obra: custo validado na avaliação técnica ("laudo Cesup") |
| Construção/reforma urbana | custo da obra validado; obra iniciada > 20%: custo × (100% − (executado − 20%)) |
| Construção/reforma rural | valor do projeto (sem obra iniciada) |
| Ressarcimento | menor entre avaliação e CV (comprovantes ≥ contemplação) |
| Quitação de financiamento | saldo devedor (deve quitar integralmente) |
| Móveis | valor da NF / preço de mercado do usado (média, tabela Molicar para laudo) |
| Serviços | valor da NF/contrato |

**Passo 3 — Valor liberável** = min(crédito disponível, teto). Se a operação tem mais de uma destinação (IQ + vendedor; terreno + obra), distribua o liberável conforme a composição declarada na proposta, respeitando o teto de cada parte.

**Passo 4 — Feche a composição.** Na aquisição, cartas p/ IQ + cartas p/ vendedor + recursos próprios (sem/com ressarcimento) + FGTS = **valor de compra e venda** `[FORMULÁRIO-BB]`. Na obra, cartas + recursos próprios devem **assegurar a conclusão integral** do projeto. Na quitação, cartas + aporte prévio do consorciado ≥ saldo devedor; o aporte é pago **antes da emissão do instrumento**.

**Passo 5 — Bem mais caro que o liberável.** Diferença com recursos próprios direto ao vendedor, ou FGTS nas regras próprias (cl. 24.4). A BB não paga nem responde pelo sinal anterior à análise.

**Passo 6 — Sobra (crédito > valor utilizado).** Destinos possíveis (cl. 24.5, versão vigente), à escolha do consorciado:
- prestações vincendas (ordem crescente);
- obrigações vinculadas ao bem, **até 10% do crédito**: transferência, tributos (ITBI), registros, seguros, tarifas, ressarcimento de despesas à BB;
- aquisição de outro imóvel (mesmas regras);
- pequena reforma até 10% do valor do imóvel (laudo < 360 dias);
- devolução em espécie, mediante quitação das obrigações com grupo e BB.
Cota já quitada: a diferença é restituída após o pagamento do crédito utilizado (cl. 24.9).
`→ norma: Res. 285 art. 18 §3º` (as destinações variam por versão — §11).

**Passo 7 — Garantia suficiente.** Avaliação do bem em AF ≥ saldo devedor das cotas usadas; se insuficiente, crédito não é disponibilizado até indicar outro bem ou garantia complementar (cl. 25.4, 25.6, 26.3.1).

## 5. Para quem e por qual meio

| Situação | Favorecido | Meio | Momento |
|---|---|---|---|
| Aquisição sem IQ | vendedor(es) — conta de titularidade informada no Formulário de Informações do Vendedor | crédito em conta ou TED | após registro do instrumento + matrícula conferida; ≤ 3 d.u. |
| Aquisição com IQ | **credor do vendedor** (pelo saldo/VMD na data) + vendedor (restante) | conta/TED | idem; IQ dá quitação e a AF a ele é cancelada para registrar a da BB |
| FGTS na aquisição | vendedor (nunca o IQ) | pago pelo **Banco do Brasil como agente SFH** | após CEF liberar e BB verificar contrato registrado |
| Quitação de financiamento | credor fiduciário/agente financiador | conta/TED | após instrumento de liquidação com pacto de AF registrado |
| Ressarcimento | consorciado (conta de titularidade) | conta/TED/PIX | após registro da AF |
| Obra (etapas) | consorciado — **conta de livre movimentação em agência BB** (não correntista: outro meio indicado) | crédito em conta | por etapa, após laudo |
| Terreno + obra | vendedor do terreno **junto com a 1ª etapa** | conta/TED | 1ª etapa |
| Móveis | fornecedor/vendedor — **somente crédito em conta** | conta | ≤ 3 d.u. após documentos e garantia |
| Móveis e-commerce (correntista) | boleto do pedido, vencimento ≥ D+3 | BB Consórcios paga o boleto | — |
| Serviços | prestador PJ — contrato: "somente crédito em conta corrente de titularidade do fornecedor"; portal: também boleto (≥ D+3) e PIX/TED se especificados na NF/contrato | — | ≤ 3 d.u. |
| Sobra em espécie / 180 dias / suspenso | consorciado | conta de depósitos ou de pagamento de titularidade, TED ou PIX | após quitação das obrigações, quando exigida |

Regras de favorecido:
- Um Formulário de Informações do Vendedor **por vendedor** (ou por casal), cada um com seus dados bancários `[FORMULÁRIO-BB]`. Rateio entre vários vendedores segue o instrumento de CV `[INFERÊNCIA]`.
- Conta deve ser **do próprio favorecido** (CPF/CNPJ do titular no formulário). Procurador pode assinar, mas o crédito vai à conta do vendedor `[INFERÊNCIA a partir de cl. 26.6]`.
- O IQ é sempre do lado do **vendedor** (credor dele); na quitação de financiamento o credor é do **consorciado**. Ambos são "credor fiduciário" na cl. 28.4 III.
- IQ exige projeção de saldo para 2 datas futuras ou carta de interveniência com **VMD**; a projeção existe porque o pagamento ocorre dias depois — o sistema deve pagar o saldo **da data efetiva do desembolso** `[INFERÊNCIA]`.

## 6. Liberação em etapas (obra)

| Tipo | Plano | Gatilho de cada etapa |
|---|---|---|
| Construção / reforma com ampliação (urbano e rural) | 50% antecipado → 40% intermediário → 10% final | 1ª: garantia registrada; 2ª: laudo de avaliação intermediária; 3ª: matrícula com averbação da obra |
| Reforma simples (sem ampliação/construção) | 100% numa etapa | laudo final atestando a conclusão |
| Aquisição + obra | terreno junto da 1ª etapa + 50/40/10 da obra | idem |

- Percentuais sobre o **valor total da obra** liberável (guias); contrato fala em parcelas "obedecido o cronograma físico-financeiro aprovado" (cl. 26.2) — o 50/40/10 é a política publicada; o cronograma pode detalhar `[PORTAL-BB]` × `[CONTRATO-BB]`.
- Laudos por empresa contratada pela BB Consórcios, credenciada no BB, ou contratada pelo consorciado com autorização (cl. 26.2.1); rural: Laudo de Fiscalização por profissional credenciado (ATNI) + ART + declaração do engenheiro + NFs de máquinas e equipamentos do projeto. Cada vistoria gera tarifa.
- Proibido incrementar o projeto aprovado ou incluir novas cotas durante o processo.
- Crédito ainda não liberado continua na conta vinculada rendendo para o consorciado (cl. 22.1) `[INFERÊNCIA quanto à apuração por etapa]`.
- Prazo de execução: o cronograma deve respeitar o "prazo limite contratual" `[PORTAL-BB]` — o valor do prazo não está publicado `[A CONFIRMAR]`.
- Regra dos 20% (urbano, obra iniciada após a contemplação, prova por alvará ou CNO): executado ≤ 20% → libera o custo total em 50/40/10; > 20% → libera até 20% + o percentual restante. Valores e etapas executados antes da contemplação nunca são pagos.

## 7. FGTS no pagamento

| Uso | Quando | Para quem vai | Regras-chave |
|---|---|---|---|
| Lance com FGTS | AGO | abate saldo da cota; deduzido da carta | 1 cota por cliente; extrato em 5 d.u.; prazo estende até liberação da CEF; saque ≤ saldo devedor do fundo comum, salvo excedente para complementar o preço quando lance + crédito ≤ valor do imóvel (cl. 20.11–20.18) |
| Complemento do preço na aquisição | na liberação | vendedor | imóvel residencial urbano com construção averbada, moradia, regras CCFGTS/CEF; formulário de autorização por titular; vedado terreno, rural, comercial, ressarcimento, obra, quitação, pagamento ao IQ |
| Amortização/liquidação pós-utilização | carta já utilizada | saldo devedor da cota | imóvel residencial urbano concluído; cotas em dia (quitação admite atraso); reduz prazo ou prestação; pode abranger várias cotas de um único imóvel; limitado ao valor da carta (excluídos reforma, taxas e impostos) e ao saldo devedor; não ter usado FGTS para isso nos últimos 2 anos (cl. 17.6–17.10) |
| Cônjuge co-titular | amortização/liquidação | idem | termo aditivo (Res. CCFGTS 616/2009); co-titular sem cobertura MIP; não pode desistir após o saque |

Sequência na aquisição com FGTS: instrumento registrado → BB (agente SFH) verifica → CEF libera → BB paga o vendedor; a liberação da carta fica **condicionada** à liberação do FGTS quando ele compõe o pagamento (cl. 20.16). Cota contemplada com FGTS **não pode ser cedida** (cl. 34.8).

## 8. Quando o dinheiro vai para o consorciado

| Hipótese | Condição | Origem |
|---|---|---|
| Ressarcimento de aquisição | imóvel comprado após a contemplação com recursos próprios; comprovantes (PIX, TED, boleto, cheque microfilmado) ≥ contemplação; até o crédito | cl. 24.1 VII, 24.10 |
| Sinal/entrada paga após contemplação | deduzido do crédito; em espécie ou conta | cl. 24.11, 26.5; móveis 23.15; serviços 23.14 |
| Obra (etapas) | conta BB de livre movimentação | cl. 26.2 |
| Sobra em espécie | quitação das obrigações com grupo e BB | cl. 24.5 |
| Crédito não utilizado em 180 dias | quitação das obrigações; espécie ou conta de titularidade | cl. 24.12 `→ norma: Res. 285 art. 15 §2º` |
| Cota quitada há menos de 180 dias da contemplação | pode pedir o crédito para aquisição até o valor de CV | cl. 24.13 |
| Contemplado que vira suspenso (sem ter utilizado) | crédito parcial = % amortizado do bem atualizado − pendências e multas; diferença volta ao fundo | cl. 21.1 `→ norma: Res. 285 art. 33` |
| Suspenso não contemplado | restituição do pago ao fundo comum + rendimentos − multa de 10% (50% grupo / 50% BB), via sorteio de suspenso ou no encerramento; sem multa se inadimplência na última AGO ≤ 2 vencimentos; juros, encargos e prêmios de seguro não voltam | cl. 10.4–10.8, 22.7–22.8 |
| Seguro com indenização maior que o saldo | diferença ao beneficiário indicado ou sucessores, imediatamente | cl. 36.6 |
| Falecido com cota quitada pela seguradora e depois contemplada | crédito aos herdeiros conforme alvará, partilha ou escritura de inventário | cl. 36.7 |
| Encerramento do grupo | créditos não utilizados comunicados em até 60 dias da última AGO para recebimento em espécie; transferência automática para a conta informada; encerramento contábil em até 120 dias; não procurados viram recursos geridos pela BB com **taxa de permanência de 5%** | cl. 40 |
| Retomada do imóvel | saldo credor após leilão | cl. 38.3 |

## 9. Depois do pagamento

- **DFI** passa a incidir na prestação a partir da liberação, calculado sobre a avaliação do imóvel em garantia (cl. 36.12).
- **Inadimplência de mais de 1 prestação** com crédito utilizado → vencimento antecipado e execução da garantia: consolidação da propriedade (Lei 9.514), leilão público, produto paga atrasadas + vincendas + obrigações; saldo credor ao consorciado; se insuficiente, ele continua devendo (cl. 38, 39.2; Lei 11.795 art. 14 §6º).
- Contemplado que **já utilizou** o crédito não pode ser excluído (cl. 10.2.1).
- **Baixa da garantia**: quitação total do saldo devedor de crédito utilizado encerra a participação; a garantia é liberada **após a AGO seguinte à liquidação** (cl. 17.3).
- Substituição/aditamento de garantia: sem nenhuma pendência; tarifa; BB pode negar fundamentadamente (cl. 37).
- Cessão de cota contemplada: aprovação cadastral e capacidade do cessionário, constituição das garantias por ele, taxas de cessão e registro; cedente em dia; vedada se contemplada com FGTS (cl. 34).
- A BB responde ao grupo por prejuízo por culpa na aprovação de garantia insuficiente ou liberação de garantia sem pagamento integral (cl. 25.9).

## 10. Prazos e SLAs

| Prazo | Valor | Origem |
|---|---|---|
| Oferta de lance | até 21h59 do dia útil anterior à AGO | cl. 20.19 |
| Pagamento do lance / extrato FGTS | 5 dias úteis da AGO | cl. 20.11–20.13 |
| Disponibilização do crédito | até o 3º dia útil após homologação (versões antigas: após contemplação) | cl. 22.1 |
| Validade das certidões | ≤ 60 dias na data da liberação | cl. 26.1 XI |
| Pagamento ao vendedor/fornecedor/prestador | até 3 dias úteis após aprovação e garantia | cl. 26.4; móveis 23.14; serviços 23.13 |
| Análise de garantias (móveis e serviços) | 15 dias úteis do recebimento na sede; se estourar, BB responde pelo aumento de preço | móveis 24.6; serviços 24.3 |
| Reforço de garantia de móvel (perda, sinistro) | 15 dias | móveis 24.2.3, 24.4 |
| Projeção de saldo do IQ / quitação | 2 datas futuras (quitação: 30 e 60 dias) | `[PORTAL-BB]` |
| Laudo para pequena reforma da sobra | emitido há < 360 dias | cl. 24.5 |
| Crédito em espécie | após 180 dias da contemplação | cl. 24.12 |
| Aviso de AGO de cancelamento de contemplação | ≥ 10 dias corridos | cl. 21.3 |
| Boleto (e-commerce, serviços) | vencimento ≥ D+3 | `[PORTAL-BB]` |
| Encerramento | comunicação ≤ 60 dias da última AGO; encerramento contábil ≤ 120 dias e ≥ 30 dias após comunicação | cl. 40 |

## 11. Diferenças entre versões de contrato (imóveis) que afetam o pagamento

| Tema | Grupos a partir de 15/12/2023 | 27/06/2024 | 19/12/2024 (vigente) |
|---|---|---|---|
| Início do D+3 | contemplação | **homologação** | homologação |
| Construção/reforma | só "se oferecidas pela BB na contratação" | idem | sem essa condição; inclui **aquisição associada a obra** como finalidade |
| Quitação de financiamento | "desde que se refira ao mesmo imóvel" | qualquer financiamento imobiliário de titularidade; inclui leasing financeiro e consórcio já utilizado | idem |
| Sobra — despesas até 10% | escritura, taxas, emolumentos, registro | + transferência, tributos, seguros, **tarifas e ressarcimento à BB** | idem |
| Sobra — devolução em espécie | não prevista | **prevista** (com quitação) | prevista |
| Espécie em 180 dias | "quitação integral junto ao grupo" | quitação com grupo **e BB**; espécie ou conta | idem |
| Comprovante de ressarcimento | cheque microfilmado, TED | + PIX | + boleto |
| Suspensão por inadimplência | 5 prestações (não contemplado ou contemplação cancelada) | **3 vencimentos** (contemplado ou não) | 3 vencimentos |
| Lance embutido (30%) | não | não | **sim** |

Versões de 2021 para trás estão publicadas como imagem escaneada e não foram conferidas `[A CONFIRMAR]`. Grupos constituídos antes de 1º/07/2024 seguem a Circ. 3.432 na utilização (ver `consorcio-utilizacao-credito` §2) — o contrato de 27/06/2024 já adota a linguagem da Res. 285.

## 12. Móveis e serviços — particularidades do pagamento

**Móveis** `[CONTRATO-BB móveis cl. 21–24]`
- Pagamento direto ao vendedor/fornecedor "em prazo compatível com vendas à vista ou conforme acordado", **somente crédito em conta**, até 3 d.u. após documentos e garantia.
- Fornecedor só entrega o bem com a AF na NF; veículo: gravame no Detran feito pela BB (tarifa na parcela seguinte); não licenciável: instrumento registrado em cartório.
- Usado: laudo quando Molicar > R$ 200 mil, sempre para caminhão/ônibus/semirreboque, embarcação ≥ R$ 100 mil; idade ≤ 12 anos (≤ 5 para motos e embarcações).
- Energia solar: além da NF e do projeto, **laudo de vistoria da concessionária após a instalação** — o pagamento ao fornecedor antecede a prova final `[A CONFIRMAR]` se há retenção.
- Sobra: despesas do bem até 10%; outro bem do mesmo segmento e classe alienado à BB; vincendas (crescente, inversa ou diluída); espécie com quitação.
- Seguro prestamista (morte): indenização quita o saldo; diferença ao beneficiário.

**Serviços** `[CONTRATO-BB serviços cl. 23–24]`
- Comunicado de Opção de Compra; NF de serviço e/ou contrato com 2 testemunhas.
- Prestador **pessoa jurídica regular**, objeto social e CNAE compatíveis e emitindo NF; vedado prestador PF, empresa do consorciado ou do cônjuge.
- Fiança obrigatória após contemplação; BB pode não disponibilizar o crédito se o saldo devedor exceder a política e pedir garantia adicional.
- Sobra: outros serviços, amortização/quitação ou entrega ao consorciado com quitação.

## 13. Casos de borda

- **Avaliação abaixo do CV**: carta limitada à avaliação; diferença do preço com recursos próprios; se a garantia ficar < saldo devedor, pedir garantia complementar.
- **Saldo do IQ maior que o reservado na proposta**: recalcular a composição na data do desembolso; consorciado cobre a diferença ou o pagamento ao vendedor reduz `[INFERÊNCIA]`.
- **Certidão vence entre a análise e o desembolso**: reapresentar (P5).
- **Parcela vence sem pagamento durante o pleito**: liberação suspensa até pagar (P4).
- **Troca do imóvel após avaliação**: nova avaliação e nova tarifa; a anterior não é estornada.
- **Desistência após assinar a proposta**: tarifas de avaliação e jurídica não são devolvidas.
- **Vendedor é ascendente**: anuência dos demais descendentes e do cônjuge; filho menor → alvará judicial.
- **Imóvel com IQ e FGTS**: FGTS só para a parte do vendedor; IQ é pago com carta ou recursos próprios.
- **Obra rural já iniciada**: não pode. **Obra urbana iniciada antes da contemplação**: não pode (prova por alvará/CNO).
- **Itens fora da parte civil** (móveis planejados, som/imagem, aparelho de ar-condicionado): não entram no custo liberável.
- **Contemplado falece com pleito em andamento**: MIP quita o saldo; crédito disponível aos herdeiros pelo título sucessório `[INFERÊNCIA]` a partir de cl. 36.7.
- **Registro feito com contrato não fornecido pelo banco**: o BB orienta a não fazer — o instrumento é emitido pela BB.

## 14. Exemplos resolvidos

**A. Aquisição urbana com IQ e FGTS.** CV R$ 600.000; avaliação R$ 560.000; 2 cartas = R$ 500.000; saldo do IQ (VMD na data) R$ 180.000; FGTS do casal R$ 40.000; recursos próprios R$ 60.000.
- Teto = min(560.000; 600.000) = 560.000 ≥ 500.000 → todo o crédito é liberável.
- Composição: cartas → IQ 180.000 + vendedor 320.000; FGTS → vendedor 40.000 (pago pelo BB agente SFH); recursos próprios 60.000 direto ao vendedor. Soma 600.000 = CV ✓.
- Garantia: 560.000 ≥ saldo devedor das 2 cotas? verificar.
- Se a avaliação fosse R$ 450.000: carta limitada a 450.000; sobra de 50.000 das cartas → destinos do §4 passo 6 (ex.: até 50.000 = 10% do crédito para ITBI/registro); o preço exige +50.000 de recursos próprios ou FGTS. `[A CONFIRMAR]` se o teto "menor entre avaliação e CV" se aplica só à carta ou à carta + FGTS.

**B. Quitação.** Saldo devedor do financiamento R$ 210.000 (projeção de 30 dias); carta R$ 200.000 → consorciado aporta R$ 10.000 antes do instrumento; BB paga R$ 210.000 ao credor (ajustado à data efetiva); imóvel desonerado e alienado à BB.

**C. Obra urbana iniciada.** Contemplação mar/2026; início mai/2026 (alvará); custo validado R$ 300.000; executado 35%; carta R$ 250.000.
- Excedente = 35% − 20% = 15% → liberável pela regra = 85% × 300.000 = R$ 255.000.
- Limitado ao crédito: R$ 250.000. Recursos próprios devem garantir a conclusão.
- Etapas: 125.000 (50%) após registro → 100.000 (40%) após laudo intermediário → 25.000 (10%) após matrícula averbada. `[INFERÊNCIA]`: percentuais aplicados ao valor liberável.

**D. Ressarcimento.** Contemplado em jan; comprou em mar por R$ 400.000 (TED de março); avaliação R$ 420.000; carta R$ 350.000 → libera R$ 350.000 ao consorciado após AF registrada; matrícula emitida após a contemplação mostrando a compra em nome dele.

**E. Veículo usado.** Carta R$ 120.000; carro 2018 (8 anos) de R$ 95.000 de PF; Molicar < 200 mil → sem laudo; CRV/ATPV-e com AF à BB; paga R$ 95.000 ao vendedor em até 3 d.u.; sobra 25.000 → até R$ 12.000 (10%) para despesas, resto para vincendas, outro bem da mesma classe ou espécie com quitação.

## 15. Divergências e pontos em aberto

- Contrato vigente mantém "cancelamento da contemplação" pela AGO (cl. 21.4) junto com o crédito parcial ao suspenso (cl. 21.1); a Res. 285 não prevê cancelamento para grupos novos (ver `consorcio-utilizacao-credito` §2). Tratar como tensão a validar com jurídico.
- Serviços: contrato diz pagamento "somente por crédito em conta corrente do fornecedor"; portal admite boleto D+3 e PIX/TED.
- Serviços: contrato veda prestador PF; lista do portal fala de "serviços diversos" sem distinguir — vale o contrato.
- Teto "menor entre avaliação e CV": incide sobre a carta ou sobre carta + FGTS.
- Prazo máximo de execução da obra e de cada etapa; o que acontece com etapa não comprovada.
- Retenção de pagamento em energia solar até o laudo da concessionária.
- Rateio de pagamento entre múltiplos vendedores e entre vendedor e IQ quando o saldo do IQ varia.
- DFI no rural.
