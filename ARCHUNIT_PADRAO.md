# Padrão de arquitetura verificado por ArchUnit

> **Para quem é:** para um agente (Claude) que vai **reestruturar um projeto Java/Quarkus existente** neste padrão e **escrever as fitness functions em ArchUnit** a partir deste documento, sem acesso ao projeto de origem.
>
> **Origem:** consolidado da branch `claude/remove-non-inherited-skills-b58sib` (skill `arquiteto-padrao` e projetos `exemplo-negocial` e `exemplo-testes`), a versão mais madura das regras.
>
> **Como ler:** a seção 1 traz as decisões, a 2 o layout de pastas, a 3 a infraestrutura dos testes, a 4 o catálogo de regras (o contrato), a 5 o processo para adequar um projeto legado e a 6 os critérios de pronto. Se algum trecho for ambíguo, **pare e pergunte ao dono da arquitetura** em vez de improvisar.

---

## 0. Regras de ouro para o agente

1. **Você não decide arquitetura.** Escolha um dos três tipos de componente (Negocial, ACL ou BFF, seção 1.2) e siga a estrutura dele. Se o projeto não couber em nenhum, pare e pergunte.
2. **Quando uma regra falha, o código está errado, não a regra.** Mova ou reescreva o código e nunca afrouxe a regra para o build passar.
3. **Não use `allowEmptyShould(true)`, `FreezingArchRule`, `@ArchIgnore` ou exceções** além dos que este documento lista. A única exceção é o baseline temporário da seção 5.
4. **Nenhuma regra cita o nome do projeto.** Todos os pacotes são montados a partir do pacote raiz descoberto em tempo de execução (seção 3.1), para que a pasta de regras seja copiável entre projetos.
5. **Toda regra tem ID estável, título e motivo com "Corrija:"** (seção 3.4). Um ID nunca é reaproveitado.
6. **Não crie pastas `shared`, `common`, `util`, `command` nem `query`.**

---

## 1. Decisões de arquitetura

### 1.1 Princípios

- **Camadas no topo, agregados dentro delas.** O caminho de qualquer arquivo responde a duas perguntas, nesta ordem: *que tipo de coisa é?* (dá a camada) e *de qual agregado é?* (dá a subpasta).
- **O domínio é Java puro**, sem framework e sem conhecer as outras camadas, testável sem subir o Quarkus.
- **A escrita passa pelo domínio; a leitura de tela não passa.** Não há pastas de CQRS: o comando usa a interface de repositório do domínio, e a consulta usa `*QueryRepository` com um record de projeção em `persistence/<agregado>/`.
- **Um caso de uso por classe** (`*UseCase`), com um único método público. A transação (`@Transactional`) vive só no caso de uso.
- **Sistemas externos só entram pelo `gateway/<sistema>/`.** Só caso de uso chama `*Gateway`. Client, DTO e classes de jar de outro sistema não saem do gateway.
- **Agregados não se conhecem no domínio:** guarde só o id do outro (`Long clienteId`), e quem junta os dois é o caso de uso.
- **Persistência com Jakarta Data** (`@Repository`, `@Find`, `@Insert`, `@Query` em HQL). **Panache é proibido.**

### 1.2 Tipos de componente

| | Negocial | ACL | BFF |
|---|---|---|---|
| Existe para | regra e dados de um bounded context | traduzir entre um sistema externo e o nosso vocabulário | adaptar os negociais para **um** canal |
| Banco | um, só dele | nenhum | nenhum |
| Regra de negócio | sim, só aqui | não | não |
| Camadas permitidas (`Tipo.CAMADAS`) | `entrypoint`, `application`, `domain`, `persistence`, `gateway` | `entrypoint`, `application`, `translator`, `gateway` | `entrypoint`, `application`, `gateway` |
| Fluxo | entrypoint → application → domain / persistence / gateway | entrypoint → application → gateway e translator | entrypoint/&lt;canal&gt; → application → gateway/&lt;negocial&gt; |

Como decidir:

1. Tem regra de negócio ou é dono de dados? Então é **Negocial**. Processo longo com estado próprio também é Negocial.
2. Traduz o vocabulário de um sistema externo? Então é **ACL**, mas só se pelo menos uma destas valer: 2 ou mais negociais consomem o sistema; ele exige isolamento (cache, rate limit, circuit breaker); uma política exige segurança separada. Se nenhuma valer, a tradução vira `gateway/<sistema>/` dentro do negocial.
3. Compõe dados para um canal? Então é **BFF**, mas só se a tela compõe 2 ou mais negociais, ou se o canal tem ritmo de deploy próprio. Se não, vira `entrypoint/<canal>/<agregado>/` dentro do negocial.
4. Faz leitura que cruza dados de 2 ou mais negociais? **Pare e pergunte** (é o tipo "Consulta", reservado).
5. Na dúvida, escolha a solução **interna** ao negocial.

