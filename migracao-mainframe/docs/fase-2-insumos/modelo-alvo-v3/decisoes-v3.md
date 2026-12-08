# Decisões da v3

A v3 parte da v2 (`docs/v2/`, decisões DV-01 a DV-15) e muda **um ponto**: como a obra é modelada. Hoje, na operação manual, cada liberação da obra é **um pedido novo**, que cai para um analista aleatório. A v3 espelha isso. Tudo o que não está aqui continua valendo como na v2.

- **DV3-01** — O processo de pagamento é **um ciclo só**: criação → documentos → análise → liquidação → encerrado. O nível "fase" deixa de existir. Substitui DV-01 da v2 (Processo > Fase > Liquidação).
- **DV3-02** — Construção e reforma com ampliação usam um agregado acima dos processos: o **Plano de obra**. Cada liberação da obra é **um processo independente**, com fila, analista, prazos e desfecho próprios. (Aquisição + obra deixou de ser modalidade: DV3-14.)
- **DV3-03** — O Plano de obra guarda o que atravessa as etapas: **reserva das cotas** até a última liberação; valor total, **percentuais** das etapas (do modelo de processo) e **saldo**; **próxima etapa permitida** (uma por vez, em ordem); **garantia** registrada na 1ª liberação; **interrupção** da obra.
- **DV3-04** — A **1ª liberação** é um processo completo (todos os documentos, parecer jurídico, laudo de avaliação, seguros, garantia, credor anterior). As **liberações seguintes** são uma modalidade própria e leve, "liberação de etapa": laudo da etapa e pagamento; a garantia já está registrada no plano.
- **DV3-05** — Os valores das etapas são **travados quando a 1ª liberação é encerrada** (percentuais do modelo aplicados ao valor liberável validado na análise). Mudança depois disso só por proposta de alteração. Substitui "fases e valores definidos na criação" da v2.
- **DV3-06** — Reprovação, cancelamento ou expiração de uma liberação **afeta só aquele processo**. Na 1ª liberação, o plano é **desfeito** (nada liberado, cotas soltas). Nas seguintes, o plano continua em execução e a mesma etapa pode ser pedida de novo.
- **DV3-07** — A obra interrompida (parada ou desistência com parte já liberada) é um desfecho do **plano**, `INTERROMPIDO`, decidido pelo backoffice. Regras da interrupção: DV3-23. Resolve o "desfecho parcial" que a v2 não tinha.
- **DV3-08** — Distribuição: **qualquer analista** assume cada liberação da fila; o reenvio após diligência volta ao mesmo analista **dentro do mesmo processo** (DV-04 continua valendo).
- **DV3-09** — Fora da obra (compra, ressarcimento, quitação, serviço), o processo é usado sozinho, sem plano; a reserva das cotas fica no próprio processo.

## Um pedido, vários bens

- **DV3-10** — O processo é **uma negociação com uma contraparte principal**, com **N itens**:
  - aquisição, quitação e serviço: um vendedor, fornecedor, prestador ou credor e um instrumento (contrato ou nota fiscal), com vários itens da mesma compra (ex.: apartamento + vaga de garagem com matrícula própria; vários itens da mesma nota);
  - ressarcimento: a contraparte é o **próprio consorciado**, e os itens podem vir de vendedores diferentes, cada um com sua nota e seu comprovante (ex.: vários eletrodomésticos comprados em lojas diferentes).
  Pagamentos acessórios continuam possíveis (interveniente quitante, FGTS).
- **DV3-11** — **Itens não têm estado próprio**. A análise é do processo inteiro; problema num item se resolve por diligência ou por proposta de alteração que o retira. Não existe reprovação parcial.
- **DV3-12** — A **cota continua exclusiva** (mantém DV-08): uma cota está em um processo ativo por vez (ou num plano de obra em execução). Compras de vendedores diferentes são processos em sequência, ou compra prévia seguida de ressarcimento.
- **DV3-13** — Garantia: um passo de garantia por instrumento de registro necessário (ex.: uma alienação cobrindo apartamento e vaga na mesma matrícula de cartório; um gravame por veículo). Todos são passos da liquidação, sem estado por item.

## Revisão de cobertura (todos os segmentos)

