# Event storming: ciclo de vida do pagamento do consórcio

Plano para conduzir, com o negócio, o event storming do pagamento do consórcio (uso da carta de crédito) nos **três segmentos**: serviços, bens móveis e imóveis. O objetivo é ligar a modelagem do sistema novo às tabelas legadas do mainframe que precisam ser migradas.

O modelo-alvo já existe (`docs/v3/modelo-de-dominio.md` no repositório Claudio). Ele afirma que **um único processo serve a todos os segmentos e modalidades**. O workshop testa essa afirmação: começa pelo caso mais simples e acrescenta complexidade a cada passada. Também expõe o que o legado faz e o modelo ainda não cobre.

**Nunca conduziu um event storming?** Leia antes o [guia de facilitação](guia-facilitacao.md): preparação, materiais, o que dizer em cada etapa, como lidar com problemas e o que fazer depois. Este README trata do **conteúdo**; o guia trata da **condução**.

As regras citadas aqui vêm da skill `consorcio-bb-especialista` (repositório Claudio, `.copilot/skills/`), com o rótulo de origem que ela usa:

| Rótulo | Significado |
|---|---|
| `[CONTRATO-BB]` | Cláusulas gerais registradas (imóveis: 19/12/2024; móveis: 16/12/2024; serviços: 29/06/2026) |
| `[PORTAL-BB]` | Regra operacional publicada no portal |
| `[FORMULÁRIO-BB]` | Campos e declarações dos formulários |
| `[POLÍTICA INTERNA]` | Critério não público, a confirmar com o negócio |
| `[INFERÊNCIA]` | Leitura ou recomendação de modelagem, não texto do BB |

## Sequência

O event storming é uma das peças. Sozinho, ele modela o processo, mas não explica as cerca de 100 colunas do legado. A ordem recomendada:

| # | Atividade | Quem | Duração | Saída |
|---|---|---|---|---|
| 1 | [Perfilamento das tabelas legadas](perfilamento-legado.md) | Técnico + DBA | 2 a 3 dias | Ficha por coluna, blocos de colunas, combinações de estado, pauta de perguntas |
| 2 | **Event storming de processo** (este documento) | Negócio, operação, técnico | 5 sessões (cerca de 4 dias) | Linha do tempo de eventos, comandos, regras, hotspots |
| 3 | Domain Storytelling com casos reais do legado | Especialista + técnico | 2 a 3 sessões de 2 h | Histórias que ligam colunas a conceitos |
| 4 | Example Mapping das regras | Negócio + QA + técnico | sessões de 25 a 30 min por regra | Exemplos que viram testes de aceitação |
| 5 | Matriz de mapeamento coluna → modelo | Técnico, validado pelo negócio | contínuo | Destino de cada coluna e de cada estado legado |
| 6 | Reconciliação de amostra migrada | Técnico + negócio | por iteração | Divergências que voltam para a matriz |

Faça o perfilamento **antes** do workshop: ele transforma perguntas abstratas em perguntas sobre dados ("esta coluna tem 7 códigos; 2 não aparecem desde 2019").

## Estratégia: do mais simples ao mais complexo

A primeira passada, em **serviços**, constrói o **esqueleto**: os eventos, comandos e regras que todo pedido tem. Cada passada seguinte só acrescenta o que é novo. A pergunta de cada passada é sempre a mesma: **"o que este caso exige que o esqueleto ainda não tem?"**