Quem chama quem: o front chama só o BFF do seu canal; o BFF chama negociais; um negocial chama outro negocial ou um ACL; um ACL chama o sistema externo. **São proibidos:** negocial chamando BFF; BFF chamando BFF, ACL ou sistema externo; ACL chamando ACL; e qualquer componente lendo o banco de outro. Isso não é verificável por ArchUnit dentro de um componente: confira antes de criar um `gateway/<sistema>/`.

---

## 2. Layout de pastas (tipo Negocial)

```text
src/main/java/<pacote raiz>/
├── entrypoint/
│   ├── rest/<agregado>/          XResource, XQueryResource, XRequest, XResponse   (API neutra)
│   ├── <canal>/                  web, mobile, taa...  (qualquer subpacote que não seja rest/mensageria/batch/apresentacao)
│   │   ├── Padrao<Canal>.java    padrão de apresentação do canal (único arquivo na raiz do canal)
│   │   └── <agregado>/           X<Canal>Resource, X<Canal>Response, X<Canal>Assembler
│   ├── mensageria/<agregado>/    consumidores (só chamam use case)
│   ├── batch/<agregado>/         jobs (só chamam use case)
│   ├── apresentacao/             Formatador, Rotulos, PadraoApresentacao (base comum aos canais)
│   ├── ExceptionMappers.java, ErroResponse.java, IdCriado.java
├── application/
│   ├── <agregado>/               <Verbo><Agregado>UseCase (1 operação cada), DadosX (records de comando)
│   ├── NaoEncontradoException.java, ConflitoException.java, Pagina.java
├── domain/
│   ├── <agregado>/               entidade de domínio, XRepository (interface), value objects
│   │   ├── fluxo/                estados, ações, tabela de transições (opcional)
│   │   └── tipo/                 variações por tipo (opcional)
│   ├── DominioException.java, Dinheiro.java
├── persistence/
│   └── <agregado>/               XEntity (JPA), XDataRepository (Jakarta Data), XMapper,
│                                 XRepositoryAdapter (implementa domain XRepository),
│                                 XQueryRepository + records de projeção (leitura de tela)
└── gateway/
    ├── <sistema>/                XClient (@RegisterRestClient), DTOs externos, XGateway,
    │                             XGatewayAdapter (implementa interface do domínio, se preciso), records próprios
    └── SistemaExternoIndisponivelException.java

src/test/java/<pacote raiz>/arquitetura/     ← as fitness functions (seção 3)
```

Regras de layout:

- **A via vem antes do agregado:** `entrypoint/mobile/cota/`, nunca `entrypoint/cota/mobile/`.
- **Um Resource por agregado.** Na raiz de um canal fica apenas o `Padrao<Canal>`.
- **`gateway` se organiza por sistema externo**, não por agregado.
- **Na raiz de uma camada** ficam apenas `package-info`, `ExceptionMappers`, `ErroResponse`, `IdCriado`, `Pagina`, `Dinheiro` e classes `*Exception`, e só quando 2 ou mais agregados as usam. Para qualquer outra coisa, pergunte.
- **Subpastas dentro de `domain/<agregado>/`** têm nome do conceito (`fluxo`, `tipo`), nunca de padrão ou técnica, e dependências num só sentido: `fluxo` ← `tipo` ← raiz do agregado.
- **Toda camada tem `package-info.java`** descrevendo o pacote. O Javadoc das classes de padrão declara o padrão e a fonte (ex.: `Padrão: Data Mapper [PoEAA].`).

**ACL** troca `domain` e `persistence` por `translator/<sistema>/XTranslator`: uma classe `final`, com métodos estáticos, que converte o modelo externo no record do nosso vocabulário. O gateway devolve o modelo externo e o use case passa pelo translator.
**BFF** tem só `entrypoint/<canal>/<recurso>/`, `application/<recurso>/` e `gateway/<negocial>/`, sem translator. O use case compõe os dados e o Assembler formata.

---

## 3. Infraestrutura das fitness functions

Todos os arquivos ficam em **`src/test/java/<pacote raiz>/arquitetura/`**, no mesmo pacote. Não use `import static`; chame `Raiz.pacote(...)`, `ArchRuleDefinition.noClasses()` etc. pelo nome da classe.

Dependência de teste: `com.tngtech.archunit:archunit-junit5` **1.4.1** (scope `test`), executada no `./mvnw verify` (Surefire).

