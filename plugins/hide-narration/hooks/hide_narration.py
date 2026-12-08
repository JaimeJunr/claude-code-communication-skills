"""Hook MessageDisplay: tira da tela frases que só anunciam o que o agente vai fazer.

Muda só o que é exibido; a transcrição e o contexto do modelo ficam com o original.
O hook não sabe se a mensagem é andamento ou resposta final, então na dúvida mantém o texto:
esconder um fato custa mais que deixar uma narração.
"""
import json
import re
import sys

# Acima disso a mensagem tende a ser resposta final, onde um "vou…" é compromisso com o leitor.
MAX_WORDS = 60
MAX_SENTENCE_WORDS = 25

# Primeira pessoa no presente: o agente falando do próprio próximo passo.
ACTION = (r"(?:vou|vamos|confiro|rodo|leio|vejo|verifico|procuro|tento|come[çc]o|sigo|checo|busco|escrevo|corrijo|"
          r"fa[çc]o|aguardo|espero|atualizo|ajusto|aplico|repito|refa[çc]o|acrescento|implemento|testo|troco|commito|"
          r"registro|reviso|monto|deixa eu)")
NARRATION = re.compile(
    # "Agora" só conta antes de ação própria ou de um rótulo curto ("Agora o teste."): com verbo em
    # terceira pessoa ("Agora eles estão no ticket") é um achado.
    rf"^(?:agora (?:{ACTION}\b|estou \w+ndo\b|(?:o|a|os|as)(?: [\w`./-]+){{1,3}}[.:]?$)|"
    r"enquanto\b|em seguida\b|antes de\b|"
    rf"(?:depois,? )?{ACTION}\b|"
    r"estou \w+(?:ando|endo|indo)\b|ainda \w+(?:ando|endo|indo)\b|"
    r"(?:lendo|conferindo|rodando|verificando|procurando|checando|abrindo|olhando|analisando|buscando|"
    r"escrevendo|implementando|aplicando|commitando|restaurando|vinculando|auditando|mapeando)\b|"
    r"(?:now,|next,|(?:let me|now i|now the|i'll|i will|i'm going to|checking|reading|running|waiting)\b))",
    re.IGNORECASE,
)
# Qualquer um destes mantém a frase: pergunta, o leitor, efeito externo ou destrutivo, ou um achado.
KEEP = re.compile(
    r"\?|\d|"
    r"\b(?:empurr\w+|de verdade|(?:fech|lig)\w+ .*tickets?)\b|"
    r":\s+(?:\S+\s+){2}\S|"                       # dois-pontos seguido de explicação
    r"\b(?:abr\w+ (?:o |um )?(?:pr|ticket)|mov[oe]\w*|salv\w+)\b|"
    r"\b(?:voc[êe]|te|seu|sua|seus|suas|you|your|"
    r"apag\w+|remov\w+|delet\w+|limp[oa]\w*|merge\w*|mergei\w*|push\w*|deploy\w*|disparo|publi[cq]\w+|envi\w+|"
    r"mand\w+ (?:o |um |a )?(?:e-?mail|mensagem|recado)|posto|postar|crio|criar|ligo|desligo|reinicio|"
    r"produ[çc][ãa]o|prod|send\w*|delet\w+|remov\w+|merg\w+|"
    r"porque|mas|por[ée]m|ent[ãa]o|s[óo] que|j[áa] que|n[ãa]o|nenhum\w*|sem|falh\w+|erro\w*|errei|quebr\w+|"
    r"bloque\w+|travou|recus\w+|parad[oa]|autoriza\w+|aprova\w+|because|but|fail\w*|error\w*|block\w*|approv\w+)\b",
    re.IGNORECASE,
)
STRUCTURED = re.compile(r"^\s*(?:[-*+>|#]|\d+[.)]\s|```)", re.MULTILINE)
SENTENCE = re.compile(r"(?<=[.!?])\s+")


def is_narration(sentence: str) -> bool:
    text = sentence.strip()
    return bool(NARRATION.match(text)) and not KEEP.search(text) and len(text.split()) <= MAX_SENTENCE_WORDS


def keep_line(line: str) -> str:
    body = line.rstrip("\n")
    if not body.strip():
        return line
    kept = [s for s in SENTENCE.split(body) if not is_narration(s)]
    return " ".join(kept) + line[len(body):] if kept else ""


def visible_text(message: str) -> str:
    if len(message.split()) > MAX_WORDS or STRUCTURED.search(message):
        return message
    shown = "".join(keep_line(line) for line in message.splitlines(keepends=True))
    # Mensagem inteira escondida vira "…": sem nada na tela, um turno que acabou parece travado.
    return shown if shown.strip() else "…"


def main() -> None:
    try:
        event = json.load(sys.stdin)
        delta = event["delta"]
        whole_message = event.get("index", 0) == 0 and event.get("final", False)
        shown = visible_text(delta) if whole_message else delta
    except (ValueError, KeyError, TypeError, AttributeError):
        return  # sem saída o Claude Code exibe o original
    if shown != delta:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "MessageDisplay", "displayContent": shown}}))


if __name__ == "__main__":
    main()
