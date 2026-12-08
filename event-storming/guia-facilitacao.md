# Guia de facilitação: como conduzir o event storming

Este guia é para quem **nunca conduziu** um event storming. Ele explica o que preparar, o que dizer e fazer em cada etapa, como saber que uma etapa terminou e o que fazer quando algo sai do trilho. O **conteúdo** do workshop (passadas, escopo, regras do consórcio, anexos) está no [README](README.md). Este documento trata da **condução**.

## 1. O que é e qual é o seu papel

Event storming é um workshop em que as pessoas do negócio e da tecnologia contam **a história de um processo em forma de eventos**: fatos que aconteceram, escritos em post-its laranja, no passado ("Nota fiscal apresentada", "Pagamento efetuado"). Os post-its ficam numa parede longa, em ordem de tempo, da esquerda para a direita. Depois vêm as camadas: quem disparou cada evento, que regra o provocou, que informação foi consultada e onde há dúvidas.

Funciona porque:
- todos escrevem ao mesmo tempo, e não só quem fala mais;
- a parede mostra contradições que numa reunião passariam despercebidas;
- eventos no passado forçam a falar do que **acontece**, e não de telas ou de tabelas.

**Seu papel como facilitador:**
- você **conduz o processo**, não o conteúdo: não decide regras nem "corrige" o negócio;
- você protege o tempo, a energia e a participação de todos;
- você transforma discussões longas em hotspots e segue em frente;
- você **não escreve** os post-its de domínio. Quem sabe escreve. Você só organiza, pergunta e marca.

Erro mais comum de quem começa: virar o modelador. Se você se pegar explicando o processo para o negócio, pare e devolva a pergunta: "É assim que acontece? Me mostrem."

## 2. Papéis na sala

| Papel | Quem | O que faz |
|---|---|---|
| **Facilitador** | Você | Conduz as etapas, faz as perguntas, controla o ritmo |
| **Co-facilitador** | Alguém do time (arquiteto ou dev) | Controla o tempo, tira fotos, cola hotspots, observa quem não está participando, assume se você precisar se concentrar numa discussão |
| **Escriba** | Um dev | Mantém em tempo real o registro digital: hotspots, decisões, glossário. Não participa da modelagem |
| **Patrocinador** | Gestor que define a regra | Abre a sessão dizendo por que ela importa; desempata quando o grupo não decide (mas não deve dominar) |
| **Participantes** | Negócio, operação, técnico | Escrevem, ordenam, discutem |

Se não houver um co-facilitador, **não faça a sessão sozinho**. Conduzir, cronometrar e registrar ao mesmo tempo não funciona.

## 3. Preparação

### 3.1 Três semanas antes

- [ ] **Alinhar com o patrocinador** (30 min): objetivo, escopo, quem decide quando houver conflito, a decisão sobre os pagamentos ao consorciado (ver README, "Escopo"). Peça que ele mesmo envie o convite: a adesão é maior.
- [ ] **Convidar** o núcleo fixo e os convidados de cada passada (README, "Participantes"). Diga no convite: o objetivo, a duração, que é **presencial e de pé**, que não precisa preparar nada, e que celulares e notebooks ficam fechados durante as etapas.
- [ ] **Reservar a sala** com uma parede livre de **8 a 10 metros**. Sem mesa no meio: as cadeiras ficam no fundo da sala, para pausas.
- [ ] **Pedir os casos reais** à operação e o resultado do perfilamento ao time técnico (README, "Insumos").

### 3.2 Uma semana antes

- [ ] **Ensaio** de 2 horas com o time técnico, usando a passada de serviços e as respostas do questionário. Serve para você praticar as falas, ver quanto tempo cada etapa leva e testar a legenda.
- [ ] **Enviar uma pré-leitura de uma página**: o que é o workshop, a legenda de cores e um exemplo de evento bem escrito. Não envie o README inteiro.
- [ ] **Pré-escrever os post-its**:
  - hotspots já conhecidos (anexo B do README), em rosa choque, separados por passada;
  - colunas e códigos do legado, em branco, **um por post-it**, agrupados pelos blocos do perfilamento. Escreva o nome técnico e, embaixo, o que se sabe ("`CD_SIT`: 7 códigos, 2 sem uso desde 2019");
  - fronteiras de entrada e saída (README, "Escopo"), em laranja.
