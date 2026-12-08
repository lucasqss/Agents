# Modelo de domínio (v3)

Um único conceito de processo serve a todos os segmentos e modalidades: **um pedido, um ciclo, uma negociação**. Na obra, um **Plano de obra** liga os processos de cada liberação. O que varia fica na caracterização do objeto e no **modelo de processo**. Agregados separados conversam por eventos. Decisões em [`decisoes-v3.md`](decisoes-v3.md).

## Agregados

| Agregado | O que guarda | Eventos que publica | Diagrama |
| --- | --- | --- | --- |
| Processo de pagamento (raiz) | Segmento, modalidade, enquadramento, condição, versão do modelo, plano de obra (quando houver) e etapa, usos de cota, negociação e itens, participantes, fontes de recurso, analista, passos de liquidação e estado | Processo criado, aprovado, encerrado, cancelado, expirado ou reprovado | `processo.puml` |
| Plano de obra | Processos de cada liberação, reserva das cotas, valor total, etapas (percentual e valor travado), saldo, próxima etapa permitida, garantia, interrupção e estado | Plano em execução, etapa liberada, plano concluído, desfeito ou interrompido | `plano-obra.puml` |
| Pagamento | Processo, beneficiário, valor, dados bancários, pré-requisitos, decisão de alçada (regra e versão), pagamento substituído (quando é reemissão) e estado | Pagamento confirmado, pagamento devolvido | `pagamento.puml` |
| Garantia | Processo (e plano de obra, quando houver), tipo (real ou pessoal), objetos ou participante garantidor, órgão de registro, exigências e estado | Garantia registrada | `garantia.puml` |
| Recurso externo | Processo, tipo (ex. FGTS), valor, órgão, número da solicitação e estado | Recurso liberado, recurso negado | `recurso-externo.puml` |
| Documento | Dono (processo, garantia ou recurso externo), item (opcional, DV3-24), tipo, participante, arquivo e estado (exigido, enviado, aprovado, recusado, dispensado) | Documento aprovado, documento recusado | `documento.puml` |
| Proposta de alteração | Processo (ou plano), itens de mudança em qualquer agregado (campo, valor anterior, valor novo), motivo, autor e estado | Proposta aceita, proposta recusada | `proposta-alteracao.puml` |
| Modelo de processo | Segmento, modalidade, enquadramento, condição (DV3-27), versão, documentos exigidos (e dispensáveis para correntista), regime de garantia, beneficiários e ordem, regras de alçada, **executor de cada passo** (sistema ou back-office, DV3-18), parâmetros (prazos) e, para obra, etapas e percentuais | Nova versão publicada | — |

## Dentro do processo

- **Uso de cota:** referência a uma cota de outro contexto e o valor usado dela. A cota é **exclusiva**: fica inteira reservada enquanto houver processo ativo, ou enquanto o plano de obra estiver em execução (DV3-12). Ao encerrar, volta a ficar livre com o saldo (crédito menos o já usado) para novos processos (DV3-16). Um processo pode usar várias cotas do mesmo segmento; a soma compõe a fonte crédito do consórcio.
- **Negociação:** o que o processo paga. Tem uma **contraparte principal** que recebe o crédito: vendedor, fornecedor, prestador ou credor (aquisição, quitação, serviço), ou o próprio consorciado (ressarcimento). Pode haver pagamentos acessórios (interveniente quitante, FGTS) (DV3-10).
- **Item (objeto do crédito):** objeto de valor, sem identidade nem estado próprio. Parte comum (valor, descrição, documento de compra) e caracterização por segmento: imóvel (matrícula, endereço, saldo devedor opcional), licenciável (chassi, placa, RENAVAM), demais móveis, serviço (escopo). Uma negociação tem um ou mais itens, todos do segmento da cota e com o enquadramento e a condição do processo (DV3-22, DV3-25, DV3-26); o uso do imóvel (moradia, investimento) é atributo do item (DV3-28); no ressarcimento, cada item pode ter vendedor, nota e comprovante próprios (DV3-10, DV3-11).
- **Participante:** cópia dos dados da pessoa no momento da transação, para fins de prova, com um ou mais papéis (consorciado, fiador, vendedor, prestador, interveniente quitante, beneficiário).
- **Fonte de recurso:** crédito do consórcio, FGTS ou recursos próprios. A soma das fontes é sempre igual ao valor total do processo.
- **Passos de liquidação:** criados na aprovação, conforme o modelo: pagamentos, garantia e recursos externos, com pré-requisitos entre si.

