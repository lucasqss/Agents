# Event storming: ciclo de vida do pagamento do consórcio

Plano para conduzir, com o negócio, o event storming do pagamento do consórcio (uso da carta de crédito). O objetivo é ligar a modelagem do sistema novo às tabelas legadas do mainframe que precisam ser migradas.

O modelo-alvo já existe (`docs/v3/modelo-de-dominio.md` no repositório Claudio). O workshop **não** recomeça do zero: ele valida e corrige esse modelo, e expõe o que o legado faz e o modelo ainda não cobre.

## Sequência

O event storming é uma das peças. Sozinho, ele modela o processo, mas não explica as cerca de 100 colunas do legado. A ordem recomendada:

| # | Atividade | Quem | Duração | Saída |
|---|---|---|---|---|
| 1 | [Perfilamento das tabelas legadas](perfilamento-legado.md) | Técnico + DBA | 2 a 3 dias | Ficha por coluna, blocos de colunas, combinações de estado, pauta de perguntas |
| 2 | **Event storming de processo** (este documento) | Negócio, operação, técnico | 1 a 2 dias | Linha do tempo de eventos, comandos, regras, hotspots |
| 3 | Domain Storytelling com casos reais do legado | Especialista + técnico | 2 a 3 sessões de 2 h | Histórias que ligam colunas a conceitos |
| 4 | Example Mapping das regras | Negócio + QA + técnico | sessões de 25 a 30 min por regra | Exemplos que viram testes de aceitação |
| 5 | Matriz de mapeamento coluna → modelo | Técnico, validado pelo negócio | contínuo | Destino de cada coluna e de cada estado legado |
| 6 | Reconciliação de amostra migrada | Técnico + negócio | por iteração | Divergências que voltam para a matriz |

Faça o perfilamento **antes** do workshop: ele transforma perguntas abstratas em perguntas sobre dados ("esta coluna tem 7 códigos; 2 não aparecem desde 2019").

## Escopo do workshop

- **Nível:** *process modelling*, não *big picture*. Comece no pedido de utilização da carta de crédito, depois da contemplação confirmada, e termine no pagamento liquidado ou no encerramento do pedido.
- **Fora do escopo:** adesão, assembleia, contemplação e cobrança de parcelas. Elas aparecem só como eventos de fronteira, por exemplo "Contemplação confirmada" e "Prestação em atraso".
- **Recorte inicial:** uma modalidade de ponta a ponta. Sugestão: aquisição de imóvel urbano, por ser a mais completa (vendedor, IQ, FGTS, garantia, registro). Depois, varra as outras modalidades só pelas **diferenças**.

## Participantes (6 a 10 pessoas)

| Papel | Por quê |
|---|---|
| Quem define a regra (gestor de produto ou norma) | Decide o que é regra e o que é costume |
| Analistas do back-office que operam o pagamento | Conhecem as exceções reais e os contornos |
| Alguém que conhece o mainframe ou a sustentação | Explica por que o sistema "obriga" algo; liga eventos a colunas |
| Representante de imóveis e de móveis/serviços | Mostra o que é comum e o que é específico do segmento |
| Facilitador | Conduz, mantém o ritmo, não modela |
| Dev/arquiteto (1 ou 2) | Escuta, faz perguntas, registra hotspots técnicos |

## Insumos para levar

1. **Respostas do questionário** que divergiram entre áreas, caíram em "Outro" ou foram marcadas como *limitação do sistema atual*. Elas entram como hotspots iniciais. Não leia o questionário inteiro na sessão.
2. **Resultado do perfilamento**: blocos de colunas, colunas mortas, flags de situação e combinações estranhas (passos 6 a 8 do [roteiro](perfilamento-legado.md)).
3. **8 a 10 casos reais** do legado, com dados sensíveis mascarados: típicos e esquisitos (pagamento devolvido, obra interrompida, várias cotas no mesmo pedido, pedido cancelado após aprovação).
4. **Lista de eventos do modelo v3**, só com o facilitador. Ela serve de checklist no fim, não de ponto de partida (ver "Conferência com o modelo v3").

## Legenda dos post-its

| Cor | Elemento | Exemplo |
|---|---|---|
| Laranja | Evento de domínio (verbo no passado) | "Documentação aprovada" |
| Azul | Comando ou decisão | "Aprovar pedido" |
| Amarelo pequeno | Ator ou papel | "Analista do back-office" |
| Lilás | Regra ou política ("sempre que… então…") | "Sempre que a garantia for registrada, liberar o pagamento ao vendedor" |
| Rosa grande | Sistema externo | "Cartório", "CEF/FGTS", "Detran", "Avaliadora" |
| Verde | Informação consultada para decidir (*read model*) | "Saldo devedor das cotas", "Valor de avaliação" |
| Vermelho/rosa choque | Hotspot: dúvida, conflito, dor | "Quem decide quando a avaliação vem abaixo do contrato?" |
| Branco | **Coluna ou tela do legado** (extensão para a migração) | "`IN_GAR_REG`", "`CD_SIT = 4`" |