- [ ] **Imprimir em A3**: a legenda de cores, as regras do jogo (seção 4), o escopo, a lista de perguntas de facilitação e o anexo A (condições de pagamento).

### 3.3 Materiais (para 10 a 12 pessoas e cerca de 4 dias)

| Item | Quantidade |
|---|---|
| Rolo de papel (kraft ou plotter), 10 m por sessão | 5 rolos ou 50 m |
| Post-it laranja (eventos) 76×76 mm | 15 blocos |
| Post-it azul (comandos) | 6 blocos |
| Post-it amarelo pequeno (atores) | 4 blocos |
| Post-it lilás (regras) | 6 blocos |
| Post-it rosa grande (sistemas externos) | 2 blocos |
| Post-it verde (informação consultada) | 4 blocos |
| Post-it rosa choque ou vermelho (hotspots), rotacionado 45° na parede | 6 blocos |
| Post-it branco (legado) | 4 blocos |
| Canetas hidrográficas pretas de ponta média, **uma por pessoa**, mais reservas | 15 |
| Fita crepe | 2 rolos |
| Bolinhas adesivas para votação | 1 cartela por pessoa por sessão |
| Etiquetas ou adesivos numerados (1 a 6) para marcar a passada | 2 cartelas |

Não use caneta esferográfica nem lápis: não se lê a dois metros. Prefira post-its de boa cola: os baratos caem da parede durante a noite.

### 3.4 Se for remoto

Event storming remoto funciona, mas com ajustes:
- use um quadro digital (Miro, Mural ou similar) com um modelo pronto: a legenda num canto, uma moldura por passada, as fronteiras já posicionadas, uma área de "estacionamento" e os post-its brancos do legado já criados;
- quebre em **blocos de 2 a 3 horas**, com pausas de 10 minutos a cada hora. Um dia remoto inteiro esgota as pessoas;
- faça uma **sessão de 15 minutos de treino** com a ferramenta antes da sessão 1: criar, mover, mudar a cor de um post-it;
- câmeras ligadas, um facilitador falando e um co-facilitador atendendo o chat e a ferramenta;
- na tempestade caótica, peça que cada pessoa trabalhe numa faixa própria do quadro, para não ficarem arrastando os post-its dos outros.

### 3.5 Montagem da sala (na véspera ou 1 hora antes)

Cole o papel na parede e prepare as áreas:

```
+------------+----------------------------------------------------------+------------+
| FRONTEIRA  |                 LINHA DO TEMPO (esquerda → direita)      | FRONTEIRA  |
| DE ENTRADA |                                                          | DE SAÍDA   |
| (laranja   |   espaço livre, o maior possível                         | (laranja   |
|  pré-      |                                                          |  pré-      |
|  escritos) |                                                          |  escritos) |
+------------+----------------------------------------------------------+------------+

Na parede ao lado (ou no fim do papel):
 [Legenda A3] [Regras do jogo A3] [Escopo A3] [Perguntas A3]
 [ESTACIONAMENTO: assuntos fora do escopo]
 [HOTSPOTS CONHECIDOS: pré-escritos, por passada]
 [LEGADO: post-its brancos agrupados por bloco do perfilamento]
 [GLOSSÁRIO: folha em branco para termos ambíguos]
```

Deixe as canetas e os post-its **laranja** numa mesa perto da parede. As outras cores ficam guardadas até a etapa em que entram: se todas as cores estiverem à mão desde o início, as pessoas misturam tudo.

## 4. Regras do jogo (cartaz para a parede)

