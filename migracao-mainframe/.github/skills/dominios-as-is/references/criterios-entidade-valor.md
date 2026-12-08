# Entidade, valor, coleção, subtipo ou controle técnico

Perguntas para classificar cada grupo candidato. Responda com evidência; se não houver, vira pergunta ao negócio.

## Entidade

Tem **identidade** e **ciclo de vida** próprios.

- Tem chave própria ou é referenciado por outros registros? (E5)
- Pode haver mais de um por registro principal? (grupo repetido, tabela filha)
- Muda de situação independentemente do registro principal? (E2: assinaturas próprias; E4: nasce depois)
- O negócio fala dele como algo que "acontece", "é aprovado", "é cancelado", "é devolvido"? (E7)
- Dois exemplos com os mesmos dados seriam **coisas diferentes**? (ex.: dois pagamentos iguais no mesmo dia continuam sendo dois pagamentos)

Três ou mais "sim": entidade.

## Valor

Descreve algo; **não** tem identidade.

- Muda sempre inteiro (todas as colunas do grupo juntas) ou nunca muda?
- Dois exemplos com os mesmos dados seriam a **mesma coisa**? (ex.: um endereço, uma conta bancária informada)
- Não tem situação própria?

## Coleção

- Grupo repetido no layout (`OCCURS`, `_1.._n`) ou tabela filha.
- Registre o máximo do layout, o máximo real (perfil) e se o limite é regra ou **SIS**.
- Classifique o item da coleção como entidade ou valor.

## Subtipo

- Só existe para um tipo de registro (`REDEFINES`, preenchimento 100% numa modalidade e 0% nas outras).
- Registre o campo discriminador e os valores.
- Pergunte: os subtipos compartilham o mesmo ciclo de vida? Se não, talvez sejam entidades diferentes.

## Controle técnico

Fora do domínio, mas precisa de destino na migração:
- data/hora e usuário da última alteração;
- flags de processamento ("já enviado ao batch X");
- contadores de reprocessamento, códigos de retorno.

Atenção: um "flag técnico" às vezes carrega significado de negócio ("enviado ao cartório"). Na dúvida, pergunte.

## Sinais de entidades achatadas numa linha

- Colunas preenchidas em momentos diferentes (E4) e alteradas por assinaturas diferentes (E2) no mesmo registro.
- Colunas que são sobrescritas quando o evento se repete (reemissão de pagamento grava por cima do anterior): a entidade existe no negócio, mas o legado guarda só a última ocorrência. Isso é **perda de histórico**: registre como ponto de dor.
- Grupos com dono diferente (E6) na mesma linha.
