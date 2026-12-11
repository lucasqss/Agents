---
mode: agent
description: "Fase 1 · 1.2 · camada 1 (modelo menor: DeepSeek ou Qwen). Preenche a ficha extrativa de UM módulo (COBOL, Natural ou outra tecnologia) a partir da extração mecânica."
---
Você vai preencher a ficha de **um** módulo (programa COBOL, objeto Natural ou arquivo de outra tecnologia; a coluna `tecnologia` da fila diz qual). Siga os passos na ordem. Não pule passos.

**Fase 1: não consulte o modelo-alvo e não use dados pessoais reais.**

Módulo: ${input:modulo:nome do módulo, ou deixe vazio para pegar o próximo da fila}

## Passos

1. Se o módulo não foi informado, abra `entregaveis/fase-1-analise-legado/1.2-inventario/fila-modulos.csv` e pegue o primeiro com status `pendente` ou `refazer`. Se for `refazer`, leia o motivo na coluna `observacao` e em `conferencia-fichas.md`.
2. Abra `entregaveis/fase-1-analise-legado/1.2-inventario/extracao/<MODULO>/resumo-mecanico.md`. Ele já tem SQL, colunas, chamadas, condições e constantes. **Não repita essas tabelas**: use o resumo para se orientar.
3. Copie [o modelo da ficha](../../modelos/ficha-modulo.md) para `entregaveis/fase-1-analise-legado/1.2-inventario/fichas-modulo/<MODULO>.md`. Troque `NOME-DO-MODULO` e `NOME-DO-MODELO` (o nome do modelo que você é). Apague o comentário de instruções e o parágrafo `0000-EXEMPLO`.
4. Para **cada** arquivo de `extracao/<MODULO>/secoes/`, um de cada vez, na ordem:
   - leia só esse arquivo;
   - escreva na ficha um título `### NOME-DO-PARAGRAFO` com o nome exato que está no resumo mecânico: parágrafo ou seção (COBOL), `(PRINCIPAL)` ou nome da sub-rotina (Natural), `BLOCO-nn` (outras tecnologias). Parte em vários arquivos tem um título só;
   - escreva os itens: `- Faz:`, `- Condição:`, `- Grava campo:`, `- Cálculo:`, `- SQL:`, `- Chama:`. Só os que existirem;
   - salve a ficha antes de passar ao próximo arquivo.
5. Preencha `## Mudanças de situação` (todo `MOVE` de literal, `SET … TO TRUE` ou `:=` de literal para campo de situação, com a condição) e `## Constantes e literais` (use a tabela de constantes do resumo).
6. Escreva `## Propósito` por último, em uma frase.
7. Releia a ficha e confira as regras abaixo. **Não altere** `fila-modulos.csv`: o script de conferência atualiza.

## Regras

- **Copie, não interprete.** Código vai entre crases, **igual** ao arquivo (pode cortar o fim de um trecho longo com `...`).
- **Toda linha que começa com `- ` termina com a linha citada**, no formato `[L123]` ou `[L123-130]`. Use os números que aparecem antes do `|` no arquivo da seção.
- A linha citada tem que estar **dentro** do parágrafo do título acima.
- Se não souber, escreva `não sei`. Se não houver nada, escreva `- nenhum`.
- Não diga se uma regra é "de negócio" ou "técnica". Não proponha entidade, domínio, tabela ou nome novo. Não resuma o que não leu.
- Nome de tabela ou coluna só se estiver no resumo mecânico.

## Exemplo de itens bem feitos

```
### 3000-PAGAR

- Faz: decide a nova situação, soma um dia e grava a tabela TBPAG. [L38-51]
- Condição: `IF PAG-VL-DEST(1) > PAG-VL-CREDITO * WS-PERC-MAX` então `MOVE 'R' TO PAG-CD-SIT` [L38-40]
- Cálculo: `COMPUTE PAG-QT-DIAS = PAG-QT-DIAS + 1` [L44]
```

Ao terminar, responda só: o nome do módulo, quantos parágrafos você escreveu e as dúvidas. Para o próximo módulo, abra um **chat novo**.