1. **Evento é um fato no passado.** "Nota fiscal apresentada", e não "apresentar nota fiscal" nem "tela de NF".
2. **Um post-it, uma ideia.** Letra grande, poucas palavras.
3. **Não existe post-it errado.** Duplicado ou fora de lugar se resolve depois.
4. **Mostre o que acontece hoje**, inclusive o que não está na norma.
5. **Discussão com mais de 2 minutos vira hotspot** e seguimos em frente.
6. **Assunto fora do escopo vai para o estacionamento.**
7. **Celular e notebook fechados** durante as etapas; pausas a cada hora.

## 5. Como escrever bons post-its

| Tipo | Ruim | Bom | Por quê |
|---|---|---|---|
| Evento | "Análise" | "Documentação aprovada" | Fato concluído, com resultado |
| Evento | "Processado" | "Pagamento creditado ao prestador" | "Processado" não diz o que aconteceu |
| Evento | "Status 4" | "Pedido aprovado" (e "`CD_SIT = 4`" num post-it branco embaixo) | O código do legado é a ponte, não o evento |
| Evento | "Cliente envia NF e fiança" | Dois post-its: "Nota fiscal apresentada" e "Fiança apresentada" | Uma ideia por post-it |
| Comando | "Aprovação" | "Aprovar pedido" | Comando é verbo no imperativo |
| Regra | "Regra de pagamento" | "Sempre que a garantia for constituída e as condições estiverem conferidas, pagar o favorecido em até 3 dias úteis" | Regra tem gatilho e consequência |
| Hotspot | "Dúvida" | "Serviço pode ser pago por PIX? Contrato diz só conta" | Hotspot é uma pergunta concreta |

Para os eventos, a forma ajuda muito: **substantivo + particípio**. Por exemplo: "Pedido registrado", "Comunicado de opção de compra recebido", "Fiança aceita", "Certidão vencida".

## 6. Roteiro da sessão 1, passo a passo

A sessão 1 (serviços) é a mais importante: ela ensina o método ao grupo e monta o esqueleto. As sessões seguintes repetem uma versão curta dos mesmos passos (seção 7).

Os tempos abaixo detalham a agenda do README. Em cada etapa, as falas sugeridas estão entre aspas: adapte ao seu jeito.

### 6.1 Abertura (30 min)

**Objetivo:** todos sabem por que estão ali, o que vai acontecer e como participar.

**Como:**
1. O **patrocinador** abre em 3 minutos: por que este trabalho importa (a migração do mainframe e o sistema novo) e que a opinião de todos conta.
2. Você apresenta, em pé, apontando para a parede:
   > "Hoje vamos contar a história do pagamento de um serviço com carta de consórcio, do momento em que o crédito está disponível até o dinheiro chegar ao prestador. Vamos contar essa história como uma sequência de **fatos que aconteceram**, em post-its laranja, da esquerda para a direita. Não precisa estar certo nem completo. Começamos por serviços porque é o caso mais simples; nos próximos dias vamos acrescentar móveis, imóvel e obra em cima do que montarmos hoje."
3. Leia as **regras do jogo** (cartaz).
4. Mostre o **escopo** (cartaz) e as **fronteiras** já coladas: "o que está à esquerda da primeira fronteira e à direita da última não vamos detalhar".
5. Peça ao patrocinador a **decisão sobre os pagamentos ao consorciado** (sobra em espécie, 180 dias), se ela não tiver sido tomada antes.

**Aquecimento (5 minutos, opcional, mas recomendado para iniciantes):** peça ao grupo os eventos de algo que todos conhecem, como "pedir uma pizza por aplicativo". Em 5 minutos surgem "Pedido feito", "Pagamento aprovado", "Pizza saiu para entrega". Isso ensina o formato sem gastar energia com o domínio. Retire esses post-its antes de começar.

### 6.2 Tempestade caótica (40 min)

**Objetivo:** tirar da cabeça das pessoas o maior número possível de eventos, sem discutir.

