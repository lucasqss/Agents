# Requisitos da migração

## 1. Escopo de dados
| Conjunto | Critério | Volume estimado | Decisão |
|---|---|---|---|
| Pedidos em andamento | | | |
| Pedidos encerrados (histórico) | período: | | migra / área de consulta / não migra |

## 2. Estratégia de virada
- Abordagem: tudo de uma vez | por segmento | convivência
- Congelamento de entrada no legado: <...>
- Pedidos em andamento: ver `matriz-estados.csv` (ação na virada)

## 3. Rastreabilidade e auditoria
- Chave de origem guardada em todo registro migrado: <formato>
- Exigências regulatórias e de auditoria (confirmadas por compliance): <...>

## 4. Requisitos não funcionais
| Requisito | Valor |
|---|---|
| Volume total | |
| Janela de execução | |
| Reexecução (idempotência) | |
| Plano de volta (rollback) | |
| Desempenho mínimo | |
| LGPD / retenção | |

## 5. Premissas e restrições
- <...>
