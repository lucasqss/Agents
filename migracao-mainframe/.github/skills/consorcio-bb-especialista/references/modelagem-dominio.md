# Lente de modelagem de domínio e roadmap

Tudo aqui é `[INFERÊNCIA]`: proposta de especialista para transformar as regras do BB em um modelo reaproveitável. Use como ponto de partida para discutir com o usuário, não como verdade negocial.

## 1. Contexto típico

Sistemas de liberação de crédito de consórcio costumam nascer de uma única jornada (ex.: aquisição de imóvel urbano) e crescer por cópia. O sinal de alerta é ter "processo de aquisição urbana", "processo de reforma", "processo de veículo" como classes separadas, cada uma com sua lista de documentos. O BB, porém, já pensa em **blocos combináveis**: as 15 relações de documentos do portal repetem os mesmos blocos (consorciado PF/PJ, imóvel urbano/rural, vendedor PF/PJ, IQ, FGTS, obra, HIS/HMP) em combinações diferentes.

## 2. Eixos que devem ser ortogonais

| Eixo | Valores observados no BB | Observações |
|---|---|---|
| Segmento | Imóveis, Móveis (classe I/II), Serviços | define contrato de cláusulas gerais e garantia padrão |
| Modalidade de utilização | aquisição, aquisição + construção, aquisição + reforma, construção, reforma, ressarcimento, quitação de financiamento, substituição de garantia, pagamento de serviço, e-commerce/boleto | a mesma modalidade existe em mais de um segmento |
| Tipo/finalidade do bem | imóvel urbano edificado, terreno, rural; veículo licenciável novo/usado; off-road; trator/máquina agrícola; máquina industrial; embarcação; energia solar; outros bens; rebanho; serviço diverso; turismo | atributos: novo/usado, idade do modelo, licenciável |
| Uso do bem | moradia, comercial, investimento; residencial/comercial/misto | dirige FGTS, DFI, HIS/HMP |
| Tipo de pessoa | PF, PJ (LTDA, S.A., associação, cooperativa), MEI/EI | dirige MIP, documentos societários, fiança de sócios |
| Relacionamento | correntista BB com cadastro atualizado ou não | dispensa documentos |
| Fonte de recursos | carta(s), recursos próprios, FGTS (titular/cônjuge), lance embutido | composição deve fechar com o preço |
| Contraparte que recebe | vendedor, IQ/credor fiduciário, consorciado, fornecedor, prestador, boleto | define conta de pagamento e validações |
| Versão do contrato | por data de inauguração do grupo | regras contratuais versionadas |

## 3. Conceitos candidatos

- **Cota / Grupo / VersãoContrato** — contexto de origem (crédito disponível, saldo devedor, índice, regime).
- **CartaDeCrédito** (crédito contemplado e confirmado) — várias por pleito, mesmo segmento.
- **PleitoDeUtilização** (a "solicitação") — agrega modalidade, objeto, cartas, composição de recursos, partes, exigências, avaliações, garantias e liberações. Estados sugeridos: rascunho → documentação entregue → em análise documental ↔ pendente de complemento → em avaliação ↔ reprovado tecnicamente (troca de bem) → instrumento emitido → aguardando registro → garantia registrada → liberação(ões) → concluído | cancelado | negado.
- **ObjetoDoCrédito** (bem ou serviço) — tipo, uso, dados de registro (matrícula, CCIR/NIRF, chassi/RENAVAM, TIE, NF).
- **Parte** com papéis: consorciado titular, co-titular, cônjuge/companheiro, compositor de renda, vendedor, cônjuge do vendedor, descendente anuente, procurador, interveniente quitante, fornecedor/prestador, responsável técnico (ART/RRT), fiador.
- **ExigênciaDocumental** — catálogo de tipos de documento + regras `(segmento, modalidade, tipo de bem, tipo de pessoa, condição) → bloco`; cada documento com validade (ex.: certidões ≤ 60 dias na liberação), dispensa (correntista), origem (portal/contrato) e responsável (consorciado, vendedor, cartório).
- **Avaliação / Vistoria / Laudo** — inicial, intermediária e final (obra), laudo de usado, laudo da concessionária (energia solar), fiscalização ATNI; gera tarifa.
- **Garantia** — tipo (AF imóvel, AF móvel, fiança, hipoteca, penhor/cessão de títulos), bem, valor de avaliação vs. saldo devedor, instrumento, registro (CRI, Detran, RTD, TIE), estado (proposta, aceita, registrada, substituída, baixada), complementar s/n.
- **RegraDeLimite** (strategy) — menor(avaliação, CV); custo validado; valor do projeto; saldo devedor; valor da NF; regra 20% de obra iniciada; diferença até 10% para despesas.
- **PlanoDeLiberação** — única ou em etapas (50/40/10), cada etapa com pré-condição (laudo, matrícula averbada) e destinatário.
- **OrdemDePagamento / Desembolso** — o coração do sistema: cota(s) de origem, finalidade (vendedor, consorciado, credor fiduciário, BB Consórcios — cl. 28.4), favorecido (CPF/CNPJ + conta de titularidade), valor, meio (conta/TED, PIX, boleto, FGTS via agente SFH), etapa, documento que atesta a operação, portões avaliados no instante do pagamento (adimplência, certidões ≤ 60 dias, registro conferido) e rendimento apurado até a véspera. Ver `pagamento-liberacao.md`.
- **Tarifa/Despesa** — avaliação, análise jurídica, vistorias, gravame, cessão, substituição de garantia; não estornáveis conforme declaração.
- **Seguro** — MIP (DPS), DFI (taxa, capital).
- **Integrações externas** — FGTS/CEF (via BB agente SFH), cartório/ONR, Detran, concessionária de energia, avaliadoras credenciadas.