**Como:**
1. Entregue a cada pessoa uma caneta e um bloco laranja.
   > "Durante os próximos 20 minutos, cada um escreve, em silêncio, todos os fatos que acontecem no pagamento de um serviço. Um por post-it, no passado. Cole na parede onde achar que ele acontece no tempo, mais ou menos. Não se preocupem com duplicados nem com ordem exata."
2. Nos primeiros 2 minutos, as pessoas travam. Escreva **você** um exemplo neutro e cole ("Pedido registrado"), e peça a uma pessoa da operação que cole o segundo.
3. Circule. Corrija **só o formato**, nunca o conteúdo: "Este é um evento? Como fica no passado?"
4. Aos 20 minutos, pergunte: "Quem ainda está escrevendo?". Dê mais 5 a 10 minutos se a maioria ainda estiver produzindo.
5. Use os 10 minutos finais para um **passeio silencioso**: cada um lê a parede inteira e acrescenta o que lembrou.

**Terminou quando:** o ritmo de post-its novos cai visivelmente. Para serviços, espere de 40 a 80 eventos.

**Armadilhas:**
- alguém começa a explicar o processo em voz alta: "Ótimo, escreve isso num post-it!";
- post-its de tela ou de sistema ("Tela de cadastro"): pergunte "o que aconteceu quando a pessoa usou essa tela?";
- uma pessoa só observa: entregue a caneta a ela e pergunte "o que você faz no seu dia que não está aqui?".

### 6.3 Linha do tempo (50 min)

**Objetivo:** transformar o caos numa história em ordem.

**Como:**
1. Peça que o grupo ordene os post-its da esquerda para a direita. Duplicados exatos: sobreponha, não jogue fora (a quantidade mostra o que todos lembram).
2. Quando dois post-its dizem a mesma coisa com palavras diferentes, pergunte: "É o mesmo fato?". Se for, o grupo escolhe o nome; se ninguém concordar, cole os dois lado a lado e um **hotspot**.
3. Termos ambíguos (por exemplo, "liberado" pode ser crédito disponível ou pagamento feito): anote no **glossário** o que cada área quer dizer.
4. Coisas que acontecem em paralelo ficam **uma embaixo da outra**, na mesma posição de tempo.
5. **Narrativa de ponta a ponta:** peça a uma pessoa da operação que leia a linha do tempo em voz alta, do início ao fim, como uma história ("O crédito está disponível, então o consorciado manda o comunicado de opção de compra, então…"). Onde a história tropeça, falta um evento.
6. **Narrativa reversa** (se sobrar tempo): comece pelo último evento e pergunte "o que precisou acontecer imediatamente antes?". Esse truque revela eventos esquecidos.

**Terminou quando:** a narrativa de ponta a ponta flui sem buracos grandes, mesmo com hotspots.

**Armadilhas:**
- o grupo trava discutindo uma exceção: hotspot e segue;
- a linha do tempo se divide em vários caminhos: por enquanto, só o **caminho feliz** fica no meio; exceções vão para baixo, e serão tratadas na etapa 6.5.

### 6.4 Eventos pivô (20 min)

**Objetivo:** dividir a história em fases que todos reconhecem.

**Como:**
1. "Quais são os 6 a 10 eventos mais importantes, os que mudam de fase o processo?"
2. Use a lista de candidatos do README como apoio, **sem impor**.
3. Marque os pivôs com fita crepe vertical no papel, ou com um post-it maior acima deles. Escreva o nome da fase entre os pivôs ("Análise", "Garantia", "Pagamento").

**Terminou quando:** o grupo concorda com as fases. Elas serão o "esqueleto" das próximas passadas.

### 6.5 Caminhos alternativos (50 min)

**Objetivo:** cobrir o que dá errado, porque é aí que está a maior parte das regras e das colunas do legado.

