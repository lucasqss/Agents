# Visão de negócio: como funciona o pagamento do consórcio

Este texto explica, sem diagramas, o caminho de um pedido de uso do crédito, do momento em que o consorciado contemplado decide usar a carta até o dinheiro chegar a quem deve receber. Os diagramas estão em [`diagramas/`](diagramas/) e as decisões em [`decisoes-v3.md`](decisoes-v3.md).

## Onde o processo começa e termina

O processo começa depois que o consorciado confirmou a contemplação e decidiu usar o crédito. Se o grupo exige fiador, ele já foi informado nesse momento.

O processo termina quando todos os beneficiários receberam o dinheiro. A baixa da garantia, o crédito em espécie depois de 180 dias, a devolução de sobra e o encerramento do grupo não fazem parte deste processo.

## O caminho em linhas gerais

1. **Preenchimento:** o consorciado informa os dados do pedido e do bem (endereço do imóvel, chassi do veículo, cotas usadas, fontes de recurso). Enquanto isso, pode alterar o que quiser e também desistir. Se abandonar, o pedido expira (padrão 30 dias).
2. **Confirmação:** quando o consorciado confirma, os dados ficam travados e as **cotas ficam reservadas para este pedido**. Os critérios do segmento são conferidos aqui: por exemplo, eletrodoméstico usado é recusado e serviço exige fiança confirmada e prestador pessoa jurídica.
3. **Envio dos documentos:** o consorciado envia os documentos exigidos para o seu segmento e modalidade, inclusive o **laudo de avaliação do bem** e, no imóvel, as **propostas de seguro (MIP e DFI)**; se a seguradora recusar, o back-office decide se dispensa o seguro. Correntista com cadastro atualizado é dispensado de alguns documentos. Se não enviar, o pedido expira.
4. **Fila de análise:** o pedido aguarda um analista do back-office; qualquer analista pode assumir.
5. **Análise:** um analista assume o pedido e só ele trabalha nele. Ao final, ele aprova, reprova ou aponta pendências.
6. **Pendências (diligência):** se faltar algo ou um documento tiver problema, o pedido volta ao consorciado. Ele só pode corrigir os itens apontados, e o pedido **volta direto para o mesmo analista**. Se o consorciado não responder, o back-office reprova.
7. **Liquidação:** com o pedido aprovado, são feitos os pagamentos e, quando necessário, o registro da garantia e a liberação de recursos externos (como o FGTS).
8. **Encerramento:** quando todos os passos da liquidação terminam, o pedido é **encerrado**.

Além de encerrado, o pedido pode terminar **reprovado** (o back-office conclui que não pode seguir), **cancelado** (desistência do consorciado) ou **expirado** (abandono antes de enviar os documentos).

## Um pedido, vários bens

Cada pedido é **uma negociação**: o consorciado compra de um vendedor (ou contrata um prestador) e esse vendedor recebe. A negociação pode ter vários itens, como um apartamento e a vaga de garagem com matrícula própria, ou vários produtos da mesma nota fiscal.

No **ressarcimento**, quem recebe é o próprio consorciado. Aí um único pedido pode juntar vários itens comprados em lojas diferentes, cada um com sua nota e seu comprovante: por exemplo, vários eletrodomésticos.

A cota fica dedicada a um pedido por vez. Para comprar de vendedores diferentes, o consorciado faz um pedido depois do outro, ou compra antes e pede o ressarcimento. Quando um pedido termina, a cota fica livre com o crédito que sobrou. Os itens de um pedido são todos do segmento da cota e do mesmo **enquadramento** e **condição** do pedido: por exemplo, só imóvel residencial urbano, ou só automóveis usados. Se um item do pedido tiver problema, o back-office aponta a pendência ou propõe retirá-lo; o restante segue.

## A obra: um pedido por liberação

Na construção e na reforma com ampliação, o crédito é liberado em etapas, sempre na conta do consorciado. Quem quer comprar um terreno e construir faz dois pedidos: a compra do terreno e, depois, a construção, com o saldo da mesma cota. A reforma simples é um pedido só, pago depois do laudo de conclusão.

Na obra em etapas, o crédito é liberado (por exemplo, 50%, 40% e 10%). **Cada liberação é um pedido novo**, como já acontece hoje: entra na fila, qualquer analista assume e ele tem seu próprio desfecho.

O que liga as liberações é o **plano de obra**, criado com o primeiro pedido:

- mantém as cotas reservadas até a última liberação;
- guarda o valor total, os percentuais de cada etapa e o saldo a liberar;
- só permite pedir a próxima etapa depois que a anterior foi paga, uma de cada vez;
- registra a garantia, feita uma vez, na primeira liberação.

A **primeira liberação** é completa: todos os documentos, análise jurídica, laudo de avaliação, seguros, registro da garantia e, se houver, pagamento do credor anterior. Os valores de cada etapa ficam travados quando ela é paga. As **liberações seguintes** são simples: o consorciado envia o laudo da etapa, o back-office analisa e a parcela é paga.

