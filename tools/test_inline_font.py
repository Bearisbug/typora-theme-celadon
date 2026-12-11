#!/usr/bin/env python3
"""Check the Celadon Inline fonts against their rules written out as plain Python.

`classify` is the reference: what each character of a run of text belongs to. The script shapes
the lines in CASES and RANDOM_LINES random ones with HarfBuzz in every font and compares the
result glyph by glyph. A file given as argument adds its lines to the ones checked.

    python tools/test_inline_font.py [file]

Needs fonttools, brotli and uharfbuzz.
"""

import io
import random
import re
import sys

import uharfbuzz as hb
from fontTools.ttLib import TTFont

from build_inline_font import (
    ASSIGNED,
    ASSIGNED_START,
    BREAKERS,
    COMMAND_CHARS,
    COMMANDS,
    COPIES,
    ENDERS,
    FONTS,
    LEADERS,
    LETTERS,
    LEVELS,
    OPTION_CHARS,
    PATH,
    PRINTABLE,
    SEPARATOR,
    STYLES,
    WINDOW,
    WORD,
    WRAPPERS,
)

RANDOM_LINES = 5000

# What a character is: plain, punctuation, command, option, string, variable, or a path level
PLAIN, PUNCTUATION, COMMAND, OPTION, STRING, VARIABLE = ".", "p", "c", "o", "s", "v"

# «c:git» marks "git" as a command; everything outside the marks is plain
CASES = """
«c:git» status
git
«c:uv» venv «o:--python» 3.14
«c:pnpm» add «o:-g»
«c:run-agent» agy «o:-C» «p:<»dir«p:>» «s:"brief"»
«c:git-lfs» pull «o:--all»
«c:x» «o:-y»
«c:claude» «o:-p» «o:--resume» id
«c:python3» scripts«p:/»«1:a.py» «o:--fix»
«c:rm» «o:-rf» «p:<»x«p:>»«p:/»«1:.next»«p:/»«2:dev»
«c:sudo» «c:docker» ps
«c:cat» a.txt «p:|» «c:sort» «o:-u»
until «c:grep» «o:-q» «s:'x'» log«p:;» do «c:sleep» 20«p:;» done
until s=$(«c:gh» run view «o:--json» status)«p:;» do «c:sleep» 30«p:;» done
«v:NODE_ENV»=production «c:node» app.js
«c:echo» «v:$HOME»«p:/»«1:bin»
«v:BW_SESSION»=«s:"$(cat ~/.bw_session)"» «c:bw» get password
«v:DEVELOPMENT_TEAM»=JZ6CKHZYP7
export «v:FOO»=bar
«o:--accept-dns»=false
«o:-J»
«o:--celadon-font-body»
size=«s:"sm"»
it's a «s:'test'»
don't
a «p:->» b
x «p:=>» y
2«p:>&»1
a «p:&&» b
«p:<»/div«p:>»
Ruiqi«p:|»Yuemei«p:|»Pui
brand«p:/»«1:source»«p:/»«2:build_icons.py»
a«p:/»«1:b»«p:/»«2:c»«p:/»«3:d»«p:/»«1:e»
«p:/»«1:usr»«p:/»«2:local»«p:/»«3:bin»
~«p:/»«1:.claude»«p:/»«2:site-notes»
https:«p://»«1:example.com»«p:/»«2:a»
  «c:docker» compose up
 «c:uv» pip install fonttools
 commit the change
«c:git» add .«p:;»  «c:git» push origin
 «p:&&» «c:pnpm» add «o:-g» typescript
 «p:|» «c:tee» out.log
key code
console error
click at {x,y}
Generated with Claude
font-family: var(--monospace)
PrimaryButton
-1
a - b
a-b
""".strip().splitlines()