**Como:**
1. Para cada fase: "O que pode dar errado aqui? O que acontece então?"
2. Use a lista "Caminhos alternativos comuns" do README como checklist. Pergunte item por item que o grupo não tiver levantado.
3. Cada caminho alternativo vira uma pequena linha de eventos **abaixo** da linha principal, saindo do ponto onde o problema aparece e voltando (ou não) para ela.
4. Para cada exceção, pergunte: "Isso acontece com que frequência?". Exceção rara e cara vira hotspot com dono; não precisa ser detalhada agora.

**Terminou quando:** a lista do README foi coberta e o grupo não lembra de outros casos.

### 6.6 Pausa e casos reais (opcional na sessão 1)

Antes de entrar nas camadas, passe **um caso real** pela linha do tempo: alguém lê o caso e o grupo aponta, em cada passo, o evento correspondente. Onde não há evento, cole um. É o melhor teste da etapa anterior.

### 6.7 Comandos e atores (40 min)

**Objetivo:** saber quem ou o que provoca cada evento.

**Como:**
1. Agora entregue os post-its **azuis** e **amarelos**.
2. Para cada evento, pergunte: "O que provocou isso?". Há três respostas possíveis:
   - **uma pessoa tomou uma decisão**: comando azul ("Aprovar pedido") + ator amarelo ("Analista do back-office"), colados à esquerda do evento;
   - **um sistema externo avisou**: post-it rosa grande ("Banco pagador") à esquerda do evento;
   - **uma regra automática disparou**: deixe para a etapa 6.8.
3. Quando a resposta for "depende", existem dois comandos diferentes, ou há uma regra no meio.

**Armadilha:** não faça todos os eventos. Concentre-se nos pivôs e nos que geraram dúvida.

### 6.8 Condições de pagamento e regras (40 min + 40 min)

**Objetivo:** tornar explícitas as regras e, em especial, as condições conferidas antes de pagar.

**Como:**
1. Entregue os post-its **lilás**. Uma regra se escreve "**sempre que** [evento], **então** [comando]", ou "**só pode** [comando] **se** [condição]".
2. Cole o anexo A (condições P1 a P12) na parede. Para cada condição: "Ela vale em serviços? Onde é verificada? É verificada de novo antes de pagar?"
3. Em **todo** post-it lilás, escreva a **origem** no canto (contrato, portal, formulário, política interna, prática). Se ninguém souber a origem, cole um hotspot ao lado.
4. Pergunte sempre: "Isso vale para todos os grupos, ou depende da data de inauguração do grupo?". Se depender, marque "**V**".
5. Para **cálculo do valor** e **favorecido e meio**, siga os roteiros do README. Não detalhe fórmulas na parede: escreva a regra em uma frase e cole um hotspot "Example Mapping" para tratar depois com exemplos.
6. Post-its **verdes** (informação consultada): "Para tomar essa decisão, o que a pessoa olha?". Exemplo: "Saldo devedor das cotas", "Valor da NF".

**Armadilha:** a sessão vira debate jurídico. Quando duas pessoas discordam sobre a regra, cole os dois post-its lilás com um hotspot entre eles e anote o dono da decisão.

### 6.9 Ponte com o legado (30 min)

**Objetivo:** ligar cada parte da história às colunas do mainframe.

**Como:**
1. Traga os post-its **brancos** pré-escritos, agrupados por bloco.
2. Peça à pessoa que conhece o mainframe que leia cada um em voz alta. O grupo responde: "Isso é gravado quando acontece o quê?". Cole o post-it branco **embaixo** do evento ou da regra correspondente.
3. Para as flags de situação, mostre as combinações do perfilamento e pergunte: "Um pedido com essa combinação está em que fase da parede?".
4. Post-its brancos que ninguém soube colocar ficam numa coluna "sem lugar". Eles viram perguntas para o Domain Storytelling.

**Terminou quando:** todos os post-its brancos de serviços foram colados ou foram para "sem lugar".

### 6.10 Fechamento da sessão (15 min)