## 4. Regras que valem como testes de aceitação

1. Soma da composição de recursos = valor de compra e venda (aquisição).
2. Liberação ao vendedor ≤ min(avaliação, CV) e ≤ soma das cartas.
3. FGTS só se: imóvel urbano residencial com construção averbada, uso moradia, modalidade aquisição, destinatário vendedor.
4. Ressarcimento exige comprovante e matrícula com data ≥ contemplação; não aceita imóvel construído pelo consorciado.
5. Quitação: cartas + aporte prévio ≥ saldo devedor.
6. Obra urbana iniciada: início ≥ contemplação; se executado > 20%, liberável = custo × (100% − (executado − 20%)).
7. Obra rural iniciada: rejeitar.
8. Etapas de obra: 2ª exige laudo intermediário; última exige matrícula com averbação (ou laudo de conclusão na reforma simples).
9. Avaliação do bem em garantia ≥ saldo devedor das cotas envolvidas.
10. Vedações de partes relacionadas (cônjuge, ascendente sem anuência, empresa do consorciado/sócios).
11. Veículo usado: idade ≤ 12 anos (moto/embarcação ≤ 5); off-road, energia renovável e máquina industrial só novos; laudo se Molicar > R$ 200 mil ou caminhão/ônibus/semirreboque; embarcação usada ≥ R$ 100 mil.
12. Boleto (serviços/e-commerce): vencimento ≥ D+3.

## 5. Trilha de roadmap sugerida

1. **Fundação de domínio** — extrair do fluxo de aquisição urbana os conceitos acima; catálogo de tipos de documento e blocos; motor simples de exigências por eixos; versionamento de regra contratual por grupo.
2. **Imóveis — modalidades sem obra** (reaproveitam a jornada de 6 passos): ressarcimento, quitação de financiamento, aquisição rural, substituição de garantia. Introduz IQ/credor fiduciário como destinatário e regras de limite por estratégia.
3. **Imóveis — obra**: plano de liberação em etapas, vistorias recorrentes, regra dos 20%, aquisição + obra (terreno na 1ª etapa), rural com ATNI.
4. **FGTS** (lance, complemento de preço, amortização/liquidação, co-titular) — integração com fluxo CEF/BB SFH.
5. **Móveis** — mesma fundação com garantia de móvel (gravame Detran, RTD, TIE), laudos de usado, fiança de sócios PJ, rebanho (GTA), energia solar (validação pós-instalação).
6. **Serviços** — fiança obrigatória, comunicado de opção de compra, pagamento por boleto/PIX.
7. **Transversais** — trilha de auditoria por regra (contrato vs. portal), painel de SLA (3 dias úteis de pagamento, 15 dias úteis de análise de garantia em móveis/serviços, 60 dias de validade de certidão), automação de dispensas para correntistas.

Ao discutir com o usuário, pergunte o que já está automatizado na aquisição urbana (entrada de documentos? checklist? avaliação? emissão de instrumento? liberação?) para decidir o que é extração e o que é construção nova.
