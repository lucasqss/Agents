# Transições e guardas (v3)

Cada transição só acontece se quem age tem permissão e se as guardas, que validam a consistência estrutural dos dados persistidos, forem atendidas. O conteúdo, como valores corretos e documentos válidos, é julgado pelo back-office. Linhas marcadas com (DV-nn) diferem dos artefatos de origem; ver `docs/v2/decisoes-v2.md` e [`decisoes-v3.md`](decisoes-v3.md) (DV3-nn).

## Processo

| De | Para | Quem age | Guardas |
| --- | --- | --- | --- |
| Início | Em criação | Consorciado | Cota contemplada, com saldo, sem outro processo ativo (cota exclusiva, DV3-12, DV3-16); ou próxima etapa liberada pelo Plano de obra (DV3-03) |
| Em criação | Aguardando documentação | Consorciado | Dados obrigatórios do processo, da negociação e de cada item preenchidos; uma contraparte principal (no ressarcimento, na obra e na reforma, o próprio consorciado); itens do segmento da cota, todos no enquadramento e na condição do processo (DV3-25, DV3-26); existe modelo de processo para a combinação (DV3-27); critérios do segmento atendidos; soma das fontes de recurso igual ao valor total; cotas reservadas (no processo, ou já no plano) |
| Em criação | Cancelado | Consorciado | Nenhuma |
| Em criação | Expirado | Sistema | Prazo do estado vencido (padrão 30 dias, configurável) |
| Aguardando documentação | Pendente de análise | Consorciado | Todos os documentos obrigatórios anexados (ou dispensados), incluindo os de cada pessoa do processo |
| Aguardando documentação | Cancelado | Consorciado | Nenhuma |
| Aguardando documentação | Expirado | Sistema | Prazo do estado vencido (padrão 30 dias, configurável) |
| Pendente de análise | Em análise | Analista | Processo sem outro analista atribuído |
| Em análise | Diligenciado | Analista | Ao menos um item apontado, cada um com motivo |
| Diligenciado | Em análise | Consorciado | Todos os itens apontados reenviados; volta para o mesmo analista |
| Pendente de análise, Em análise ou Diligenciado | Reprovado | Analista | Motivo registrado (inclui diligência sem resposta) |
| Pendente de análise, Em análise ou Diligenciado | Cancelado | Back-office | A pedido do consorciado; motivo registrado |
| Em análise | Em liquidação | Analista | Beneficiários definidos com valores somando o valor do processo; dados bancários de cada beneficiário; passos de liquidação criados conforme a configuração |
| Em liquidação | Encerrado | Sistema | Todos os pagamentos confirmados; garantia registrada e recursos externos liberados, quando houver; cota liberada com o saldo (DV3-16) |
| Em liquidação | Reprovado | Back-office | Exigência da garantia sem solução; motivo registrado; **nenhum pagamento confirmado** (depois disso, exceção manual, DV3-17) |
| Em liquidação | Cancelado | Back-office | A pedido do consorciado; nenhum pagamento confirmado |

## Plano de obra

| De | Para | Quem age | Guardas |
| --- | --- | --- | --- |
| Início | Aguardando primeira liberação | Consorciado | 1º processo confirmado em construção ou reforma com ampliação; etapas e percentuais do modelo; cotas reservadas no plano |
| Aguardando primeira liberação | Em execução | Sistema | 1º processo encerrado (garantia registrada); valores das etapas travados |
| Aguardando primeira liberação | Desfeito | Sistema | 1º processo reprovado, cancelado ou expirado; cotas liberadas com o saldo |
| Em execução | Em execução | Sistema | Processo de etapa encerrado e há saldo: libera a próxima etapa |
| Em execução | Em execução | Sistema | Processo de etapa reprovado, cancelado ou expirado: a mesma etapa pode ser pedida de novo |
| Em execução | Concluído | Sistema | Última etapa encerrada; saldo zero; obra averbada |
| Em execução | Interrompido | Back-office | Obra parada ou desistência; motivo registrado; sem prazo automático; cotas liberadas com o saldo; garantia continua registrada (DV3-23) |

## Pagamento