| Arquivo | Papel |
|---|---|
| `Raiz.java` | descobre o pacote raiz, configura o ArchUnit e oferece os montadores de padrão |
| `Tipo.java` | declara `NOME` e `CAMADAS` do componente (um arquivo por tipo) |
| `Condicoes.java` | predicados e condições customizados e os nomes das anotações opcionais |
| `ClassesExternas.java` | identifica classes que vêm de jars de outros sistemas; é **o único arquivo editado por projeto** |
| `FormatoDaFalha.java` | formata a mensagem de falha (Regra / Por quê / Corrija / Onde) |
| `ArquiteturaTest.java` | `@AnalyzeClasses(locations = Raiz.class, importOptions = DoNotIncludeTests.class)`, com um campo `ArchTests.in(RegrasX.class)` por grupo |
| `Regras*.java` | um arquivo por grupo de regras (seção 4) |
| `CatalogoDeRegrasTest.java` | teste JUnit que valida o formato de todas as regras |

### 3.1 `Raiz`

- `PACOTE` é o pacote de `Raiz` sem o sufixo `.arquitetura`. Se a pasta não terminar em `.arquitetura`, lança `IllegalStateException`.
- Implementa `LocationProvider`, devolvendo `Locations.ofPackage(PACOTE)`.
- Num bloco `static`, define `archRule.failOnEmptyShould=false` (regras de pastas que o componente não tem passam vazias) e `failureDisplayFormat=FormatoDaFalha`.
- Montadores:
  - `pacote("domain")` → `<raiz>.domain..`, o pacote e seus subpacotes;
  - `exato("entrypoint")` → `<raiz>.entrypoint`, só o pacote;
  - `emQualquer("entrypoint")` → `<raiz>..entrypoint..`.

### 3.2 `Condicoes`

- **Anotações pelo nome (String)**, nunca por `.class`, porque ACL e BFF não têm essas dependências e a pasta precisa compilar:
  - `ENTITY = "jakarta.persistence.Entity"`
  - `REPOSITORY = "jakarta.data.repository.Repository"`
  - `TRANSACTIONAL = "jakarta.transaction.Transactional"`
  - `REST_CLIENT = "org.eclipse.microprofile.rest.client.inject.RegisterRestClient"`
- `estaoEmCanal()`: classe sob `entrypoint.<via>` em que `<via>` não é `rest`, `mensageria`, `batch` nem `apresentacao`. Nenhuma regra lista os canais, então um canal novo herda todas as regras automaticamente.
- `internoDoGateway()`: classe em `gateway` que não é fachada (sufixo `Gateway`, `GatewayAdapter` ou `Exception`) e que é modelo externo, ou que depende diretamente de um. É **modelo externo** a classe que tem sufixo `Client` ou é anotada com `REST_CLIENT`, a que depende de uma classe de `ClassesExternas` ou a que é usada, direta ou transitivamente, por uma dessas.
- `implementaInterfaceDoDominio()`, `usamGateway()`, e `usamDominio()` (dependência direta de algo em `domain`; é assim que se identifica um caso de uso **de escrita**).
- `implementacaoDaEscrita()`: classe em `persistence` com sufixo `DataRepository`, `Mapper` ou `RepositoryAdapter`.
- `terUmUnicoMetodoPublico()`: exatamente um método público declarado, sem contar os sintéticos.
- `naoRetornarTipoDe(camada)` e `naoRetornarModeloExterno()`: condições sobre o tipo de retorno de métodos.
- `ondeOModeloExternoPode()`: devolve `gateway`; se `Tipo.CAMADAS` contém `translator` (ACL), devolve também `translator` e `application`.
- `estarNoUnicoCanal()`: todas as classes de canal ficam no mesmo segmento `entrypoint.<canal>` (usada no BFF).

### 3.3 `ClassesExternas`

- Uma classe é externa quando vem de um jar cujo `groupId` está em `CONFIGURACAO`. O `groupId` é lido de `META-INF/maven/<groupId>/<artifactId>/pom.properties` dentro do jar; sem esse descritor, é deduzido pela pasta do repositório Maven local.
- `CONFIGURACAO` inclui o marcador `${project.groupId}`, resolvido a partir do `pom.xml`, do `<groupId>` ou do `<parent><groupId>`. Isso cobre o catálogo corporativo, que compartilha o `groupId` do componente. Acrescente um `groupId` por sistema externo usado.
- Classes do próprio pacote raiz nunca são externas. `PACOTES_QUE_NAO_SAO_EXTERNOS` lista exceções, como bibliotecas internas da equipe que usam o mesmo `groupId`.
- Acrescentar um sistema externo é esperado. **Remover um `groupId` para o build passar é afrouxar regra.**

### 3.4 Formato obrigatório de cada regra

```java
@ArchTest
static final ArchRule dom008AgregadosIndependentes = SlicesRuleDefinition.slices()
        .matching(Raiz.pacote("domain.(*)"))
        .should().notDependOnEachOther()
        .allowEmptyShould(true)                     // se houver, vem ANTES do .as
        .as("DOM-008: UM AGREGADO NÃO PODE DEPENDER DE OUTRO NO DOMÍNIO")
        .because("o agregado guarda só o id do outro; assim cada um muda sem arrastar o resto."
                + " Corrija: troque a referência pelo id e coordene os dois agregados no use case");
```