1. **Narrativa final:** alguém lê a parede inteira do início ao fim.
2. **Revisão dos hotspots:** leia todos em voz alta; para os novos, defina um dono provisório.
3. **Rodada de saída:** cada pessoa diz, em uma frase, o que mais a surpreendeu.
4. **Fotos:** o co-facilitador fotografa a parede em trechos de 1 metro, com sobreposição, e depois uma foto geral. Faça isso **antes** de alguém mexer em algo.
5. **Preservar a parede:** se a sala não puder ficar montada, enrole o papel com os post-its virados para dentro, com cuidado, e numere os rolos.

## 7. Sessões seguintes (passadas 2 a 6)

Cada sessão repete uma versão curta do roteiro:

| Etapa | Duração típica | Como |
|---|---|---|
| Recapitulação | 15 min | Alguém lê o esqueleto em voz alta. Lembre a pergunta da passada: "**o que este caso exige que o esqueleto ainda não tem?**" |
| Tempestade focada | 20 a 30 min | Só os eventos **novos** deste segmento ou modalidade. Cada post-it novo leva o **número da passada** num canto |
| Inserção na linha do tempo | 30 min | Os post-its novos são encaixados no esqueleto, entre os pivôs existentes. Se precisar **mover ou trocar** algo do esqueleto, cole um hotspot de mudança: "Passada 4 exigiu …" |
| Caminhos alternativos novos | 30 a 60 min | A lista da passada no README |
| Camadas (comandos, regras, verdes, sistemas externos) | 30 a 60 min | Só para o que é novo |
| Casos reais | 30 min | 2 ou 3 casos da passada pela parede |
| Ponte com o legado | 30 min | Post-its brancos do segmento |
| "O que mudou no esqueleto?" | 15 min | Leia os hotspots de mudança da passada |

Se o espaço da parede acabar, **não comprima** o esqueleto. Estenda o papel para baixo ou use uma segunda parede para a passada, com setas para os pontos de encaixe.

## 8. Técnicas de condução

**Para manter o ritmo:**
- Use um cronômetro visível e anuncie: "Faltam 5 minutos para esta etapa".
- Aplique a **regra dos 2 minutos**: quando uma discussão passa de 2 minutos sem avançar, diga: "Isso é importante demais para resolvermos agora. Vou colar um hotspot e o [nome] fica como dono". E siga.
- Pausas de 10 minutos a cada hora, sem negociar.

**Para equilibrar a participação:**
- Quem fala muito: dê a essa pessoa um trabalho ("Você pode ler a linha do tempo em voz alta?") ou peça: "Vamos ouvir quem ainda não falou".
- Quem fala pouco: pergunte diretamente, sobre algo que só ela sabe: "Na operação, como isso acontece de verdade?".
- O chefe na sala: combine antes com o patrocinador que ele fala **por último** nas discussões, para não encerrar o assunto.

**Para separar regra de prática:**
- "Isso está escrito em algum lugar, ou é como a gente sempre fez?"
- "Isso é regra, ou é assim porque o sistema obriga?" Se for limitação do sistema, marque o post-it lilás com "**SIS**". Essas regras provavelmente não vão para o sistema novo.

**Para lidar com "depende":**
- "Depende de quê?" A resposta é uma regra lilás, um caminho alternativo ou uma diferença entre segmentos. Nunca deixe "depende" passar sem post-it.

**Para manter o foco no processo:**
- Discussão sobre tela, campo ou banco de dados: "O que aconteceu no negócio quando esse campo foi preenchido?". Se for importante, vira post-it branco.
- Assunto fora do escopo (adesão, assembleia, cobrança): agradeça e cole no **estacionamento**.

## 9. Problemas comuns e o que fazer

