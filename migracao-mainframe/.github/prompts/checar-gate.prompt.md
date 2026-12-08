---
mode: agent
description: "Verifica um gate (1 ou 2) item a item contra os entregáveis e prepara a ata."
---
Use a skill [migracao-analise-metodo](../skills/migracao-analise-metodo/SKILL.md) e a referência [gates](../skills/migracao-analise-metodo/references/gates.md).

Gate: ${input:gate:1 ou 2}

1. Para cada item do checklist, procure a evidência em `entregaveis/` e marque ok, pendente (o que falta, onde) ou não se aplica.
2. Gate 1: procure termos do modelo-alvo nos entregáveis da Fase 1 (ex.: "Processo de pagamento", "Plano de obra", "Uso de cota", "Recurso externo", "v3") e reporte ocorrências.
3. Procure possíveis dados pessoais (sequências de 11 ou 14 dígitos, nomes próprios em CSVs) e reporte.
4. Preencha um rascunho da [ata](../../modelos/ata-gate.md) em `entregaveis/<fase>/gate-<n>/ata.md`. A aprovação é humana.
