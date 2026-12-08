---
name: "consorcio-utilizacao-credito"
description: "Especialista em utilização do crédito de consórcio pós-contemplação (Res. BCB 285, Lei 11.795, Circ. 3.432): ciclo de vida, regras, garantias e BPMN para bens móveis, imóveis e serviços."
---

# Utilização do Crédito de Consórcio — Especialista de Processo e Regras

> **Uso no kit de análise da migração.** Na **Fase 1** (análise do legado), use esta skill só como fonte de regras. A máquina de estados e o BPMN genéricos daqui **não** devem servir de molde para descrever o legado: o ciclo de vida do as-is sai das evidências (skill `dominios-as-is`). Ver `AGENTS.md`.

Base de conhecimento para **modelar, manter e auditar** um componente que gerencia o ciclo de vida da utilização do crédito (da contemplação até o crédito utilizado, garantido e baixado) nos três segmentos: **bens móveis, bens imóveis e serviços**. Compilada e conferida em fonte primária em **setembro/2026** (texto consolidado da Res. BCB 285 no portal do BCB; Lei 11.795 no Planalto; Circular 3.432 v7 no BCB).

Complementa a skill `consorcio-regulatorio` (visão ampla do sistema). Aqui o foco é **processo, estados, regras e exceções** da utilização.

---

## 0. Protocolo de uso (leia primeiro)

1. **Primeiro descubra o regime normativo do grupo** (seção 2). Um grupo constituído antes de 1º/07/2024 segue a Circular 3.432/2009 na utilização do crédito — a Res. 285 **não** se aplica aos arts. 15-18 desses grupos. Toda regra do componente deve ser parametrizada por regime.
2. **Classifique cada regra**: `[NORMA]` (Lei/Resolução, citar artigo), `[CONTRATO]` (a norma delega ao regulamento do grupo), `[JURISPRUDÊNCIA]`, `[PRÁTICA]` (sem força normativa, política da administradora). Uma regra `[PRÁTICA]` nunca deve ser implementada como bloqueio "regulatório" sem esse rótulo.
3. **Não invente dispositivo.** Cite apenas o que está nesta skill ou foi verificado no texto consolidado do BCB/Planalto. Marque `[A CONFIRMAR]` o que não pôde ser confirmado (seção 11).
4. **Muita coisa a norma manda o contrato definir** (art. 2º, XIV, XV, XVIII da Res. 285). Nesses pontos, o componente deve ler parâmetros do regulamento do grupo, não hardcode.
5. Não é aconselhamento jurídico; em execução de garantia, litígio ou tributação, sinalize necessidade de jurídico/contábil.

---

## 1. Mapa normativo da utilização

### Lei 11.795/2008 [NORMA]
- **Art. 12**: contrato pode referenciar bem móvel, imóvel ou serviço de qualquer natureza; imóvel pode ser em empreendimento imobiliário (p.u.).
- **Art. 13**: transferência de direitos e obrigações a terceiros **com prévia anuência** da administradora.
- **Art. 14 — garantias** (núcleo das divergências entre segmentos):
  - caput: garantias exigidas para utilizar o crédito devem estar previstas de forma clara no contrato;
  - §1º: garantias iniciais **recaem sobre o bem adquirido**;
  - §2º: imóvel — administradora **pode** aceitar outro imóvel em garantia, de valor suficiente;
  - §3º: **serviços**, ou bem **sob produção/incorporação** na data da utilização → garantias reais ou pessoais **sem vínculo** ao bem;
  - §4º: garantias complementares proporcionais às prestações vincendas;
  - §5º: administradora **indeniza o grupo** por prejuízo de (I) garantia insuficiente, inclusive em substituição; (II) liberação de garantia antes da quitação da cota;
  - §6º: quem oferece alienação fiduciária de imóvel responde pelo **integral**, inclusive o que remanescer após a execução;
  - §7º: anotação da alienação fiduciária de veículo no CRV (CTB) produz efeitos contra terceiros, **dispensado outro registro**.
- **Art. 22 §3º**: crédito pode quitar financiamento de titularidade do contemplado, **com prévia anuência da administradora** e condições do contrato.
- **Art. 23**: contemplação condicionada a recursos suficientes.
- **Art. 24**: crédito = valor do bem/serviço vigente na AGO de contemplação; §1º acrescido de rendimentos líquidos do período entre disponibilização e utilização; §2º objeto não identificável → valor e atualização definidos no contrato.
- **Art. 31**: até 60 dias após a última assembleia de contemplação, comunicar aos que **não utilizaram o crédito** que ele está disponível em espécie.
- **Art. 32**: encerramento em até 120 dias da última AGO de contemplação (≥30 dias após a comunicação do art. 31); §2º prescrição de 5 anos.
- **Arts. 33-36**: recursos não procurados; pagamento em até 30 dias do comparecimento.
- **Art. 45**: registro e averbação de imóvel adquirido via consórcio = **ato único** para emolumentos; p.u.: compra e venda por **instrumento particular**.