- O ID segue `ABC-NNN`, com o prefixo do grupo e o próximo número livre do arquivo. **IDs aposentados não voltam** (CAN-002 e CAN-003 estão aposentados).
- O título vem em CAIXA ALTA no `.as(...)`, e o `.because(...)` traz o motivo seguido de ` Corrija: <ação concreta>`.
- O nome do campo começa pelo ID em minúsculas: `dom008...`.
- **Uma regra, um motivo.** Se a frase tem "nem", "ou" ou uma lista de assuntos, quebre em várias regras.
- `CatalogoDeRegrasTest` percorre os campos `ArchTests` de `ArquiteturaTest` e, em cada `Regras*`, todo `static ArchRule`. Ele falha se a descrição não casar `^([A-Z]{3})-(\d{3}): ([^a-z]+), because (.+)$`, se um ID se repetir, se o prefixo variar dentro do mesmo arquivo ou se o nome do campo não começar pelo ID.
- `FormatoDaFalha` quebra a descrição em `, because ` e ` Corrija: ` e imprime:

```text
VIOLAÇÃO DE ARQUITETURA (N ocorrências)
  Regra:   DOM-001: DOMÍNIO NÃO PODE DEPENDER DE FRAMEWORK
  Por quê: ...
  Corrija: ...
  Onde:
    - <violação>
```

---

## 4. Catálogo de regras (o contrato)

Notação: `P(x)` = `Raiz.pacote(x)`, `E(x)` = `Raiz.exato(x)`, `Q(x)` = `Raiz.emQualquer(x)`.
**Tipos:** **T** = todos (Negocial, ACL, BFF); **N** = só Negocial; **A** = só ACL; **B** = só BFF. Regras de **T** que citam uma camada inexistente no tipo passam vazias.
**Vazio permitido:** marque `allowEmptyShould(true)` só onde a coluna diz "sim". Nas demais regras, `failOnEmptyShould=false` já cobre a falta de classes; **GER-001 é a única com `allowEmptyShould(false)`.**

### 4.1 GER: estrutura geral (`RegrasGerais`), tipos T

| ID | Título | Implementação | Vazio |
|---|---|---|---|
| GER-001 | TODO CÓDIGO FICA EM UMA DAS CAMADAS DO TIPO DO COMPONENTE | `classes().should().resideInAnyPackage(Tipo.CAMADAS → P(c))`. O motivo cita `Tipo.NOME` e as camadas. A regra **nunca** passa vazia: se nenhuma classe for importada, a pasta `arquitetura` está no pacote errado. | **não** (`false`) |
| GER-002 | SEM CICLOS ENTRE PACOTES | `slices().matching(PACOTE + ".(*).(*)..").should().beFreeOfCycles()`, com fatias por camada e agregado | — |
| GER-003 | RAIZ DA CAMADA SÓ ACEITA OS TIPOS LISTADOS | classes em `E(entrypoint\|application\|domain\|persistence\|gateway\|translator)` devem casar o nome com `.*\.(ExceptionMappers\|ErroResponse\|IdCriado\|Pagina\|Dinheiro\|package-info\|[A-Za-z]*Exception)(\$.*)?` | — |
| GER-004 | NÃO EXISTEM PASTAS SHARED, COMMON, UTIL, COMMAND NEM QUERY | `noClasses().should().resideInAnyPackage(Q(shared), Q(common), Q(util), Q(command), Q(query))` | — |
| GER-005 | ENDPOINT FICA EM ENTRYPOINT.&lt;VIA&gt;.&lt;AGREGADO&gt; | classes com `@jakarta.ws.rs.Path` e sem `REST_CLIENT` devem estar em `E("entrypoint.*.*")` | — |

### 4.2 DOM: domínio puro (`RegrasDominio`), tipo N

Todas as regras são `noClasses().that().resideInAPackage(P(domain)).should().dependOnClassesThat()...`, exceto a DOM-008.

