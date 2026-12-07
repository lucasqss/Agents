# Event storming: ciclo de vida do pagamento do consórcio

Plano para conduzir, com o negócio, o event storming do pagamento do consórcio (uso da carta de crédito). O objetivo é ligar a modelagem do sistema novo às tabelas legadas do mainframe que precisam ser migradas.

O modelo-alvo já existe (`docs/v3/modelo-de-dominio.md` no repositório Claudio). O workshop **não** recomeça do zero: ele valida e corrige esse modelo, e expõe o que o legado faz e o modelo ainda não cobre.

As regras citadas aqui vêm da skill `consorcio-bb-especialista` (repositório Claudio, `.copilot/skills/`), com o rótulo de origem que ela usa:

| Rótulo | Significado |
|---|---|
| `[CONTRATO-BB]` | Cláusulas gerais registradas (imóveis: versão de 19/12/2024) |
| `[PORTAL-BB]` | Regra operacional publicada no portal |
| `[FORMULÁRIO-BB]` | Campos e declarações dos formulários |
| `[POLÍTICA INTERNA]` | Critério não público, a confirmar com o negócio |
| `[INFERÊNCIA]` | Leitura ou recomendação de modelagem, não texto do BB |

## Sequência

O event storming é uma das peças. Sozinho, ele modela o processo, mas não explica as cerca de 100 colunas do legado. A ordem recomendada:

| # | Atividade | Quem | Duração | Saída |
|---|---|---|---|---|
| 1 | [Perfilamento das tabelas legadas](perfilamento-legado.md) | Técnico + DBA | 2 a 3 dias | Ficha por coluna, blocos de colunas, combinações de estado, pauta de perguntas |
| 2 | **Event storming de processo** (este documento) | Negócio, operação, técnico | 3 dias (podem ser separados) | Linha do tempo de eventos, comandos, regras, hotspots |
| 3 | Domain Storytelling com casos reais do legado | Especialista + técnico | 2 a 3 sessões de 2 h | Histórias que ligam colunas a conceitos |
| 4 | Example Mapping das regras | Negócio + QA + técnico | sessões de 25 a 30 min por regra | Exemplos que viram testes de aceitação |
| 5 | Matriz de mapeamento coluna → modelo | Técnico, validado pelo negócio | contínuo | Destino de cada coluna e de cada estado legado |
| 6 | Reconciliação de amostra migrada | Técnico + negócio | por iteração | Divergências que voltam para a matriz |

Faça o perfilamento **antes** do workshop: ele transforma perguntas abstratas em perguntas sobre dados ("esta coluna tem 7 códigos; 2 não aparecem desde 2019").

## Escopo do workshop

**Nível:** *process modelling*, não *big picture*.

**Fronteira de entrada.** Estes eventos aparecem no quadro, mas não são detalhados:
- "Contemplação homologada";
- "Crédito disponibilizado em conta vinculada": até o 3º dia útil após a homologação, rendendo a favor do contemplado até a véspera de cada pagamento `[CONTRATO-BB cl. 22.1]`;
- "Contemplação confirmada": cadastro, adimplência e capacidade de pagamento `[CONTRATO-BB cl. 22.2]`, `[POLÍTICA INTERNA]`.

O lance embutido e o lance com FGTS entram só como deduções do crédito disponível.

**Fronteira de saída.** Também aparecem sem detalhe:
- "DFI passou a incidir", a partir da liberação `[CONTRATO-BB cl. 36.12]`;
- "Vencimento antecipado", por inadimplência de mais de uma prestação após a utilização `[CONTRATO-BB cl. 38]`;
- "Garantia baixada", após a AGO seguinte à quitação `[CONTRATO-BB cl. 17.3]`.

**Fora do escopo:** adesão, assembleia, sorteio, lances e cobrança de parcelas.

