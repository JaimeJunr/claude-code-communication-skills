"""Contract for the optional hide-narration plugin: a display-only filter for progress narration.

Todas as frases são inventadas; os padrões vêm de transcrições reais, o texto não.
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

PLUGIN_DIR = Path(__file__).resolve().parent.parent / "plugins" / "hide-narration"
SCRIPT = PLUGIN_DIR / "hooks" / "hide_narration.py"

NARRATION = [
    "Vou ler o arquivo de configuração agora.",
    "Agora o teste.",
    "Agora as correções no leitor.",
    "Confiro o resultado no navegador.",
    "Vou rodar a suíte.",
    "Estou lendo o histórico da rotina.",
    "Lendo o código do leitor.",
    "Escrevo o teste primeiro.",
    "Vou conferir o log:",
    "Now I'll read the spec.",
    "Let me check the logs.",
    "Next, the sync.",
    "Checking the logs.",
    "Vou ler o leitor. Agora o teste.",
]
FACTS = [
    "Estou parado esperando você.",                  # estado que depende do usuário
    "Aguardo a sua autorização.",
    "Abro o PR agora?",                              # pergunta: decisão do usuário
    "Vou apagar as worktrees antigas.",              # ação destrutiva anunciada
    "Faço o merge agora.",                           # efeito externo
    "Agora faço o deploy em produção.",
    "Vou mandar o e-mail ao cliente.",
    "Confiro, porque o teste falhou.",               # carrega um achado
    "Agora os 51 testes passam.",                    # número é resultado
    "Vou parar: o hook bloqueou o commit.",
    "Rodei a suíte e passou.",                       # passado é relato
    "O README tem 403 linhas.",
    "Agora o relatório aparece na aba nova.",        # "agora" + verbo em 3ª pessoa é achado
    "Agora eles também estão no ticket.",
    "Descobri a causa no leitor de cota.",
    "I'll wait for your approval.",
    "Corrijo um detalhe antes: o botão fechava o painel aberto.",   # depois dos dois-pontos vem o achado
    "Vou mover os arquivos para outra pasta.",
    "Escrevo a nota e abro o PR.",
    "Estou salvando no repositório.",
    "Vou ligar a nota ao ticket antigo.",
    "Estou conferindo e depois fecho o ticket.",
    "Commito e empurro.",
    "Aplicando de verdade.",
    "Vou ler o cache que já está em memória.",       # oração com "que" costuma carregar o achado
    "Agora estou escondendo o atalho que o app recria.",
    "Vou ligá-los ao registro antigo.",
    "Aguardo o revisor.",                            # espera é estado, não próximo passo
    "Confiro o resultado e apago a cópia.",          # segunda ação na mesma frase
    "Vou ler o config.yml.",                         # nome de arquivo
    "Agora implemento o `normalizador`.",
    "Vou conferir na Hetzner.",                      # nome próprio
    "Rodo a suíte antes de seguir.",
    "Enquanto o build roda, preparo o changelog.",
    "Agora o teste passa.",                          # "agora" + nome + verbo é resultado
    "Now the build works.",
    "I will open a PR.",
    "I'll publish the package.",
    "Agora o teste no Windows.",                     # o rótulo também não pode trazer nome
    "Next, the 51 tests.",
    "Next, the server crashes.",                     # sujeito + verbo é resultado
    "Next, the tests pass.",
    "Running out of memory.",                        # gerúndio sem objeto é estado
    "Rodando muito devagar.",
    "I'll run the tests if approved.",
    "I'll check the logs without changing anything.",
]


class HideNarrationTest(unittest.TestCase):
    def shown(self, delta: str, **extra) -> str:
        event = {"hook_event_name": "MessageDisplay", "delta": delta, "index": 0, "final": True, **extra}
        result = subprocess.run([sys.executable, "-I", str(SCRIPT)], input=json.dumps(event),
                                capture_output=True, text=True, check=True)
        if not result.stdout.strip():
            return delta  # sem saída o Claude Code exibe o original
        output = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "MessageDisplay")
        return output["displayContent"]

    def test_hides_pure_narration(self):
        for sentence in NARRATION:
            with self.subTest(sentence=sentence):
                self.assertEqual(self.shown(sentence), "…")  # some o texto, fica o sinal de que houve fala

    def test_keeps_anything_the_reader_may_need(self):
        for sentence in FACTS:
            with self.subTest(sentence=sentence):
                self.assertEqual(self.shown(sentence), sentence)

    def test_hides_only_the_announcement_beside_a_fact(self):
        self.assertEqual(self.shown("A suíte passou. Vou ler o guia."), "A suíte passou.")
        self.assertEqual(self.shown("Vou ler o guia.\nA suíte passou."), "A suíte passou.")

    def test_never_rewrites_text_it_keeps(self):
        # Comando copiado da tela não pode mudar: nem espaço, nem trecho dentro de código inline.
        for text in ("Use `sed 's/a.  b/x/'`.", "O alias é `a. Vou ler. b`.", "Pronto.  Feito."):
            with self.subTest(text=text):
                self.assertEqual(self.shown(text), text)
        self.assertEqual(self.shown("Pronto.  Feito. Vou ler o log."), "Pronto.  Feito.")

    def test_leaves_long_messages_whole(self):
        # Resposta final é longa: esconder frase dela perderia compromisso ou próximo passo.
        answer = "O leitor novo está pronto. " + "Cada caso foi conferido no ambiente de teste. " * 8 + "Vou ler o GOALS."
        self.assertEqual(self.shown(answer), answer)

    def test_leaves_streamed_batches_whole(self):
        # No terminal uma mensagem longa chega em lotes; um lote isolado não diz o tamanho dela.
        self.assertEqual(self.shown("Vou ler o GOALS.\n", final=False), "Vou ler o GOALS.\n")
        self.assertEqual(self.shown("Vou ler o GOALS.", index=1), "Vou ler o GOALS.")

    def test_leaves_structured_text_whole(self):
        for text in ("- Vou ler o GOALS.", "| Vou ler | o GOALS. |", "```\nVou ler.\n```", "> Vou ler o GOALS.", "~~~text\nVou ler o log.\n~~~", "    reading\n", "\treading"):
            with self.subTest(text=text):
                self.assertEqual(self.shown(text), text)

    def test_bad_input_shows_the_original(self):
        result = subprocess.run([sys.executable, "-I", str(SCRIPT)], input="not json", capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_plugin_ships_one_display_hook_and_no_log(self):
        manifest = json.loads((PLUGIN_DIR / ".claude-plugin" / "plugin.json").read_text())
        self.assertEqual(manifest["name"], "hide-narration")
        self.assertTrue((PLUGIN_DIR / "LICENSE").is_file())
        config = json.loads((SCRIPT.parent / "hooks.json").read_text())["hooks"]
        self.assertEqual(list(config), ["MessageDisplay"])
        hook = config["MessageDisplay"][0]["hooks"][0]
        self.assertEqual(hook["command"], 'bash "${CLAUDE_PLUGIN_ROOT}/hooks/hide-narration.sh"')
        self.assertEqual(hook["timeout"], 5)
        self.assertNotIn("open(", SCRIPT.read_text())  # o protótipo gravava o texto das mensagens em disco


if __name__ == "__main__":
    unittest.main()
