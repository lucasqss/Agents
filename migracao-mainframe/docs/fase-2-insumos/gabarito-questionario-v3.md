# Entendimento atual (gabarito — não mostrar durante a entrevista)

O que a v3 assume hoje para cada pergunta da pauta, com a decisão de origem. Perguntas sem entrada aqui são lacunas: a v3 ainda não tem posição. Compare depois que o negócio devolver o questionário preenchido e marque cada pergunta como **confirma**, **diverge** ou **novo**; divergências viram decisões novas (DV3-nn) ou mudanças nos diagramas. Perguntas com subitens a), b), c) mantêm o número: a entrada vale para o conjunto. Este arquivo não vai para o negócio. A versão enxuta mostra a referência (ex.: ref. TR-06) de cada pergunta: use-a para achar a entrada aqui.

Referências: DE-nn (v1, `docs/modelos/estados/decisoes.md`), DV-nn (v2, `docs/v2/decisoes-v2.md`), DV3-nn (v3, `docs/v3/decisoes-v3.md`).

## Transversal

| Pergunta | Entendimento atual | Origem |
| --- | --- | --- |
| TR-01 | Começa depois da confirmação da contemplação e da decisão de usar o crédito; a fiança, quando exigida, já foi informada | visão de negócio v3 |
| TR-02 | Termina quando todos os pagamentos foram confirmados e a garantia e os recursos externos foram concluídos | transições v3 |
| TR-03 | Fora: crédito em espécie após 180 dias, devolução de sobra, baixa da garantia, encerramento do grupo. Despesas até 10%: sem posição | DE-01 |
| TR-04 | Ver `cobertura.md` | DV3-14 a DV3-24 |
| TR-05 | O canal é atributo; o ator é sempre o consorciado, mesmo quando a agência abre | DE-08 |
| TR-06 | Não: cota exclusiva, um processo ativo por vez (ou plano de obra em execução) | DV-08, DV3-12 |
| TR-07 | Sim, várias cotas do mesmo segmento | modelo de domínio v3 |
| TR-08 | A cota volta livre com o saldo e pode ser usada em novos processos até o saldo acabar | DV3-16 |
| TR-09 | Fora do processo; prazo contratual a confirmar | DV3-16 |
| TR-10 | Presa ao confirmar os dados (fim do preenchimento); solta em qualquer desfecho; no plano de obra, até a última etapa | DE-02, DV3-03 |
| TR-11 | Cota em dia é pré-requisito do pagamento, não do andamento | DV-13 |
| TR-13 | Sim, N itens sem estado próprio | DV3-10, DV3-11 |
| TR-14 | Uma contraparte principal por processo; no ressarcimento a contraparte é o consorciado e os itens podem vir de vendedores diferentes; pagamentos acessórios: IQ e FGTS | DV3-10 |
| TR-15 | Enquadramento por segmento (catálogo a confirmar); muda documentos, critérios, limites e passos, não estados | DV3-25, DV3-27 |
| TR-16 | Condição: novo, usado ou não se aplica (terreno, rebanho, serviço); campo do processo | DV3-26 |
| TR-17 | Não: todos os itens com o enquadramento e a condição do processo | DV3-25, DV3-26 |
| TR-19 | Combinação sem modelo de processo não pode ser criada; barrada ao confirmar os dados | DV3-27 |
| TR-20 | Uso é atributo do item, fora da classificação; serve a FGTS e seguro DFI | DV3-28 |
| TR-21 | Não: cotas e itens do mesmo segmento | DV3-22 |
| TR-22 | Diligência ou proposta de alteração que retira o item; sem reprovação parcial | DV3-11 |
| TR-23 | Vendedor/fornecedor/prestador/credor, consorciado (ressarcimento, obra, reforma), IQ | DV3-10, DV3-15 |
| TR-24 | Livre até confirmar os dados; depois só por proposta de alteração | DE-02, DV-10 |
| TR-25 | Critérios do segmento impedem confirmar (ex.: eletro usado, serviço sem fiança, prestador PF) | DE-09 |
| TR-26 | Expira por prazo no preenchimento e na documentação (padrão 30 dias, configurável); expirado ≠ cancelado | DE-04, DV-14 |
| TR-27 | O modelo de processo marca os documentos dispensáveis; o documento nasce dispensado | DV-15 |
| TR-28 | O consorciado envia todos os documentos, inclusive laudo e propostas de seguro | DV-03, DV-05 |
| TR-29 | Certidões com até 60 dias são conferidas no pagamento | DV-13 |
| TR-30 | Fila; qualquer analista assume | DV3-08 |
| TR-31 | O mesmo analista do início ao fim do processo; a pendência volta direto para ele | DV-04, DV3-08 |
| TR-32 | Um analista só; parecer jurídico faz parte da análise; sem subetapas | DE-15 |
| TR-33 | Laudo é documento enviado pelo consorciado; desfavorável → reprovação | DV-03, DE-14 |
| TR-34 | Sem prazo automático e sem limite de rodadas; sem resposta, o back-office reprova; o consorciado só corrige o que foi apontado | DV-14 |
| TR-35 | O analista reprova, com motivo; sem recurso | transições v3 |
| TR-36 | Sim, sempre: proposta de alteração com aceite do consorciado, aplicada por inteiro. Recusa do cliente: o back-office faz nova proposta; impasse pode levar ao cancelamento | DV-10 |
| TR-37 | Pelo back-office, via proposta de alteração | DV-10 |
| TR-38 | Por pagamento, regra parametrizada (valor, segmento, modalidade, tipo de beneficiário), um nível | DV-02 |
| TR-39 | Recusa do aprovador abre proposta de alteração | DV-02 |
| TR-40 | A alçada é por pagamento; o IQ é pago antes do registro da nova garantia | DV-02, DE-16 |
| TR-41 | Ordem definida no modelo de processo, por pré-requisitos (ex.: IQ → garantia → vendedor) | DV-02, DE-19 |
| TR-42 | Cota em dia, certidões até 60 dias, conta de titularidade, garantia registrada, recurso externo liberado; o pagamento espera até cumprir | DV-13 |
| TR-45 | O back-office corrige e cria um novo pagamento que aponta para o devolvido; o consorciado não participa | DV-11 |
| TR-46 | Definido por passo no modelo (sistema ou back-office) | DV3-18 |
| TR-47 | Por passo: sistema (ex.: gravame) ou back-office; fora do sistema, o back-office registra o andamento | DV-06, DV3-18 |
| TR-48 | Exigência que muda dados → proposta de alteração; exigência de documentos → diligência e nova análise | garantia v3 |
| TR-49 | Sem pagamento confirmado: reprova. Com pagamento confirmado: exceção manual, sem reprovação | DV3-17 |
| TR-50 | Um passo por instrumento de registro necessário | DV3-13 |
| TR-52 | Recurso externo: back-office solicita e acompanha; pagamento espera a liberação; negado → proposta de alteração ou cancelamento | DV-09 |
| TR-55 | Sozinho até enviar os documentos; depois, pede ao back-office | DE-26 |
| TR-56 | 1º pagamento confirmado, em todas as modalidades | DV3-17 |
| TR-57 | Processo: encerrado, reprovado, cancelado, expirado. Plano de obra: concluído, desfeito, interrompido | DV-07, DV3-06, DV3-07 |
| TR-59 | Propostas de MIP e DFI são documentos da análise | DV-05 |
| TR-60 | O back-office decide: dispensa, outra apólice ou reprovação | DV3-21 |
| TR-61 | Executor por passo no modelo; falha da automação cai para o back-office | DV3-18 |
| TR-62 | Muda regras e valores, não estados | DE-43 |