**Decisão a tomar na abertura:** os pagamentos **ao consorciado** fora da utilização normal entram no escopo? São eles:
- sobra em espécie;
- crédito em espécie após 180 dias;
- crédito parcial de quem virou suspenso;
- restituição no encerramento do grupo.

Eles usam o mesmo mecanismo de pagamento e provavelmente as mesmas tabelas do legado `[INFERÊNCIA]`. Recomendação: incluir pelo menos a sobra e os 180 dias.

**Três passadas:**
1. **Aquisição de imóvel urbano**, de ponta a ponta. É a mais completa: vendedor, IQ, FGTS, garantia e registro.
2. **Obra**, de ponta a ponta: construção, reforma e aquisição associada a obra. É ela que cria o Plano de obra.
3. **Demais modalidades e segmentos**, só pelas **diferenças**: rural, ressarcimento, quitação de financiamento, móveis e serviços.

## Participantes (8 a 12 pessoas)

| Papel | Por quê |
|---|---|
| Quem define a regra (gestor de produto ou norma) | Decide o que é regra e o que é costume |
| Analistas do back-office que operam o pagamento | Conhecem as exceções reais e os contornos |
| Jurídico / Cesup (análise jurídica e documental) | Vedações, partes relacionadas, conferência do registro |
| Quem opera o FGTS (BB como agente do SFH) | Sequência com a CEF e condição da liberação da carta |
| Tesouraria / conciliação | Conta vinculada, controle diário, identificação da finalidade de cada pagamento `[CONTRATO-BB cl. 28]` |
| Representantes de imóveis e de móveis/serviços | Mostram o que é comum e o que é específico do segmento |
| Alguém que conhece o mainframe ou a sustentação | Explica por que o sistema "obriga" algo; liga eventos a colunas |
| Compliance (pelo menos no dia 2) | Res. BCB 285 e Circ. 3.432: favorecidos permitidos e finalidade |
| Facilitador | Conduz, mantém o ritmo, não modela |
| Dev/arquiteto (1 ou 2) | Escuta, faz perguntas, registra hotspots técnicos |

## Insumos para levar

1. **Respostas do questionário** que divergiram entre áreas, caíram em "Outro" ou foram marcadas como *limitação do sistema atual*. Elas entram como hotspots iniciais. Não leia o questionário inteiro na sessão.
2. **Resultado do perfilamento**: blocos de colunas, colunas mortas, flags de situação e combinações estranhas (passos 6 a 8 do [roteiro](perfilamento-legado.md)).
3. **10 a 12 casos reais** do legado, com dados sensíveis mascarados. Cubra:
   - **grupos de versões de contrato diferentes**, ao menos um de antes de 1º/07/2024;
   - aquisição com IQ e FGTS;
   - obra em etapas e obra iniciada antes do pedido;
   - quitação de financiamento e ressarcimento;
   - veículo usado;
   - um caso com sobra;
   - um pagamento devolvido;
   - um pedido cancelado após a aprovação.
4. **Casos de cálculo prontos**: os exemplos resolvidos A a E da skill (anexo C).
5. **Hotspots já conhecidos** (anexo B), colados no quadro antes do workshop.
6. **Condições de pagamento P1 a P12** (anexo A), impressas para a etapa de regras.
7. **Lista de eventos do modelo v3**, só com o facilitador. Ela serve de checklist no fim, não de ponto de partida (ver "Conferência com o modelo v3").

## Legenda dos post-its

