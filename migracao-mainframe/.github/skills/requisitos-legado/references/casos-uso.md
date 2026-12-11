# Casos de uso a partir do legado

Como ir dos pontos de entrada do sistema atual (menus, transações, jobs, integrações) a casos de uso do as-is. Vale para qualquer tecnologia; os exemplos usam Natural e COBOL.

## 1. De onde vêm os candidatos

`montar_candidatos.py` gera `candidatos-casos-uso.csv` e uma cadeia por candidato em `1.2-inventario/cadeias/C-nnn.md`:

| Tipo | Origem no código | Ator provável |
|---|---|---|
| `opcao-menu` | `DECIDE ON … VALUE` (ou `IF #OPCAO =`) logo depois de `INPUT USING MAP`, com `FETCH`/`CALLNAT` no ramo | quem usa a tela |
| `transacao` | programa online (CICS com mapa, `RETURN TRANSID`, ou objeto Natural com tela) que nenhum menu alcança | quem usa a tela |
| `job` | job do JCL, com os programas de cada step (inclusive Natural batch, pelo `CMSYNIN`) | Agendador |
| integração | `candidatos-integracoes.csv`: arquivo lido e não gravado nos JCLs recebidos (entrada), gravado e não lido (saída), FTP/NDM, MQ, `LINK`/`CALL` para programa sem fonte | sistema externo |

O rótulo da opção vem do texto do mapa que começa com o valor (`1 - CONSULTAR PAGAMENTO`): é o melhor nome inicial, mas confira na tela real.

## 2. Candidato → caso de uso

Um caso de uso é **um objetivo de um ator**, completo do ponto de vista dele. Decida, para cada candidato:

| Situação | Decisão |
|---|---|
| Uma opção, um objetivo | 1 candidato → 1 UC |
| Opções que chegam ao mesmo objetivo por caminhos diferentes (consultar por número / por CPF) | n candidatos → 1 UC com fluxos alternativos |
| Opção de "manutenção" com `DECIDE ON #FUNCAO` (incluir, alterar, excluir) | 1 candidato → "Manter X" com subfluxos, ou vários UC se os atores forem diferentes |
| Submenu (a opção só abre outro menu) | não é UC: é navegação, vai para o mapa de funcionalidades |
| Opção e job fazem a mesma coisa (on-line e em lote) | 1 UC com dois gatilhos, ou 2 UC que incluem um terceiro; diga qual e por quê |
| Job técnico (backup, reorganização, limpeza sem regra) | descarte com motivo |
| Cadeia de jobs com um só resultado de negócio (gera remessa → transmite) | 1 UC, ator Agendador, com os jobs como passos |
| Objeto que nada alcança | não é UC: pergunta (código morto? chamado por outro sistema?) |

Registre a decisão no `catalogo-casos-uso.csv`: coluna `candidatos` com todos os `C-nnn` cobertos; descarte com status `descartado` e o motivo em `observacao`.

**Nome:** verbo no infinitivo + objeto, no vocabulário do negócio (questionário, event storming) ou do legado: "Liberar pagamento do pedido", "Gerar remessa diária". Nunca nomes do modelo-alvo.

## 3. Fluxo principal

Siga a tabela de eventos da cadeia (ela já está em ordem de execução e desce nas chamadas):

- Um passo por ação com significado para o ator ou para o negócio. Junte eventos técnicos (abrir arquivo, mover para área de trabalho) no passo que eles servem.
- Cada passo do sistema cita `[OBJETO Lnnn]`; passo fora do sistema diz "fora do sistema" e de onde veio.
- A cadeia mostra **todos** os ramos (`IF`/`DECIDE` não são resolvidos). O fluxo principal é o caminho de sucesso; o resto vai para alternativos e exceções.
- `END TRANSACTION`, `COMMIT`, `SYNCPOINT`: diga onde termina a unidade de trabalho. O que acontece depois dela (aviso por MQ, log) não é desfeito se falhar.

## 4. Fluxos alternativos e exceções

| No código | Vira |
|---|---|
| `REINPUT 'MENSAGEM'`, `REINPUT #MSG` com `#MSG :=` antes | exceção: a mensagem e a condição que leva a ela |
| `ESCAPE ROUTINE` / `ESCAPE BOTTOM` depois de validação | exceção ou fim antecipado |
| `IF` com caminho de negócio diferente (outra modalidade, outro tipo de bem) | fluxo alternativo |
| `SET KEY PFn` / `*PF-KEY` (Natural), `EIBAID` / `DFHPFn` (CICS) | alternativo: voltar, cancelar, paginar, confirmar |
| `ON ERROR`, `BACKOUT TRANSACTION`, `ROLLBACK`, `ABEND` | exceção técnica: só documente o efeito para o ator (o que fica gravado, que mensagem aparece) |
| `NONE VALUE` no menu | exceção "opção inválida" do menu (fica no UC de navegação ou no mapa de funcionalidades) |

## 5. Regras, dados e estado

- Condição que decide negócio → regra no `1.5-regras/catalogo-regras.csv` (crie se faltar) e cite `RN-nnn` no passo.
- Dados: copie da coluna "Grava"/"Lê" da cadeia e da `matriz-crud.csv`. Para Adabas, o "arquivo" é a DDM (`DDM:NOME`); para Db2, a tabela.
- Pré e pós-condições dizem o **estado** da entidade antes e depois (código e nome), ligado ao ciclo de vida.

## 6. Exemplo curto

Menu `MENUPAG`, opção `'2'` (rótulo `2 - LIBERAR PAGAMENTO`), `CALLNAT 'PAGLIB'`; `PAGLIB` faz `FIND PEDIDO`, valida a situação e o valor (`REINPUT` com a mensagem), grava `CD-SIT := 'L'` e `UPDATE`, `END TRANSACTION`, `CALL 'MQPUT'`.

- UC-01 "Liberar pagamento do pedido", ator Usuário, gatilho menu MENUPAG opção 2, candidato C-002.
- Pré-condição: pedido em aberto (`CD-SIT` = `'A'`). Pós-condição: `CD-SIT` = `'L'`, data de liberação gravada, aviso enviado (INT-001).
- Exceções: "PEDIDO NAO ESTA EM ABERTO" (RN-001), "VALOR ABAIXO DO MINIMO" (RN-002, SIS se o mínimo for fixo no código e o negócio disser que deveria ser parâmetro).
- Pergunta: quem consome a fila MQ? O aviso sai depois do `END TRANSACTION`: se falhar, a liberação fica gravada sem aviso?

O exemplo completo e conferido está em `scripts/testes/especificacao/`.
