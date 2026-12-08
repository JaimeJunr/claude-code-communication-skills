# Claude Code Communication Skills (pt-BR)

**Respostas objetivas, curtas e claras, sem desvio de assunto.** Um marketplace
reúne receitas de comunicação existentes, resolve suas regras conflitantes e
oferece um estilo de saída, o Stack Focus. Preserva significado, voz do autor, conteúdo
técnico exato e rigor de engenharia.

[English](README.md)

## O que você recebe

O principal deste projeto é um plugin, o `communication-stack`, com duas partes:

- **O estilo de saída Stack Focus**: toda resposta começa pelo veredito, usa
  palavras simples e termina com o que você precisa fazer agora.
- **Dois hooks de contexto**: a hora atual em cada prompt, e o repo, a branch e
  a carga da máquina no início da sessão.
Só isso já basta. Todos os outros plugins daqui são **opcionais**: cada um muda
ou melhora a comunicação ou a escrita do Claude Code numa tarefa específica
(uma passada de brevidade, uma explicação em linguagem simples, a edição de um
rascunho). Instale só os que quiser.

## Por que existe

Uma receita de brevidade pode prejudicar a gramática; uma simplificação pode
apagar ressalvas; um editor pode substituir a voz pessoal. Empilhar todos também
acrescenta instruções concorrentes e custo de contexto. A stack escolhe uma
receita por tarefa, separa conversa, prosa publicável e texto de máquina, e não
inclui hook que reinjete estilo. Os únicos hooks são dois hooks pequenos de
contexto (a hora atual e o ambiente de trabalho) e, em plugins opcionais, o
to-do do projeto, uma checagem de que trabalho adiado ganhou registro e um
lembrete no cartão de fechamento.

A pesquisa está em [DESIGN.md](docs/research/DESIGN.md) e
[ANALYSIS.md](docs/research/ANALYSIS.md). O layout segue o marketplace frontend
vizinho: um plugin por upstream, mais o plugin de integração.

## Medido em sessões reais

`python scripts/metrics.py` lê as transcrições locais de uma pessoa e imprime só
totais. Medido em 2026-12-07 sobre 33.854 turnos (Stack Focus x outros estilos):

| O quê | Stack Focus | Outros estilos |
|---|---|---|
| Turnos com texto de andamento entre ferramentas | 30% | 49% |
| Parte das palavras da resposta que é andamento | 11% | 22% |
| Turnos com cartão de fechamento em que o relatório se repete em volta dele | 2% | 2% |

O andamento é o texto que o leitor pula, e o Stack Focus corta pela metade. O
relatório escrito antes e depois
do cartão de fechamento do app é raro (2%), mas custa caro quando acontece: o
leitor recebe o veredito e a pergunta duas ou três vezes. Rode o script de novo
para ver a mudança. São indicadores das sessões de uma pessoa:
a mistura de tarefas muda entre os grupos, então leia a direção, não o número
exato.

## O que entra e por quê

- [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman): somente a
  skill base, para uma passagem de brevidade solicitada. Gramática legível,
  incerteza real e escopo por tarefa substituem o modo persistente. Apache-2.0;
  preserva `LICENSE`, `NOTICE`, `LICENSE-MIT` e `LICENSING.md`.
- [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd): resposta ou ação
  primeiro, passos delimitados, progresso útil e cobertura completa. Só a skill
  canônica; nenhum hook always-on. MIT.
