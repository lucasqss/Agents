# Entregáveis da Fase 1: Análise do legado

> **Fase 1 é cega ao modelo-alvo.** Nada aqui usa nomes do modelo novo nem consulta o modelo-alvo. Nenhum dado pessoal real.

| Pasta | Subfase | Conteúdo esperado |
|---|---|---|
| `1.1-planejamento/` | Planejamento | `plano-analise.md` |
| `1.2-inventario/` | Inventário técnico | gerados pelos scripts: `extracao/<MODULO>/`, `matriz-crud.csv`, `layouts/`, `jobs/`, `jobs.json`, `cadeia-jobs.md`, `ddl-colunas.csv`, `ddm-campos.csv`, `inventario-extracao.md`, `inventario-natural.md`, `fila-modulos.csv`, `conferencia-fichas.md`, `candidatos-casos-uso.csv`, `candidatos-integracoes.csv`, `cadeias/C-nnn.md`, `mapa-menus.md`, `visao-mecanica.md`; feitos pelos modelos: `fichas-modulo/`, `sintese-<escopo>.md`, `inventario-fontes.md`; caminho manual: `fichas-programa/` |
| `1.3-perfilamento/` | Perfilamento e qualidade | `ficha-coluna.csv`, `relatorio-qualidade.md`, `scripts/<tabela>/`, resultados agregados (CSV), `perguntas.md` |
| `1.4-processo-atual/` | Processo atual | `sessao-<n>.md` (event storming), `hotspots.csv`, `glossario.md`, histórias do Domain Storytelling, questionário consolidado |
| `1.5-regras/` | Regras atuais | `catalogo-regras.csv` |
| `1.6-dominios-as-is/` | Domínios do as-is | `evidencias/`, `grupos-atualizacao.csv`, `grupos-atualizacao.md`, `modelo-dominio-as-is.md` |
| `1.7-especificacao-as-is/` | Especificação do as-is | `catalogo-casos-uso.csv`, `casos-uso/UC-nn-<nome>.md`, `ciclo-vida/<ENTIDADE>.md`, `catalogo-integracoes.csv`, `visao-geral-as-is.md`, `conferencia-especificacoes.md` (gerado) |
| `gate-1/` | Gate 1 | `ata.md` |

Modelos de cada arquivo em `../../modelos/`. Método e checklists na skill `migracao-analise-metodo`.