Sem posição: TR-12, TR-18 (mudança de enquadramento ou condição depois do envio), TR-43, TR-44, TR-51, TR-53, TR-54, TR-58, TR-63, TR-64, TR-65.

## Combinações

Seção **Enquadramento e condição**, presente em quase todas as pautas: as listas são o catálogo inicial, a confirmar (DV3-25, DV3-26); enquadramento e condição mudam documentos, critérios de entrada, limites e passos da liquidação, não estados (DV3-27); itens de enquadramentos ou condições diferentes vão para pedidos separados (DV3-25, DV3-26); o uso do imóvel é atributo do item (DV3-28).

| Pergunta | Entendimento atual | Origem |
| --- | --- | --- |
| IMV-01-03 | Mesmo caminho; variações só na configuração do modelo | DE-43, cobertura |
| IMV-01-07 | Mesmo pedido (mesmo vendedor e instrumento) | DV3-10 |
| IMV-01-08 | Pedidos separados | DV3-10, DV3-12 |
| IMV-01-12 | Paga IQ → termo de quitação aprovado → registro → vendedor | DE-16, DV3-19 |
| IMV-01-15 | Sim, vendedor só após a garantia | DE-19 |
| IMV-01-16 | Sim, a pedido, pelo back-office, enquanto nenhum pagamento foi confirmado | DE-28, DV3-17 |
| IMV-01-17 | Exceção manual, sem reprovação | DV3-17 |
| IMV-03-06 a IMV-03-08 | Não obrigatório; separado em aquisição de terreno + construção com o saldo | DV3-14, DV3-16 |
| IMV-04-07 | Terreno do consorciado (inferência) | DV3-14 |
| IMV-04-08 | Percentuais do modelo de processo (ex.: 50/40/10) | DV3-03 |
| IMV-04-10 | Travados quando a 1ª liberação é encerrada; depois só por proposta de alteração | DV3-05 |
| IMV-04-12 | Pedido novo por etapa; qualquer analista | DV3-02, DV3-08 |
| IMV-04-13 | Sempre o consorciado | DV3-15 |
| IMV-04-14 | O consorciado contrata e envia o laudo | DE-39 |
| IMV-04-15 | Em ordem, uma de cada vez | DV3-03 |
| IMV-04-16 | Sim, a mesma etapa pode ser pedida de novo | DV3-06 |
| IMV-04-17 | Plano concluído exige a obra averbada | transições v3 |
| IMV-04-18 | Registrada na 1ª liberação; as seguintes não têm garantia | DV3-04 |
| IMV-04-19 | Presas até a última etapa | DV3-03 |
| IMV-04-22 | Back-office decide, sem prazo automático; cotas livres com o saldo; garantia continua | DV3-23 |
| IMV-04-23 | Plano interrompido | DV3-07, DV3-23 |
| IMV-04-24 | Plano desfeito; cotas livres | DV3-06 |
| IMV-05-06 | Sim, plano de obra | DV3-02 |
| IMV-05-07 a IMV-05-09 | Processo único sem plano; laudo de conclusão como documento; paga o consorciado | DV3-20 |
| IMV-06-05 | Comprovante com data ≥ contemplação | DE-31 |
| IMV-06-09 | Mesmo caminho da aquisição, muda quem recebe | DE-31 |
| IMV-06-10 | Sim | cobertura |
| IMV-07-08 | Paga credor → termo de quitação → registro | DE-29, DV3-19 |
| IMV-07-10 | Exceção manual | DV3-17 |
| VCL-01-10 | Gravame automático, com queda para o back-office | DV3-18 |
| VCL-01-11 | Depois do gravame | DE-19 |
| MOV-01-07 | Paga agente → termo/baixa → novo gravame | DV3-19 |
| BEM-01-08 | Depois do registro do instrumento | DE-19 |
| BEM-05-05 | Mesma loja: um pedido; lojas diferentes: pedidos separados | DV3-10 |
| BEM-06-05 | Só se tiverem o mesmo enquadramento e condição (ex.: ambos bens de consumo novos) | DV3-25, DV3-26 |
| BEM-06-06 | Sim, um pedido | DV3-10 |
| BEM-06-09 | Os outros seguem; o item é retirado por proposta | DV3-11 |
| SRV-01-05 | Na confirmação da contemplação | DE-23 |
| SRV-01-06 | Prestador pessoa jurídica | DE-09 |
| SRV-01-09 | Sim, automático pela regra de alçada | DE-23, DV-02 |

Sem posição: demais perguntas das combinações, em especial imv-08 (substituição de garantia), imv-09 (móvel com imóvel em garantia), bem-02 (registro de embarcação e aeronave), bem-03 (laudo da energia solar depois do pagamento), bem-07 (boleto vencido e loja que cancela) e srv-02 (turismo).