| Cor | Elemento | Exemplo |
|---|---|---|
| Laranja | Evento de domínio (verbo no passado) | "Documentação aprovada" |
| Laranja com relógio | **Evento de tempo** (prazo que vence) | "Certidão venceu (60 dias)", "180 dias sem utilizar" |
| Azul | Comando ou decisão | "Aprovar pedido" |
| Amarelo pequeno | Ator ou papel | "Analista do back-office" |
| Lilás | Regra ou política ("sempre que… então…") | "Sempre que a garantia for registrada, liberar o pagamento ao vendedor" |
| Rosa grande | Sistema externo | ver lista abaixo |
| Verde | Informação consultada para decidir (*read model*) | "Saldo devedor das cotas", "Valor de avaliação" |
| Vermelho/rosa choque | Hotspot: dúvida, conflito, dor | "Quem decide quando a avaliação vem abaixo do contrato?" |
| Branco | **Coluna ou tela do legado** (extensão para a migração) | "`IN_GAR_REG`", "`CD_SIT = 4`" |

**Marcas extras nos post-its de regra (lilás):**
- **Origem**, em todo post-it de regra: contrato, portal, formulário, política interna ou prática. Regra sem origem vira hotspot.
- **"V"** quando a regra varia pela **versão do contrato** do grupo (data de inauguração). No sistema, ela vira parâmetro versionado, não constante.

**Sistemas externos (rosa grande) que devem aparecer:**
- Cartório de registro de imóveis (CRI), ONR e RTD;
- Detran (gravame);
- CEF (FGTS);
- BB como agente do SFH;
- conta vinculada no BB e BB DTVM (aplicação);
- empresas avaliadoras credenciadas;
- técnico credenciado para obra rural (ATNI);
- concessionária de energia (laudo de energia solar);
- SVR (valores não procurados no encerramento).

**Post-it branco:** é a ponte para a migração. Sempre que um evento ou regra corresponder a uma coluna, código ou tela do mainframe, cole-o embaixo. No fim, cada coluna relevante do perfilamento deve estar colada em algum lugar. As que sobrarem viram perguntas.

## Agenda

### Dia 1: aquisição urbana, a história como ela acontece

| Tempo | Etapa | Como |
|---|---|---|
| 20 min | Abertura | Objetivo, escopo, legenda e decisão sobre os pagamentos ao consorciado. Regra: "fale do que acontece hoje, inclusive do que não está na norma" |
| 45 min | **Tempestade caótica** | Cada um escreve eventos em silêncio, laranja, verbo no passado, sem discutir |
| 60 min | **Linha do tempo** | Ordenar, juntar duplicados, nomear eventos ambíguos. Colocar as fronteiras de entrada e saída. Marcar hotspots em vez de discutir longamente |
| 30 min | **Eventos pivô** | Escolher os eventos que dividem o fluxo em fases (candidatos abaixo) |
| 75 min | **Caminhos alternativos** | Lista abaixo |
| 30 min | **Casos reais** | Passar 3 casos do legado pela linha do tempo, incluindo um de grupo antigo. Onde o caso não cabe, falta um evento ou há um hotspot |

**Eventos pivô candidatos:**
- contemplação confirmada (fronteira);
- pedido registrado, com as tarifas pagas;
- documentação aprovada;
- avaliação concluída;
- pedido aprovado;
- instrumento registrado (garantia constituída);
- condições conferidas para pagamento;
- pagamento efetuado;
- sobra destinada;
- pedido encerrado.

**Caminhos alternativos a provocar:**
- Documento recusado ou pendente; certidão vencida antes do pagamento (limite de 60 dias na data da liberação) `[CONTRATO-BB cl. 26.1 XI]`.
- **Parcela vencida e não paga durante o pedido**: a liberação para até regularizar `[CONTRATO-BB cl. 26.7]`.
- Avaliação abaixo do valor de compra e venda: a carta fica limitada à avaliação e o consorciado completa com recursos próprios; se a garantia ficar menor que o saldo devedor, é preciso garantia complementar `[CONTRATO-BB cl. 25.4]`, `[POLÍTICA INTERNA]`.
- Troca do imóvel após a avaliação: nova avaliação e nova tarifa, sem estorno da anterior `[PORTAL-BB]`.
- Desistência após assinar a proposta: as tarifas não são devolvidas `[FORMULÁRIO-BB]`.
- Saldo do IQ na data do pagamento maior que o previsto na proposta `[INFERÊNCIA]`.
- Vendedor ascendente ou parte relacionada (cônjuge, empresa própria): anuências ou vedação `[CONTRATO-BB cl. 24.3]`.
- Imóvel com vedação (ônus, penhora, inventário, construção irregular…) `[CONTRATO-BB cl. 24.3]`.
- FGTS negado ou atrasado pela CEF. A carta fica condicionada à liberação do FGTS quando ele compõe o pagamento `[CONTRATO-BB cl. 20.16]`.
- Pagamento devolvido (conta inválida) e reemissão.
- **Sobra** (crédito maior que o valor utilizado). Destinos `[CONTRATO-BB cl. 24.5]`, que variam por versão:
  - parcelas vincendas;
  - até 10% do crédito para despesas;
  - outro imóvel;
  - pequena reforma;
  - espécie, mediante quitação.