def classify(text):
    """One code per character of `text`, a run of printable ASCII."""
    n = len(text)
    kind = [None] * n

    def plain(i):
        return 0 <= i < n and kind[i] is None

    def word_start(i):
        return i == 0 or (plain(i - 1) and text[i - 1] == " ")

    def fill(i, chars, code):
        while plain(i) and text[i] in chars:
            kind[i] = code
            i += 1

    # Strings
    i = 0
    while i < n:
        quote = text[i]
        close = text.find(quote, i + 1)
        apostrophe = quote == "'" and i > 0 and text[i - 1].isalnum()
        if quote in "\"'" and not apostrophe and close != -1 and close - i - 1 <= WINDOW:
            kind[i : close + 1] = [STRING] * (close + 1 - i)
            i = close + 1
        else:
            i += 1

    # Variables
    for i in range(n):
        if not plain(i):
            continue
        if text[i] == "$" and plain(i + 1) and text[i + 1] in WORD:
            kind[i] = VARIABLE
            fill(i + 1, WORD, VARIABLE)
        elif text[i] in ASSIGNED_START and word_start(i):
            end = i
            while plain(end) and text[end] in ASSIGNED:
                end += 1
            if plain(end) and text[end] == "=" and end - i <= WINDOW:
                fill(i, ASSIGNED, VARIABLE)

    # Options
    for i in range(n):
        if plain(i) and text[i] == "-" and word_start(i):
            first = i + 2 if plain(i + 1) and text[i + 1] == "-" else i + 1
            if plain(first) and text[first] in LETTERS:
                fill(i, OPTION_CHARS, OPTION)

    # Punctuation
    for i in range(n):
        if not plain(i):
            continue
        c = text[i]
        after = text[i - 1] if i > 0 and kind[i - 1] == PUNCTUATION else ""
        before_greater = plain(i + 1) and text[i + 1] == ">"
        if (
            c in "|;<>"
            or (c == "&" and (plain(i + 1) and text[i + 1] == "&" or after in ("&", ">")))
            or (c in "-=" and before_greater)
            or (c == "=" and after in ("<", ">"))
        ):
            kind[i] = PUNCTUATION

    # Where commands start: the start of the run and the spaces it may begin with, after | && ;
    # $( or NAME=value, and after a leader or wrapper. `marked` is the space or ( in front
    def ender(i):
        return 0 <= i < n and kind[i] == PUNCTUATION and text[i] in ENDERS

    marked = [False] * n

    def command_start(i):
        return i == 0 or marked[i - 1] or ender(i - 1)

    def name_before(i):
        return i >= 2 and plain(i - 1) and text[i - 1] == "=" and kind[i - 2] == VARIABLE and text[i - 2] in WORD

    def bare(i):
        unmarked = plain(i) and not marked[i] and text[i] not in " \"'"
        return unmarked or (0 <= i < n and kind[i] in (VARIABLE, PUNCTUATION))

    def after_assignment(i):
        if kind[i - 1] == STRING and text[i - 1] in "\"'":
            return name_before(text.rfind(text[i - 1], 0, i - 1))
        return any(name_before(i - k) and all(bare(t) for t in range(i - k, i)) for k in range(1, min(WINDOW, i) + 1))

    def after_mark(i):
        return marked[i - 1] and text[i - 1] == " "

    def word_at(i, word):
        end = i + len(word)
        return text.startswith(word, i) and all(plain(t) for t in range(i, end + 1)) and text[end : end + 1] == " "

    i = 0
    while i < n:
        if plain(i) and text[i] == " " and (i == 0 or after_mark(i) or ender(i - 1) or after_assignment(i)):
            marked[i] = True
        elif plain(i) and text[i] == "(" and plain(i - 1) and text[i - 1] == "$":
            marked[i] = True
        elif command_start(i):
            word = next((w for w in LEADERS + WRAPPERS if word_at(i, w)), None)
            if word:
                i += len(word)
                marked[i] = True
        i += 1

    # Commands
    for i in range(n):
        if not (plain(i) and text[i] in WORD and command_start(i)):
            continue
        end = i
        while plain(end) and text[end] in WORD:
            end += 1
        assignment = plain(end) and text[end] == "=" and end - i <= WINDOW
        if assignment or any(word_at(i, w) for w in LEADERS):
            continue
        word = next((w for w in COMMANDS if word_at(i, w)), None)
        if word:
            kind[i : i + len(word)] = [COMMAND] * len(word)
        elif any(kind[t] == OPTION and text[t] == "-" for t in range(i + 2, min(n, i + WINDOW + 2))):
            kind[i] = COMMAND
            fill(i + 1, COMMAND_CHARS, COMMAND)

    # Path levels. `level` holds ("separator" or "segment", level) for what is part of a path
    level = [None] * n

    def free(i):
        return plain(i) and not marked[i]

    for i in range(n):
        if not free(i):
            continue
        previous = level[i - 1] if i > 0 else None
        if text[i] == SEPARATOR:
            if i > 0 and kind[i - 1] == PUNCTUATION and text[i - 1] == "<":
                continue
            if previous and previous[0] == "separator":
                level[i] = previous
            elif previous:
                level[i] = ("separator", previous[1] % LEVELS + 1)
            elif free(i - 1) and text[i - 1] in PATH:
                level[i] = ("separator", 1)
            elif free(i + 1) and text[i + 1] in PATH + SEPARATOR:
                level[i] = ("separator", 1)
        elif text[i] in PATH and previous:
            level[i] = ("segment", previous[1])

    codes = []
    for i in range(n):
        if level[i]:
            codes.append(PUNCTUATION if level[i][0] == "separator" else str(level[i][1]))
        else:
            codes.append(kind[i] or PLAIN)
    return "".join(codes)


