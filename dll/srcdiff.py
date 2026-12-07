"""Function bodies of a C/C++ source file, to tell real edits apart from shifted line numbers."""
import re


def functions_of(text):
    """(name, first_line, last_line) for every top-level or namespace-level function body."""
    clean = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'',
                   lambda m: re.sub(r"[^\n]", " ", m.group()), text, flags=re.S)
    clean = re.sub(r"^[ \t]*#(?:[^\n]*\\\n)*[^\n]*", lambda m: re.sub(r"[^\n]", " ", m.group()), clean, flags=re.M)
    out, stack, head_start, line, head_line = [], [], 0, 1, 1
    for i, ch in enumerate(clean):
        if ch == "\n":
            line += 1
        elif ch == "{":
            head = clean[head_start:i]
            inside_function = any(kind == "fn" for kind, *_ in stack)
            m = re.search(r"([A-Za-z_~][\w:~]*)\s*\([^;{}]*\)\s*(?:const\s*)?(?:noexcept\s*)?(?::[^;{}]*)?$", head, re.S)
            if not inside_function and m and not re.match(r"\s*(if|for|while|switch|struct|class|enum|union)\b", head.strip()) \
                    and "=" not in head.split("(")[0]:
                first = line - head.lstrip().count("\n")
                stack.append(("fn", m.group(1), first))
            else:
                stack.append(("other",))
            head_start = i + 1
        elif ch == "}":
            if stack:
                item = stack.pop()
                if item[0] == "fn":
                    out.append((item[1], item[2], line))
            head_start = i + 1
        elif ch == ";":
            head_start = i + 1
    return out
