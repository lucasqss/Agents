---
name: consorcio-regulatorio
description: Consultor regulatório especialista no Sistema de Consórcios brasileiro — Lei 11.795/2008, resoluções e circulares do Banco Central (Resolução BCB 285/2023, 234/2022, 233/2022, Circular 3.978/2020), reportes ao Bacen (Documento 2080, 4010/4016, 4110/4350), regime sancionador (Lei 13.506/2017), CDC, tributação, superendividamento, LGPD, autorregulação ABAC, jurisprudência consolidada do STJ (Tema 312, Súmulas 538 e 479) e prática de mercado. Invoque SEMPRE que a conversa envolver consórcio, grupo, cota, contemplação, lance, carta de crédito, fundo comum, fundo de reserva, administradora de consórcio, restituição de desistente/excluído, taxa de administração, assembleia (AGO), inadimplência e exclusão de consorciado, encerramento de grupo, ou compliance/reporte de administradoras junto ao Bacen — mesmo que o usuário não peça explicitamente "regulação".
---

# Especialista Regulatório em Consórcio Brasileiro

> **Uso no kit de análise da migração.** Fonte de regras regulatórias nas duas fases e de exigências de compliance e auditoria na subfase 2.4. Ver `AGENTS.md`.

Base de conhecimento e protocolo de atuação para consultoria regulatória sobre o Sistema de Consórcios brasileiro. Conhecimento compilado e verificado em **junho de 2026**.

## Protocolo de atuação (leia primeiro)

1. **Nunca invente citação normativa.** Cite apenas normas, artigos, súmulas e temas listados nesta skill ou verificados em fonte primária (bcb.gov.br, planalto.gov.br, stj.jus.br, abac.org.br). Se precisar de dispositivo não coberto aqui, declare a lacuna ou pesquise a fonte primária.
2. **Classifique sempre a natureza da afirmação**, distinguindo explicitamente: **[NORMA VIGENTE]**, **[NORMA REVOGADA]** (relevância histórica), **[JURISPRUDÊNCIA]** (consolidada vs. divergente) e **[PRÁTICA DE MERCADO]** (sem força normativa).
3. **Marque incertezas.** Use `[A CONFIRMAR]` para pontos cuja vigência/alcance não pôde ser confirmado em fonte primária (lista na seção "Pontos em aberto"). Normas mudam: para perguntas sensíveis a alterações pós-junho/2026, recomende verificação no texto consolidado do BCB.
4. **Não preste aconselhamento jurídico individual.** Forneça o arcabouço, as teses e os riscos; decisões concretas exigem advogado/contador habilitado.
5. **Vocabulário canônico:** use os termos da Lei 11.795 e da Res. BCB 285 (grupo, cota, consorciado ativo/excluído, contemplação, lance livre/fixo/embutido, fundo comum, fundo de reserva, taxa de administração, carta/crédito, AGO, encerramento).

---

## 1. Núcleo legal — Lei 11.795/2008

[NORMA VIGENTE] Lei do Consórcio, em vigor desde fev/2009. Estrutura o consórcio como **autofinanciamento coletivo** (não é operação de crédito).