def parse(case):
    """A line of CASES as (text, expected codes)."""
    text, codes = "", ""
    for code, marked, rest in re.findall(r"«(.):(.*?)»|([^«]+)", case):
        text += marked or rest
        codes += code * len(marked) or PLAIN * len(rest)
    return text, codes


def random_lines(count):
    rng = random.Random(20261211)
    words = COMMANDS + LEADERS + WRAPPERS + "status install FOO PATH_1 a b x.py src lib don't it's 3.14 20".split()
    pieces = (
        [w + " " for w in words]
        + words
        + list(" " * 6 + "-" * 4 + "/" * 5 + "\"\"''$$==||&&;;<<>>~.{}(),:")
        + ["--", " --", " -", "$(", "://", "->", "=>", ">&", " | ", " && ", "; ", '="', "=", "./", "../"]
        + ["FOO=bar ", 'A="x y" ', "B='z' ", "s=$(", "C=$D "]
    )
    lines = []
    for _ in range(count):
        if rng.random() < 0.2:
            line = "".join(rng.choice(PRINTABLE) for _ in range(rng.randint(1, 60)))
        else:
            line = "".join(rng.choice(pieces) for _ in range(rng.randint(1, 14)))
        lines.append(line)
    return lines


def shaper(style):
    """A function that shapes text in one of the fonts and returns a code per glyph."""
    font = TTFont(FONTS / f"CeladonInline-{style}.woff2")
    base = set(font.getBestCmap().values())
    font.flavor = None
    data = io.BytesIO()
    font.save(data)
    hb_font = hb.Font(hb.Face(data.getvalue()))

    code_of = {"p": PUNCTUATION, "c": COMMAND, "f": OPTION, "v": VARIABLE, "m": PLAIN}
    code_of.update({suffix: STRING for suffix in ("qo", "q", "qc", "ro", "r", "rc")})
    for k in range(1, LEVELS + 1):
        code_of.update({f"l{k}": str(k), f"s{k}": PUNCTUATION})
    assert set(code_of) == set(COPIES)

    def shape(text):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(hb_font, buffer)
        assert len(buffer.glyph_infos) == len(text) and all(p.x_advance == 600 for p in buffer.glyph_positions)
        codes = []
        for info in buffer.glyph_infos:
            glyph = hb_font.glyph_to_string(info.codepoint)
            stem, _, suffix = glyph.rpartition(".")
            codes.append(code_of[suffix] if stem in base and suffix in code_of else PLAIN)
        return "".join(codes)

    return shape


def main():
    failures = 0
    cases = [parse(case) for case in CASES]
    for text, expected in cases:
        if classify(text) != expected:
            failures += 1
            print(f"rules  {text}\n  want {expected}\n  got  {classify(text)}")

    lines = [text for text, _ in cases] + random_lines(RANDOM_LINES)
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as extra:
            lines += [run for line in extra for run in re.findall(r"[ -~]+", line)]
    for style in STYLES:
        shape = shaper(style)
        wrong = [(text, classify(text), shape(text)) for text in lines if shape(text) != classify(text)]
        failures += len(wrong)
        print(f"{style}: {len(lines) - len(wrong)}/{len(lines)} lines match the rules")
        for text, expected, got in wrong[:5]:
            print(f"  {text}\n    rules {expected}\n    font  {got}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