- 180 dias sem utilizar: crédito em espécie `[CONTRATO-BB cl. 24.12]`.
- Falecimento do consorciado com pedido em andamento (MIP) `[INFERÊNCIA a partir de cl. 36.7]`.
- Cancelamento e expiração do pedido.

### Dia 2: aquisição urbana, regras, cálculo, pagamento e legado

| Tempo | Etapa | Como |
|---|---|---|
| 45 min | **Comandos e atores** | Para cada evento: quem ou o que o dispara (azul + amarelo) |
| 60 min | **Condições de pagamento** | Com o anexo A na parede: onde cada condição P1 a P12 é verificada, por quem e **quando é verificada de novo**. Elas valem na data do pagamento, não só na aprovação |
| 45 min | **Cálculo do valor** | Modelar como política lilás + verdes. Detalhar só o suficiente e mandar para Example Mapping com os casos do anexo C |
| 45 min | **Para quem e por qual meio** | Ver abaixo |
| 30 min | **Políticas restantes** | Lilás com origem e marca "V". Regra sem origem vira hotspot |
| 60 min | **Ponte com o legado** | Colar os post-its brancos sob eventos e regras. Mapear cada combinação de flags de situação para uma fase da linha do tempo |
| 15 min | Revisão | O que ficou aberto para o dia 3 |

**Cálculo do valor (sequência da skill):**
1. Crédito disponível: soma das cartas do mesmo segmento + rendimentos até a véspera − lance embutido − lance com FGTS.
2. Teto da modalidade:
   - aquisição: o menor entre a avaliação e o valor de compra e venda;
   - obra: o custo validado;
   - quitação: o saldo devedor;
   - móveis e serviços: o valor da nota fiscal.
3. Valor liberável: o menor entre o crédito disponível e o teto.
4. A composição de recursos fecha com o preço: cartas para o IQ + cartas para o vendedor + recursos próprios + FGTS = valor de compra e venda `[FORMULÁRIO-BB]`.
5. Garantia: a avaliação precisa ser maior ou igual ao saldo devedor das cotas usadas `[CONTRATO-BB cl. 25.3]`.

**Para quem e por qual meio:**
- **Favorecidos permitidos** `[CONTRATO-BB cl. 28.4]`: só quatro.
  - vendedor;
  - consorciado, nos casos previstos;
  - credor fiduciário: o IQ do vendedor ou o credor da quitação;
  - BB Consórcios: tarifas e demais pagamentos previstos.
- **Exigências de toda ordem de pagamento:** finalidade identificada, cota(s) de origem, favorecido com CPF/CNPJ e conta da própria titularidade, e documento que atesta a operação. Registre essa ordem como post-it verde: é o que a conciliação diária cobra e o que o legado precisa ter gravado.
- **Casos particulares:**
  - IQ: recebe o saldo da **data efetiva** do pagamento, apurado por projeção ou pelo valor mínimo de desconto (VMD) `[PORTAL-BB]`;
  - FGTS: vai só ao vendedor, nunca ao IQ, e é pago pelo BB como agente do SFH depois que a CEF libera `[CONTRATO-BB cl. 20.16]`;
  - prazo: até 3 dias úteis após a aprovação e a garantia registrada `[CONTRATO-BB cl. 26.4]`.