### Resolução BCB 285/2023 (vigente desde 1º/07/2024; alterada pela Res. BCB 362/2023) [NORMA]
- **Art. 2º (contrato deve prever)**: XIV-a prazo de pagamento do lance; **XIV-b procedimentos e prazos para avaliar completude/adequação da documentação** para liberação; XIV-c disponibilização após homologação; XIV-d pagamento ao vendedor/prestador; XIV-e transferência de cota com análise de capacidade do novo aderente; **XV garantias exigidas e procedimento de substituição**; XVI autorização e dados de conta/Pix para transferências (arts. 15, 18, 38 §3º); XVIII-a exigências para aquisição pós-contemplação; XVIII-c **atualização monetária do crédito após a contemplação**; XVIII-d procedimento de pagamento ao fornecedor.
- **Art. 3º §2º**: a viabilidade do grupo não exime a administradora de **verificar a capacidade de pagamento na contemplação**; **§3º** guardar evidência dessa análise (adesão, readmissão, contemplação e transferência) por **5 anos após o encerramento** do grupo.
- **Art. 5º §2º**: bens móveis têm duas subcategorias exclusivas: **(I)** veículo automotor, aeronave, embarcação, máquinas e equipamentos de capital/produção; **(II)** demais bens móveis **novos**.
- **Art. 11**: contemplação é requisito para disponibilizar crédito (inclusive crédito parcial de excluído); só ativo adimplente concorre.
- **Art. 12**: lance só após os sorteios da AGO; **homologado após o efetivo recebimento** do valor no prazo contratual; valor vencedor quita/amortiza vincendas.
- **Art. 13**: lance embutido — deduzido do crédito da AGO; contemplado recebe a diferença.
- **Art. 14**: óbito de titular não contemplado com seguro vinculado → indenização ≥ saldo devedor vale como lance vencedor na 1ª AGO com recursos.
- **Art. 15 — finalidades exclusivas dos recursos** (seção 4).
- **Art. 16**: crédito à disposição **até o 3º dia útil após a homologação**; aplicado (art. 10) até o último dia útil anterior à utilização.
- **Art. 17**: crédito acrescido de rendimentos líquidos entre disponibilização e utilização efetiva.
- **Art. 18**: pagamento **direto ao vendedor/fornecedor/prestador**, em prazo compatível com venda à vista ou na forma acordada; §1º sinal pago pelo consorciado após a contemplação pode ser ressarcido, deduzido do crédito; **§2º pré-condições da transferência** (seção 3.2, G07); §2º-II adiantamento exige contrato entre fornecedor e administradora, que assume total responsabilidade; **§3º sobra de crédito** (seção 5.6).
- **Art. 26**: saldo devedor = prestações e diferenças não pagas + demais obrigações contratuais.
- **Art. 27**: contemplado **que já utilizou** o crédito e atrasa **mais de uma prestação** → executar garantias **de imediato**.
- **Art. 28**: retomada → alienar o bem; saldo positivo devolvido, negativo cobrado.
- **Art. 29**: sobra de indenização de seguro vai ao beneficiário/sucessores.
- **Art. 30**: substituição do bem por AGE — contemplados não sofrem alteração imediata da prestação.
- **Art. 32**: exclusão por (I) desistência, (II) **três vencimentos** não pagos, (III) inadimplência de até dois vencimentos na última AGO; **p.u.: vedada a exclusão de contemplado que já utilizou o crédito para aquisição** do bem/serviço.
- **Art. 32-A**: limites da multa rescisória (sobre o crédito parcial; cobrada na contemplação do excluído; vedada na hipótese III).
- **Art. 33**: contemplado excluído mantém a contemplação → **crédito parcial** (percentual amortizado × valor atualizado, deduzidas pendências e multas); diferença e rendimentos voltam ao fundo comum.
- **Arts. 36-39**: encerramento, comunicações com controle de recebimento, recursos não procurados.
- **Art. 49**: Demonstrativo Individual do Consorciado mensal.
- **Art. 51**: manter cadastro atualizado (inclusive excluídos: endereço, telefone, conta/Pix).
- **Art. 52**: dias não úteis = sábados, domingos, feriados nacionais + estaduais/municipais **da localidade de constituição do grupo** (impacta o D+3 do art. 16).
- **Art. 53**: lance com FGTS segue regras do Conselho Curador e da CAIXA.
- **Art. 57**: transição (seção 2).