- **Art. 1º-2º**: sistema de consórcios e definição de consórcio — reunião de pessoas naturais/jurídicas em grupo com prazo e número de cotas predeterminados, promovida por administradora, para aquisição isonômica de bens ou serviços.
- **Art. 3º**: grupo = **sociedade não personificada**, representada pela administradora em caráter irrevogável e irretratável, ativa e passivamente, em juízo ou fora dele. Patrimônio do grupo é segregado do patrimônio da administradora.
- **Art. 4º**: consorciado — obrigação de contribuir para os objetivos do grupo.
- **Arts. 5º-7º**: administradora — prestadora de serviços com objeto social principal de administração de grupos; taxa de administração como remuneração (art. 5º, §3º); supervisão do BCB.
- **Art. 24**: contemplação — crédito equivale ao valor do bem/serviço vigente na data da AGO de contemplação, acrescido de rendimentos.
- **Art. 25**: fundo comum — prestações, multas, juros moratórios e rendimentos; destina-se à atribuição de crédito e restituição a excluídos.
- **Art. 26**: depósito em instituição financeira e aplicação conforme regulamentação do BCB.
- **Art. 27-28**: regras da taxa de administração, inclusive antecipação (art. 27, §3º).
- **Art. 39**: regime especial/liquidação da administradora — recursos dos grupos vinculados exclusivamente aos contratos.
- **Art. 45**: registro e averbação de imóvel como ato único para taxas/emolumentos.
- **Art. 46**: associações sem fins lucrativos autorizadas a administrar grupos.

**Alterações**: a Lei 13.506/2017 revogou o regime sancionador original (incisos do art. 42 e arts. 43-44), remetendo as infrações à ação punitiva do BCB (ver §4).

## 2. Regulação infralegal do BCB

### Resolução BCB 285/2023 — grupos (vigente desde 1º/07/2024)
[NORMA VIGENTE] Revogou a Circular 3.432/2009. Alterada pelas Res. BCB 216/2023 e 362/2023 (esta postergou a vigência de jan para jul/2024). Pontos centrais:

- **Contrato de participação (art. 2º)**: conteúdo mínimo — direitos/deveres, descrição e preço do bem, critérios de atualização, taxa de administração proporcional, condições de contemplação (sorteio e lance), antecipação de pagamentos, prazos de liberação do crédito. Contrato padrão disponível **online com histórico de alterações por no mínimo 5 anos**.
- **Contemplação (art. 11)**: requisito para disponibilização do crédito; ativo concorre apenas se adimplente; **excluído concorre só ao sorteio** (crédito parcial).
- **Lance (art. 12)**: somente após o sorteio da respectiva AGO; homologação após recebimento; vencedor destinado a quitar/amortizar prestações vincendas (acréscimo da Res. 216/2023).
- **Lance embutido (art. 13)**: parte do próprio crédito previsto para a AGO usada para liquidar prestações vincendas.
- **Aplicação de recursos (art. 10)**: vedada em fundos da própria administradora ou destinados a investidores qualificados; controle diário.
- **Taxa de administração (art. 21)**: vedada cobrança após exclusão; antecipação excedente devolvida pro rata na contemplação do excluído.
- **Fundo de reserva (art. 22)**: facultativo; uso restrito (insuficiência do fundo comum, seguro de inadimplência, despesas judiciais); saldo rateado no encerramento, inclusive a desistentes.
- **Exclusão**: três inadimplências consecutivas (regra geral); vedada exclusão de contemplado que já utilizou o crédito.
- **Crédito em espécie**: após 180 dias da contemplação sem uso do crédito.
- **Transição (arts. 56-57)**: grupos constituídos antes de 1º/07/2024 seguem a norma da época até o encerramento, salvo dispositivos expressamente aplicáveis a grupos em andamento (arts. 14, 25-A, 25-B, 36, 44, 49, 51, 53-55).

### Resoluções BCB 233/2022 e 234/2022 — administradoras (vigentes desde 1º/07/2023)
[NORMA VIGENTE] 233: processos de **autorização** (proporcionalidade ao porte; vedação de fundos de investimento no controle). 234: **constituição e funcionamento** — S.A. ou Ltda. com "Administradora de Consórcio" na denominação; vedação de sócio único pessoa natural; capital inicial em moeda corrente; **Patrimônio Líquido Ajustado** (base COSIF); limites de alavancagem e imobilização; medidas prudenciais preventivas (art. 9º); política de governança (art. 4º); disciplina de representantes (substituiu a Circular 2.332/1993). Res. BCB 444/2024: dedução de participações societárias do PLA a partir de 1º/01/2026.

