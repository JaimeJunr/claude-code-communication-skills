"""Hook MessageDisplay: tira da tela a frase que só anuncia o próximo passo do agente.

Muda só o que é exibido; a transcrição e o contexto do modelo ficam com o original.
O hook não sabe se a mensagem é andamento ou resposta final, então só esconde frase que é anúncio
curto de leitura, checagem, teste ou escrita, em mensagem curta. Na dúvida, mostra.
"""
import json
import re
import sys

# Acima disso a mensagem tende a ser resposta final, onde um "vou…" é compromisso com o leitor.
MAX_MESSAGE_WORDS = 60
MAX_SENTENCE_WORDS = 14

# Lista do que pode sumir, não do que deve ficar: verbo fora dela mantém a frase.
OPENER = re.compile(
    r"^(?:(?:agora )?(?:vou (?:ler|ver|conferir|verificar|procurar|checar|olhar|buscar|rodar|testar|analisar|"
    r"investigar|medir|escrever|implementar|montar|revisar)|"
    r"(?:estou )?(?:lendo|conferindo|verificando|procurando|checando|olhando|analisando|buscando|rodando|testando)"
    r"(?=$| (?:o|a|os|as|esse|essa|este|esta|cada)\b)|"
    r"leio|vejo|confiro|verifico|procuro|checo|olho|busco|rodo|testo|analiso|investigo|escrevo|implemento|reviso)\b|"
    r"(?:now,? )?(?:let me|i'll|i will|i'm going to) (?:read|check|look|run|search|verify|inspect|test)\b|"
    r"(?:reading|checking|running|looking (?:at|for|into))(?= (?:the|this|that|these|those)\b))",
    re.IGNORECASE,
)
# "Agora o teste." é rótulo do próximo passo; "Agora o teste passa." é resultado. Por isso o rótulo é
# fechado: artigo, um nome e no máximo um complemento com preposição, sem espaço para verbo.
LABEL = re.compile(
    r"^(?:(?P<agora>agora (?:o|a|os|as) )\w+(?: (?:de|do|da|dos|das|no|na|nos|nas|em|para|com)(?: (?:o|a|os|as))? \w+)?|"
    r"(?P<next>next, the )\w+)$",  # duas palavras já cabem sujeito e verbo ("the tests pass")
    re.IGNORECASE,
)
# Número, nome de arquivo ou de código, pergunta, vírgula ou dois-pontos no meio: há mais que um anúncio.
DETAIL = re.compile(r"[\d`\"*_/\\#@()\[\]{}<>=;?!,]|[.:](?=\S)|:\s| [-—–] ")
# Achado, ressalva, segunda ação, o leitor, ou efeito externo e destrutivo.
CAVEAT = re.compile(
    r"\b(?:e|ou|que|se|mas|porque|pois|então|antes|depois|enquanto|não|nenhum\w*|nada|sem|só|apenas|já|ainda|"
    r"de verdade|você|te|seu|sua|seus|suas|and|but|because|not|your|you|if|unless|before|after|without|while|until|when|then|only|never|"
    r"apag\w+|remov\w+|delet\w+|limp\w+|merge\w*|push\w*|deploy\w*|publi\w+|envi\w+|mand\w+|instal\w+|commit\w*|"
    r"ticket\w*|mensag\w+|e-?mail\w*|produção|prod|falh\w+|erro\w*|quebr\w+|bloque\w+|trav\w+|parad\w+|"
    r"autoriz\w+|aprov\w+|fail\w*|error\w*|send\w*)\b",
    re.IGNORECASE,
)
STRUCTURED = re.compile(r"^(?: {4}|\t)|^\s*(?:[-*+>|#]|\d+[.)]\s|```|~~~)", re.MULTILINE)
# O grupo devolve o separador original; o lookahead (crases pares à frente) impede cortar dentro de
# código inline, onde um ponto não é fim de frase.
SENTENCE = re.compile(r"((?<=[.!?])\s+)(?=(?:[^`]*`[^`]*`)*[^`]*$)")


def is_announcement(sentence: str) -> bool:
    text = sentence.strip().rstrip(".:…")
    label = LABEL.match(text)
    opener = label or OPENER.match(text)
    if not opener or len(text.split()) > MAX_SENTENCE_WORDS or CAVEAT.search(text):
        return False
    # No rótulo só a introdução é fixa; o resto passa pelas mesmas checagens.
    rest = text[label.end(label.lastgroup) if label else opener.end():]
    # Maiúscula depois da abertura é nome próprio ou sigla: informa de quê se trata.
    return not DETAIL.search(rest) and not any(c.isupper() for c in rest)


def keep_line(line: str) -> str:
    body = line.rstrip("\n")
    if not body.strip():
        return line
    parts = SENTENCE.split(body)
    if not any(map(is_announcement, parts[::2])):
        return line
    kept = ""
    for i in range(0, len(parts), 2):
        if not is_announcement(parts[i]):
            kept += (parts[i - 1] if kept else "") + parts[i]
    return kept + line[len(body):] if kept else ""


def visible_text(message: str) -> str:
    if len(message.split()) > MAX_MESSAGE_WORDS or STRUCTURED.search(message):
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