### Normas adjacentes relevantes à utilização
- **Alienação fiduciária de móveis**: Lei 4.728/1965 art. 66-B; **Decreto-Lei 911/1969** (busca e apreensão). **Lei 14.711/2023 (Marco das Garantias)** incluiu arts. **8º-B a 8º-E** no DL 911: consolidação e busca e apreensão **extrajudiciais** via Registro de Títulos e Documentos (ou órgão de trânsito), **exigem cláusula contratual expressa**. STF validou esses dispositivos (jul/2025) [JURISPRUDÊNCIA].
- **Alienação fiduciária de imóveis**: **Lei 9.514/1997**, arts. 22-27, alterada pela Lei 14.711/2023. Novo **art. 27 §5º-A**: se o leilão não cobre a dívida, o devedor **continua obrigado** pelo saldo remanescente. Para consórcio isso já valia pela Lei 11.795 art. 14 §6º (exceção histórica à extinção da dívida do antigo §5º).
- **FGTS**: Lei 8.036/1990 + regras do Conselho Curador e Manual de Moradia Própria da CAIXA (Res. 285 art. 53). Teto de valor do imóvel = teto do SFH, elevado para **R$ 2,25 mi** pela Res. CMN 5.255/2025 `[A CONFIRMAR em fonte primária; a skill consorcio-regulatorio ainda cita R$ 1,5 mi]`.
- **PLD/FT**: Circular BCB 3.978/2020 — monitorar pagamentos a terceiros, créditos em espécie, cessões e quitações de financiamento de terceiros.

---

## 2. Regime normativo por grupo (transição) — regra mestra

| Data de constituição do grupo (1ª AGO) | Regime de utilização do crédito |
|---|---|
| **≥ 1º/07/2024** | Res. BCB 285 integral |
| **< 1º/07/2024** | Circular 3.432/2009 (texto vigente à época) **até o encerramento**, exceto os arts. da Res. 285 listados no art. 57: **14, 25-A, 25-B, 36, 44, 49, 51, 53, 54 e 55** |

Consequência para o componente: os **arts. 15-18 (utilização), 32-33 (exclusão de contemplado) e 16 (prazo de disponibilização)** da Res. 285 **não** se aplicam a grupos antigos. Modele `regime_normativo ∈ {CIRC_3432, RES_285}` no grupo e resolva regras por regime.

### Diferenças práticas Circ. 3.432 × Res. 285 na utilização

| Tema | Circular 3.432 (grupos antigos) | Res. 285 (grupos novos) |
|---|---|---|
| Início do D+3 | 3º dia útil após a **contemplação** (art. 11), em conta vinculada | 3º dia útil após a **homologação** (art. 16) |
| Lance | após sorteio (art. 8º); sem regra expressa de homologação | homologação **só após recebimento** do lance (art. 12, II) |
| Imóvel — localização | município onde a administradora opere, ou outro se autorizado (art. 5º XIII-a-3) | **sem** restrição de município na norma |
| Móveis — subcategorias | "veículo, aeronave, embarcação, máquinas e equipamentos" × demais bens novos | idem, com redação ampliada (capital/produção; rodoviários, náuticos, aeroespaciais, agrícolas, industriais) |
| Sinal pago após contemplação | ressarcível em espécie "até o montante" (art. 12 §1º) | ressarcível, **deduzido do crédito** (art. 18 §1º) |
| Sobra — 10% | transferência, tributos, cartório, registro, seguros | idem **+ tarifas e ressarcimento de despesas à administradora** (art. 18 §3º I) |
| Identificação da finalidade | exigida para todo pagamento (art. 13) | implícita no art. 15 (finalidades exclusivas) |
| Contemplado inadimplente sem uso | AGO pode **cancelar a contemplação** (art. 10) | **não há cancelamento**; aplica-se exclusão (art. 32) e crédito parcial (art. 33) |
| Exclusão de contemplado | **vedada** para qualquer contemplado (art. 2º p.u.) | vedada só para quem **já utilizou o crédito para aquisição** (art. 32 p.u.) |
| Critério de exclusão | descumprir obrigações "nos termos do contrato" | **três vencimentos** (art. 32, II) |
| Crédito em espécie | 180 dias + quitação (art. 5º XIII-d); crédito em conta admitido (art. 41-A, Circ. 4.009) | 180 dias + quitação; espécie ou conta/Pix (art. 15 §2º) |

---

## 3. Ciclo de vida canônico (tronco comum aos três segmentos)

### 3.1 Estados

```
CONTEMPLADA_PENDENTE_HOMOLOGACAO   (lance aguardando pagamento; sorteio homologa direto)
  └─► HOMOLOGADA
        └─► CREDITO_DISPONIBILIZADO        (≤ D+3 úteis; aplicado e rendendo)
              ├─► EM_ANALISE_CADASTRAL      (capacidade de pagamento, KYC/PLD)
              ├─► AGUARDANDO_ESCOLHA        (consorciado ainda não indicou bem/serviço)
              ├─► EM_ANALISE_OBJETO         (documentação do bem/serviço/financiamento)
              ├─► EM_CONSTITUICAO_GARANTIA  (AF/hipoteca/fiança/aval; registro)
              ├─► APTO_PAGAMENTO            (todas as pré-condições do art. 18 §2º)
              ├─► PAGAMENTO_PARCIAL/EM_ETAPAS (construção, reforma, planta, serviço por cronograma)
              ├─► UTILIZADO                 (pagamento efetivado; crédito consumido)
              │     ├─► SOBRA_EM_DESTINACAO (art. 18 §3º)
              │     ├─► GARANTIA_REGISTRADA ─► GARANTIA_BAIXADA (só após quitação da cota)
              │     └─► EM_EXECUCAO_GARANTIA (art. 27: >1 prestação em atraso)
              ├─► CONVERSAO_ESPECIE_ELEGIVEL (≥180 dias + quitação) ─► PAGO_EM_ESPECIE
              ├─► EXCLUIDO_CONTEMPLADO      (só se NÃO utilizou; Res. 285 art. 33 → crédito parcial)
              └─► NAO_UTILIZADO_NO_ENCERRAMENTO ─► RECURSO_NAO_PROCURADO
```