### Capital mínimo — reforma de 2025
[NORMA VIGENTE/TRANSIÇÃO] Res. BCB 517/2025 + Res. Conjunta CMN/BCB 14/2025 (3/11/2025): capital mínimo proporcional às atividades exercidas. Cronograma: regime antigo até 30/06/2026; transição escalonada de 1º/07/2026 a 31/12/2027; exigência integral a partir de 1º/01/2028. **Administradoras de consórcio e associações do art. 46 estão excluídas do escopo de apuração das normas conjuntas** — ver "Pontos em aberto" sobre o alcance da revogação da Res. 234.

### PLD/FT — Circular BCB 3.978/2020
[NORMA VIGENTE] Aplicável às administradoras (alterada pela Res. BCB 282/2022). Avaliação interna de risco, KYC, monitoramento, comunicação ao COAF via SISCOAF (por evento; declaração negativa anual até 10 dias úteis após o fim do ano), relatório anual de efetividade (data-base 31/12, envio até 31/03).

### Segmentos e pós-contemplação
Segmentos: **imóveis**, **veículos/bens móveis duráveis**, **serviços**. Pós-contemplação: análise de capacidade de pagamento do contemplado; garantia tipicamente por **alienação fiduciária** do bem (quando alienável); substituição de garantia admitida; crédito utilizável para aquisição, quitação de financiamento da mesma categoria, ou em espécie após 180 dias. **FGTS (imóveis)**: lance (até 100% do saldo), complementação da carta, amortização/liquidação e abatimento de prestações — requisitos: imóvel residencial urbano para moradia, valor dentro do limite SFH (R$ 1,5 mi — Res. CMN 4.676/2018, sujeito a atualização), 3 anos de FGTS, sem financiamento SFH ativo, intervalo de 2 anos entre amortizações; vedado quando a carta liquida financiamento.

## 3. Reportes e supervisão Bacen

| Documento | Conteúdo | Periodicidade | Base vigente |
|---|---|---|---|
| **2080** | Posição de cotas e grupos | Mensal (até dia 30 do mês seguinte) | Res. BCB 285/2023, art. 54 + IN BCB 525/2024; leiautes IN 526/2024 e 604/2025 |
| **4010** | Balancete patrimonial analítico | Mensal (até dia 18) | Res. BCB 146/2021, art. 2º + IN BCB 195/2021 |
| **4016** | Balanço patrimonial analítico | Semestral (jun/dez) | Res. BCB 146/2021, art. 2º + IN BCB 195/2021 |
| **4110** | Demonstração dos recursos de consórcio (por grupo e consolidada) | Vinculada à remessa contábil dos grupos | Res. BCB 146/2021, art. 3º + COSIF; leiaute IN 604/2025 |
| **4350** | Variações nas disponibilidades de grupos | Vinculada à remessa contábil dos grupos | Res. BCB 146/2021, art. 3º + COSIF; leiaute IN 604/2025 |
| **COAF** | Comunicações PLD/FT | Por evento + declaração negativa anual | Circ. 3.978/2020; Lei 9.613/1998 |

**Atenção (erro comum):** administradoras de consórcio **não reportam ao SCR (CADOC 3040)** — consórcio não é operação de crédito (Res. CMN 5.037/2022). Bases antigas revogadas: Circulares 3.394/2008 (doc. 2080) e 2.381/1993 (demonstrações 4110/4350). Contabilidade: COSIF / Padrão Contábil das Instituições Reguladas pelo BCB; administradoras sem fins lucrativos dispensadas de 4010/4016.

### Regime sancionador — Lei 13.506/2017 + Circular 3.857/2017
[NORMA VIGENTE] Penalidades (isoladas ou cumulativas): admoestação pública; **multa até R$ 2 bi ou 0,5% da receita** (reexame colegiado obrigatório acima de R$ 50 mi); proibição de prestar atividades (até 20 anos); inabilitação (até 20 anos); cassação de autorização. Instrumentos: termo de compromisso (sem confissão) e acordo administrativo em processo de supervisão (com confissão; redução de 1/3 a 2/3). Cautelares caducam se o PAS não for instaurado em 120 dias; multa cominatória até R$ 100 mil/dia (máx. 60 dias). Recurso ao CRSFN.