| # | Passada | O que entra de novo | Origem |
|---|---|---|---|
| 1 | **Serviços** (serviços diversos, turismo) | O esqueleto: pedido, documentos, análise, aprovação, condições de pagamento, pagamento único, sobra, encerramento. Garantia **pessoal** (fiança, sem registro). Prestador PJ com CNAE compatível. NF ou contrato com duas testemunhas. Recusa pela política de crédito | `[CONTRATO-BB serviços cl. 23–24]` |
| 2 | **Outros bens** (classe II: NF, e-commerce, ressarcimento) | Garantia **real** sobre o bem: AF escrita na NF, e o fornecedor só entrega com ela. Pagamento por **boleto** (e-commerce, D+3). **Vários itens** no mesmo pedido. **Consorciado como favorecido** (ressarcimento), com comprovantes posteriores à contemplação | `[CONTRATO-BB móveis cl. 23–24]`, `[PORTAL-BB]` |
| 3 | **Veículos e demais bens classe I** | **Registro em órgão externo**: gravame no Detran, instrumento em cartório, TIE/TIEM. **Avaliação** (laudo de usado conforme valor e tipo). Idade máxima do bem. **Quitação de financiamento** (favorecido: credor do consorciado). Fiança dos sócios para PJ em máquinas. Energia solar: laudo da concessionária **depois** da instalação. Rebanho: GTA | `[CONTRATO-BB móveis cl. 23–24]`, `[PORTAL-BB]` |
| 4 | **Imóvel: aquisição urbana** | Análise jurídica (Cesup), vedações do imóvel, partes relacionadas. Avaliação por credenciada, que limita a carta. Instrumento registrado no CRI com AF. **Dois favorecidos** no mesmo pedido (IQ + vendedor). **Recurso externo** (FGTS, pago pelo BB como agente do SFH). Seguros MIP e DFI. Tarifas não estornáveis | `[CONTRATO-BB imóveis cl. 24–28, 36]` |
| 5 | **Imóvel: demais modalidades** | Rural (terra nua + benfeitorias; FGTS vedado). Ressarcimento e quitação de imóvel (aporte **antes** do instrumento). Substituição de garantia. Bem móvel com **imóvel em garantia**: garantia e objeto do crédito como eixos independentes | `[CONTRATO-BB imóveis]`, `[FORMULÁRIO-BB]` |
| 6 | **Obra** | **Plano de obra**: várias liberações ligadas, em etapas 50/40/10 com laudo. Regra dos 20% de obra iniciada. Terreno pago junto com a 1ª etapa. Fiscalização de obra rural (ATNI) | `[CONTRATO-BB cl. 26.2]`, `[PORTAL-BB]` |

**Regra para o facilitador:** se uma passada exigir **mudar** algo do esqueleto, em vez de só acrescentar, não ajuste em silêncio. Registre a mudança e o motivo num hotspot. Essas mudanças são a prova (ou o desmentido) de que um único processo serve a todos os segmentos.

**Cuidados com essa ordem:**
- Serviços não tem avaliação nem registro de garantia. O esqueleto não pode presumir que **garantia** é sempre fiança. Modele "garantia constituída" como evento genérico; o tipo vem nas passadas seguintes.
- Os especialistas de imóveis só aparecem na passada 4. Chame **ao menos um** deles desde a passada 1, para apontar cedo onde o esqueleto vai quebrar.
- O volume de pedidos de serviços pode ser pequeno. Ele é o começo porque é o mais simples, não o mais importante. Por isso a passada 1 é curta e a de imóvel é a mais longa.

## Escopo

**Nível:** *process modelling*, não *big picture*.

**Fronteira de entrada.** Estes eventos aparecem no quadro, mas não são detalhados:
- "Contemplação homologada";
- "Crédito disponibilizado em conta vinculada": até o 3º dia útil após a homologação, rendendo a favor do contemplado até a véspera de cada pagamento `[CONTRATO-BB cl. 22.1]`;
- "Contemplação confirmada": cadastro, adimplência e capacidade de pagamento `[CONTRATO-BB cl. 22.2]`, `[POLÍTICA INTERNA]`.

O lance embutido e o lance com FGTS entram só como deduções do crédito disponível.

**Fronteira de saída.** Também aparecem sem detalhe:
- "Vencimento antecipado", por inadimplência após a utilização (imóveis: mais de uma prestação, `[CONTRATO-BB cl. 38]`);
- "Garantia baixada", após a quitação (imóveis: após a AGO seguinte, `[CONTRATO-BB cl. 17.3]`);
- "DFI passou a incidir" (imóveis), a partir da liberação `[CONTRATO-BB cl. 36.12]`.

**Fora do escopo:** adesão, assembleia, sorteio, lances e cobrança de parcelas.

**Decisão a tomar na abertura:** os pagamentos **ao consorciado** fora da utilização normal entram no escopo? São eles:
- sobra em espécie;
- crédito em espécie após 180 dias;
- crédito parcial de quem virou suspenso;
- restituição no encerramento do grupo.