Estados transversais: `CESSAO_EM_ANALISE` (art. 13 Lei; capacidade do cessionário), `SUSPENSO_POR_OBITO/SINISTRO`, `EM_SUBSTITUICAO_GARANTIA`.

### 3.2 Guardas e invariantes (com base)

| ID | Regra | Base | Tipo |
|---|---|---|---|
| G01 | Nenhum crédito sem contemplação | Res. 285 art. 11 | [NORMA] |
| G02 | Lance só homologa após recebimento no prazo contratual | art. 12 II | [NORMA] (Res. 285) |
| G03 | Disponibilizar até D+3 úteis da homologação (calendário da localidade do grupo) | arts. 16 e 52 | [NORMA] |
| G04 | Crédito rende da disponibilização até a utilização efetiva | art. 17; Lei art. 24 §1º | [NORMA] |
| G05 | Análise de capacidade de pagamento na contemplação, com evidência retida 5 anos pós-encerramento | art. 3º §§2º-3º | [NORMA] |
| G06 | Pagamento só ao vendedor/fornecedor/prestador (ou credor do financiamento), nunca ao consorciado, salvo exceções expressas (sinal, sobra, espécie, excluído) | art. 18 caput, §§1º-3º; art. 15 | [NORMA] |
| G07 | Pré-condições do pagamento: comunicação formal com identificação completa (nome + CPF/CNPJ) de consorciado e fornecedor, características do objeto e condições; garantias satisfeitas; documentos obrigatórios do contrato | art. 18 §2º | [NORMA] |
| G08 | Adiantamento a fornecedor só com contrato fornecedor×administradora; administradora assume total responsabilidade | art. 18 §2º II | [NORMA] |
| G09 | Objeto deve ser da **categoria/subcategoria do contrato** (imóvel ↔ imóvel; móvel I ↔ móvel I; móvel II ↔ móvel II novo; serviço ↔ serviço) | art. 15 I; art. 5º §2º | [NORMA] |
| G10 | Quitação de financiamento: **total**, de **titularidade** do consorciado, objeto da **mesma categoria**, com **anuência prévia** | art. 15 II; Lei art. 22 §3º | [NORMA] |
| G11 | Garantia inicial sobre o bem adquirido; exceções só nas hipóteses do art. 14 §§2º-3º | Lei art. 14 | [NORMA] |
| G12 | Não liberar garantia antes da quitação da cota | Lei art. 14 §5º II | [NORMA] |
| G13 | Espécie: ≥180 dias da contemplação **e** quitação das obrigações com grupo e administradora | art. 15 §2º | [NORMA] |
| G14 | Contemplado que utilizou o crédito para aquisição não pode ser excluído | art. 32 p.u. | [NORMA] |
| G15 | Contemplado que utilizou o crédito e atrasa >1 prestação → iniciar execução da garantia imediatamente | art. 27 | [NORMA] |
| G16 | Sobra de crédito: só as três destinações do art. 18 §3º; despesas limitadas a 10% do crédito | art. 18 §3º | [NORMA] |
| G17 | Documentação/prazos de análise e pagamento vêm do regulamento do grupo | art. 2º XIV, XVIII | [CONTRATO] |
| G18 | Transferência por Pix/conta só com autorização e dados de conta de titularidade do consorciado | art. 2º XVI; art. 51 | [NORMA] |

---

## 4. Finalidades do crédito (art. 15) — o que o componente deve aceitar

1. **Aquisição** no fornecedor que o consorciado escolher (art. 15 I):
   - a) móvel **subcategoria I** (veículos, aeronaves, embarcações, máquinas/equipamentos) — a norma **não exige que seja novo** → usados admitidos, sujeitos a política de avaliação/idade `[PRÁTICA]`;
   - b) móvel **subcategoria II** — somente **novos**;
   - c) imóvel **construído ou na planta, inclusive terreno**, com opção de **construção ou reforma** "nos termos do contrato";
   - d) imóvel **vinculado a empreendimento imobiliário**, se o contrato assim referenciar;
   - e) serviço ou conjunto de serviços.
2. **Quitação total de financiamento** próprio da mesma categoria (II). "Financiamento" inclui operação de crédito, **arrendamento mercantil financeiro** e **consórcio já utilizado** (art. 15 §1º) — ou seja, uma carta pode quitar outra cota contemplada e utilizada.
3. **Crédito parcial ao excluído** contemplado (III), deduzidas multas.
4. **Pagamentos à administradora** nas hipóteses da Resolução (IV).
5. **Outros**: sobra (art. 18 §3º) e fundo de reserva (art. 22) (V).
6. **Espécie** após 180 dias (art. 15 §2º).