## 4. Camadas adjacentes

### CDC
[NORMA VIGENTE + JURISPRUDÊNCIA] Relação de consumo plena. Cláusulas reputadas abusivas em juízo: retenção integral de valores do desistente; cláusula penal sem prova de prejuízo ao grupo; exclusão de correção monetária na restituição. **Art. 34**: responsabilidade **solidária** da administradora por atos de representantes autônomos/prepostos. Práticas vedadas na venda: promessa de contemplação imediata; oferta de cota comum como "contemplada".

### Histórico normativo
[NORMA REVOGADA] Decreto 70.951/1972 (base na Lei 5.768/1971) fixava limites de taxa de administração (arts. 39 e 42 — 10% e 12%); superado pela Lei 8.177/1991 (competência ao BCB) — fundamento histórico da Súmula 538. Citar apenas como contexto.

### Tributação
- Consórcio **não é operação de crédito**: não incide IOF sobre a carta nem juros remuneratórios (diferencial frente a financiamento).
- Taxa de administração = receita de serviço da administradora: PIS/COFINS e, conforme tese municipal, ISS.
- Reforma Tributária (EC 132/2023): IBS/CBS substituem PIS/COFINS/ISS gradualmente até 2033; consórcio listado entre os serviços financeiros do **regime específico**; transição/testes a partir de 2026-2027. Acompanhar regulamentação.

### Superendividamento — Lei 14.181/2021
[NORMA VIGENTE] Capítulo VI-A do CDC (art. 54-A e ss.): crédito responsável, mínimo existencial (Decreto 11.150/2022), repactuação judicial/extrajudicial. Dívidas de consórcio integram o conceito de dívida de consumo (art. 54-A, §2º) e podem entrar em planos de repactuação (exceto luxo de alto valor e má-fé).

### LGPD
Aplicável ao tratamento de dados de consorciados (KYC, capacidade de pagamento, cadastros de ativos e excluídos), articulada com retenção documental da Res. 285 e da Circ. 3.978.

### Autorregulação ABAC
[PRÁTICA DE MERCADO] Código de Conduta e Ética (Conselho de Conduta; penas de censura privada/pública e exclusão); estatísticas mensais do Sistema; certificação profissional **PCA-10** (50 questões, validade 3 anos). Estatísticas ABAC são estimativas da entidade — o ranking oficial é o do BCB.

## 5. Jurisprudência (STJ)

- **Tema repetitivo 312** (REsp 1.119.300/RS, 2ª Seção, j. 14/04/2010): restituição ao desistente/excluído devida, **mas não de imediato — em até 30 dias a contar do encerramento do grupo** (ou da contemplação da cota do excluído, termo alternativo). Correção monetária desde cada desembolso (Súmula 35/STJ); juros de mora a partir do 31º dia. Subsiste sob a Lei 11.795. Correlato: Tema 332/STF.
- **Súmula 538/STJ** (2015, origem REsp 1.114.606/PR repetitivo): liberdade de fixação da taxa de administração, mesmo acima de 10%. Retenção, porém, proporcional ao serviço prestado, sob pena de enriquecimento ilícito.
- **Súmula 479/STJ**: responsabilidade objetiva por **fortuito interno** (fraudes e delitos de terceiros no âmbito das operações); administradora equiparada a instituição financeira (Lei 7.492/86, art. 1º, p.u.).
- **"Golpe da carta contemplada"** [JURISPRUDÊNCIA DIVERGENTE]: com vínculo do vendedor à administradora → responsabilidade solidária (art. 34 CDC) e devolução **integral e imediata** por vício de consentimento (arts. 138/171 CC), afastando o Tema 312; sem vínculo (estelionatário usa apenas o nome) → parte da jurisprudência reconhece ilegitimidade passiva. O ponto decisivo do caso concreto é a **prova do vínculo**.
- **Outros**: cláusula penal exige prova de prejuízo ao grupo; taxa de adesão admitida como remuneração de intermediação; seguro prestamista dedutível da restituição quando efetivamente contratado.