Eles usam o mesmo mecanismo de pagamento e provavelmente as mesmas tabelas do legado `[INFERÊNCIA]`. Recomendação: incluir pelo menos a sobra e os 180 dias.

## Participantes

**Núcleo fixo, em todas as sessões (6 a 8 pessoas):**

| Papel | Por quê |
|---|---|
| Quem define a regra (gestor de produto ou norma) | Decide o que é regra e o que é costume |
| Analistas do back-office que operam o pagamento | Conhecem as exceções reais e os contornos |
| Tesouraria / conciliação | Conta vinculada, controle diário, finalidade de cada pagamento `[CONTRATO-BB imóveis cl. 28; móveis cl. 16]` |
| Um especialista de imóveis | Aponta cedo onde o esqueleto vai quebrar |
| Alguém que conhece o mainframe ou a sustentação | Explica por que o sistema "obriga" algo; liga eventos a colunas |
| Facilitador | Conduz, mantém o ritmo, não modela |
| Dev/arquiteto (1 ou 2) | Escuta, faz perguntas, registra hotspots técnicos |

**Convidados por passada:**

| Passada | Convidados |
|---|---|
| 1 Serviços | Representante de serviços (e de turismo, se for área separada) |
| 2 e 3 Bens móveis | Representantes de móveis (veículos e máquinas); quem cuida do gravame no Detran |
| 4 e 5 Imóvel | Representantes de imóveis; jurídico / Cesup; quem opera o FGTS (BB como agente do SFH) |
| 6 Obra | Quem acompanha obras e laudos; representante rural |
| Fechamento | Compliance (Res. BCB 285 e Circ. 3.432: favorecidos permitidos e finalidade) |

## Insumos para levar

1. **Respostas do questionário** que divergiram entre áreas, caíram em "Outro" ou foram marcadas como *limitação do sistema atual*. Elas entram como hotspots iniciais, na passada a que pertencem. Não leia o questionário inteiro na sessão.
2. **Resultado do perfilamento**: blocos de colunas, colunas mortas, flags de situação e combinações estranhas (passos 6 a 8 do [roteiro](perfilamento-legado.md)). Separe por segmento, se o legado tiver tabelas diferentes.
3. **Casos reais** do legado, com dados sensíveis mascarados. São 2 ou 3 por passada:

   | Passada | Casos |
   |---|---|
   | 1 | Serviço com pagamento único; turismo; um caso com sobra |
   | 2 | Compra por NF; e-commerce por boleto; ressarcimento com vários itens |
   | 3 | Veículo novo e usado; quitação de financiamento de veículo; energia solar ou máquina |
   | 4 | Aquisição com IQ e FGTS; pagamento devolvido; pedido cancelado após a aprovação |
   | 5 | Rural; ressarcimento; quitação de financiamento imobiliário |
   | 6 | Obra em etapas; obra iniciada antes do pedido |

   Inclua **grupos de versões de contrato diferentes**, ao menos um de antes de 1º/07/2024.
4. **Casos de cálculo prontos**: os exemplos resolvidos da skill (anexo C).
5. **Hotspots já conhecidos** (anexo B), colados no quadro antes da passada correspondente.
6. **Condições de pagamento P1 a P12** (anexo A), impressas.
7. **Lista de eventos do modelo v3**, só com o facilitador. Ela serve de checklist no fim, não de ponto de partida (ver "Conferência com o modelo v3").

## Legenda dos post-its

| Cor | Elemento | Exemplo |
|---|---|---|
| Laranja | Evento de domínio (verbo no passado) | "Documentação aprovada" |
| Laranja com relógio | **Evento de tempo** (prazo que vence) | "Certidão venceu (60 dias)", "180 dias sem utilizar" |
| Azul | Comando ou decisão | "Aprovar pedido" |
| Amarelo pequeno | Ator ou papel | "Analista do back-office" |
| Lilás | Regra ou política ("sempre que… então…") | "Sempre que a garantia for constituída, liberar o pagamento ao favorecido" |
| Rosa grande | Sistema externo | ver lista abaixo |
| Verde | Informação consultada para decidir (*read model*) | "Saldo devedor das cotas", "Valor da NF" |
| Vermelho/rosa choque | Hotspot: dúvida, conflito, dor | "Serviço pode ser pago por PIX?" |
| Branco | **Coluna ou tela do legado** (extensão para a migração) | "`IN_GAR_REG`", "`CD_SIT = 4`" |