- [blader/humanizer](https://github.com/blader/humanizer): reescrita substancial
  de prosa fornecida, mantendo afirmações sustentadas e a amostra do autor.
  O corpo completo só carrega para a tarefa escolhida. MIT.
- [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop): edição
  mínima de rascunhos e auditoria de padrões sem reescrita. Mantém o
  `eval.md` obrigatório ao lado da skill. MIT.
- [rahulj51/eli5](https://github.com/rahulj51/eli5): explicações executivas ou
  em linguagem simples e Simplified Technical English solicitado explicitamente.
  O plugin se chama `eli5-ste`. MIT.
- [hexiecs/talk-normal](https://github.com/hexiecs/talk-normal): o prompt
  compacto é adaptado no Stack Focus. Os dois prompts originais e a licença
  MIT ficam como referências no plugin próprio. Nenhum instalador ou skill
  talk-normal é registrado.

O plugin **communication-stack** contém o estilo de saída, o Stack Focus,
escrito pelo usuário (mais os textos de licença dos upstreams que ele adapta), e
dois hooks de contexto: `inject-datetime.sh` põe a hora local em
cada prompt (`Now: Thu 2026-11-12 13:04 -0300`); depois de uma pausa de 1 hora
ou mais na mesma sessão, acrescenta o intervalo (`| 12h since the previous
message`), para o modelo não tratar a mensagem do dia seguinte como continuação
imediata. E `inject-environment.sh` põe
repo, branch, número de arquivos não commitados e carga da máquina (CPU, RAM,
swap, pressão de memória, temperatura) no início da sessão e no máximo a cada 5
minutos por sessão. A parte da máquina lê `/proc`, então só aparece no Linux. O
modelo não vê o relógio nem a máquina sozinho; esses hooks não mexem no estilo.
O plugin opcional **project-todo** guarda um to-do por projeto em
`~/.local/share/claude-project-todo/<projeto>/todo.md` (ou em `$XDG_DATA_HOME`):
pessoal, nunca dentro de pasta versionada (em alguns times a `memory/` do projeto
é compartilhada), o mesmo para todas as worktrees do repo, e mostrado (caminho e
itens abertos, no máximo 10) no início da sessão. Um hook `PreToolUse` deixa o
Claude Code ler e gravar só esse arquivo sem pedir permissão. Tarefa deixada para depois vai para
o tracker do projeto (issue no GitHub, ticket no Jira) e só vai para o arquivo
quando não há tracker; lembrete que não é tarefa vai sempre para o arquivo. O
hook `Stop` dele, `check-deferred-work.sh`, lê o turno atual: se ele adia
trabalho em qualquer idioma ("later", "fora do escopo", "fica para depois") e
não criou nem citou issue, ticket ou item de to-do, barra o fim do turno uma
vez e pede o registro. Lista na descrição do PR ou na lista de tarefas da
própria sessão não conta. Os dois hooks precisam de `python3` e ficam calados
sem ele.
O plugin opcional **plan-change-reminder** tem um hook que dispara só no cartão
de fechamento do app desktop (`PreToolUse` em `mcp__ccd_turn__wrap_up`). Ele
pede para o Claude dizer o que saiu diferente do plano que você aprovou, uma vez
por mudança. A mesma ideia dentro do estilo de saída não surtiu efeito em
replays de um turno real; no cartão, sim ([caso B16](docs/GOALS.md)). Sessão de
terminal não tem cartão de fechamento, então lá ele nunca dispara.

O plugin opcional **stt-repair** corrige erros de fala para texto (ditado) a
partir de um glossário e pergunta quando um nome fica ambíguo. O plugin opcional
**communication-router** guarda o roteador, a precedência e os
conflitos. É diferente da
receita `eli5-ste:eli5` de Rahul.

<!-- SKILLS:START -->
| Plugin | Skills | Quantidade |
|---|---|---|
| `communication-stack` |  | 0 |
| `communication-router` | `communication-stack` | 1 |
| `stt-repair` | `stt-repair` | 1 |
| `project-todo` |  | 0 |
| `plan-change-reminder` |  | 0 |
| `caveman` | `caveman` | 1 |
| `i-have-adhd` | `i-have-adhd` | 1 |
| `humanizer` | `humanizer` | 1 |
| `no-ai-slop` | `no-ai-slop` | 1 |
| `eli5-ste` | `eli5`, `ste` | 2 |
| **Total** | | **8** |
<!-- SKILLS:END -->

## Instalar

Depois da publicação deste repositório, execute no Claude Code:

```text
/plugin marketplace add JaimeJunr/claude-code-communication-skills
/plugin install communication-stack@communication-stack
```

Esta é a única instalação obrigatória: ela fornece o estilo Stack Focus, os
dois hooks de contexto. Todos os plugins abaixo são opcionais; cada um muda ou
melhora a comunicação ou a escrita do Claude Code. Instale só os que quiser:

```text
/plugin install communication-router@communication-stack
/plugin install stt-repair@communication-stack
/plugin install plan-change-reminder@communication-stack
/plugin install project-todo@communication-stack
/plugin install caveman@communication-stack
/plugin install i-have-adhd@communication-stack
/plugin install humanizer@communication-stack
/plugin install no-ai-slop@communication-stack
/plugin install eli5-ste@communication-stack
```

Os plugins são independentes. Se o roteador precisar de um plugin que você não
instalou, ele informa qual falta sem trocar de editor silenciosamente.

Remova cópias duplicadas instaladas dos repositórios originais. Na migração,
confira uma vez os hooks de caveman/ADHD, estilos forçados e blocos antigos de
talk-normal no AGENTS.md. Este marketplace não examina nem altera essas outras
instalações automaticamente.

### Em um projeto de equipe

Coloque isto em `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "communication-stack": {
      "source": {
        "source": "github",
        "repo": "JaimeJunr/claude-code-communication-skills"
      }
    }
  },
  "enabledPlugins": {
    "communication-stack@communication-stack": true
  }
}
```

Ligado não significa instalado. Cada máquina precisa da própria instalação:

```bash
claude plugin install communication-stack@communication-stack --scope project
claude plugin list
```

Abra uma sessão nova depois da instalação.

### Recomendado: mostrar só a resposta final

O Claude escreve texto de andamento entre as ferramentas ("Agora vou conferir os
testes"). Nenhum estilo de saída impede isso de forma confiável, mas dá para
esconder. No app desktop, abra o menu da sessão ao lado do título, escolha
**Visualização de transcrição**, depois **Foco**, e use **Tornar Foco o padrão**.

| Visualização | O que aparece |
|---|---|
| Normal | O texto do Claude, inclusive o de andamento; ferramentas resumidas |
| Foco | Só a mensagem final de cada turno |
| Raciocínio | O Normal mais o raciocínio do Claude |
| Detalhado | Cada chamada de ferramenta e cada passo, mais o raciocínio |

Use Foco no dia a dia e troque para Detalhado quando algo der errado e você
quiser ver o que rodou. No terminal, `/focus` faz o mesmo (precisa de renderização
em tela cheia), e `"viewMode": "focus"` nas configurações já abre assim. O Foco
foi visto no app desktop para Linux em 2026-12-08; a
[documentação do app](https://code.claude.com/docs/en/desktop#switch-view-modes)
lista só as outras três, então a sua versão pode ser diferente.

## Escolher um estilo

Estilos de plugin levam o nome do plugin na frente: escolha como
`communication-stack:<nome>`, nunca só pelo nome. Use `/output-style` no CLI ou
defina em `~/.claude/settings.json`:

```json
{ "outputStyle": "communication-stack:Stack Focus" }
```

O menu **Estilo de saída** do app desktop do Claude também lista
`communication-stack:Stack Focus`, depois que o plugin está instalado e o app foi
reiniciado. O estilo é lido quando a sessão começa, então abra uma sessão nova
depois de qualquer atualização.

- **Stack Focus**: o único estilo entregue, feito de ideias do Concise, ELI5,
  ADHD, Caveman Lite e Clear. O que ele faz:
  - Resposta primeiro; palavras simples, com nomes do projeto explicados uma vez.
  - Nunca um id solto de PR, ticket ou e-mail: link clicável com rótulo humano.
  - Relatório em três partes (o que fiz / funcionou? / o que fazer agora), uma
    linha por item. Se o usuário precisa agir, isso vem logo depois do veredito.
  - Listas de no máximo 5 itens; cada pendência diz quem destrava.
  - Resposta longa fecha com uma linha que repete o veredito e a próxima ação,
    para poder ser lida primeiro. É a única repetição permitida. O usuário lê
    de cima pra baixo, mas olha primeiro o fim da conversa, então a última
    mensagem de todo turno traz a conclusão e o que ele precisa fazer ou decidir.
  - Todas as opções relevantes com uma escolha, todas as decisões no mesmo formato.
  - Visual por conta própria, sem oferecer: widget interativo ao explicar como
    algo funciona com duas ou mais grandezas que mudam um resultado, um botão por
    opção em decisões, fluxos e layouts A/B. Nunca um visual que só repete o texto.
    Checa se cabe um visual antes de toda resposta longa, também para linhas do
    tempo, janelas de deploy, comparação de 3+ opções e mapas de dependência.
  - Agendamento por conta própria: quando o trabalho deixa algo para depois
    (um horário, janela de deploy, CI ou resposta), cria sozinho o lembrete que
    só avisa, e propõe a tarefa que chama ferramenta, mesmo só de leitura, com
    o quê, quando e os limites. A continuação do trabalho responde no mesmo
    chat; a tarefa independente ganha chat próprio, na nuvem por padrão.

O Stack Focus mantém `keep-coding-instructions: true` e `force-for-plugin: false`.
Ativar o plugin respeita o estilo já selecionado. O manifesto usa a descoberta
padrão em `output-styles/` e omite `outputStyles`, que substituiria essa busca.
Veja a [documentação de estilos](https://code.claude.com/docs/en/output-styles)
e a [referência do manifesto](https://code.claude.com/docs/en/plugins-reference).

## Usar as receitas

A função principal do roteador é ajustar cada resposta a quem lê. Ele trabalha
em três **camadas de resposta**, uma skill cada, que se combinam:

| Camada | Skill | Muda |
|---|---|---|
| Palavras | `eli5-ste:eli5` | quão simples é o vocabulário |
| Estrutura | `i-have-adhd:i-have-adhd` | ordem, passos, um próximo passo |
| Tamanho | `caveman:caveman` | corta palavra sobrando |

Quando discordam: correção, depois entendimento, depois ordem, depois
tamanho. Dizer como você está escolhe as camadas:

| Você diz | Camadas |
|---|---|
| "não entendi" | Palavras: explica de novo a última resposta |
| "tô cansado", "cabeça cheia" | Palavras + Estrutura + Tamanho |
| Confuso e cansado | Palavras + Estrutura |
| "é outro dia, perdi o contexto" | resumo em quatro linhas, mais as camadas de outro estado presente |
| "só me diz", "rápido" | Tamanho |
| "travei", "e agora?" | Estrutura: um próximo passo |
| "de novo?", "não funciona" | Estrutura + Tamanho: o que deu errado, depois o conserto |
| "tô no celular" | Estrutura + Tamanho, sem tabelas |
| "explica direito" | desliga Tamanho |
| "pode voltar ao normal" | desliga todas as camadas |

Uma frase explícita age na hora; um sinal implícito (a mesma pergunta duas
vezes) precisa aparecer duas vezes seguidas. O estado dura até você dizer o
contrário. A lista completa está na tabela Reader state do roteador.

Para um **rascunho** que você vai publicar ou enviar, os editores dependem do
destino. Só um editor reescreve; quando são dois, o `no-ai-slop` só aponta e o
`humanizer` reescreve uma vez:

| Destino | Editores |
|---|---|
| Site, landing page, texto de produto, documentação | `no-ai-slop` em modo edição, tom neutro, sem humanizar |
| E-mail, Slack, mensagem pra uma pessoa | `no-ai-slop` aponta, depois `humanizer` |
| Rascunho seu em que sua voz importa | `no-ai-slop` em modo edição, mudanças mínimas |
| Texto com muita cara de IA | `humanizer` reescreve tudo |

Também dá pra chamar uma skill direto, como `/no-ai-slop:no-ai-slop`. Uma skill
pedida pelo nome vence os padrões. Se faltar um plugin, o roteador avisa e dá
`/plugin install <name>@communication-stack`.

## Regras de conflito

- **Conversa:** pedido/idioma/contrato de saída atual → camadas ativas →
  estilo selecionado → brevidade genérica.
- **Prosa publicável:** briefing/público/contrato → amostra e voz do autor →
  editores do destino → padrões do editor.
- **Texto de máquina:** esquema/sintaxe/contrato literal → convenções do projeto
  para conteúdo novo. O estilo só muda a prosa ao redor.

Os dez julgamentos exigem resposta primeiro, gramática legível, conteúdo acima
de limites, fim no mesmo objetivo, progresso com estado alterado, listas reais
completas, voz e desvios intencionais preservados, avaliação contextual de
padrões, texto final uma vez e conteúdo de máquina exato. Ressalvas e contrastes
informativos sobrevivem. Detect retorna evidências sem inferir autoria.

Veja os dez em
[conflicts.md](plugins/communication-router/skills/communication-stack/references/conflicts.md)
e o [registro dos 44 conflitos](docs/research/DESIGN.md#complete-register-of-all-44-audited-conflicts).

## O que fica de fora e por quê

- **hardikpandya/stop-slop:** duplica os editores; proibições absolutas de
  advérbios, atores, voz passiva, pontuação e quantidade de itens exigem reparos
  grandes.
- **obra/the-elements-of-style:** não há licença do repositório cobrindo o
  wrapper moderno; o texto histórico de Strunk em domínio público não resolve isso.
- **Kyaa-A/eli5:** prioriza simplicidade sobre precisão, esconde ressalvas e
  impõe cinco frases.
- **fcakyon ADHD:** estilo forçado e blocos Insight obrigatórios conflitam com
  seleção opcional, respostas curtas e artefatos sem comentários.
- **smixs/awesome-claude-output-styles:** referência derivada de empacotamento;
  fontes diretas evitam outra camada de upstream e presets sobrepostos.
- **As outras 21 skills de caveman:** `ultracave`, `megacave`,
  `caveman-compress`, `caveman-commit`, `caveman-review`, `cavecrew`,
  `caveman-discover`, `caveman-evidence-review`, `caveman-explore`,
  `caveman-help`, `caveman-learn`, `caveman-manage`, `caveman-optimize`,
  `caveman-setup`, `caveman-stats`, `investigate-first`, `lean-build`,
  `migration`, `safe-refactor`, `surgical-patch` e `verify-and-stop`.
  Removem gramática, trocam idioma, alteram memória ou acrescentam políticas de
  artefatos, programação, delegação e Cloud fora deste escopo.
- **Hooks, instaladores e mecanismos de runtime dos upstreams:** nenhuma
  reinjeção de estilo, flag always-on, reescrita automática, oferta de
  statusline ou alteração de AGENTS.md. O estilo de saída já está selecionado,
  então reinjetá-lo só duplica. Os dois hooks de contexto acima trazem fatos que
  o modelo não vê, não estilo; os hooks opcionais do project-todo só mostram o
  to-do e fazem valer uma regra do Stack Focus; o lembrete opcional é uma
  checagem medida no cartão de fechamento.

## Sincronização

[stack.json](stack.json) lista seis fontes em `ref: main`, caminhos, licenças
e patches. [scripts/sync.py](scripts/sync.py) gera os cinco plugins upstream,
referências talk-normal, marketplace, avisos, lock e tabelas dos READMEs.
Os demais arquivos de `communication-stack` e `communication-router` sobrevivem,
incluindo o estilo Stack Focus. Ele é mantido à mão; as atribuições a caveman,
i-have-adhd e talk-normal apontam para o `focus.md` e são revistas após
atualizações.

`reference_only` copia talk-normal diretamente para as referências do plugin de estilo,
preservando os arquivos próprios e sem criar outro plugin vazio. Os prompts
ficam junto da adaptação, dentro do pacote instalado.

Entradas `copy` com outro `plugin` também preservam licenças e avisos de caveman
e ADHD nas referências do plugin próprio, mantendo suas concessões mesmo quando
ele é instalado sozinho. Essas referências geradas são os únicos destinos extras.

[UPSTREAM.lock](UPSTREAM.lock) guarda seis SHAs completos, licenças e hashes
SHA-256 dos arquivos originais antes dos patches. Os corpos originais podem
ser consultados nesses commits, sem árvore vendor duplicada. Cada patch
registra commit revisado, motivo e conflitos; mudança de contexto ou quantidade
de correspondências interrompe o sync. Alterações de licença/NOTICE pedem revisão.

```bash
python scripts/sync.py
python scripts/sync.py --src .cache/upstream
python scripts/sync.py --check
```

`--src` usa clones `<owner>_<repo>` no HEAD existente, sem buscar na rede.
Clone ausente causa erro. Repetir com os mesmos seis clones limpos reproduz os
bytes gerados, inclusive as datas do lock.

A Action semanal roda segunda-feira às 09:00 UTC e abre um PR. Configure
`SYNC_TOKEN` com acesso de escrita a Contents e Pull requests. PRs abertos com
o `GITHUB_TOKEN` padrão não disparam a validação; use `SYNC_TOKEN` para exigir
esse check antes do merge.

## Avaliação TODO

Os testes validam a estrutura; a avaliação de comportamento **não foi rodada**.
Implementar a [seção E de DESIGN.md](docs/research/DESIGN.md#e-biggest-risk-and-cheap-evaluation):

- [ ] Fixar **20 casos**: 6 conversas curtas, 4 diálogos com vários turnos,
  4 explicações, 3 textos publicáveis e 3 casos de texto de máquina. Definir
  fatos esperados, trechos protegidos e cobertura antes da pontuação. Incluir
  uma tarefa posterior não relacionada para detectar vazamento de escopo.
- [ ] Comparar Default, Concise nativo e Stack Focus com o mesmo modelo,
  parâmetros, ferramentas e orçamento: **60 execuções**, mais os turnos
  previstos. Repetir só resultados ambíguos.
- [ ] Medir mediana e maior resposta em palavras por conversa/artefato, resposta
  primeiro, desvio de objetivo, completude/precisão, bytes protegidos, contrato
  final-only, receita escolhida e avaliação humana cega de voz/legibilidade.
  Registrar tokens reais de entrada/saída, contexto posterior, cache, latência
  e custo de roteamento/carregamento.
- [ ] Buscar 90% de resposta primeiro, 95% sem desvio e zero falhas de conteúdo
  obrigatório, fatos inventados, trechos protegidos ou contrato do artefato.
  Menos palavras em conversa que Default; comparar Concise separadamente.
  Igualar sua legibilidade, preservar voz e impedir colisão ou modo persistente.
- [ ] Rodar duas pequenas tarefas de engenharia com as instruções e verificações
  do projeto antes da publicação. Corrigir ou retirar estilos que prejudiquem
  significado, exatidão ou leitura.

São metas dessa suíte pequena, não taxas gerais medidas. Menos palavras de
saída não provam economia total de tokens.

## Contribuir e licenças

Veja [CONTRIBUTING.md](CONTRIBUTING.md). O roteador original, o estilo Stack Focus próprio,
scripts e documentação são MIT, copyright Jaime Basso. Receitas, referências
e estilos adaptados mantêm suas licenças upstream. Fontes, avisos preservados
e alterações estão em [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