## Dentro do plano de obra

- **Etapa:** número, percentual (do modelo), valor (travado quando a 1ª liberação é encerrada) e processo que a liberou.
- **Saldo:** crédito do plano menos o já liberado; a próxima etapa só é liberada quando a anterior foi paga.
- **Garantia:** registrada no processo da 1ª liberação e referenciada pelo plano; as liberações seguintes não têm passo de garantia.

## Regras do domínio

- Segmento, modalidade, **enquadramento** e **condição** classificam o processo e escolhem o modelo de processo; não há subtipos de processo nem estados por combinação (DV3-27). A "liberação de etapa" é uma modalidade com configuração própria (laudo da etapa e pagamento).
- Todos os itens de um processo seguem o mesmo regime de garantia. Há um passo de garantia por instrumento de registro necessário (DV3-13). Serviço usa garantia pessoal (fiador) e não passa por registro.
- Itens não têm estado: problema num item se resolve por diligência ou por proposta que o retira; não há reprovação parcial (DV3-11).
- Os dados bancários pertencem ao pagamento. Devolução encerra o pagamento e a correção cria um novo pagamento que aponta para o anterior.
- O documento é a mesma entidade do envio ao aceite. Recusa e reenvio mudam o estado, e o histórico guarda cada arquivo e decisão. Laudo de avaliação e propostas de seguro são documentos.
- O processo só vai para liquidação com todos os documentos obrigatórios aprovados.
- A proposta aceita é aplicada por inteiro: cada agregado valida sua parte, e se uma falhar nenhuma é aplicada.
- Reprovar, cancelar ou expirar um processo de etapa afeta só aquele processo; o plano segue em execução.
- Depois do 1º pagamento confirmado, o processo não é reprovado nem cancelado; passo sem solução é exceção tratada pelo back-office (DV3-17).
- Os estados não dependem de quem executa: o mesmo passo pode ser automático num segmento e manual em outro (DV3-18).
- O processo e o plano ficam presos à versão do modelo com que nasceram. Parâmetros ficam no modelo. A versão do contrato do grupo muda regras, não estados.
- Todo agregado mantém histórico de estados com autor, motivo e data.

## Diferenças para a v2

| v2 | v3 |
| --- | --- |
| Processo > Fase > Liquidação | Processo com um ciclo só (DV3-01) |
| Obra = várias fases do mesmo processo | Obra = Plano de obra + um processo por liberação (DV3-02) |
| Fases e valores definidos na criação | Percentuais do modelo; valores travados ao encerrar a 1ª liberação (DV3-05) |
| Fase reprovada reprova o processo inteiro | Reprovação afeta só a liberação; obra parada = plano `INTERROMPIDO` (DV3-06, DV3-07) |
| Processo classificado só por segmento e modalidade | Mais enquadramento (ex.: residencial urbano, rural, automóvel) e condição (novo, usado) (DV3-25 a DV3-27) |
| Aquisição + obra como modalidade | Aquisição de terreno seguida de construção, com o saldo da cota (DV3-14, DV3-16) |
| Garantia sempre registrada pelo back-office | Executor de cada passo no modelo: sistema ou back-office (DV3-18) |
| Vários bens por processo, sem definição de contraparte | Uma negociação por processo, com contraparte principal e N itens sem estado (DV3-10, DV3-11) |
| Mesmo processo atravessa as etapas | Cada liberação vai para a fila; qualquer analista assume (DV3-08) |
