# Checklists dos gates

Para cada item, registre: **ok**, **pendente** (com o que falta e o dono) ou **não se aplica** (com justificativa). O gate é aprovado em reunião formal, com ata (`modelos/ata-gate.md`). Pendências não críticas podem ser aceitas com dono e prazo, desde que registradas na ata.

## Gate 1: diagnóstico do legado aprovado

**Inventário (1.2)**
- [ ] Todas as tabelas no escopo estão no inventário, com volume e chaves.
- [ ] Todos os programas que **gravam** essas tabelas foram analisados (ficha do programa); os que só leem estão ao menos listados.
- [ ] Matriz CRUD consolidada; dependências não analisadas listadas.
- [ ] Cadeia de jobs e frequências conhecidas (ou pergunta registrada ao agendamento).

**Perfilamento (1.3)**
- [ ] Toda coluna no escopo tem ficha, com significado conhecido ou dúvida registrada com dono.
- [ ] Toda combinação de estado encontrada nos dados foi explicada ou está registrada como dúvida.
- [ ] Anomalias de qualidade classificadas e quantificadas.

**Processo e regras (1.4, 1.5)**
- [ ] Linha do tempo do processo atual transcrita e validada pelos participantes.
- [ ] Toda regra catalogada tem origem; as de política interna estão confirmadas pelo negócio ou registradas como dúvida.
- [ ] Regras que variam por versão do contrato estão marcadas (V), com a data de corte.
- [ ] Regras por limitação do sistema estão marcadas (SIS).
- [ ] Divergências entre fontes (contrato × portal × código × prática) registradas.

**Domínios do as-is (1.6)**
- [ ] Toda coluna está num grupo, é controle técnico, ou é dúvida.
- [ ] Toda entidade do as-is tem evidência, confiança, ciclo de vida e dono (ou lacuna registrada).
- [ ] Toda fronteira de domínio proposta tem critério explícito.
- [ ] **Nenhum entregável da Fase 1 usa o vocabulário do modelo-alvo** (verificação por busca de termos e por revisão).
- [ ] Modelo do as-is apresentado e validado pelo negócio.

**Especificação do as-is (1.7)**
- [ ] Todo candidato a caso de uso (`C-nnn`) está num caso de uso, numa fusão ou num descarte com motivo; todo candidato a integração (`I-nnn`) está no catálogo de integrações.
- [ ] `conferir_especificacoes.py` sem erros (citações, IDs de regra, caso de uso e integração, PlantUML).
- [ ] Casos de uso e ciclos de vida validados pelo negócio (status `validado`, com quem validou).
- [ ] Toda integração tem direção, meio, parceiro e casos de uso (ou pergunta com dono).
- [ ] Visão geral do as-is com mapa de funcionalidades, tecnologias encontradas e o que não foi analisado.

**Geral**
- [ ] Hotspots com dono e prazo.
- [ ] Nenhum dado sensível real nos entregáveis.

## Gate 2: solução definida

**Decisões e confronto (2.1, 2.2)**
- [ ] Hotspots críticos resolvidos; não críticos com dono e prazo.
- [ ] Confronto manual registrado pelo responsável pela análise (`2.2-confronto/decisoes-alvo.md`).
- [ ] Alvo revisado disponível e referenciado pelo mapeamento.
- [ ] Hotspots "não cabe no alvo revisado" da 2.3 resolvidos ou com dono e prazo.

**Mapeamento (2.3)**
- [ ] Toda coluna no escopo tem destino (migra, descarta, histórico); nenhuma "dúvida".
- [ ] Todo código encontrado nos dados tem de-para.
- [ ] Toda combinação de estado com registros tem estado de destino e, se houver pedidos em andamento, ação na virada.
- [ ] Tratamento de registros inválidos decidido pelo negócio, com volumes.
- [ ] Parâmetros por versão de contrato identificados.

**Requisitos e aceite (2.4, 2.5)**
- [ ] Escopo de dados e de histórico aprovado.
- [ ] Estratégia de virada e tratamento de pedidos em andamento aprovados.
- [ ] Requisitos não funcionais (volume, janela, reexecução, rollback, rastreio, LGPD) definidos.
- [ ] Exigências de compliance e auditoria confirmadas.
- [ ] Critérios de reconciliação e amostra de referência aprovados pelo negócio.

**Rastreabilidade (2.6)**
- [ ] RTM completa: toda regra e todo atributo de destino têm origem e caso de teste.
- [ ] Baseline aprovada; mudanças posteriores passam por solicitação de mudança.
