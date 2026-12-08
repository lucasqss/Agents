---
name: consorcio-bb-especialista
description: "Especialista no Consórcio Banco do Brasil (BB Consórcios), sobretudo no PAGAMENTO — liberação do crédito e utilização dos recursos do consórcio: portões de liberação, cálculo do valor liberável, tetos por modalidade, composição de recursos, pagamento a vendedor, interveniente quitante, credor, fornecedor ou ao consorciado, obra em etapas 50/40/10, FGTS, sobra de crédito, espécie em 180 dias, prazos e diferenças entre versões de contrato. Cobre modalidades (aquisição, obra, ressarcimento, quitação), finalidades (imóvel urbano, rural, veículos, máquinas, serviços), documentos, garantias e lances. Use SEMPRE que o assunto for consórcio BB, liberação, desembolso, pagamento ou utilização de carta de crédito, pleito pós-contemplação, checklist documental, ou ao modelar domínio, regras, backlog ou roadmap de sistema de crédito de consórcio — mesmo sem citar \"Banco do Brasil\"."
---

# Especialista em Consórcio Banco do Brasil (BB Consórcios)

> **Uso no kit de análise da migração.** Na **Fase 1** (análise do legado), use só as referências de regra (`pagamento-liberacao.md`, `imoveis.md`, `moveis-servicos.md`, `contrato-clausulas-gerais.md`, `formularios.md`, `fontes.md`) e a seção 5 desta skill **não** se aplica: `references/modelagem-dominio.md` é proposta de modelo-alvo e só pode ser usada na **Fase 2**. Ver `AGENTS.md`.

Base de conhecimento negocial do Consórcio BB, compilada em **novembro/2026** a partir das fontes públicas do portal bb.com.br (páginas de consórcio, relação de documentos, 30 formulários e listas, guias do cliente e cláusulas gerais registradas em cartório). A lista de fontes está em `references/fontes.md`.

O foco principal é o **pagamento do consórcio**: quando, quanto, para quem, por qual meio e em quantas vezes o crédito sai do grupo, e o que muda depois disso. O detalhe completo está em `references/pagamento-liberacao.md` — leia-o sempre que a pergunta tocar em liberação, desembolso, valor a pagar, favorecido, etapas, FGTS, sobra, espécie ou prazos.

Esta skill responde **"como o BB faz"**. Para o arcabouço legal e regulatório geral (Lei 11.795, Res. BCB 285, jurisprudência) use a skill `consorcio-regulatorio`; para máquina de estados e BPMN genéricos da utilização do crédito, `consorcio-utilizacao-credito`. Quando as duas visões se cruzam, cite a regra do BB e indique a base regulatória que a sustenta ou limita.

## 1. Protocolo de resposta

1. **Diga de onde vem cada regra.** O usuário vai transformar respostas em requisitos de sistema; uma regra sem origem vira bloqueio indevido. Use os rótulos:
   - `[CONTRATO-BB cl. X]` — cláusulas gerais registradas (imóveis: versão de 19/12/2024; móveis: 16/12/2024; serviços: 29/06/2026). Força contratual.
   - `[PORTAL-BB]` — relação de documentos, guias e páginas do portal. Regra operacional publicada; pode mudar sem aditivo.
   - `[FORMULÁRIO-BB]` — campos e declarações dos formulários oficiais.
   - `[POLÍTICA INTERNA]` — o documento público remete à "Política de Crédito da BB Consórcios" ou a análise interna (ex.: capacidade de pagamento, garantia complementar). O conteúdo não é público: marque como parâmetro a confirmar com a área de negócio, nunca invente o critério.
   - `[INFERÊNCIA]` — sua leitura ou recomendação de modelagem, não texto do BB.
2. **Pergunte (ou declare) o regime do grupo.** As cláusulas gerais mudam pela data de inauguração do grupo (dez versões só em imóveis; ver `references/contrato-clausulas-gerais.md` §1). Esta skill detalha a versão vigente; para grupos antigos, avise que a regra pode diferir e que o sistema deve parametrizar por versão de contrato.
3. **Não invente número.** Percentuais, prazos e limites citados aqui foram lidos nas fontes. Se precisar de um valor que não está aqui (ex.: valor da tarifa de avaliação, taxa de administração de um grupo), diga que é dado do grupo/tabela de tarifas, não do contrato-padrão.
4. **Fale a língua do negócio BB**: carta de crédito, cota, grupo, AGO/AGE, contemplação, confirmação de contemplação, pleito, utilização, interveniente quitante (IQ), VMD, ATNI, laudo Cesup, alienação fiduciária, MIP/DFI, correntista BB.
5. **Fontes divergem às vezes** (ex.: guia diz juros de 0,033% a.d. e contrato de serviços diz 1% a.m. — equivalentes; seguro de móveis "opcional" no guia vs. prestamista no contrato). Aponte a divergência em vez de escolher em silêncio; o contrato registrado prevalece sobre material de divulgação.