| ID | Título | Pacotes proibidos para o domínio | Vazio |
|---|---|---|---|
| DOM-001 | DOMÍNIO NÃO PODE DEPENDER DE FRAMEWORK | `jakarta.enterprise..`, `jakarta.inject..`, `jakarta.transaction..`, `io.quarkus..`, `org.eclipse.microprofile..` | — |
| DOM-002 | DOMÍNIO NÃO PODE DEPENDER DE PERSISTÊNCIA | `jakarta.persistence..`, `jakarta.data..`, `org.hibernate..`, `P(persistence)` | — |
| DOM-003 | DOMÍNIO NÃO PODE DEPENDER DE APPLICATION (SERVICE LAYER) | `P(application)` | — |
| DOM-004 | DOMÍNIO NÃO PODE DEPENDER DE GATEWAY EXTERNO | `P(gateway)`. Se a regra precisa do sistema externo, declare a interface no domínio e implemente-a num `*GatewayAdapter`. | — |
| DOM-005 | DOMÍNIO NÃO PODE DEPENDER DE HTTP NEM DO ENTRYPOINT | `jakarta.ws.rs..`, `P(entrypoint)`. Lance `DominioException` e traduza no `ExceptionMappers`. | — |
| DOM-006 | DOMÍNIO NÃO PODE USAR BEAN VALIDATION | `jakarta.validation..` | — |
| DOM-007 | DOMÍNIO NÃO PODE DEPENDER DE APRESENTAÇÃO DE CANAL | `P(entrypoint.apresentacao)` | — |
| DOM-008 | UM AGREGADO NÃO PODE DEPENDER DE OUTRO NO DOMÍNIO | `slices().matching(P("domain.(*)")).should().notDependOnEachOther()` | sim |

### 4.3 CMD: escrita e casos de uso (`RegrasEscrita`), tipos T (as regras de persistência ficam vazias em ACL e BFF)

| ID | Título | Implementação | Vazio |
|---|---|---|---|
| CMD-001 | CASO DE USO QUE USA O DOMÍNIO NÃO PODE USAR *QUERYREPOSITORY | em `P(application)`, as classes `usamDominio()` não podem depender de classe com sufixo `QueryRepository` | — |
| CMD-002 | USE CASE NÃO PODE USAR A IMPLEMENTAÇÃO DO REPOSITÓRIO | `P(application)` não depende de `implementacaoDaEscrita()` | — |
| CMD-003 | USE CASE NÃO PODE USAR ENTIDADE JPA | `P(application)` não depende de sufixo `Entity` nem de `jakarta.persistence..` ou `io.quarkus.hibernate..` | — |
| CMD-004 | ENTRYPOINT NÃO PODE ACESSAR O BANCO | `P(entrypoint)` não depende de sufixo `Entity` nem de `implementacaoDaEscrita()` | — |
| CMD-005 | A IMPLEMENTAÇÃO DA ESCRITA SÓ É USADA PELA INTERFACE DO DOMÍNIO | fora de `P(persistence)`, ninguém depende de `implementacaoDaEscrita()`, que é resolvida via CDI | — |
| CMD-006 | IMPLEMENTAÇÃO DE INTERFACE DO DOMÍNIO QUE CHAMA SISTEMA EXTERNO É UM *GATEWAYADAPTER EM GATEWAY | classes que satisfazem `implementaInterfaceDoDominio()` e `usamGateway()` devem estar em `P(gateway)` e ter o sufixo `GatewayAdapter` | sim |
| CMD-007 | *GATEWAYADAPTER SÓ LIGA O DOMÍNIO AO GATEWAY EXTERNO | sufixo `GatewayAdapter` não depende de `P(application)`, `P(persistence)` nem `P(entrypoint)` | sim |
| CMD-008 | *GATEWAYADAPTER SÓ É USADO PELA INTERFACE DO DOMÍNIO | `noClasses().should().dependOnClassesThat().haveSimpleNameEndingWith("GatewayAdapter")` | sim |
| CMD-009 | *USECASE TEM UM ÚNICO MÉTODO PÚBLICO | sufixo `UseCase` deve satisfazer `terUmUnicoMetodoPublico()` | — |
| CMD-010 | CASO DE USO QUE USA O DOMÍNIO NÃO PODE USAR JAKARTA DATA | em `P(application)`, as classes `usamDominio()` não podem depender de `jakarta.data..` | — |

### 4.4 QRY: leitura de tela (`RegrasLeitura`), tipos T

| ID | Título | Implementação |
|---|---|---|
| QRY-001 | *QUERYREPOSITORY NÃO PODE DEPENDER DO DOMÍNIO | sufixo `QueryRepository` não depende de `P(domain)` |
| QRY-002 | PERSISTENCE NÃO PODE DEPENDER DE APPLICATION NEM ENTRYPOINT | `P(persistence)` não depende de `P(application)` nem de `P(entrypoint)` |
| QRY-003 | ENTRYPOINT NÃO PODE CHAMAR REPOSITÓRIO | `P(entrypoint)` não depende de classe anotada com `REPOSITORY`; do repositório, o entrypoint só vê os records projetados |

### 4.5 SHR: entidades e gateways (`RegrasPersistenciaEGateway`), tipos T (o prefixo é histórico e não muda)