**Marcas extras:**
- **Origem**, em todo post-it de regra (lilás): contrato, portal, formulário, política interna ou prática. Regra sem origem vira hotspot.
- **"V"** quando a regra varia pela **versão do contrato** do grupo (data de inauguração). No sistema, ela vira parâmetro versionado, não constante.
- **Número da passada** (1 a 6) em cada post-it novo. No fim, o quadro mostra visualmente o que é comum a todos e o que é específico.

**Sistemas externos (rosa grande), na ordem em que costumam aparecer:**
- conta vinculada no BB e BB DTVM (aplicação) e o banco que paga (TED, PIX, boleto): passada 1;
- Detran (gravame), cartório de títulos e documentos (RTD), Marinha (TIE/TIEM), empresas de laudo de usados, concessionária de energia, órgão estadual de defesa sanitária (GTA): passada 3;
- cartório de registro de imóveis (CRI) e ONR, empresas avaliadoras credenciadas, Cesup, CEF (FGTS), BB como agente do SFH: passada 4;
- técnico credenciado para obra rural (ATNI): passada 6;
- SVR (valores não procurados no encerramento): fronteira.

**Post-it branco:** é a ponte para a migração. Sempre que um evento ou regra corresponder a uma coluna, código ou tela do mainframe, cole-o embaixo. No fim, cada coluna relevante do perfilamento deve estar colada em algum lugar. As que sobrarem viram perguntas.

## Agenda

### Sessão 1 (1 dia): serviços, o esqueleto

| Tempo | Etapa | Como |
|---|---|---|
| 30 min | Abertura | Objetivo, estratégia das passadas, escopo, legenda e decisão sobre os pagamentos ao consorciado. Regra: "fale do que acontece hoje, inclusive do que não está na norma" |
| 40 min | **Tempestade caótica** | Cada um escreve eventos em silêncio, laranja, verbo no passado, sem discutir |
| 50 min | **Linha do tempo** | Ordenar, juntar duplicados, nomear eventos ambíguos. Colocar as fronteiras de entrada e saída |
| 20 min | **Eventos pivô** | Escolher os eventos que dividem o fluxo em fases (candidatos abaixo) |
| 50 min | **Caminhos alternativos comuns** | Lista abaixo. Valem para todos os segmentos; as passadas seguintes só acrescentam os próprios |
| 40 min | **Comandos e atores** | Para cada evento: quem ou o que o dispara (azul + amarelo) |
| 40 min | **Condições de pagamento** | Com o anexo A: quais valem em serviços, onde são verificadas e **quando são verificadas de novo** (elas valem na data do pagamento, não só na aprovação) |
| 40 min | **Valor, favorecido e meio** | Ver "Cálculo do valor" e "Para quem e por qual meio" abaixo |
| 30 min | **Ponte com o legado** | Colar os post-its brancos de serviços |

**Eventos pivô candidatos (esqueleto):**
- contemplação confirmada (fronteira);
- pedido registrado;
- documentação aprovada;
- garantia constituída (em serviços, fiança aceita);
- pedido aprovado;
- condições conferidas para pagamento;
- pagamento efetuado;
- sobra destinada;
- pedido encerrado.

As passadas seguintes devem **inserir** pivôs entre estes (avaliação concluída, garantia registrada, recurso externo liberado, etapa liberada), e não trocá-los.