### Dia 3: obra, diferenças e fechamento

| Tempo | Etapa | Como |
|---|---|---|
| 90 min | **Passada de obra** | Linha do tempo própria, reaproveitando o que for igual à aquisição (detalhe abaixo) |
| 90 min | **Diferenças por modalidade e segmento** | Para cada combinação, só o que muda em relação às duas passadas (tabela abaixo) |
| 30 min | **Fronteiras** | Agrupar eventos por dono. Comparar com os agregados do v3 (Processo, Plano de obra, Pagamento, Garantia, Recurso externo, Documento, Proposta de alteração) |
| 30 min | **Conferência com o modelo v3** | Ver seção própria |
| 30 min | **Hotspots** | Priorizar por votação (3 votos por pessoa). Cada hotspot sai com dono e prazo |

**Passada de obra:**
- Liberação em etapas `[PORTAL-BB]`:
  - construção e reforma com ampliação: 50% após a garantia, 40% após o laudo intermediário e 10% após a matrícula com a obra averbada;
  - reforma simples: uma etapa, após o laudo final.
- Aquisição associada a obra: o vendedor do terreno recebe junto com a 1ª etapa.
- Obra urbana já iniciada: regra dos 20%. O que foi executado antes da contemplação nunca é pago; obra rural iniciada é vedada `[PORTAL-BB]`.
- Durante a obra, não se aumenta o projeto nem se incluem cotas.
- Cada vistoria gera tarifa.
- Obra rural: fiscalização por técnico credenciado (ATNI).
- Caminhos alternativos: etapa não comprovada, laudo reprovado, obra interrompida, prazo de execução (valor não publicado: hotspot).

**Diferenças a varrer:**

| Combinação | O que muda |
|---|---|
| Imóvel rural | Garantia sobre terra nua + benfeitorias; FGTS vedado; até 4 módulos fiscais depende de aprovação prévia |
| Ressarcimento | Paga ao consorciado; comprovantes e matrícula com data igual ou posterior à contemplação; meios de comprovante variam por versão |
| Quitação de financiamento | Paga ao credor do consorciado; aporte do consorciado **antes** do instrumento; projeção do saldo para 30 e 60 dias |
| Veículo | Só crédito em conta; gravame no Detran; laudo de usado conforme valor e tipo; limite de idade |
| Outros bens / e-commerce | Boleto do pedido com vencimento a partir de D+3 (correntista) |
| Energia solar | Laudo da concessionária **depois** da instalação: há retenção do pagamento? |
| Serviços | Prestador PJ; fiança obrigatória; meio de pagamento diverge entre contrato e portal |
| Móveis e serviços | Análise de garantia em até 15 dias úteis, com responsabilidade da BB se atrasar `[CONTRATO-BB móveis cl. 24.6]` |

## Perguntas de facilitação

- "O que precisa ser verdade para este evento acontecer?" → revela condições e regras.
- "Isso ainda precisa ser verdade no dia do pagamento?" → revela as condições que são conferidas de novo.
- "Isso é regra, ou é assim porque o sistema obriga?" → separa negócio de limitação do legado.
- "Isso vale para todos os grupos, ou depende da data de inauguração do grupo?" → marca "V".
- "De onde vem essa regra: contrato, portal, formulário, política interna ou prática?" → origem.
- "Quem recebe esse dinheiro, em que conta e com que finalidade?" → favorecido e meio.
- "E se sobrar crédito? E se faltar?" → sobra e complemento.
- "Quem pode desfazer isso? O que acontece com o que já foi pago?" → revela estados e compensações.
- "Isso tem prazo? O que acontece quando vence?" → evento de tempo.
- "Onde isso fica gravado hoje?" → gera post-it branco.
- "Pode acontecer mais de uma vez no mesmo pedido?" → revela coleções (pagamentos, etapas, vendedores, cotas).