| Situação | O que fazer |
|---|---|
| Ninguém escreve no início da tempestade | Escreva o primeiro post-it você mesmo; peça o segundo a alguém específico; lembre que não existe post-it errado |
| Post-its viram frases longas | "Qual é o fato principal? Consegue dizer em 3 a 5 palavras?" |
| Duas áreas usam a mesma palavra com sentidos diferentes | Cole os dois sentidos no glossário; dê nomes diferentes aos eventos |
| Duas áreas fazem o mesmo processo de jeitos diferentes | Não force um consenso. Faça duas linhas paralelas, uma por área, e cole um hotspot. A diferença é um achado |
| Discussão acalorada sobre uma regra | Hotspot com os dois lados escritos, dono da decisão e prazo. Siga |
| Alguém diz "isso não acontece nunca" e outro diz "acontece toda semana" | Ótimo sinal. Hotspot "frequência?" e peça o dado ao time técnico (o perfilamento pode responder) |
| O grupo se perde em detalhes de uma exceção rara | "Com que frequência isso acontece?" Se for raro, hotspot com dono e siga |
| A sessão atrasa | Corte camadas, não a linha do tempo. Comandos e verdes podem ser feitos só para os pivôs |
| Energia baixa depois do almoço | Faça uma etapa de pé e em movimento (narrativa de ponta a ponta, passeio silencioso) logo após o almoço |
| Alguém pega o notebook | Lembre a regra com leveza; ofereça uma pausa se a pessoa precisar resolver algo |
| Alguém descobre um erro do legado ao vivo | Registre como hotspot; não procure culpados. Erro do legado é insumo para a migração |

## 10. Depois de cada sessão

**No mesmo dia ou no dia seguinte (até 48 horas):**
1. **Transcreva** a parede a partir das fotos, numa tabela:

   | Ordem | Fase | Evento | Passada | Comando | Ator / sistema | Regra (origem, V, SIS) | Informação consultada | Legado | Hotspot |
   |---|---|---|---|---|---|---|---|---|---|
   | 1 | Pedido | Comunicado de opção de compra recebido | 1 | Registrar opção de compra | Consorciado | — | — | `DT_OPCAO` | — |

2. **Consolide os hotspots** numa lista única: número, descrição, passada, dono, prazo, situação.
3. **Atualize o glossário**.
4. **Envie aos participantes** a transcrição e a lista de hotspots, com um prazo curto para correções (2 a 3 dias). Isso dá a todos a chance de corrigir o que foi mal interpretado.

**Ao final de todas as sessões:**
- Gere os entregáveis listados no README ("Registro e entregáveis").
- Agende o Domain Storytelling e o Example Mapping com os hotspots e as regras que pediram exemplos.
- Faça uma retrospectiva de 30 minutos com o co-facilitador e o escriba: o que funcionou, o que mudar na próxima vez.

## 11. Checklists rápidos

**Véspera:**
- [ ] Sala reservada, parede livre, cadeiras no fundo
- [ ] Papel colado, áreas marcadas (fronteiras, estacionamento, hotspots, legado, glossário)
- [ ] Cartazes A3 colados: legenda, regras do jogo, escopo, perguntas, anexo A
- [ ] Post-its pré-escritos: fronteiras, hotspots conhecidos, legado
- [ ] Materiais conferidos; só o laranja à vista
- [ ] Casos reais impressos e mascarados
- [ ] Co-facilitador e escriba confirmados; cronômetro pronto

**No dia, antes de começar:**
- [ ] Água e café na sala
- [ ] Planilha do escriba aberta (hotspots, decisões, glossário)
- [ ] Combinado com o patrocinador: abertura de 3 minutos e falar por último nas discussões

**No fim do dia:**
- [ ] Fotos em trechos de 1 metro e geral
- [ ] Hotspots novos com dono provisório
- [ ] Parede preservada (ou enrolada e numerada)
- [ ] Próxima sessão confirmada com os convidados da passada

## 12. Para saber mais

- Alberto Brandolini, *Introducing EventStorming* (Leanpub). O livro do criador da técnica.
- Para as etapas seguintes: *Domain Storytelling*, de Stefan Hofer e Henning Schwentner; e o artigo "Introducing Example Mapping", de Matt Wynne.