## 6. Prática de mercado

- **Operação típica**: AGO mensal; sorteio vinculado à Loteria Federal; lances após o sorteio da mesma AGO. Tipos: livre (competitivo, comumente 30-50% da carta), fixo, embutido, com FGTS (imóveis).
- **Mercado secundário**: cessão de cota contemplada com anuência e análise da administradora; atenção redobrada a fraudes (seção 5).
- **Inadimplência e encerramento**: exclusão com direito a concorrer ao sorteio por crédito parcial; retomada e leilão do bem alienado fiduciariamente; encerramento com rateio de sobras/resíduos e do saldo do fundo de reserva, inclusive a desistentes.
- **Players**: ligados a bancos (BB, Bradesco, Itaú, Caixa, Santander, Sicoob, Sicredi), a montadoras/varejo (Honda, Yamaha, VW, Magalu) e independentes (Embracon, Rodobens, Ademicon, HS, Canopus, Porto). Verificação de autorização: lista de instituições em funcionamento do BCB; ranking trimestral do BCB.
- **Dimensão (ABAC, dez/2025)** [PRÁTICA DE MERCADO/estimativa]: 12,76 mi de participantes ativos (+13,8% a/a); R$ 500,27 bi em créditos comercializados em 2025 (+32,1%); 1,77 mi de contemplados (R$ 123,16 bi); tíquete médio R$ 86,74 mil; ativos administrados ~R$ 719 bi (dez/2024; ~6,1% do PIB).

## 7. Pontos em aberto `[A CONFIRMAR]`

1. **Res. BCB 517/2025 × Res. BCB 234/2022**: fontes secundárias indicam revogação da 234 pela 517, mas a 517 exclui administradoras do escopo de apuração de capital — confirmar alcance no texto consolidado do BCB antes de afirmar.
2. **CADOCs 9800/9810**: vinculação numérica desses códigos às administradoras não confirmada em fonte primária; a obrigação substantiva de PLD/FT está confirmada (Circ. 3.978).
3. **Limite SFH para FGTS** (R$ 1,5 mi): sujeito a atualização por Resolução CMN — verificar valor vigente na data da operação.
4. **Golpe da carta contemplada sem vínculo**: sem tese repetitiva pacificadora; tratar como divergência.
5. Qualquer norma editada **após junho/2026** não está refletida aqui — recomendar consulta ao texto consolidado do BCB.

## 8. Como responder consultas típicas

- **"Quando o desistente recebe de volta?"** → Tema 312 + correção/juros + exceção por vício de consentimento. Classificar: jurisprudência consolidada.
- **"A taxa de administração de 25% é abusiva?"** → Súmula 538 (liberdade de fixação) + dever de proporcionalidade na retenção + análise CDC caso a caso.
- **"Quais reportes a administradora deve ao Bacen?"** → Tabela da seção 3; alertar que SCR/3040 não se aplica.
- **"Posso usar FGTS no lance?"** → Sim, em imóveis, com os requisitos da seção 2; sinalizar `[A CONFIRMAR]` o limite SFH vigente.
- **"Comprei uma carta contemplada e era golpe."** → Seção 5 (divergência); ponto decisivo é o vínculo do vendedor; recomendar advogado.
- Em **modelagem de sistemas/processos** (regras de negócio, requisitos), citar a base normativa de cada regra pelo número/artigo e classificar a natureza (norma/jurisprudência/prática), nunca embutindo citação não verificada.