**Caminhos alternativos comuns:**
- Documento recusado ou pendente; certidão ou documento vencido antes do pagamento (imóveis: até 60 dias na data da liberação, `[CONTRATO-BB cl. 26.1 XI]`).
- **Parcela vencida e não paga durante o pedido**: a liberação para até regularizar `[CONTRATO-BB imóveis cl. 26.7; móveis cl. 23.17; serviços cl. 23.16]`.
- Pedido recusado pela política de crédito (saldo devedor acima do permitido; pedido de garantia adicional) `[CONTRATO-BB serviços cl. 23.5]`, `[POLÍTICA INTERNA]`.
- Prazo de análise da garantia estourado: em móveis e serviços, 15 dias úteis, e a BB responde pelo aumento de preço `[CONTRATO-BB móveis cl. 24.6; serviços cl. 24.3]`.
- Parte relacionada: prestador que é empresa do consorciado ou do cônjuge (vedado em serviços).
- Pagamento devolvido (conta inválida) e reemissão.
- **Sobra** (crédito maior que o valor utilizado). Em serviços: outros serviços, amortização ou quitação, ou entrega ao consorciado com quitação. Os destinos variam por segmento e por versão.
- 180 dias sem utilizar: crédito em espécie.
- Desistência, cancelamento e expiração do pedido.
- Falecimento do consorciado com pedido em andamento (seguro prestamista ou MIP) `[INFERÊNCIA]`.

**Cálculo do valor (sequência da skill):**
1. Crédito disponível: soma das cartas do mesmo segmento + rendimentos até a véspera − lance embutido − lance com FGTS.
2. Teto da modalidade. Em serviços e móveis, o valor da NF ou do contrato. As passadas seguintes trazem os outros tetos:
   - usado: média de mercado;
   - aquisição de imóvel: o menor entre a avaliação e o valor de compra e venda;
   - quitação: o saldo devedor;
   - obra: o custo validado.
3. Valor liberável: o menor entre o crédito disponível e o teto.
4. A composição de recursos fecha com o preço. Bem ou serviço mais caro que o liberável: a diferença é do consorciado.
5. Garantia suficiente: o valor da garantia precisa ser maior ou igual ao saldo devedor das cotas usadas.

Modele o cálculo como política lilás + verdes, detalhe só o suficiente e mande para Example Mapping com os casos do anexo C.

**Para quem e por qual meio:**
- **Favorecidos permitidos**: só quatro `[CONTRATO-BB imóveis cl. 28.4; móveis cl. 16.4]`.
  - vendedor, fornecedor ou prestador;
  - consorciado, nos casos previstos;
  - credor fiduciário: o IQ do vendedor ou o credor na quitação;
  - BB Consórcios: tarifas e demais pagamentos previstos.
- **Exigências de toda ordem de pagamento:** finalidade identificada, cota(s) de origem, favorecido com CPF/CNPJ e conta da própria titularidade, e documento que atesta a operação. Registre essa ordem como post-it verde: é o que a conciliação diária cobra e o que o legado precisa ter gravado.
- **Prazo:** até 3 dias úteis após a aprovação e a garantia constituída.
- **Meio em serviços:** o contrato diz "somente crédito em conta" do prestador; o portal admite boleto (D+3), PIX e TED. É hotspot desde a sessão 1 (anexo B).

### Sessão 2 (meio dia): bens móveis, passadas 2 e 3

| Tempo | Etapa | Como |
|---|---|---|
| 15 min | Recapitulação | O esqueleto da sessão 1, na parede |
| 60 min | **Passada 2: outros bens** | AF escrita na NF; boleto e-commerce; vários itens; ressarcimento (favorecido = consorciado; comprovantes válidos) |
| 90 min | **Passada 3: veículos e classe I** | Ver abaixo |
| 30 min | **Casos reais e ponte com o legado** | 2 ou 3 casos de móveis; post-its brancos |
| 15 min | **O que mudou no esqueleto?** | Revisar os hotspots de mudança |

**Passada 3:**
- gravame no Detran, com tarifa na parcela seguinte;
- instrumento registrado em cartório para bens não licenciáveis;
- TIE/TIEM para embarcações;
- laudo de usado: tabela Molicar acima de R$ 200 mil; sempre para caminhão, ônibus e semirreboque; embarcação a partir de R$ 100 mil;
- idade máxima: 12 anos de modelo, ou 5 para motos e embarcações; alguns bens só novos;
- quitação de financiamento de veículo: paga ao agente financeiro do consorciado;
- máquinas com consorciado PJ: fiança dos sócios;
- energia solar: há retenção até o laudo da concessionária? (anexo B);
- rebanho: GTA com emissão posterior à contemplação.