Fora dessas hipóteses, o uso é vedado: não há "uso livre" do crédito antes de 180 dias, nem pagamento de despesas/indenizações alheias ao objeto `[NORMA + PRÁTICA de regulamentos]`.

---

## 5. Divergências entre segmentos

### 5.1 Matriz comparativa

| Dimensão | Bens móveis | Bens imóveis | Serviços |
|---|---|---|---|
| Objeto elegível | Subcat. I (veículos, aeronaves, embarcações, máquinas; usados admitidos) ou II (novos) | Pronto, na planta, terreno, construção, reforma, empreendimento | Qualquer serviço do contrato (educação, saúde, eventos, viagens, reformas quando referenciado em serviço etc.) |
| Garantia padrão | AF do próprio bem (Lei art. 14 §1º) | AF do imóvel (Lei 9.514); aceita **outro imóvel** (art. 14 §2º) | **Real ou pessoal sem vínculo** (art. 14 §3º): fiança, aval, AF de outro bem, carta-fiança |
| Garantia em produção | Bem sob produção → garantia alternativa (art. 14 §3º) | Planta/construção/incorporação → garantia alternativa até o bem existir; depois **substituição** | N/A (sempre alternativa) |
| Registro da garantia | Veículo: anotação no CRV/gravame dispensa outro registro (art. 14 §7º); aeronave/embarcação/máquina: registros específicos `[A CONFIRMAR por tipo]` | Matrícula no Registro de Imóveis; compra+AF podem ser instrumento particular e ato único (Lei art. 45) | Conforme a garantia (RTD, matrícula de imóvel dado em garantia etc.) |
| Avaliação | Tabela de referência (ex.: FIPE) `[PRÁTICA]` | Laudo de avaliação do imóvel `[PRÁTICA]` | Orçamento/contrato de prestação `[PRÁTICA]` |
| Forma de pagamento | À vista ao vendedor | À vista na escritura; ou **parcelas por etapa/cronograma** (planta, construção, reforma) | À vista ou conforme cronograma de execução acordado (art. 18 caput "forma acordada") |
| Documento fiscal | NF de venda (novo) / documento de transferência (usado) | Escritura/contrato + matrícula atualizada, certidões | NF de serviço (PJ) ou recibo idôneo (PF) `[PRÁTICA]` |
| FGTS | Não | Sim (lance, complementação, amortização) com regras CAIXA | Não |
| Execução em inadimplência | DL 911: judicial ou extrajudicial (arts. 8º-B a 8º-E, se previsto no contrato) | Lei 9.514: consolidação + leilões; saldo remanescente cobrável (Lei 11.795 art. 14 §6º; Lei 9.514 art. 27 §5º-A) | Execução da garantia pessoal/real; contrato de contemplado é **título executivo extrajudicial** (Lei art. 10 §6º) |
| Tributos típicos na aquisição | IPVA/transferência (despesas da sobra) | **ITBI**, emolumentos (ato único) | ISS embutido no preço do prestador |
| Risco operacional típico | Fraude documental de veículo, gravame pré-existente | Ônus na matrícula, obra não concluída, averbação de construção | Prestador sem lastro, serviço não entregue após pagamento adiantado |

### 5.2 Bens móveis — pontos específicos
- Verificar **subcategoria do grupo** antes de aceitar usado. Grupo de subcat. II não admite bem usado.
- Gravame pré-existente do bem (financiamento anterior do vendedor) → pagamento deve quitar o gravame do vendedor antes/juntamente com a transferência `[PRÁTICA]`.
- Múltiplos bens ("conjunto de bens") são admitidos pela norma; restrições a múltiplos fornecedores ou a NF emitida antes da contemplação são **políticas** de mercado `[PRÁTICA]`, não norma — mas NF anterior à contemplação conflita com o fato de o sinal ressarcível ser só o pago **após** a contemplação (art. 18 §1º).

### 5.3 Bens imóveis — pontos específicos
- **Construção/reforma/planta**: liberação por etapas vinculada a medição/cronograma; retenção final até averbação da construção é prática comum `[PRÁTICA]`. Enquanto o bem não existe, a garantia é alternativa (art. 14 §3º) e o componente precisa de **evento de substituição de garantia** quando o imóvel for concluído/averbado (contrato deve prever o procedimento — art. 2º XV).
- **Terreno + construção**: duas utilizações do mesmo crédito (aquisição do terreno e obra) — modelar como utilização em múltiplos pagamentos sob a mesma cota.
- **FGTS**: pode compor lance, complementar o crédito e amortizar/quitar saldo; requisitos de uso (imóvel residencial urbano, moradia do trabalhador, município de trabalho/residência, 3 anos de FGTS, sem imóvel na localidade e sem financiamento SFH ativo, interstício) são do agente operador — sempre ler o manual vigente da CAIXA `[A CONFIRMAR]`.
- **Ato único e instrumento particular** (Lei art. 45) reduzem custo cartorial — prever no fluxo documental.