| De | Para | Quem age | Guardas |
| --- | --- | --- | --- |
| Aguardando condição | Regra de alçada | Sistema | Todos os pré-requisitos cumpridos: passos anteriores da liquidação, garantia registrada, recurso externo liberado, cotas em dia, certidões válidas (DV-13) |
| Regra de alçada | Liberado ou Aguardando aprovação | Sistema | Resultado registrado com a regra e a versão da parametrização |
| Aguardando aprovação | Liberado | Aprovador | Aprovador com alçada para o valor |
| Aguardando aprovação | Ajuste de dados | Aprovador | Motivo registrado; abre proposta de alteração |
| Ajuste de dados | Regra de alçada | Consorciado | Proposta aceita e aplicada |
| Liberado | Enviado | Back-office ou sistema | Dados bancários completos |
| Enviado | Confirmado | Back-office ou sistema | Confirmação do banco registrada |
| Enviado | Devolvido | Back-office ou sistema | Motivo da devolução registrado |
| Devolvido | Substituído | Back-office | Novo pagamento criado com os dados bancários corrigidos, apontando para este (DV-11) |

## Garantia

| De | Para | Quem age | Guardas |
| --- | --- | --- | --- |
| Aguardando contrato | Aguardando assinaturas | Back-office | Contrato anexado |
| Aguardando assinaturas | Em registro | Back-office ou sistema (DV3-18) | Contrato assinado anexado; termo de quitação da alienação anterior aprovado, quando houver (DV3-19) |
| Em registro | Exigência | Back-office | Exigência descrita e anexada |
| Exigência | Ajuste de dados | Back-office | Exigência altera dados do processo; abre proposta de alteração |
| Ajuste de dados | Diligenciado | Consorciado | Proposta aceita |
| Exigência | Diligenciado | Back-office | Itens a enviar apontados |
| Diligenciado | Análise dos novos documentos | Consorciado | Itens apontados reenviados |
| Análise dos novos documentos | Diligenciado | Analista | Ainda há item pendente |
| Análise dos novos documentos | Em registro | Analista | Nenhum item pendente |
| Em registro | Registrada | Back-office ou sistema (DV3-18) | Comprovante de registro anexado (no automático, retorno do órgão; falha cai para o back-office) |

Sem solução para a exigência, o back-office reprova o processo se nenhum pagamento foi confirmado; caso contrário, trata como exceção (DV3-17). Na liberação de etapa da obra não há garantia: ela foi registrada na 1ª liberação e fica no plano.

## Recurso externo (ex. FGTS)

| De | Para | Quem age | Guardas |
| --- | --- | --- | --- |
| Aguardando solicitação | Em análise no órgão | Back-office | Data e número da solicitação registrados |
| Em análise no órgão | Exigência | Back-office | Exigência descrita |
| Exigência | Em análise no órgão | Back-office | Itens atendidos, com diligência e análise quando envolver documentos |
| Em análise no órgão | Liberado | Back-office | Comprovante de liberação anexado |
| Em análise no órgão | Negado | Back-office | Motivo registrado; abre proposta de alteração ou cancelamento |

## Documento

| De | Para | Quem age | Guardas |
| --- | --- | --- | --- |
| Início | Exigido | Sistema | Exigido pelo modelo de processo para o processo, a garantia ou o recurso externo |
| Início | Dispensado | Sistema | Documento dispensável no modelo e participante correntista com cadastro atualizado (DV-15) |
| Exigido | Enviado | Consorciado | Arquivo anexado |
| Enviado | Aprovado | Analista | Nenhuma |
| Enviado | Recusado | Analista | Motivo registrado |
| Recusado | Enviado | Consorciado | Novo arquivo anexado (histórico preservado) |
| Exigido ou Recusado | Dispensado | Back-office | Dispensa decidida pelo back-office, com motivo (ex.: seguro recusado pela seguradora, DV3-21) |

## Proposta de alteração

| De | Para | Quem age | Guardas |
| --- | --- | --- | --- |
| Início | Em ajuste | Back-office | Motivo registrado |
| Em ajuste | Aguardando confirmação | Back-office | Ao menos uma mudança; após as mudanças, soma das fontes igual ao valor total e soma das etapas do plano igual ao crédito usado, quando houver plano |
| Aguardando confirmação | Em ajuste | Consorciado | Motivo da recusa registrado |
| Aguardando confirmação | Aplicada | Consorciado | Valores anteriores ainda iguais aos atuais |

## Pontos a confirmar com o negócio

- Prazos de expiração (padrão 30 dias por estado).
- Aquisição de terreno separada da construção, divergindo do pagamento simultâneo do portal (DV3-14).
- Prazo contratual para a sobra de crédito virar devolução (DV3-16).
- Regras de dispensa do seguro (DV3-21) e prazos contratuais da obra (DV3-23).
- Ressarcimento: prazo máximo entre a data da nota e o pedido.
- Embarcação e aeronave: órgão de registro da garantia.