### Sessão 3 (1 dia): imóvel, aquisição urbana (passada 4)

| Tempo | Etapa | Como |
|---|---|---|
| 15 min | Recapitulação | Esqueleto + acréscimos de móveis |
| 60 min | **Linha do tempo da aquisição urbana** | Inserir no esqueleto: proposta e tarifas, avaliação, análise jurídica, instrumento, registro no CRI, conferência da matrícula |
| 60 min | **Caminhos alternativos de imóvel** | Lista abaixo |
| 45 min | **Dois favorecidos e recurso externo** | IQ + vendedor no mesmo pedido; FGTS (ver abaixo) |
| 45 min | **Condições de pagamento de imóvel** | P6 a P8 e P11 do anexo A: avaliação, registro, seguros, FGTS |
| 30 min | **Cálculo** | Caso A do anexo C |
| 45 min | **Casos reais e ponte com o legado** | Incluindo um grupo de versão antiga |

**Caminhos alternativos de imóvel:**
- avaliação abaixo do valor de compra e venda: a carta fica limitada à avaliação e o consorciado completa; se a garantia ficar menor que o saldo devedor, é preciso garantia complementar `[CONTRATO-BB cl. 25.4]`, `[POLÍTICA INTERNA]`;
- troca do imóvel após a avaliação: nova avaliação e nova tarifa, sem estorno da anterior `[PORTAL-BB]`;
- desistência após assinar a proposta: as tarifas de avaliação e de análise jurídica não são devolvidas `[FORMULÁRIO-BB]`;
- imóvel com vedação (ônus, penhora, inventário, construção irregular…) ou vendedor parte relacionada (ascendente, cônjuge, empresa própria) `[CONTRATO-BB cl. 24.3]`;
- saldo do IQ na data do pagamento maior que o previsto na proposta `[INFERÊNCIA]`;
- FGTS negado ou atrasado pela CEF.

**Dois favorecidos e recurso externo:**
- o IQ recebe o saldo da **data efetiva** do pagamento, apurado por projeção ou pelo valor mínimo de desconto (VMD) `[PORTAL-BB]`;
- o FGTS vai só ao vendedor, nunca ao IQ, e é pago pelo BB como agente do SFH depois que a CEF libera;
- quando o FGTS compõe o pagamento, a carta fica condicionada à liberação dele `[CONTRATO-BB cl. 20.16]`.

### Sessão 4 (meio dia): imóvel, demais modalidades (passada 5)

Só as diferenças em relação à passada 4:

| Modalidade | O que muda |
|---|---|
| Rural | Garantia sobre terra nua + benfeitorias; FGTS vedado; até 4 módulos fiscais depende de aprovação prévia |
| Ressarcimento | Paga ao consorciado; comprovantes e matrícula com data igual ou posterior à contemplação; meios aceitos variam por versão |
| Quitação de financiamento | Paga ao credor do consorciado; aporte **antes** do instrumento; projeção do saldo para 30 e 60 dias; caso B do anexo C |
| Substituição de garantia | Troca do imóvel alienado; tarifa; sem pagamento ao vendedor |
| Bem móvel com imóvel em garantia | Objeto da passada 3 com a garantia da passada 4 |

### Sessão 5 (1 dia): obra (passada 6) e fechamento

| Tempo | Etapa | Como |
|---|---|---|
| 120 min | **Passada de obra** | Ver abaixo; caso C do anexo C |
| 30 min | **O que mudou no esqueleto?** | Revisar todos os hotspots de mudança das 6 passadas |
| 45 min | **Fronteiras** | Agrupar eventos por dono. Comparar com os agregados do v3 (Processo, Plano de obra, Pagamento, Garantia, Recurso externo, Documento, Proposta de alteração) |
| 30 min | **Conferência com o modelo v3** | Ver seção própria |
| 45 min | **Hotspots** | Priorizar por votação (3 votos por pessoa). Cada hotspot sai com dono e prazo |

**Passada de obra:**
- Liberação em etapas `[PORTAL-BB]`:
  - construção e reforma com ampliação: 50% após a garantia, 40% após o laudo intermediário e 10% após a matrícula com a obra averbada;
  - reforma simples: uma etapa, após o laudo final.