| ID | Título | Implementação | Vazio |
|---|---|---|---|
| SHR-001 | GATEWAY NÃO PODE DEPENDER DAS OUTRAS CAMADAS | classes em `P(gateway)` sem o sufixo `GatewayAdapter` não dependem de `P(application\|domain\|entrypoint\|persistence\|translator)` | — |
| SHR-002 | ENTIDADE JPA NÃO TEM REGRA DE NEGÓCIO | métodos não sintéticos de classes com sufixo `Entity` devem casar `(get\|set\|is)[A-Z].*` | — |
| SHR-003 | CLIENT E MODELO DE SISTEMA EXTERNO NÃO SAEM DO GATEWAY | fora de `ondeOModeloExternoPode()`, ninguém depende de `internoDoGateway()` | — |
| SHR-004 | SÓ USE CASE CHAMA GATEWAY DE SISTEMA EXTERNO | fora de `P(gateway\|translator\|application\|entrypoint)`, ninguém depende de `P(gateway)`. O entrypoint está na lista porque pode ver as `*Exception` do gateway; a SHR-006 fecha o resto. | — |
| SHR-005 | UM GATEWAY NÃO PODE DEPENDER DE OUTRO | `slices().matching(P("gateway.(*)")).should().notDependOnEachOther()` | sim |
| SHR-006 | ENTRYPOINT NÃO PODE CHAMAR GATEWAY | `P(entrypoint)` não depende de classe com sufixo `Gateway` | — |

### 4.6 CAN: canais de atendimento (`RegrasCanais`), tipos T

| ID | Título | Implementação | Vazio |
|---|---|---|---|
| CAN-001 | UM CANAL NÃO PODE USAR CLASSE DE OUTRO CANAL | `slices().matching(P("entrypoint.(*)")).should().notDependOnEachOther()`, ignorando dependências **para** `P(entrypoint.apresentacao)` | sim |
| CAN-004 | FORMATAÇÃO SÓ NO ENTRYPOINT | fora de `P(entrypoint)`, ninguém depende de `P(entrypoint.apresentacao)` | — |
| CAN-005 | BASE COMUM DE APRESENTAÇÃO NÃO PODE DEPENDER DE UM CANAL | `P(entrypoint.apresentacao)` não depende de `estaoEmCanal()` | — |
| CAN-006 | USE CASE NÃO PODE DEPENDER DE ENTRYPOINT | `P(application)` não depende de `P(entrypoint)` | — |
| CAN-007 | ENDPOINT DE CANAL NÃO PODE DEVOLVER TIPO DE PERSISTENCE | métodos públicos de classes `estaoEmCanal()` devem satisfazer `naoRetornarTipoDe("persistence")` | sim |
| CAN-008 | ASSEMBLER E PADRÃO DE CANAL NÃO PODEM DEPENDER DE FRAMEWORK | classes com sufixo `Assembler`, prefixo `Padrao` ou em `P(entrypoint.apresentacao)` não dependem de `jakarta.enterprise..`, `jakarta.inject..`, `jakarta.persistence..` nem `io.quarkus..`. Use métodos estáticos ou uma constante `INSTANCIA`. | — |
| CAN-009 | ASSEMBLER E PADRÃO DE CANAL NÃO PODEM CONSULTAR O BANCO | as mesmas classes não dependem de classe anotada com `REPOSITORY` | — |

(CAN-002 e CAN-003 estão aposentadas, porque a CAN-001 passou a cobri-las.)

### 4.7 TEC: onde cada tecnologia pode aparecer (`RegrasTecnologia`), tipos T

| ID | Título | Implementação | Vazio |
|---|---|---|---|
| TEC-001 | @ENTITY SÓ EM PERSISTENCE | classes anotadas com `ENTITY` ficam em `P(persistence)` | — |
| TEC-002 | PANACHE NÃO É USADO | nenhuma classe depende de `io.quarkus.hibernate.orm.panache..` | — |
| TEC-003 | @REPOSITORY (JAKARTA DATA) SÓ EM PERSISTENCE | classes anotadas com `REPOSITORY` ficam em `P(persistence)` | — |
| TEC-004 | REST CLIENT SÓ EM GATEWAY | classes anotadas com `REST_CLIENT` ficam em `P(gateway)` | — |
| TEC-005 | TIMEOUT, RETRY E CIRCUIT BREAKER SÓ EM GATEWAY | fora de `P(gateway)`, ninguém depende de `org.eclipse.microprofile.faulttolerance..` | — |
| TEC-006 | @PATH SÓ NO ENTRYPOINT | classes com `@Path` e sem `REST_CLIENT` ficam em `Q(entrypoint)` | — |
| TEC-007 | BEAN VALIDATION SÓ NO ENTRYPOINT | fora de `Q(entrypoint)`, ninguém depende de `jakarta.validation..` | — |
| TEC-008 | @SERVEREXCEPTIONMAPPER SÓ NO ENTRYPOINT | métodos com `org.jboss.resteasy.reactive.server.ServerExceptionMapper` são declarados em `Q(entrypoint)` | — |
| TEC-009 | @TRANSACTIONAL EM MÉTODO SÓ NO USE CASE | métodos anotados com `TRANSACTIONAL` são declarados em `Q(application)` | sim |
| TEC-010 | @TRANSACTIONAL EM CLASSE SÓ NO USE CASE | classes anotadas com `TRANSACTIONAL` ficam em `Q(application)` | sim |
| TEC-011 | CLASSE DE DEPENDÊNCIA DE OUTRO SISTEMA SÓ EM GATEWAY E ENTRYPOINT | fora de `Q(entrypoint)` e de `ondeOModeloExternoPode()`, ninguém depende de `ClassesExternas.externas()` | — |
| TEC-012 | TIPOS E ANOTAÇÕES DE SEGURANÇA SÓ NO ENTRYPOINT | fora de `Q(entrypoint)`, ninguém depende de `jakarta.annotation.security..`, `io.quarkus.security..`, `org.eclipse.microprofile.jwt..` nem `io.smallrye.jwt..`. O entrypoint monta um `Autor`, um dado puro, e o entrega ao use case. | — |