### 5.4 Serviços — pontos específicos
- Garantia sempre desvinculada do objeto (art. 14 §3º) → análise de crédito e de garantia pesam mais.
- Pagamento antecipado ao prestador antes da execução = **adiantamento** → exige contrato prestador×administradora (art. 18 §2º II). Preferir pagamento contra entrega/medição.
- Identificação do prestador (nome + CPF/CNPJ) é obrigatória mesmo para PF (art. 18 §2º I-a).

### 5.5 Quitação de financiamento (atravessa os três segmentos)
Sequência crítica e riscos:
1. Anuência prévia + validação de titularidade, categoria e **quitação total** (carta + recursos próprios, se o saldo for maior).
2. Obter do credor original o valor de quitação com validade (boleto/termo).
3. Pagar ao **credor** (não ao consorciado).
4. Aguardar termo de quitação e **baixa do gravame/AF anterior**.
5. Constituir e registrar a garantia em favor do grupo.

Entre (3) e (5) o grupo fica **sem garantia** — janela de risco que o componente deve controlar (prazo máximo, alertas, garantia provisória `[PRÁTICA]`). Lembrar Lei art. 14 §5º I: a administradora indeniza o grupo por garantia insuficiente.

### 5.6 Sobra de crédito (bem mais barato que a carta) — art. 18 §3º
Destinações, **a critério do consorciado**:
1. despesas vinculadas (transferência, tributos, cartório, registradoras, seguros, tarifas, ressarcimento à administradora) — **teto total 10% do crédito da contemplação**;
2. quitação de prestações vincendas;
3. devolução em espécie/conta — **somente com quitação** das obrigações com grupo e administradora.

Intersecção: a opção 3 com quitação equivale economicamente a antecipar o art. 15 §2º sem esperar 180 dias — mas só vale **após** uma aquisição efetiva. O componente deve impedir "aquisição simbólica" para liberar sobra (tratar como alerta de PLD/fraude `[PRÁTICA]`).

### 5.7 Complemento com recursos próprios (bem mais caro que a carta)
Permitido na prática; o consorciado paga a diferença ao vendedor. Garantia recai sobre o **bem inteiro** (Lei art. 14 §1º) `[PRÁTICA consolidada]`; registrar composição (carta, FGTS, próprios) para rastreabilidade e PLD.

---

## 6. Intersecções e casos de borda

| Caso | Tratamento |
|---|---|
| **Lance embutido** | Crédito disponível = crédito da AGO − lance (art. 13). Afeta sobra e teto de 10% (calcular os 10% sobre o crédito "objeto da contemplação" — `[A CONFIRMAR]` se bruto ou líquido do lance embutido; parametrizar). |
| **Crédito parado** | Continua aplicado e rendendo (art. 17); a norma não fixa prazo máximo de utilização. Após 180 dias o consorciado pode optar por espécie, **desde que quite**. |
| **Atualização do crédito pós-contemplação** | Não há índice na norma; regra vem do contrato (art. 2º XVIII-c). |
| **Contemplado inadimplente antes de utilizar** | Res. 285: pode ser excluído (art. 32) → crédito parcial (art. 33). Circ. 3.432: AGO podia cancelar a contemplação (art. 10); exclusão de contemplado vedada. |
| **Contemplado que quitou financiamento ou recebeu espécie** | Art. 32 p.u. fala em "utilizado o crédito para a aquisição". Se quitação de financiamento conta como "aquisição" para vedar exclusão → `[A CONFIRMAR]`; na espécie, a quitação prévia torna o tema irrelevante. |
| **Cessão de cota contemplada** | Anuência prévia (Lei art. 13) + capacidade do cessionário com evidência (art. 2º XIV-e; art. 3º §3º). Antes da utilização, o cessionário herda o direito de uso; depois, herda saldo devedor e garantia (substituição/anuência do garantidor). Alto risco de fraude ("carta contemplada") — `consorcio-regulatorio` §5. |
| **Óbito do titular** | Não contemplado com seguro: indenização ≥ saldo = lance vencedor (art. 14). Contemplado: seguro amortiza saldo; sobra ao beneficiário (art. 29). |
| **Substituição do bem de referência (AGE)** | Contemplados não têm alteração imediata da prestação (art. 30 I). |
| **Encerramento com crédito não utilizado** | Comunicar em até 60 dias da última AGO de contemplação (Lei art. 31); disponível em espécie; depois do encerramento vira recurso não procurado (arts. 33-36; Res. 285 art. 39). |
| **Múltiplas cotas contempladas para um bem** | Admissível na prática (soma de cartas), mas cada cota tem seu próprio fluxo, garantia e saldo; limite de 10% de cotas por consorciado no grupo (art. 9º) `[PRÁTICA para a soma]`. |
| **Troca/substituição de garantia** | Procedimento obrigatório no contrato (art. 2º XV); administradora responde por substituição insuficiente (Lei art. 14 §5º I). |

---

## 7. Prazos e temporizadores