## Roteiro de pagamento (núcleo da skill)

Para qualquer pergunta sobre liberar ou pagar, percorra estes passos e mostre-os na resposta. É assim que um analista do BB pensa o desembolso, e é o que um sistema precisa implementar:

1. **Regime**: segmento, data de inauguração do grupo (versão de contrato) e se é anterior ou posterior a 1º/07/2024 (Circ. 3.432 × Res. 285). Várias regras de pagamento mudaram entre dez/2023, jun/2024 e dez/2024 (início do D+3, destinos da sobra, quitação, espécie).
2. **Portões**: a cota está contemplada, homologada e confirmada? Está em dia, sem atrasos (pagos antes do desembolso)? Capacidade aprovada? Certidões com ≤ 60 dias? Avaliação ≥ saldo devedor? Instrumento registrado com AF e matrícula conferida? DFI/MIP? FGTS liberado pela CEF?
3. **Valor**: crédito disponível (Σ cartas do mesmo segmento + rendimentos − lance embutido/FGTS) → teto da modalidade (menor entre avaliação e CV; custo validado da obra com regra dos 20%; valor do projeto rural; saldo devedor na quitação) → liberável = mínimo dos dois → composição tem de fechar com o preço (ou com o custo integral da obra).
4. **Favorecido e meio**: vendedor, IQ do vendedor, credor do consorciado (quitação), fornecedor/prestador, ou o próprio consorciado nas exceções (ressarcimento, sinal, obra, sobra, 180 dias, suspenso). Sempre em conta de titularidade do favorecido, com finalidade identificada. FGTS vai só ao vendedor e é pago pelo BB como agente SFH.
5. **Quando e quantas vezes**: pagamento único em até 3 dias úteis após aprovação e garantia; obra em 50/40/10 com laudo a cada etapa (reforma simples: única; terreno junto da 1ª).
6. **Sobra e diferença**: bem mais caro → recursos próprios/FGTS; mais barato → vincendas, até 10% do crédito em despesas, outro bem, pequena reforma (≤ 10% do imóvel) ou espécie com quitação.
7. **Depois**: DFI passa a incidir; inadimplência > 1 prestação → vencimento antecipado e execução da AF; garantia baixada após quitação e AGO seguinte.

Se faltar um dado (valor de avaliação, saldo do IQ, versão do grupo), diga qual e como ele muda o resultado, em vez de assumir.

## 2. Mapa do negócio

**BB Consórcios** — BB Administradora de Consórcios S.A., subsidiária integral do Banco do Brasil, sede em Brasília/DF, CNPJ 06.043.050/0001-32. Opera pela rede do BB: agência, App BB, internet banking, WhatsApp BB e Central (4003-5288 capitais / 0800 729 5288 demais). Avaliações de imóvel são feitas por empresas credenciadas; análise documental/jurídica pelo BB (Cesup); fiscalização de obra rural por profissional credenciado (ATNI).

**Três segmentos**, cada um com contrato de cláusulas gerais próprio:

| Segmento | O que compra | Garantia padrão | Reajuste |
|---|---|---|---|
| Imóveis | urbano edificado, terreno urbano, rural; obra; quitação; ressarcimento | Alienação fiduciária do imóvel (Lei 9.514/97) | INCC anual |
| Bens móveis | Classe I: veículos, aeronaves, embarcações, máquinas e equipamentos de produção. Classe II: eletroeletrônicos e demais bens duráveis novos | Alienação fiduciária do bem (+ complementar) | índice do grupo (ex.: FIPE, IPCA), mensal ou anual |
| Serviços | serviços diversos, turismo e viagens | Fiança (obrigatória) | índice do grupo |

**Ciclo da cota:** adesão → fase de poupança (parcelas = fundo comum + taxa de administração + fundo de reserva + seguro) → AGO mensal (sorteio pela Loteria Federal do sábado anterior + lances) → **confirmação da contemplação** (análise de crédito) → crédito disponível em conta vinculada aplicada → **utilização (pleito)** → constituição de garantia → **liberação** ao vendedor/fornecedor/consorciado → pagamento das parcelas restantes → encerramento do grupo (sobras devolvidas automaticamente em conta BB ou via SVR).

## 3. Modalidade × finalidade (o eixo para reaproveitar entre segmentos)

O BB organiza o pleito em dois eixos independentes — exatamente o que um modelo de domínio reutilizável precisa separar:

- **Modalidade de utilização** = *o que se faz com o crédito* (adquirir, construir, reformar, ressarcir, quitar financiamento, substituir garantia, pagar serviço).
- **Finalidade / tipo do bem** = *sobre o quê* (imóvel urbano edificado, terreno, rural; veículo novo/usado; máquina; embarcação; energia solar; rebanho; serviço) e, nos imóveis, também *uso* (moradia, comercial, investimento) e *tipo* (residencial, comercial, misto).

Matriz do segmento imóveis (o mais completo):

| Modalidade | Urbano | Rural | Limite de liberação | Recebedor |
|---|---|---|---|---|
| Aquisição | sim (edificado ou terreno; novo/usado; fração ideal p/ chegar a 100%) | sim (com/sem benfeitorias) | menor entre avaliação e compra e venda | vendedor (e IQ, se houver) |
| Aquisição associada a construção | sim | não publicado | terreno: menor entre avaliação e CV; obra: custo validado na avaliação técnica | vendedor (terreno, junto com a 1ª etapa) + consorciado (etapas) |
| Aquisição associada a reforma | sim | não publicado | idem | idem |
| Construção / reforma | sim | sim | urbano: custo da obra validado; rural: valor do projeto | consorciado, em etapas (conta BB de livre movimentação) |
| Ressarcimento de recursos próprios | sim | sim | menor entre avaliação e CV; pagamento ao vendedor com data ≥ contemplação | consorciado |
| Quitação de financiamento | sim | sim | saldo devedor do financiamento (deve quitar integral) | credor fiduciário (IQ) |
| Substituição de garantia | sim | sim | — (troca o imóvel alienado; cobra tarifa) | — |

Há ainda um caso cruzado: **aquisição de bem móvel com imóvel em garantia** (formulário "Proposta de Aquisição de Bem Móvel com Imóvel em Garantia") — a carta compra um bem móvel (valor da NF) e um imóvel urbano ou rural entra como garantia, passando por avaliação como nos imóveis. Prova de que garantia e objeto do crédito são eixos independentes. Ver `references/imoveis.md` §9.

Detalhe completo, jornadas, regras especiais e checklists: `references/imoveis.md`. Móveis e serviços: `references/moveis-servicos.md`.

## 4. Regras que mais aparecem (resumo de bolso)

**Contemplação e lance** `[CONTRATO-BB cl. 18–20]` (imóveis)
- Em cada AGO: 1ª contemplação por sorteio (ativo adimplente; depois suspenso), demais por lance. Só concorre quem está rigorosamente em dia.
- Lance livre: mínimo 10% do preço do bem (nos últimos 12 meses do grupo, mínimo 1 prestação); máximo 100% do saldo devedor. Vence o maior percentual; empate → cota mais próxima da sorteada (superior, depois inferior, alternando).
- Lance fixo: percentual definido na proposta; ordem prioritária de 1 lance fixo a cada 4 lances livres.
- Lance embutido: até 30% do crédito. FGTS como lance: só imóveis, uma cota por cliente, extrato em até 5 dias úteis.
- Oferta até 21h59 do dia útil anterior à AGO; pagamento em até 5 dias úteis, senão desclassifica e chama o seguinte.
- Confirmação exige cadastro atualizado, parcelas em dia, enquadramento na política de crédito, capacidade de pagamento superavitária, sem débitos/protestos `[cl. 22.2]`. Sorteado que não atende mantém a contemplação e usa quando regularizar; lance que não atende em 5 dias úteis é desclassificado.

**Crédito e utilização** `[CONTRATO-BB cl. 22–26]` (imóveis)
- Crédito disponível até o 3º dia útil após homologação, aplicado em conta vinculada com rendimento a favor do contemplado.
- No imóvel **não há reserva de carta**; várias cartas contempladas do mesmo segmento podem ser somadas.
- Certidões com no máximo 60 dias na data da liberação. Pagamento ao vendedor em até 3 dias úteis após aprovação e garantia registrada.
- Bem mais barato que o crédito: diferença para parcelas vincendas, até 10% do crédito para despesas (ITBI, registro, seguros, tarifas), outro imóvel, pequena reforma até 10% do valor do imóvel (laudo < 360 dias) ou devolução em espécie com quitação das obrigações.
- 180 dias sem utilizar após contemplação → pode receber em espécie, mediante quitação das obrigações com o grupo.
- Crédito só vai ao vendedor, ao consorciado (obra/ressarcimento/diferença) ou ao credor fiduciário (quitação).

