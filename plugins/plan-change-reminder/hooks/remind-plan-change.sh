#!/usr/bin/env bash
# Lembra de avisar mudança de plano no momento do cartão de fechamento do app. A mesma ideia dentro
# do output style não surtiu efeito em replay de turno real; no cartão, sim (docs/GOALS.md, caso B16).
# O cartão é chamado em todo turno: o texto pede só o que ainda não foi relatado.
# Sem permissionDecision: o hook só acrescenta contexto e não muda o fluxo de permissão do cartão.
cat <<'JSON'
{"hookSpecificOutput":{"hookEventName":"PreToolUse","additionalContext":"Before you write the report of work the user approved, compare each step you ran since your last closing report with what they approved: another target, input or date, an extra write, or something of theirs you opened. Any difference, even a sensible one, even if you already mentioned it between tool calls: the second paragraph is \"Changed the plan: <approved> -> <done>, because <reason>.\" A difference you already put in an earlier closing report is not new: do not repeat it. No new difference: write nothing about it."}}
JSON