- Aquisição associada a obra: o vendedor do terreno recebe junto com a 1ª etapa.
- Obra urbana já iniciada: regra dos 20%. O que foi executado antes da contemplação nunca é pago; obra rural iniciada é vedada.
- Durante a obra, não se aumenta o projeto nem se incluem cotas.
- Cada vistoria gera tarifa.
- Obra rural: fiscalização por técnico credenciado (ATNI).
- Caminhos alternativos: etapa não comprovada, laudo reprovado, obra interrompida, prazo de execução (valor não publicado: hotspot).

## Perguntas de facilitação

- "O que este caso exige que o esqueleto ainda não tem?" → acréscimo da passada.
- "Para encaixar isso, precisamos mudar algo que já estava no quadro?" → hotspot de mudança.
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
- "Pode acontecer mais de uma vez no mesmo pedido?" → revela coleções (itens, pagamentos, etapas, vendedores, cotas).

## Conferência com o modelo v3

Use no fim da sessão 5, só para conferir. Eventos que o modelo v3 publica hoje:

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
- garantia **pessoal** aceita (fiança de serviços), que não passa por registro;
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

1. **Fotos** do quadro por sessão, ou o board digital exportado (Miro, Mural).
2. **Esqueleto transcrito** (sessão 1) e, para cada passada, **só os acréscimos**: eventos, comandos, atores, regras (com origem e marca "V") e hotspots.
3. **Lista de mudanças no esqueleto**, com a passada que as exigiu e o motivo.
4. **Tabela das condições de pagamento por segmento**: quais valem, onde são verificadas e quando são verificadas de novo.
5. **Lista de hotspots priorizados**, com dono e prazo.
6. **Tabela de ponte com o legado**: evento ou regra → coluna, código ou tela do mainframe. Ela alimenta a matriz de mapeamento coluna → modelo.
7. **Lista de regras que variam por versão do contrato**, para virar parâmetros versionados.
8. **Diferenças em relação ao modelo v3** e a decisão de cada uma.
9. **Regras candidatas a Example Mapping**, com os casos reais e do anexo C que as ilustram.

---

## Anexo A: condições de pagamento (cumulativas, na data do pagamento)

Fonte: `pagamento-liberacao.md` §3 da skill, escrita a partir do contrato de imóveis. A coluna "Segmentos" é `[INFERÊNCIA]` a validar na sessão 1. Se uma condição falha depois da aprovação, a liberação para até regularizar; não há base para liberar "com pendência".

| # | Condição | Segmentos | Origem |
|---|---|---|---|
| P1 | Cota contemplada, homologada e confirmada | todos | `[CONTRATO-BB cl. 22.2]` |
| P2 | Cadastro atualizado; prestações rigorosamente em dia; sem débitos com a BB; sem protestos ou restrições | todos | `[CONTRATO-BB cl. 22.2, 22.5, 26.4]` |
| P3 | Capacidade de pagamento das vincendas aprovada | todos | `[POLÍTICA INTERNA]` |
| P4 | Todas as obrigações em atraso pagas antes da liberação | todos | `[CONTRATO-BB imóveis cl. 26.7; móveis 23.17; serviços 23.16]` |
| P5 | Documentos completos; certidões com até 60 dias na data da liberação | todos (60 dias: imóveis) | `[CONTRATO-BB cl. 26.1 XI]` |
| P6 | Avaliação aprovada; valor da garantia maior ou igual ao saldo devedor das cotas | imóveis; usados de móveis | `[CONTRATO-BB cl. 25.3, 26.3]` |
| P7 | Garantia constituída: fiança aceita (serviços), AF na NF ou gravame/registro (móveis), instrumento registrado no CRI com matrícula conferida (imóveis) | todos, cada um com seu tipo | `[CONTRATO-BB imóveis cl. 25.2; móveis cl. 24; serviços cl. 24]` |
| P8 | MIP aceito (quando exigido); DFI contratado | imóveis | `[CONTRATO-BB cl. 36.1, 36.12]` |
| P9 | Tarifas pagas (avaliação e análise jurídica em imóveis) | imóveis; tarifas de móveis vêm na parcela | `[FORMULÁRIO-BB]`, `[PORTAL-BB]` |
| P10 | Opção comunicada formalmente; dados bancários do favorecido | todos | `[CONTRATO-BB imóveis cl. 26.1 III; móveis 23.3; serviços 23.2]` |
| P11 | FGTS (se houver): liberado pela CEF; contrato registrado verificado pelo BB | imóveis | `[CONTRATO-BB cl. 20.16]` |
| P12 | Obra: etapa anterior comprovada por laudo; última com matrícula averbada | obra | `[CONTRATO-BB cl. 26.2]`, `[PORTAL-BB]` |