## Conferência com o modelo v3

Use no fim do dia 3, só para conferir. Eventos que o modelo v3 publica hoje:

| Agregado | Eventos |
|---|---|
| Processo de pagamento | Processo criado, aprovado, encerrado, cancelado, expirado, reprovado |
| Plano de obra | Plano em execução, etapa liberada, plano concluído, desfeito, interrompido |
| Pagamento | Pagamento confirmado, pagamento devolvido |
| Garantia | Garantia registrada |
| Recurso externo | Recurso liberado, recurso negado |
| Documento | Documento aprovado, documento recusado |
| Proposta de alteração | Proposta aceita, proposta recusada |
| Modelo de processo | Nova versão publicada |

Candidatos a conferir com atenção, porque podem não estar cobertos `[INFERÊNCIA]`:
- condições de pagamento conferidas, e pagamento suspenso por condição que falhou;
- sobra destinada, e os pagamentos ao consorciado fora da utilização normal;
- rendimento apurado até a véspera do pagamento;
- tarifa cobrada, que é um pagamento à BB Consórcios;
- eventos de fronteira: crédito disponibilizado, DFI passou a incidir, garantia baixada.

Para cada diferença, registre uma das conclusões abaixo:
- o modelo está incompleto e ganha um evento ou estado;
- o workshop descreveu um contorno do legado, que não vira modelo;
- falta decisão do negócio, e a diferença vira hotspot.

## Registro e entregáveis

1. **Fotos** do quadro por etapa, ou o board digital exportado (Miro, Mural).
2. **Linha do tempo transcrita** de cada passada: eventos em ordem, com comandos, atores, regras (com origem e marca "V") e hotspots.
3. **Tabela das condições de pagamento**: onde cada uma é verificada e quando é verificada de novo.
4. **Lista de hotspots priorizados**, com dono e prazo.
5. **Tabela de ponte com o legado**: evento ou regra → coluna, código ou tela do mainframe. Ela alimenta a matriz de mapeamento coluna → modelo.
6. **Lista de regras que variam por versão do contrato**, para virar parâmetros versionados.
7. **Diferenças em relação ao modelo v3** e a decisão de cada uma.
8. **Regras candidatas a Example Mapping**, com os casos reais e do anexo C que as ilustram.

---

## Anexo A: condições de pagamento (cumulativas, na data do pagamento)

Fonte: `pagamento-liberacao.md` §3 da skill. Se uma condição falha depois da aprovação, a liberação para até regularizar; não há base para liberar "com pendência".

| # | Condição | Origem |
|---|---|---|
| P1 | Cota contemplada, homologada e confirmada | `[CONTRATO-BB cl. 22.2]` |
| P2 | Cadastro atualizado; prestações rigorosamente em dia; sem débitos com a BB; sem protestos ou restrições | `[CONTRATO-BB cl. 22.2, 22.5, 26.4]` |
| P3 | Capacidade de pagamento das vincendas aprovada | `[POLÍTICA INTERNA]` |
| P4 | Todas as obrigações em atraso pagas antes da liberação | `[CONTRATO-BB cl. 26.7]` |
| P5 | Documentos completos; certidões com até 60 dias na data da liberação | `[CONTRATO-BB cl. 26.1 XI]` |
| P6 | Avaliação aprovada; avaliação maior ou igual ao saldo devedor das cotas | `[CONTRATO-BB cl. 25.3, 26.3]` |
| P7 | Instrumento assinado e registrado, com AF à BB Consórcios na matrícula; matrícula conferida | `[CONTRATO-BB cl. 25.2]` |
| P8 | MIP aceito (quando exigido); DFI contratado | `[CONTRATO-BB cl. 36.1, 36.12]` |
| P9 | Tarifas de avaliação e análise jurídica pagas | `[FORMULÁRIO-BB]` |
| P10 | Opção comunicada formalmente; dados bancários do favorecido | `[CONTRATO-BB cl. 26.1 III]` |
| P11 | FGTS (se houver): liberado pela CEF; contrato registrado verificado pelo BB | `[CONTRATO-BB cl. 20.16]` |
| P12 | Obra: etapa anterior comprovada por laudo; última com matrícula averbada | `[CONTRATO-BB cl. 26.2]`, `[PORTAL-BB]` |

