# Evidências para descobrir domínios no legado

## Força de cada evidência

| Evidência | Pergunta que responde | Força para "atualizado junto" | Armadilhas |
|---|---|---|---|
| **E1. Código: mesma instrução** | O programa grava essas colunas no mesmo `INSERT`/`UPDATE`? | Alta | `REWRITE` de registro inteiro e `UPDATE` "de tudo" gravam junto o que não muda junto |
| **E1. Código: mesma unidade de trabalho** | Essas gravações acontecem no mesmo caminho lógico, antes do mesmo `COMMIT`? | Alta (online); média em batch | Em batch, `COMMIT` de checkpoint não é fronteira de negócio |
| **E2. Dados: mudança conjunta** | Entre dois snapshots, essas colunas mudaram nos mesmos registros? | Alta | Intervalo longo junta mudanças de momentos diferentes; intervalo curto tem pouca amostra |
| **E2. Assinatura de atualização** | Que conjuntos de colunas mudam de uma vez? | Alta | Assinaturas raras podem ser correções manuais |
| **E3. Coocorrência de preenchimento** | Essas colunas estão preenchidas nas mesmas linhas? | Baixa sozinha | Colunas sempre preenchidas coocorrem com tudo; foram excluídas dos blocos no script |
| **E4. Nascimento por estado** | Em que situação do pedido a coluna passa a ser preenchida? | Média | Ordem dos códigos ≠ ordem do processo; confirme a sequência |
| **E4. Por modalidade** | A coluna só existe para um tipo de pedido? | Média (subtipo) | Modalidade com pouco volume distorce percentuais |
| **E5. Estrutura** | Há chave, grupo repetido, `REDEFINES`, tabela filha? | Alta para entidade/coleção/subtipo | Chave técnica (sequencial) não prova identidade de negócio |
| **E6. Dono** | Que programa, job ou área grava? | Média para fronteira | Programa "faz-tudo" grava muitos grupos |
| **E7. Linguagem** | Como o negócio chama e descreve isso? | Alta para nomear e para fronteira | Mesma palavra com sentidos diferentes em áreas diferentes (glossário) |

## Combinando

- **E1 + E2 concordam**: grupo forte. Quase certamente um mesmo momento do processo ou uma mesma "coisa".
- **E1 diz junto, E2 diz separado**: o código grava por conveniência (registro inteiro). Use E2 e registre o conflito.
- **E2 diz junto, E1 diz separado**: dois programas diferentes rodam no mesmo intervalo, ou há um job que encadeia gravações. Investigue a cadeia de jobs.
- **E3 alto, E2 separado**: dados preenchidos ao longo do tempo no mesmo registro, por momentos diferentes. Provavelmente **momentos distintos** de uma entidade, ou entidades diferentes achatadas na mesma linha.
- **E4 mostra nascimento no mesmo estado**: reforça que o grupo pertence ao mesmo evento do processo.

## Gerando a evidência E2 na prática

1. Combine com o DBA duas descargas da mesma tabela, com o mesmo layout, em datas diferentes. Comece com 15 a 30 dias e ajuste pelo volume de mudanças.
2. Se houver tabela de histórico, log de auditoria ou arquivo de movimento diário (comum em batch), ele é melhor: cada par de versões consecutivas de um registro é uma mudança isolada.
3. Rode `10-mudanca-conjunta.sql` e exporte: contagem por coluna, assinaturas, grupos (limiar 0,8, testando 0,7 e 0,9) e dependências.
4. Se os grupos mudarem muito com o limiar, a evidência é fraca: amplie a amostra.

## Matriz de evidências (formato)

Uma linha por coluna (modelo `modelos/grupos-atualizacao.csv`):

```
tabela;coluna;grupo_codigo(E1);programas(E1/E6);grupo_mudanca(E2);bloco_preenchimento(E3);nasce_em_estado(E4);so_modalidade(E4);estrutura(E5);termo_negocio(E7);grupo_proposto;forca;conflito;observacao
```