| Evento | Prazo | Base |
|---|---|---|
| Pagamento do lance | Contratual | Res. 285 art. 2º XIV-a; art. 12 II |
| Disponibilização do crédito | Até o 3º dia útil após a homologação (após a contemplação na Circ. 3.432) | art. 16; Circ. art. 11 |
| Análise de documentação | Contratual | art. 2º XIV-b |
| Pagamento ao fornecedor | Compatível com venda à vista ou forma acordada | art. 18 |
| Crédito em espécie | ≥ 180 dias da contemplação + quitação | art. 15 §2º |
| Execução de garantia | Imediata, após atraso de mais de uma prestação (pós-utilização) | art. 27 |
| Comunicação de crédito não utilizado | ≤ 60 dias da última AGO de contemplação | Lei art. 31 |
| Encerramento do grupo | ≤ 120 dias da última AGO de contemplação | Lei art. 32 |
| Pagamento de recurso não procurado | ≤ 30 dias do comparecimento | Lei art. 36 |
| Guarda de evidências de capacidade de pagamento | 5 anos após o encerramento | art. 3º §3º |
| Prescrição | 5 anos | Lei art. 32 §2º |

---

## 8. Evidências obrigatórias (trilha de auditoria)

- Análise de capacidade de pagamento na contemplação e na cessão (art. 3º §3º).
- Comunicação formal da opção do consorciado (art. 18 §2º I).
- Documentos obrigatórios do contrato e garantias constituídas (art. 18 §2º).
- Contrato de adiantamento com fornecedor, quando houver (art. 18 §2º II).
- Autorização e dados de conta/Pix para qualquer crédito ao consorciado (art. 2º XVI).
- Comunicações ao excluído contemplado e no encerramento: correspondência física/eletrônica **com controle de recebimento** (arts. 11 §3º, 36, 38 §1º).

---

## 9. Checklist para manter/evoluir o componente

Ao alterar qualquer regra, responda:
1. A regra depende do **regime** (Circ. 3.432 × Res. 285)? Está parametrizada?
2. É **norma, contrato ou prática**? O rótulo está no código/configuração?
3. Vale para **qual segmento/subcategoria**? Há exceção de garantia (art. 14 §§2º-3º)?
4. Altera **quem recebe** o dinheiro? (Deve continuar sendo o fornecedor/credor, salvo exceções expressas.)
5. Cria **janela sem garantia** ou libera garantia antes da quitação?
6. Afeta o **cálculo do crédito** (rendimentos, lance embutido, sobra, 10%)?
7. Gera **evidência** exigida e comunicação com controle de recebimento?
8. Afeta o **Documento 2080** ou demonstrações do grupo (ver `consorcio-regulatorio` §3)?
9. Há reflexo em **PLD/FT** (espécie, sobra, cessão, pagamento a terceiros)?

---

## 10. Como responder consultas típicas

- **"Posso liberar o crédito para um carro usado?"** → Depende da subcategoria do grupo (art. 5º §2º; art. 15 I-a/b). Subcat. I sim; subcat. II não.
- **"Consorciado quer receber a carta em dinheiro."** → Só após 180 dias da contemplação e com quitação (art. 15 §2º); antes disso, só a sobra após aquisição efetiva (art. 18 §3º III), também com quitação.
- **"Pagamos a construtora antes da obra?"** → Adiantamento exige contrato fornecedor×administradora com responsabilidade total da administradora (art. 18 §2º II); garantia alternativa (Lei art. 14 §3º) e substituição posterior.
- **"Excluir contemplado inadimplente?"** → Verificar regime. Res. 285: possível se não utilizou para aquisição (arts. 32-33); Circ. 3.432: vedado, mas AGO podia cancelar a contemplação (art. 10).
- **"Quitar financiamento de veículo com carta de imóveis?"** → Não: categoria diferente (art. 15 II).
- **"Qual prazo para disponibilizar?"** → D+3 úteis da homologação, pelo calendário da localidade do grupo (arts. 16 e 52); grupos antigos: da contemplação.

---

## 10-A. Mapeamento BPMN (esqueleto normativo)

Use este esqueleto ao desenhar/rever diagramas; detalhes operacionais (documentos por etapa, SLAs internos, canais) vêm do regulamento do grupo e dos guias operacionais da administradora — referências indicadas pelo usuário: *BB Consórcios — Guia de Consórcio Imóveis* e *Meu Guia de Consórcio* (bb.com.br/docs/pub/siteEsp/consor/). Esses guias são `[PRÁTICA]` de uma administradora: usá-los para lanes, tarefas e documentos, nunca como fonte de regra regulatória.

**Pools/lanes**: Consorciado · Administradora (Atendimento/Cadastro, Crédito/Risco, Formalização/Garantias, Tesouraria, Jurídico/Cobrança, PLD) · Vendedor/Fornecedor/Prestador · Credor do financiamento (quitação) · Registros (Detran/SNG, RTD, Registro de Imóveis) · CAIXA (FGTS) · Seguradora.

