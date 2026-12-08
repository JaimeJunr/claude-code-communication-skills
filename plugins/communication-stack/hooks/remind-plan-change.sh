#!/usr/bin/env bash
# Lembra de avisar mudança de plano no momento do cartão de fechamento do app. A mesma frase dentro
# do output style não surtiu efeito (0/3 em replay de turno real, 2026-12-08); aqui deu 6/6 quando disparou (issue #24).
# Sem permissionDecision: o hook só acrescenta contexto e não muda o fluxo de permissão do cartão.
cat <<'JSON'
{"hookSpecificOutput":{"hookEventName":"PreToolUse","additionalContext":"Before you write the report of work the user approved, compare each step you ran with what they approved: another target, input or date, an extra write, or something of theirs you opened. Any difference, even a sensible one, even if you already mentioned it between tool calls: the second paragraph is \"Changed the plan: <approved> -> <done>, because <reason>.\" No difference: write nothing about it."}}
JSON
