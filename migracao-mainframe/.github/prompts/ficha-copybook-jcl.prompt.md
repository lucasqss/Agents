---
mode: agent
description: "Fase 1 · 1.2 · camada 1 (modelo menor). Completa o que o script não reconheceu em layouts de copybook ou em jobs JCL."
---
**Fase 1: não consulte o modelo-alvo e não use dados pessoais reais.**

Arquivo: ${input:arquivo:caminho de layouts/<COPYBOOK>.md ou jobs/<JOB>.md em entregaveis/fase-1-analise-legado/1.2-inventario/}

## Passos

1. Abra o arquivo informado e vá para a seção `## Não reconhecido`. Se estiver vazia, responda "nada a completar" e pare.
2. Para cada linha da seção, abra o fonte em `legado/` (o caminho está no cabeçalho do arquivo) e leia **só** as linhas citadas e as 10 seguintes.
3. Crie, no fim do arquivo, a seção `## Complemento (camada 1)` com um item por linha não reconhecida:
   - `- [Lnnn] o que é: <PROC não expandida | RENAMES | instrução desconhecida | outro>; o que faz: <uma frase>; trecho: \`<copiado>\``
4. **Não altere** as tabelas geradas pelo script: elas são regravadas a cada extração. Se o script errou, escreva `- erro do script: …` no complemento.

## Regras

- Copie, não interprete. Trecho copiado entre crases, igual ao fonte.
- Toda linha cita `[Lnnn]` do fonte.
- Se não souber, escreva `não sei`.