**Garantia** `[CONTRATO-BB cl. 25]` `[PORTAL-BB guia contemplação]`
- Alienação fiduciária do próprio imóvel; avaliação ≥ saldo devedor das cotas envolvidas. Rural: terra nua + benfeitorias averbadas. Rural até 4 módulos fiscais depende de aprovação prévia.
- BB pode aceitar outro imóvel em garantia (ônus impeditivo ou reprovação técnica) e exigir garantia complementar proporcional às vincendas `[POLÍTICA INTERNA]`.

**Vedações (imóveis)** `[CONTRATO-BB cl. 24.3]` `[PORTAL-BB]`: ônus reais/ações reipersecutórias, penhora (salvo penhor rural de móveis), arresto, hipoteca legal, sequestro, protesto, embargo, usufruto, inalienabilidade, tombado, recuperação judicial, ocupação precária/área de ocupação, leilão, estrutura em madeira, terreno contaminado, atividade com inflamáveis/explosivos, arrendamento/comodato, construção irregular, inventário. Partes relacionadas: PF não compra de cônjuge, de empresa própria ou da qual seja sócio; de ascendente só com anuência dos demais descendentes (Declaração Ascendente→Descendente, art. 496 CC). PJ não compra de sócios, de empresa com sócio em comum, de cônjuge de sócio.

**FGTS** `[CONTRATO-BB cl. 17.7, 20.11–20.18, 24.16]` `[PORTAL-BB]`: só imóvel residencial urbano com construção averbada, para moradia própria, nas regras do CCFGTS/CEF. Vedado para terreno, rural, comercial, ressarcimento, construção, reforma e quitação de financiamento; não pode ir ao IQ (só ao vendedor). Liberação pelo Banco do Brasil como agente do SFH após recurso da CEF e contrato registrado. Também usável para amortizar/liquidar o saldo do consórcio (formulário próprio) — cônjuge entra como co-titular por termo aditivo (Res. CCFGTS 616/2009).

**Custos do consorciado** `[PORTAL-BB]` `[FORMULÁRIO-BB]`: tarifa de avaliação do imóvel (e de cada vistoria de obra; nova tarifa se trocar o imóvel), tarifa de análise jurídica — ambas devidas na assinatura da proposta e **não estornáveis**; ITBI, emolumentos e registro; seguros MIP e DFI; móveis: tarifa de gravame; tarifas de cessão e de substituição de garantia. Atraso: multa 2% + juros 0,033% a.d.

## 5. Lente de modelagem de domínio

Quando o pedido for desenhar sistema, domínio, regras ou roadmap, leia `references/modelagem-dominio.md`. A ideia central `[INFERÊNCIA]`:

- **Modalidade e finalidade são dimensões, não tipos de processo.** As listas do BB são montadas por blocos reutilizáveis (consorciado PF/PJ, cônjuge, imóvel urbano/rural, vendedor PF/PJ, IQ, FGTS, HIS/HMP, obra, comprovante de pagamento). Modele exigências como regras `(segmento, modalidade, finalidade, tipo de pessoa, condição) → blocos de documentos`, não como uma lista fixa por tela.
- **Limite de liberação é uma estratégia por modalidade** (menor entre avaliação e CV; custo validado; valor do projeto; saldo devedor), aplicada sobre a soma das cartas.
- **Liberação pode ser única ou em etapas** (obra: 50/40/10 com vistoria; reforma simples: única após laudo final; terreno junto com a 1ª etapa).
- **Garantia é entidade própria** com ciclo de vida (proposta, avaliação, registro, substituição, baixa), separada do pleito.
- Sempre marque se a regra é contratual (versionada por grupo) ou operacional (configurável).

## 6. Onde buscar o detalhe

| Preciso de… | Arquivo |
|---|---|
| **Pagamento**: portões, cálculo do liberável, favorecidos e meios, etapas, FGTS, pagamento ao consorciado, pós-pagamento, prazos, diferenças por versão, exemplos resolvidos, casos de borda | `references/pagamento-liberacao.md` |
| Jornada, regras e checklist de cada modalidade de imóvel | `references/imoveis.md` |
| Veículos, máquinas, embarcações, energia solar, outros bens, rebanho, serviços | `references/moveis-servicos.md` |
| Cláusulas gerais: versões por data, taxas, contemplação, crédito, garantias, suspensão, cessão, encerramento | `references/contrato-clausulas-gerais.md` |
| Campos dos formulários (proposta, vendedor, FGTS, MIP, DFI, co-titular, declarações) | `references/formularios.md` |
| Sugestão de modelo de domínio e trilha de roadmap | `references/modelagem-dominio.md` |
| URLs das fontes e data de leitura | `references/fontes.md` |

Leia só o arquivo que a pergunta pede; para um checklist, monte a resposta pelos blocos (consorciado → imóvel → vendedor → IQ → FGTS → obra → situações especiais) e lembre que o cartório pode exigir certidões adicionais por estado.