## Anexo B: hotspots já conhecidos

Colar no quadro antes da passada indicada. Fonte: `pagamento-liberacao.md` §6 e §15 da skill.

| Passada | Hotspot |
|---|---|
| 1 | Serviços: o contrato diz "somente crédito em conta do fornecedor"; o portal admite boleto (a partir de D+3), PIX e TED |
| 1 | O contrato vigente mantém o cancelamento da contemplação pela AGO (cl. 21.4), mas a Res. 285 não o prevê para grupos novos. Validar com o jurídico |
| 3 | Energia solar: o pagamento ao fornecedor fica retido até o laudo da concessionária? |
| 4 | O teto "menor entre avaliação e valor de compra e venda" vale só para a carta ou para carta + FGTS? |
| 4 | Como ratear o pagamento entre vários vendedores, e entre vendedor e IQ quando o saldo do IQ muda até a data do pagamento? |
| 4 | Versões de contrato de 2021 para trás não foram conferidas: que regras de pagamento valem para esses grupos? |
| 5 | DFI no imóvel rural |
| 6 | Qual o prazo máximo de execução da obra e de cada etapa? O que acontece com etapa não comprovada? |
| 6 | Os percentuais 50/40/10 da obra incidem sobre o custo total ou sobre o valor liberável? |

## Anexo C: casos de cálculo para o workshop

Fonte: `pagamento-liberacao.md` §14 da skill. Use para testar a linha do tempo e como ponto de partida do Example Mapping. A skill não traz caso resolvido de serviços: leve um caso real para a sessão 1.

| Passada | Caso | Dados | Resultado esperado |
|---|---|---|---|
| 3 | **E. Veículo usado** | Carta R$ 120.000; carro 2018 de R$ 95.000, vendedor PF, tabela abaixo de R$ 200 mil | Sem laudo; paga R$ 95.000 ao vendedor em até 3 dias úteis; sobra 25.000 → até 12.000 (10%) para despesas e o resto para vincendas, outro bem da mesma classe ou espécie com quitação |
| 4 | **A. Aquisição urbana com IQ e FGTS** | Compra e venda R$ 600.000; avaliação R$ 560.000; 2 cartas = R$ 500.000; saldo do IQ R$ 180.000; FGTS R$ 40.000; recursos próprios R$ 60.000 | Teto 560.000 → todo o crédito é liberável. Cartas: IQ 180.000 + vendedor 320.000; FGTS 40.000 ao vendedor (pago pelo BB agente do SFH); recursos próprios 60.000. Soma = 600.000. Variação: com avaliação de R$ 450.000, a carta fica limitada a 450.000 e sobram 50.000 |
| 5 | **D. Ressarcimento** | Contemplação em jan; compra em mar por R$ 400.000; avaliação R$ 420.000; carta R$ 350.000 | Libera R$ 350.000 ao consorciado após a AF registrada |
| 5 | **B. Quitação** | Saldo do financiamento R$ 210.000 (projeção de 30 dias); carta R$ 200.000 | Consorciado aporta R$ 10.000 antes do instrumento; BB paga R$ 210.000 ao credor, ajustado à data efetiva |
| 6 | **C. Obra urbana iniciada** | Contemplação mar/2026; início mai/2026; custo validado R$ 300.000; executado 35%; carta R$ 250.000 | Regra dos 20% → 255.000, limitado ao crédito: 250.000. Etapas: 125.000 → 100.000 → 25.000 (percentuais sobre o liberável é `[INFERÊNCIA]`, ver anexo B) |
