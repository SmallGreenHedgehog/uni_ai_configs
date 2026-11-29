import json


def quote_value_if_needed(value: str) -> str:
    unsafe_start = set("!&*{}[],#|>@`\"'-?:")
    has_forbidden_break = "\n" in value or "\r" in value
    needs_quoting = not value or ": " in value or " #" in value or value[0] in unsafe_start or has_forbidden_break
    quoted_value = json.dumps(value, ensure_ascii=False) if needs_quoting else value
    return quoted_value