### 4.8 NOM: o nome diz onde a classe mora (`RegrasNomes`), tipos T

O motivo de todas termina em: `Corrija: mova a classe para a pasta certa ou troque o sufixo do nome`.

| ID | Título | Implementação | Vazio |
|---|---|---|---|
| NOM-001 | *USECASE FICA EM APPLICATION | sufixo `UseCase` em `Q(application)` | — |
| NOM-002 | *RESOURCE FICA EM ENTRYPOINT | sufixo `Resource` em `Q(entrypoint)` | — |
| NOM-003 | *ASSEMBLER FICA EM ENTRYPOINT | sufixo `Assembler` em `Q(entrypoint)` | sim |
| NOM-004 | *GATEWAY FICA EM GATEWAY | sufixo `Gateway` em `P(gateway)` | sim |
| NOM-005 | *ENTITY FICA EM PERSISTENCE | sufixo `Entity` em `P(persistence)` | — |
| NOM-006 | *MAPPER E *REPOSITORYADAPTER FICAM EM PERSISTENCE | sufixo `Mapper` ou `RepositoryAdapter` em `P(persistence)` | sim |
| NOM-007 | PADRAO* FICA EM ENTRYPOINT | prefixo `Padrao` em `P(entrypoint)` | sim |

### 4.9 ACL: só traduz (`RegrasAcl`), tipo A

| ID | Título | Implementação |
|---|---|---|
| ACL-001 | ACL NÃO TEM BANCO NEM TRANSAÇÃO | nenhuma classe depende de `jakarta.persistence..`, `jakarta.data..`, `jakarta.transaction..` nem `org.hibernate..` |
| ACL-002 | TRANSLATOR NÃO PODE DEPENDER DE FRAMEWORK | `P(translator)` não depende de `jakarta.enterprise..`, `jakarta.inject..`, `jakarta.ws.rs..`, `jakarta.validation..`, `io.quarkus..` nem `org.eclipse.microprofile..` |
| ACL-003 | TRANSLATOR SÓ CONHECE OS DADOS DOS DOIS LADOS | `P(translator)` não depende de `P(application)` nem de classes com sufixo `Resource`, `Client` ou `Gateway` |
| ACL-004 | SÓ USE CASE CHAMA TRANSLATOR | fora de `P(translator)` e `P(application)`, ninguém depende do sufixo `Translator` |
| ACL-005 | *TRANSLATOR FICA EM TRANSLATOR.&lt;SISTEMA&gt; | sufixo `Translator` em `P("translator.*")` |
| ACL-006 | USE CASE NÃO PODE DEVOLVER MODELO DE SISTEMA EXTERNO | métodos públicos de `P(application)` satisfazem `naoRetornarModeloExterno()` |

### 4.10 BFF: só adapta para um canal (`RegrasBff`), tipo B

| ID | Título | Implementação |
|---|---|---|
| BFF-001 | BFF NÃO TEM BANCO NEM TRANSAÇÃO | igual à ACL-001 |
| BFF-002 | UM BFF ATENDE UM CANAL SÓ | classes `estaoEmCanal()` satisfazem `estarNoUnicoCanal()` |
| BFF-003 | ENDPOINT DE CANAL NÃO PODE DEVOLVER TIPO DE GATEWAY | métodos públicos de classes `estaoEmCanal()` satisfazem `naoRetornarTipoDe("gateway")` |
| BFF-004 | BFF SÓ TEM ENTRADA DE CANAL | nenhuma classe em `P(entrypoint.rest)`, `P(entrypoint.mensageria)` nem `P(entrypoint.batch)` |

### 4.11 Montagem do `ArquiteturaTest` por tipo

| Tipo | Grupos `ArchTests.in(...)` |
|---|---|
| Negocial | Gerais, Dominio, Escrita, Leitura, PersistenciaEGateway, Canais, Tecnologia, Nomes |
| ACL | os mesmos grupos comuns, sem Dominio, **mais `RegrasAcl`** |
| BFF | os mesmos grupos comuns, sem Dominio, **mais `RegrasBff`** |

