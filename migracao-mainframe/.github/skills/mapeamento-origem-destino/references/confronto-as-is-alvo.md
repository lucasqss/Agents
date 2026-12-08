# Confronto entre o modelo do as-is e o modelo-alvo (subfase 2.2)

O modelo do as-is foi construído **sem** olhar o alvo. Agora os dois são comparados para revisar o alvo com base no que o legado revelou.

## Passos

1. Liste os elementos do as-is: domínios, entidades, valores, coleções, subtipos, ciclos de vida, relações, pontos de dor.
2. Liste os elementos do alvo: agregados, conceitos internos, estados, eventos, regras (em `docs/fase-2-insumos/modelo-alvo-v3/modelo-de-dominio.md` e `transicoes-e-guardas.md`).
3. Para cada elemento, uma linha em `confronto-as-is-alvo.csv`:

```
id;elemento_as_is;elemento_alvo;situacao(coincide|diverge|so_as_is|so_alvo);evidencia_legado;analise;decisao(alterar_alvo|contorno_legado|hotspot);decisao_ref;dono;prazo
```

4. Perguntas para cada divergência:
   - O legado guarda isso porque o **negócio precisa**, ou por limitação técnica (**SIS**)?
   - O alvo deixou de fora algo que acontece de verdade (evento, estado, coleção)?
   - O alvo separa o que o legado mostra que muda junto (risco de consistência), ou junta o que o legado mostra que muda separado (risco de contenção)?
   - O ciclo de vida do alvo cobre todas as combinações de estado encontradas nos dados?
   - Os pedidos em andamento no legado conseguem cair num estado válido do alvo?
5. Decisões "alterar alvo" viram itens de decisão no padrão do modelo (`DV3-nn`), com contexto, decisão e consequência.

## Eventos do alvo para conferir com o event storming

Lista do modelo v3 no momento da cópia (confira o arquivo, que pode ter mudado):

| Agregado do alvo | Eventos |
|---|---|
| Processo de pagamento | criado, aprovado, encerrado, cancelado, expirado, reprovado |
| Plano de obra | em execução, etapa liberada, concluído, desfeito, interrompido |
| Pagamento | confirmado, devolvido |
| Garantia | registrada |
| Recurso externo | liberado, negado |
| Documento | aprovado, recusado |
| Proposta de alteração | aceita, recusada |
| Modelo de processo | nova versão publicada |

Pontos a conferir com atenção (levantados durante o planejamento do event storming, `[INFERÊNCIA]`):
- garantia **pessoal** aceita (fiança de serviços), que não passa por registro;
- condições de pagamento conferidas, e pagamento suspenso por condição que falhou;
- sobra destinada, e pagamentos ao consorciado fora da utilização normal;
- rendimento apurado até a véspera do pagamento;
- tarifa cobrada (pagamento à administradora);
- eventos de fronteira: crédito disponibilizado, DFI passou a incidir, garantia baixada.

Para cada diferença: o alvo ganha evento ou estado; ou é contorno do legado; ou é hotspot.
