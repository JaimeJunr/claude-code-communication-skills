"""Contract for the optional plan-change-reminder plugin: one reminder at the app's closing card."""
import json
import subprocess
import unittest
from pathlib import Path

PLUGIN_DIR = Path(__file__).resolve().parent.parent / "plugins" / "plan-change-reminder"
SCRIPT = PLUGIN_DIR / "hooks" / "remind-plan-change.sh"


class PlanChangeReminderTest(unittest.TestCase):
    def test_plugin_ships_one_hook_only_on_the_closing_card(self):
        manifest = json.loads((PLUGIN_DIR / ".claude-plugin" / "plugin.json").read_text())
        self.assertEqual(manifest["name"], "plan-change-reminder")
        self.assertTrue((PLUGIN_DIR / "LICENSE").is_file())
        self.assertEqual(sorted(path.name for path in SCRIPT.parent.iterdir()),
                         ["hooks.json", "remind-plan-change.sh"])
        config = json.loads((SCRIPT.parent / "hooks.json").read_text())["hooks"]
        command = 'bash "${CLAUDE_PLUGIN_ROOT}/hooks/remind-plan-change.sh"'
        self.assertEqual(config, {"PreToolUse": [{"matcher": "mcp__ccd_turn__wrap_up",
                                                  "hooks": [{"type": "command", "command": command}]}]})

    def reminder(self) -> dict:
        result = subprocess.run(["bash", str(SCRIPT)], input="{}", capture_output=True, text=True, check=True)
        return json.loads(result.stdout)["hookSpecificOutput"]

    def test_reminds_without_deciding_the_permission(self):
        # Caso B16: a frase dentro do output style não surtiu efeito; no cartão de fechamento, sim.
        output = self.reminder()
        self.assertEqual(sorted(output), ["additionalContext", "hookEventName"])
        self.assertEqual(output["hookEventName"], "PreToolUse")
        for phrase in ("with what they approved", '"Changed the plan:', "write nothing about it."):
            self.assertIn(phrase, output["additionalContext"])

    def test_asks_only_for_changes_not_yet_reported(self):
        # O cartão é chamado em todo turno: sem escopo, a mesma mudança voltaria em cada relatório.
        text = self.reminder()["additionalContext"]
        self.assertIn("since your last closing report", text)
        self.assertIn("already put in an earlier closing report", text)


if __name__ == "__main__":
    unittest.main()
