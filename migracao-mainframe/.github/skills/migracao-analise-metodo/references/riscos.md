# Riscos típicos da análise e mitigação

| Risco | Sinal | Mitigação |
|---|---|---|
| Regra escondida em programa | Comportamento nos dados que nenhuma fonte de negócio explica | Analisar todos os programas que gravam as tabelas (gate 1); comparar regras do código com o catálogo |
| Viés do modelo-alvo na Fase 1 | Entregáveis da Fase 1 com nomes do alvo; "isso vai virar X" | Fase 1 cega; modelo-alvo fora do kit e do contexto; verificação no gate 1 |
| Pedidos em andamento subestimados | Matriz de estados sem coluna de ação na virada | Quantificar pedidos por estado já no perfilamento; tratar na 2.3 e 2.4 |
| Dado inconsistente sem dono | Anomalias sem decisão | Toda anomalia com dono e volume; decisão do negócio na 2.3 |
| Regra que varia por versão do contrato tratada como única | Regras sem marca V; colunas que nascem/morrem por ano | Pergunta obrigatória "depende da data do grupo?"; perfil por ano |
| Histórico perdido no legado | Colunas sobrescritas; evento repetido grava por cima | Registrar como ponto de dor; buscar outra fonte (movimento, log, GDG) |
| Evidência fraca de atualização conjunta | Grupos mudam muito com o limiar | Ampliar amostra; usar arquivo de movimento ou log |
| Burocracia de mudança no cascata | Toda descoberta vira solicitação de mudança | Ciclos curtos dentro de cada fase; baseline só no gate |
| Dados sensíveis no repositório ou no chat | CPF, nomes ou contas em CSV ou conversa | Só agregados; revisão no gate; mascaramento na extração |
| Especialistas indisponíveis | Hotspots sem resposta | Patrocinador define quem decide (1.1); prazo por hotspot |