O post-it **branco** é a ponte para a migração. Sempre que um evento ou regra corresponder a uma coluna, código ou tela do mainframe, cole-o embaixo. No fim, cada coluna relevante do perfilamento deve estar colada em algum lugar. As que sobrarem viram perguntas.

## Agenda

### Dia 1: a história como ela acontece

| Tempo | Etapa | Como |
|---|---|---|
| 15 min | Abertura | Objetivo, escopo, legenda. Regra: "fale do que acontece hoje, inclusive do que não está na norma" |
| 45 min | **Tempestade caótica** | Cada um escreve eventos em silêncio, laranja, verbo no passado, sem discutir |
| 60 min | **Linha do tempo** | Ordenar, juntar duplicados, nomear eventos ambíguos. Marcar hotspots em vez de discutir longamente |
| 30 min | **Eventos pivô** | Escolher 4 a 6 eventos que dividem o fluxo em fases. Candidatos: pedido registrado, documentação aprovada, pedido aprovado, garantia registrada, pagamento efetuado, pedido encerrado |
| 60 min | **Caminhos alternativos** | Recusa de documento, pendência, avaliação abaixo do valor, troca de bem, cancelamento, expiração, devolução do pagamento, obra interrompida |
| 30 min | **Casos reais** | Passar 2 ou 3 casos do legado pela linha do tempo. Onde o caso não cabe, falta um evento ou há um hotspot |

### Dia 2: regras, decisões e ponte com o legado

| Tempo | Etapa | Como |
|---|---|---|
| 60 min | **Comandos e atores** | Para cada evento: quem ou o que o dispara (azul + amarelo) |
| 60 min | **Políticas e regras** | Lilás entre eventos e comandos. Para cada regra, marcar a origem: contrato registrado, portal, formulário, política interna ou prática. Regra sem origem vira hotspot |
| 30 min | **Informação para decidir** | Verde: o que a pessoa consulta para tomar cada decisão (saldo, avaliação, certidões, versão do contrato do grupo) |
| 60 min | **Ponte com o legado** | Colar os post-its brancos (colunas e códigos do perfilamento) sob os eventos e regras. Mapear cada combinação de flags de situação para uma fase da linha do tempo |
| 30 min | **Fronteiras** | Agrupar eventos por quem é dono deles. Comparar com os agregados do v3 (Processo, Plano de obra, Pagamento, Garantia, Recurso externo, Documento) |
| 30 min | **Hotspots** | Priorizar por votação (3 votos por pessoa). Cada hotspot sai com dono e prazo |

## Perguntas de facilitação

- "O que precisa ser verdade para este evento acontecer?" → revela portões e regras.
- "Isso é regra, ou é assim porque o sistema obriga?" → separa negócio de limitação do legado.
- "Isso vale para todos os grupos, ou depende da data de inauguração do grupo?" → regras contratuais variam pela versão do contrato e precisam virar parâmetros versionados.
- "Quem pode desfazer isso? O que acontece com o que já foi pago?" → revela estados e compensações.
- "Onde isso fica gravado hoje?" → gera post-it branco.
- "Pode acontecer mais de uma vez no mesmo pedido?" → revela coleções (pagamentos, etapas, participantes).

## Conferência com o modelo v3

Use no fim do dia 2, só para conferir. Eventos que o modelo v3 publica hoje:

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

Para cada diferença, registre uma das conclusões abaixo:
- o modelo está incompleto e ganha um evento ou estado;
- o workshop descreveu um contorno do legado, que não vira modelo;
- falta decisão do negócio, e a diferença vira hotspot.

## Registro e entregáveis

1. **Fotos** do quadro por etapa, ou o board digital exportado (Miro, Mural).
2. **Linha do tempo transcrita**: eventos em ordem, com comandos, atores, regras (com origem) e hotspots.
3. **Lista de hotspots priorizados**, com dono e prazo.
4. **Tabela de ponte com o legado**: evento ou regra → coluna, código ou tela do mainframe. Ela alimenta a matriz de mapeamento coluna → modelo.
5. **Diferenças em relação ao modelo v3** e a decisão de cada uma.
6. **Regras candidatas a Example Mapping** (etapa 4 da sequência), com os casos reais que as ilustram.
