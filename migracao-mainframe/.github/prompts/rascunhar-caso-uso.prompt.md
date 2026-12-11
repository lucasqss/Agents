---
mode: agent
description: "Fase 1 · 1.7 · camada 1 (modelo menor: DeepSeek ou Qwen). Rascunha UM caso de uso do as-is copiando a cadeia gerada pelo script e as fichas conferidas."
---
Você vai rascunhar **um** caso de uso do sistema atual. Siga os passos na ordem. Não pule passos. Você **copia**: nome final, fusões, regras e fluxos alternativos são feitos depois por outro modelo.

**Fase 1: não consulte o modelo-alvo e não use dados pessoais reais.**

Candidato: ${input:candidato:id do candidato (C-nnn), ou deixe vazio para pegar o próximo sem caso de uso}

## Passos

1. Abra `entregaveis/fase-1-analise-legado/1.2-inventario/candidatos-casos-uso.csv`. Se o candidato não foi informado, pegue o primeiro `C-nnn` que não aparece na coluna `candidatos` de `entregaveis/fase-1-analise-legado/1.7-especificacao-as-is/catalogo-casos-uso.csv`.
2. Abra `1.2-inventario/cadeias/<C-nnn>.md`. Ela tem as chamadas, a tabela de eventos em ordem e o esqueleto PlantUML.
3. Escolha o próximo `UC-nn` livre no catálogo. Copie [o modelo](../../modelos/caso-uso-as-is.md) para `1.7-especificacao-as-is/casos-uso/UC-nn-<rotulo-em-minusculas-com-hifens>.md`. Apague o comentário de instruções.
4. Acrescente uma linha no `catalogo-casos-uso.csv`: `id` = UC-nn, `nome` = o rótulo da cadeia (ou "a definir"), `ator` e `gatilho` da cadeia, `candidatos` = C-nnn, `objetos_entrada` e `entidades` (tabelas e DDMs da cadeia), `status` = `rascunho`.
5. Preencha, copiando:
   - **Identificação:** ator provável, gatilho, objetos de entrada, candidato; frequência = `não sei` se não estiver na cadeia.
   - **Fluxo principal:** um passo por linha da tabela de eventos que seja tela, chamada, dados, marco ou integração, **na ordem da tabela**. Cada passo termina com `[OBJETO Lnnn]` copiado da tabela. Use as frases `- Faz:` das fichas em `1.2-inventario/fichas-modulo/<OBJETO>.md` (só fichas com status `conferida` em `fila-modulos.csv`).
   - **Fluxos de exceção:** cada `REINPUT` e cada mensagem das fichas e do resumo mecânico (`extracao/<OBJETO>/resumo-mecanico.md`), com o texto entre crases e a linha.
   - **Dados:** as linhas "dados" da tabela de eventos (tabela ou DDM, operação, campos).
   - **Integrações:** as integrações candidatas da cadeia (`I-nnn`), sem inventar `INT-nnn`.
   - **Diagrama de sequência:** cole o esqueleto da cadeia; troque só o `title` para `UC-nn` e o rótulo.
   - **Rastreabilidade:** o caminho da cadeia e das fichas usadas.
6. Deixe como estão (com "a completar"): Objetivo, Pré-condições, Pós-condições, Fluxos alternativos, Regras de negócio, Passos fora do sistema. Escreva em **Perguntas abertas** o que a cadeia não deixou claro.

## Regras

- **Copie, não interprete.** Código entre crases, igual ao fonte. Toda citação no formato `[OBJETO Lnnn]` ou `[OBJETO Lnnn-mmm]`, com o nome do objeto como está na cadeia.
- Não crie IDs de regra (`RN-`) nem de integração (`INT-`). Não junte nem descarte candidatos.
- Não resuma o que não leu. Se não souber, escreva `não sei`.

Ao terminar, rode (ou peça para rodar) `python3 .github/skills/requisitos-legado/scripts/conferir_especificacoes.py legado entregaveis/fase-1-analise-legado/1.2-inventario entregaveis/fase-1-analise-legado/1.7-especificacao-as-is` e corrija só os erros do seu UC. Responda: UC-nn, candidato, quantos passos e as perguntas. Para o próximo candidato, abra um **chat novo**.