---

## 5. Processo para reestruturar um projeto existente

### 5.1 Pré-requisitos

- Árvore git limpa.
- **Diagnóstico aprovado pelo dono.** Faça o inventário de pacotes e classes, proponha o tipo do componente com a frase "Tipo X porque Y" (no README) e liste os agregados.
- **Testes de caracterização nos pontos críticos.** O ArchUnit verifica estrutura, não comportamento: sem esses testes, um build verde não prova que nada mudou.

### 5.2 Instalação

1. Crie `src/test/java/<pacote raiz>/arquitetura/` com os arquivos da seção 3 e os `Regras*` do tipo escolhido. O pacote raiz é o pai de `entrypoint` e `application`.
2. Configure `ClassesExternas.CONFIGURACAO` com os `groupId`s dos sistemas externos.
3. Adicione `archunit-junit5` 1.4.1 ao `pom.xml`.
4. **Projeto novo ou já no padrão:** rode `./mvnw verify` e pronto. **Projeto legado:** siga o baseline abaixo.

### 5.3 Baseline com `@ArchIgnore`

1. Marque **cada campo** de regra com `@ArchIgnore(reason = "adequacao:<tag>")`, no campo e não no grupo de `ArquiteturaTest`.
2. Rode `./mvnw verify`, que deve ficar verde com todas as regras ignoradas, e faça o commit `adequacao(baseline): desliga as regras de arquitetura`.
3. Libere uma tag por vez, **nesta ordem**, corrigindo o código até o build voltar ao verde. Faça **um commit por tag**: `adequacao(<tag>): <o que mudou>`.

| # | Tag | Regras | Trabalho típico |
|---|---|---|---|
| 1 | `estrutura` | GER-001, 003, 004, 005 | mover cada classe para `<camada>/<agregado>`; eliminar `shared`, `util`, `command` e `query` |
| 2 | `dominio` | DOM-* | separar a entidade JPA (`persistence/XEntity` + `XMapper`) do modelo de domínio; criar a interface `XRepository` no domínio e o `XRepositoryAdapter` |
| 3 | `persistencia` | SHR-*, TEC-* | trocar Panache por Jakarta Data; tirar a lógica das `*Entity`; isolar o REST client em `gateway/<sistema>` |
| 4 | `application` | CMD-*, QRY-* | quebrar `*Service` "god class" em um `*UseCase` por operação; leitura de tela via `*QueryRepository` + record |
| 5 | `entrypoint` | CAN-* | parar de expor a entidade na API: criar `Request`/`Response` e `Assembler` por canal |
| 6 | `nomes` | NOM-* | renomear sufixos |
| 7 | `ciclos` | GER-002 | inverter dependências com interface ou mover a classe |

Regras do método:

- **`estrutura` vem sempre primeiro.** Com `failOnEmptyShould=false`, as outras regras passam sem validar nada enquanto as pastas estiverem erradas.
- Se liberar uma tag não gerar nenhuma falha, **desconfie**: confira se as classes estão no pacote que a regra analisa.
- Um `@ArchIgnore` só é removido, nunca adicionado ou retageado depois do baseline. Não libere a próxima tag com a atual vermelha.
- Se corrigir uma tag exigir quebrar outra já liberada, pare e pergunte.
- A adequação termina quando `grep -r ArchIgnore src/test` não encontra nada. Não deixe a adequação aberta por muito tempo, porque as tags ainda ignoradas não barram violações novas.

---

## 6. Critérios de pronto

- [ ] O `Tipo.java` reflete o tipo aprovado e o README tem a linha "Tipo X porque Y".
- [ ] O pacote `arquitetura` está em `<pacote raiz>.arquitetura` e não contém o nome do projeto em nenhum padrão de pacote.
- [ ] Todas as regras do tipo estão presentes, com os IDs e títulos deste catálogo e a mesma semântica.
- [ ] `CatalogoDeRegrasTest` está verde.
- [ ] `./mvnw verify` está verde, sem nenhum `@ArchIgnore`, `FreezingArchRule` ou `allowEmptyShould(true)` fora dos listados.
- [ ] Nenhum teste de caracterização ou de domínio quebrou.
- [ ] Toda camada tem `package-info.java`.

## 7. Quando parar e perguntar ao dono

- Para criar um tipo, componente ou agregado novo, ou para trocar o `Tipo.java`.
- Para extrair um ACL ou BFF como componente separado, ou ao encontrar algo que pareça o tipo "Consulta".
- Para alterar, desligar ou afrouxar uma regra, ou para criar uma regra nova (que deve seguir a seção 3.4 com o próximo ID livre).
- Quando algo usado por vários agregados não está na lista da raiz de camada (GER-003).
- Para editar uma migration existente, ou renomear ou remover um campo de um `*Response` de canal.