- **DV3-14** — **Aquisição + obra deixa de ser modalidade.** Não há lei que obrigue a compra do terreno junto da obra; o pagamento simultâneo é regra operacional `[PORTAL-BB]`. O consorciado faz uma **aquisição de terreno** comum (processo sem plano, contraparte: vendedor) e depois uma **construção** no terreno que é dele (com Plano de obra), usando o saldo da mesma cota (DV3-16). Validar com o negócio a mudança em relação ao portal **[A CONFIRMAR]**.
- **DV3-15** — Na construção, na reforma e nas etapas da obra, a contraparte principal é **sempre o consorciado** (conta de livre movimentação, `[CONTRATO-BB cl. 26.2]`).
- **DV3-16** — **Saldo da cota.** Ao encerrar o processo, a cota volta a ficar livre com o crédito restante e pode entrar em novo processo, quantas vezes for preciso, até o saldo acabar. Plano desfeito ou interrompido também libera as cotas com o saldo. Saldo = crédito da cota − valores usados em processos encerrados. Quando a sobra vira devolução fica fora do processo **[A CONFIRMAR prazo contratual]**. Complementa DV3-12.
- **DV3-17** — **Depois do 1º pagamento confirmado** não há reprovação nem cancelamento, em nenhuma modalidade (inclusive quando o primeiro é ao credor anterior). Se um passo seguinte não tiver solução (ex.: garantia), o processo fica em liquidação com o passo bloqueado e o back-office trata a exceção fora da máquina (retoma DE-20 da v1). Resolve o ponto de não cancelamento.
- **DV3-18** — **Executor por passo.** Os estados são os mesmos para todos; o modelo de processo diz, por segmento e modalidade, se cada passo (registro da garantia, envio do pagamento, conferência de pré-requisitos) é feito pelo **sistema** ou pelo **back-office**. Falha da automação cai para o back-office no mesmo estado. Ex.: gravame do veículo automático, cartório manual. Substitui DV-06 na parte "sempre fora do sistema".
- **DV3-19** — O **termo de quitação** da alienação anterior é documento do passo de garantia; a garantia só entra em registro com ele aprovado. Sem estado novo (substitui DE-29 da v1).
- **DV3-20** — **Reforma simples** (sem ampliação, liberação única): processo único **sem plano**; o laudo de conclusão é documento da análise e o pagamento vai ao consorciado.
- **DV3-21** — **Seguro recusado:** o back-office decide. Pode **dispensar** o seguro (o documento passa a Dispensado, com motivo e autor), diligenciar outra apólice ou reprovar. Regras de dispensa **[A CONFIRMAR]**.
- **DV3-22** — Todos os itens do processo são do **mesmo segmento** (o da cota). *(Parte "finalidades diferentes aceitas" substituída por DV3-25: os itens têm o mesmo enquadramento e a mesma condição.)*
- **DV3-23** — **Interrupção da obra:** decidida pelo back-office, sem prazo automático. Ao interromper, as cotas ficam livres com o saldo e a garantia continua registrada. Prazos contratuais da obra **[A CONFIRMAR]**.
- **DV3-24** — O documento pode referenciar um **item** do processo (nota e comprovante de cada item no ressarcimento).

## Enquadramento e condição

- **DV3-25** — Nova variável do processo, **enquadramento**: o que é o objeto dentro do segmento, com nome genérico para todos os segmentos. Catálogo por segmento, versionado no modelo de processo. Exemplos **[A CONFIRMAR com o negócio]**: imóvel — residencial urbano, comercial urbano, misto urbano, terreno urbano, rural; veículo — automóvel, moto, pesado; bens móveis — máquina agrícola, máquina industrial, off-road, embarcação, aeronave, energia solar, rebanho, bens de consumo (classe II); serviços — serviços diversos, turismo. **Todos os itens do processo têm o enquadramento do processo**; para outro enquadramento, outro processo. Substitui a parte de DV3-22 que aceitava finalidades diferentes.
- **DV3-26** — Segunda variável do processo, **condição**: novo, usado ou não se aplica (terreno, rebanho, serviço). Todos os itens têm a mesma condição. Um veículo novo e um usado são processos diferentes.
- **DV3-27** — O modelo de processo passa a ser escolhido por **segmento × modalidade × enquadramento × condição**. Essas variáveis mudam documentos, critérios de entrada, limites e passos da liquidação (ex.: FGTS, tipo de registro da garantia), **não os estados**. Combinações não permitidas (ex.: off-road usado, energia solar usada) simplesmente não têm modelo.
- **DV3-28** — O **uso** do imóvel (moradia, investimento) é atributo do item, fora da chave; serve às regras (FGTS, seguro DFI).