Se uma liberação seguinte for reprovada, cancelada ou expirar, só aquele pedido termina; o consorciado pode pedir a mesma etapa de novo. Se a primeira liberação não for adiante, o plano é desfeito e as cotas ficam livres. Se a obra parar com parte já liberada, o back-office registra a **interrupção** do plano: as cotas ficam livres com o saldo e a garantia continua registrada.

## Como funcionam os pagamentos

Cada beneficiário tem seu próprio pagamento, que anda de forma independente. Um mesmo pedido pode ter vários pagamentos.

Alguns pagamentos precisam esperar outra coisa acontecer antes. O exemplo mais comum é a compra de um imóvel ainda financiado em outro banco:

1. Primeiro, paga-se o banco que financiou o imóvel, para quitar a dívida antiga.
2. Depois, registra-se a nossa garantia sobre o imóvel.
3. Só então o vendedor recebe.

Antes de sair, cada pagamento confere suas condições (garantia registrada, recurso externo liberado, cotas em dia, certidões válidas) e passa por uma **regra de alçada** configurável, que considera valor, segmento, modalidade e tipo de beneficiário. Dependendo do resultado, o pagamento sai automaticamente ou precisa da aprovação de alguém com alçada.

Se o aprovador recusar, o back-office propõe um ajuste e o consorciado precisa aceitar. Depois do aceite, o pagamento passa de novo pela regra de alçada, porque o valor pode ter mudado.

Depois de liberado, o pagamento é enviado ao banco. Se o banco devolver, por exemplo por dados bancários errados, o back-office corrige e **cria um novo pagamento**, que aponta para o devolvido; assim fica o histórico de tudo o que foi efetivado e devolvido. O consorciado não participa dessa correção.

## Como funciona o registro da garantia

Quando o segmento exige garantia real (imóvel, veículo, demais bens móveis), ela precisa ser registrada antes de certos pagamentos. No imóvel, o registro é feito em cartório; no veículo, no Detran. Serviço usa garantia pessoal (fiador), já informada na contemplação, sem registro.

A emissão do contrato, as assinaturas e o registro podem ser automáticos (como o gravame do veículo) ou feitos fora do sistema, com o back-office atualizando o andamento; o caminho é o mesmo. Se o imóvel tinha alienação a outro banco, o registro só começa com o termo de quitação aprovado. O cartório pode devolver o contrato com exigências:

1. Se a exigência muda algum dado do pedido, o back-office propõe o ajuste e o consorciado precisa aceitar.
2. Se a exigência pede novos documentos, o consorciado os envia.
3. O back-office sempre analisa os novos documentos antes de reenviar ao cartório.
4. Quando o cartório aceita, a garantia fica registrada e os pagamentos que dependiam dela podem sair.

Se a exigência não tiver solução, o back-office reprova o pedido, desde que nenhum dinheiro tenha saído. Se já houve pagamento, o caso vira exceção tratada pelo back-office.

## Recursos externos (FGTS)

Quando parte do pagamento vem do FGTS, o back-office solicita o recurso à Caixa, acompanha exigências e registra a liberação. O pagamento correspondente só sai depois da liberação. Se o recurso for negado, o back-office propõe trocar a fonte de recurso ou o processo é cancelado.

## Quando o back-office precisa mudar dados

Depois da confirmação, o consorciado não altera mais os dados do pedido. Quando o back-office precisa mudar algo (um valor, um beneficiário, um endereço, as cotas usadas), ele faz uma **proposta de mudança**.

Nada muda até o consorciado aceitar. Se ele recusar, precisa dizer o motivo, e o back-office faz uma nova proposta. Se o impasse não se resolver, o back-office pode cancelar o processo. O sistema guarda o histórico de todas as propostas, inclusive as recusadas.

## Quem pode cancelar

1. O consorciado pode desistir sozinho enquanto preenche os dados ou antes de enviar os documentos.
2. Depois disso, só o back-office cancela, a pedido do consorciado.
3. Depois do primeiro pagamento confirmado, o processo não pode mais ser cancelado nem reprovado.

## O que muda de um produto para outro

O caminho é o mesmo para imóvel, bens móveis e serviços, em qualquer modalidade (aquisição, construção, reforma, ressarcimento, quitação de financiamento). O que muda é a configuração de cada combinação, no **modelo de processo**. A combinação é dada por quatro informações do pedido: segmento, modalidade, **enquadramento** (por exemplo residencial urbano, terreno, rural, automóvel, embarcação, turismo) e **condição** (novo, usado ou não se aplica). Cada combinação define:

- se há plano de obra, com quantas etapas e quais percentuais;
- quem executa cada passo: o sistema ou o back-office;
- quais documentos cada modalidade exige (a liberação de etapa exige só o laudo), quem envia cada um e quais são dispensáveis para correntista;
- se há garantia e onde ela é registrada;
- quem são os beneficiários e em que ordem recebem;
- as regras de alçada;
- os prazos.