## Anexo B: hotspots já conhecidos

Colar no quadro antes do workshop. Fonte: `pagamento-liberacao.md` §15 e §6 da skill.

1. O contrato vigente mantém o cancelamento da contemplação pela AGO (cl. 21.4), mas a Res. 285 não o prevê para grupos novos. Validar com o jurídico.
2. Serviços: o contrato diz "somente crédito em conta do fornecedor"; o portal admite boleto (a partir de D+3), PIX e TED.
3. O teto "menor entre avaliação e valor de compra e venda" vale só para a carta ou para carta + FGTS?
4. Qual o prazo máximo de execução da obra e de cada etapa? O que acontece com etapa não comprovada?
5. Energia solar: o pagamento ao fornecedor fica retido até o laudo da concessionária?
6. Como ratear o pagamento entre vários vendedores, e entre vendedor e IQ quando o saldo do IQ muda até a data do pagamento?
7. DFI no imóvel rural.
8. Os percentuais 50/40/10 da obra incidem sobre o custo total ou sobre o valor liberável?
9. Versões de contrato de 2021 para trás não foram conferidas: que regras de pagamento valem para esses grupos?

## Anexo C: casos de cálculo para o workshop

Fonte: `pagamento-liberacao.md` §14 da skill. Use para testar a linha do tempo e como ponto de partida do Example Mapping.

| Caso | Dados | Resultado esperado |
|---|---|---|
| **A. Aquisição urbana com IQ e FGTS** | Compra e venda R$ 600.000; avaliação R$ 560.000; 2 cartas = R$ 500.000; saldo do IQ R$ 180.000; FGTS R$ 40.000; recursos próprios R$ 60.000 | Teto 560.000 → todo o crédito é liberável. Cartas: IQ 180.000 + vendedor 320.000; FGTS 40.000 ao vendedor (pago pelo BB agente do SFH); recursos próprios 60.000. Soma = 600.000. Variação: com avaliação de R$ 450.000, a carta fica limitada a 450.000 e sobram 50.000 |
| **B. Quitação** | Saldo do financiamento R$ 210.000 (projeção de 30 dias); carta R$ 200.000 | Consorciado aporta R$ 10.000 antes do instrumento; BB paga R$ 210.000 ao credor, ajustado à data efetiva |
| **C. Obra urbana iniciada** | Contemplação mar/2026; início mai/2026; custo validado R$ 300.000; executado 35%; carta R$ 250.000 | Regra dos 20% → 255.000, limitado ao crédito: 250.000. Etapas: 125.000 → 100.000 → 25.000 (percentuais sobre o liberável é `[INFERÊNCIA]`, ver anexo B item 8) |
| **D. Ressarcimento** | Contemplação em jan; compra em mar por R$ 400.000; avaliação R$ 420.000; carta R$ 350.000 | Libera R$ 350.000 ao consorciado após a AF registrada |
| **E. Veículo usado** | Carta R$ 120.000; carro 2018 de R$ 95.000, vendedor PF, tabela abaixo de R$ 200 mil | Sem laudo; paga R$ 95.000 ao vendedor em até 3 dias úteis; sobra 25.000 → até 12.000 (10%) para despesas e o resto para vincendas, outro bem da mesma classe ou espécie com quitação |