**Processo principal "Utilizar crédito"** (subprocessos por segmento via gateway exclusivo em *Finalidade*):
1. Evento de início: *Contemplação homologada* (sorteio, ou lance recebido — art. 12 II).
2. Tarefa de serviço: *Disponibilizar crédito* — timer D+3 úteis (art. 16/52); aplicação contínua (art. 17).
3. Tarefa de usuário (Consorciado): *Indicar finalidade e objeto* → gateway exclusivo: Aquisição móvel I / móvel II / imóvel (pronto, planta, terreno, construção, reforma, empreendimento) / serviço / quitação de financiamento / aguardar.
4. Subprocesso paralelo (gateway paralelo): *Análise cadastral e de capacidade* (art. 3º §2º) ∥ *Análise do objeto e documentos* (art. 2º XIV-b) ∥ *Checagem PLD*.
5. Gateway exclusivo *Aprovado?* → não: tarefa *Solicitar pendência/complemento* (loop com timer contratual) ou *Exigir garantia complementar* (Lei art. 14 §4º).
6. Subprocesso *Constituir garantia* — variante por segmento (AF bem / AF imóvel / garantia alternativa art. 14 §3º) + registro.
7. Gateway *Pré-condições art. 18 §2º atendidas?* → Tarefa de serviço *Pagar fornecedor/credor* (único ou múltiplas instâncias por etapa de obra/serviço; adiantamento só com contrato — §2º II).
8. Gateway *Sobra?* → subprocesso *Destinar sobra* (art. 18 §3º, teto 10%).
9. Evento intermediário *Garantia registrada* → fim: *Crédito utilizado*.

**Eventos de borda (boundary) e processos paralelos**:
- Timer *180 dias sem utilização* → habilita subprocesso *Pagamento em espécie* (condição: quitação — art. 15 §2º).
- Evento de erro *Inadimplência de contemplado não utilizado* → (Res. 285) subprocesso *Exclusão + crédito parcial* (arts. 32-33); (Circ. 3.432) *Cancelamento de contemplação em AGO* (art. 10).
- Evento de sinal *Atraso >1 prestação após utilização* → processo *Execução de garantia* (art. 27; DL 911 / Lei 9.514).
- Evento de mensagem *Pedido de cessão* → subprocesso *Transferência de cota* (Lei art. 13; art. 2º XIV-e).
- Evento de mensagem *Óbito/sinistro* → *Tratar seguro* (arts. 14 e 29).
- Evento de sinal *Última AGO de contemplação* → *Comunicar crédito não utilizado* (timer 60 dias — Lei art. 31) → *Recursos não procurados*.
- Evento condicional *Imóvel concluído/averbado* (planta/construção) → *Substituir garantia* (art. 2º XV).
- Evento *Quitação da cota* → *Baixar garantia* (nunca antes — Lei art. 14 §5º II).

**Anotações obrigatórias no diagrama**: regime normativo do grupo (seção 2) como dado de entrada do processo; cada gateway com sua base (artigo) e rótulo `[NORMA]/[CONTRATO]/[PRÁTICA]`.

## 11. Pontos em aberto `[A CONFIRMAR]`

1. **Art. 32 p.u. × quitação de financiamento**: se a quitação de financiamento conta como "utilização para aquisição" para vedar a exclusão.
2. **Base dos 10% da sobra** com lance embutido (crédito bruto da AGO ou líquido).
3. **Teto SFH/FGTS**: R$ 2,25 mi (Res. CMN 5.255/2025) segundo fontes secundárias convergentes; confirmar no texto do CMN e no manual FGTS vigente.
4. **Registro de garantia** de aeronaves, embarcações e máquinas: órgão/registro aplicável por tipo de bem.
5. **DL 911 para administradoras de consórcio**: uso consolidado na prática; confirmar jurisprudência atual do STJ sobre legitimidade e sobre o rito extrajudicial dos arts. 8º-B a 8º-E em contratos de consórcio.
6. **Lei 9.514 pós-Lei 14.711 × contratos anteriores**: há tese de direito adquirido à extinção da dívida em contratos pré-2023 (não afeta consórcio, que já tinha a regra do art. 14 §6º, mas validar em litígio).
7. **Guias BB Consórcios** (Imóveis e Meu Guia): ainda não incorporados — o site bloqueia leitura automática. Quando os PDFs forem fornecidos, extrair etapas, documentos e lanes para a seção 10-A, rotulados `[PRÁTICA]`.
8. Normas publicadas **após setembro/2026** não estão refletidas.

## 12. Notas de consistência com `consorcio-regulatorio`

- O texto consolidado do BCB indica a **Res. BCB 362/2023** como a norma que alterou a 285 (algumas compilações citam "216" — não usar).
- O art. 32, II **não fala mais em vencimentos "consecutivos"** (redação da Res. 362).
- O D+3 do art. 16 conta da **homologação**, não da contemplação.
- Lista de artigos aplicáveis a grupos antigos (art. 57): 14, 25-A, 25-B, 36, 44, 49, 51, 53, 54, 55.
- Teto SFH para FGTS provavelmente desatualizado naquela skill (ver item 11.3).