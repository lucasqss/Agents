# Instruções do Copilot

- Responda em **português do Brasil**.
- Siga o [`AGENTS.md`](../AGENTS.md) da raiz: ele lista as skills, os prompts e as regras do projeto.
- **Fase 1 (análise do legado) é cega ao modelo-alvo.** Não consulte o modelo-alvo, onde quer que esteja, e não use nomes do modelo novo em tarefas da Fase 1.
- **O confronto as-is × alvo (2.2) é manual.** Nenhum agente compara o as-is com o alvo nem propõe mudanças no alvo. Na Fase 2, o mapeamento parte do alvo revisado que o usuário fornecer.
- **Dados sensíveis:** nunca peça, aceite, grave ou repita CPF, CNPJ, nomes, contas ou endereços reais. Trabalhe só com layout, código e resultados agregados.
- Toda afirmação sobre regra ou dado cita a origem (contrato, portal, formulário, política interna, código com linha, dado com script, negócio, inferência). Não invente significado: registre como pergunta.
- Antes de uma tarefa, leia o `SKILL.md` indicado no `AGENTS.md` e só as referências que ele mandar abrir.
- Salve entregáveis em `entregaveis/`, usando os modelos de `modelos/`.
- **Legado em camadas.** Com muitos módulos, rode os extratores (`extrair_cobol.py`, `extrair_natural.py`, `extrair_generico.py`), faça as fichas com `/ficha-modulo` (modelo menor), confira com `conferir_fichas.py` e analise com `/sintetizar-modulos` (modelo forte), sem ler o fonte inteiro.
- **Especificação do as-is (1.7).** `montar_candidatos.py` gera candidatos e cadeias; `/rascunhar-caso-uso` (modelo menor) copia; `conferir_especificacoes.py` confere; `/especificar-caso-uso`, `/especificar-ciclo-vida`, `/catalogar-integracoes`, `/visao-geral-as-is` (modelo forte) fecham. Toda afirmação cita `[OBJETO Lnnn]`, regras por `RN-nnn`, diagramas em PlantUML. Skill `requisitos-legado`.
