#!/usr/bin/env python3
"""Build Celadon Inline, the inline code font: Maple Mono's Basic Latin with colours built in.

Typora renders inline code as one run of text, so a theme cannot colour a part of it. This font
does: each output file holds the Basic Latin glyphs of one Maple Mono style plus coloured copies
of them, `calt` rules swap in the copy that fits what a glyph belongs to (a command name, an
option, a string, a variable, a level of a path), and a COLR table paints every copy with one
palette colour. The theme sets the palette colours with @font-palette-values.

The rules, in the order the font applies them to a run of text:

  strings      "..." and '...' that close within WINDOW glyphs
  variables    $NAME, and NAME in NAME=value at the start of a word
  options      -x and --long at the start of a word
  punctuation  | && ; < > and the arrows -> =>
  commands     the first word of the run, or the word after | && ; $( NAME=value or a leader,
               when it is one of COMMANDS and has an argument, or when an option follows
               within WINDOW glyphs
  paths        a colour per level in a/b/c, the slashes as punctuation

tools/test_inline_font.py holds the same rules as plain Python and checks the fonts against them.

Run from anywhere with fonttools and brotli installed:

    python tools/build_inline_font.py
"""

import string
from pathlib import Path

from fontTools import subset
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent

FONTS = Path(__file__).resolve().parent.parent / "celadon" / "fonts"
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")

# Palette entries in order. These colours show only where @font-palette-values is not supported
PALETTE = {
    "punctuation": "#7f8388",
    "level1": "#a8873a",
    "level2": "#5f9a6e",
    "level3": "#5c8fd0",
    "command": "#5c8fd0",
    "option": "#9a7fc4",
    "string": "#4f9d94",
    "variable": "#7b8ca6",
}

PRINTABLE = "".join(chr(c) for c in range(0x20, 0x7F))
LETTERS = string.ascii_letters
WORD = LETTERS + string.digits + "_"

# How far a rule looks ahead for a closing quote, the = of an assignment or an option
WINDOW = 40

# Paths: the first level keeps the text colour, deeper ones than LEVELS start over at level 1
LEVELS = 3
SEPARATOR = "/"
# A path ends at any of these, and the next one starts at the first level again
BREAKERS = " \"'`,;|<>"
PATH = "".join(c for c in PRINTABLE if c != SEPARATOR and c not in BREAKERS)

OPTION_CHARS = WORD + "-"
COMMAND_CHARS = WORD + "-.+"
# NAME in NAME=value
ASSIGNED_START = string.ascii_uppercase + "_"
ASSIGNED = string.ascii_uppercase + string.digits + "_"

COMMANDS = """
    git gh svn hg
    npm npx pnpm yarn bun bunx deno node tsx tsc
    pip pip3 pipx python python3 uv uvx poetry conda pytest ruff mypy
    cargo rustc rustup go make cmake
    brew apt apt-get dnf yum pacman apk
    docker docker-compose podman kubectl helm terraform
    ssh scp sftp rsync curl wget ping dig nc
    ls cd cp mv rm mkdir rmdir touch cat head tail grep egrep rg fd find sed awk sort uniq wc
    cut tr tee echo printf source sleep chmod chown ln du df ps kill pkill killall
    tar zip unzip gzip sudo xargs nohup exec env
    open pbcopy pbpaste defaults launchctl codesign xcrun xcodebuild adb osascript
    vim vi nano bash sh zsh jq yq ffmpeg magick claude codex bw
    tailscale systemctl journalctl psql mysql sqlite3 redis-cli
    java javac mvn gradle ruby gem bundle php composer dotnet flutter dart swift pod
    wrangler vercel eslint prettier vitest jest playwright
""".split()
# The word after one of these is where a command starts too. LEADERS stay plain themselves,
# WRAPPERS are commands and have to be in COMMANDS
LEADERS = "if then else elif do while until time".split()
WRAPPERS = "sudo xargs nohup exec".split()
# Punctuation that ends a command, so that the next word starts one
ENDERS = "|&;"

# Coloured copies of glyphs: suffix -> (characters, palette entry)
COPIES = {
    **{f"l{k}": (PATH, f"level{k}") for k in range(1, LEVELS + 1)},
    **{f"s{k}": (SEPARATOR, "punctuation") for k in range(1, LEVELS + 1)},
    "p": ("|&;<>-=", "punctuation"),
    "c": (COMMAND_CHARS, "command"),
    "f": (OPTION_CHARS, "option"),
    # Double-quoted strings: opening quote, what is inside, closing quote. Then single-quoted
    "qo": ('"', "string"),
    "q": (PRINTABLE.replace('"', ""), "string"),
    "qc": ('"', "string"),
    "ro": ("'", "string"),
    "r": (PRINTABLE.replace("'", ""), "string"),
    "rc": ("'", "string"),
    "v": (WORD + "$", "variable"),
    # The space or the ( of $( in front of a command, as a mark for the rules. No colour
    "m": (" (", None),
}

DESCRIPTION = (
    "Celadon Inline is the Basic Latin range of Maple Mono with colours for commands, options, "
    "strings, variables and path levels built in, made for the Celadon theme for Typora. "
    "Modified from Maple Mono (https://github.com/subframe7536/maple-font)."
)


def copy_of(base):
    """A glyph that draws `base`; COLR gives it its colour."""
    component = GlyphComponent()
    component.glyphName = base
    component.x = component.y = 0
    component.flags = 0x0204  # USE_MY_METRICS | ROUND_XY_TO_GRID
    glyph = Glyph()
    glyph.numberOfContours = -1
    glyph.components = [component]
    return glyph


def features(name):
    """The feature code. `name` maps a character to its glyph name."""

    def glyphs(chars, suffix=None):
        return [name[c] + (f".{suffix}" if suffix else "") for c in chars]

    def group(names):
        return "[" + " ".join(names) + "]"

    def typed(word, lookup=None):
        return " ".join(name[c] + "'" + (f" lookup {lookup}" if lookup else "") for c in word)

    def ahead(cls, count):
        return " ".join([cls] * count)

    classes = {
        "ALL": glyphs(PRINTABLE) + [g for suffix, (chars, _) in COPIES.items() for g in glyphs(chars, suffix)],
        "ALNUM": glyphs(LETTERS + string.digits),
        "LETTER": glyphs(LETTERS),
        "WORD": glyphs(WORD),
        "VARIABLE": glyphs(WORD, "v"),
        "NAME_START": glyphs(ASSIGNED_START),
        "NAME_START_V": glyphs(ASSIGNED_START, "v"),
        "NAME": glyphs(ASSIGNED),
        "OPTION_CHAR": glyphs(OPTION_CHARS),
        "OPTION": glyphs(OPTION_CHARS, "f"),
        "COMMAND_CHAR": glyphs(COMMAND_CHARS),
        "COMMAND": glyphs(COMMAND_CHARS, "c"),
        "WORD_C": glyphs(WORD, "c"),
        "STARTER": glyphs(" (", "m") + glyphs(ENDERS, "p"),
        "ENDER": glyphs(ENDERS, "p"),
        # What an unquoted value in NAME=value is made of at the time the commands are found
        "BARE": glyphs(c for c in PRINTABLE if c not in " \"'") + glyphs(WORD + "$", "v") + glyphs("|&;<>-=", "p"),
        "SPACE": [name[" "], name[" "] + ".m"],
        "PATH": glyphs(PATH),
        **{f"L{k}": glyphs(PATH, f"l{k}") for k in range(1, LEVELS + 1)},
    }
    for quote, s in (('"', "q"), ("'", "r")):
        inside = PRINTABLE.replace(quote, "")
        classes[f"IN_{s}"] = glyphs(inside)
        classes[f"STRING_{s}"] = glyphs(inside, s)

    space, hyphen, equal, dollar = name[" "], name["-"], name["="], name["$"]
    less, greater, ampersand, paren = name["<"], name[">"], name["&"], name["("]
    separator = name[SEPARATOR]
    lookups = {}

    # A quote opens a string when the same quote follows within WINDOW glyphs. An apostrophe
    # right after a letter or digit does not
    rules = []
    for quote, s in (('"', "q"), ("'", "r")):
        q = name[quote]
        rules += [
            f"sub [{q}.{s}o @STRING_{s}] {q}' by {q}.{s}c;",
            f"sub [{q}.{s}o @STRING_{s}] @IN_{s}' by @STRING_{s};",
        ]
    for quote, s in (('"', "q"), ("'", "r")):
        q = name[quote]
        if quote == "'":
            rules.append(f"ignore sub @ALNUM {q}';")
        rules += [f"sub {q}' {ahead(f'@IN_{s}', k)} {q} by {q}.{s}o;" for k in range(WINDOW + 1)]
    lookups["strings"] = rules

    # "ignore sub @ALL x'" stops at an x that has anything before it, so the rules after it
    # see only an x at the start of the run
    rules = [
        f"sub [{dollar}.v @VARIABLE] @WORD' by @VARIABLE;",
        f"sub {dollar}' @WORD by {dollar}.v;",
    ]
    assignment = [f"@NAME_START' {ahead('@NAME', k)} {equal} by @NAME_START_V;" for k in range(WINDOW)]
    rules += [f"sub {space} {rule}" for rule in assignment]
    rules.append("ignore sub @ALL @NAME_START';")
    rules += [f"sub {rule}" for rule in assignment]
    lookups["variables"] = rules

    option = [f"{hyphen}' @LETTER by {hyphen}.f;", f"{hyphen}' {hyphen} @LETTER by {hyphen}.f;"]
    lookups["options"] = (
        [f"sub [{hyphen}.f @OPTION] @OPTION_CHAR' by @OPTION;"]
        + [f"sub {space} {rule}" for rule in option]
        + [f"ignore sub @ALL {hyphen}';"]
        + [f"sub {rule}" for rule in option]
    )

    lookups["punctuation"] = [f"sub {name[c]}' by {name[c]}.p;" for c in "|;<>"] + [
        f"sub {ampersand}' {ampersand} by {ampersand}.p;",
        f"sub [{ampersand}.p {greater}.p] {ampersand}' by {ampersand}.p;",
        f"sub [{hyphen} {equal}]' {greater} by [{hyphen}.p {equal}.p];",
        f"sub [{less}.p {greater}.p] {equal}' by {equal}.p;",
    ]

    # The space in front of a command becomes space.m: after a command ends, after NAME=value
    # with the value bare or quoted, after a leader or a wrapper that stands where a command
    # starts, and at the start of the run, which is how an indented line of a code block and
    # the text after one of its highlighted words begin. A space after space.m is one too. The
    # ( of $( becomes a mark as well
    starters = LEADERS + WRAPPERS
    lookups["positions"] = (
        [f"sub @ENDER {space}' by {space}.m;", f"sub {dollar} {paren}' by {paren}.m;"]
        + [f"sub {space}.m {space}' by {space}.m;"]
        + [f"sub @VARIABLE {equal} {ahead('@BARE', k)} {space}' by {space}.m;" for k in range(1, WINDOW + 1)]
        + [
            f"sub @VARIABLE {equal} {name[quote]}.{s}o {ahead(f'@STRING_{s}', k)} {name[quote]}.{s}c {space}' by {space}.m;"
            for quote, s in (('"', "q"), ("'", "r"))
            for k in range(WINDOW + 1)
        ]
        + [f"sub @STARTER {typed(w)} {space}' lookup mark;" for w in starters]
        + [f"ignore sub @ALL {group(sorted({name[w[0]] for w in starters}))}';"]
        + [f"sub {typed(w)} {space}' lookup mark;" for w in starters]
        + [f"ignore sub @ALL {space}';", f"sub {space}' by {space}.m;"]
    )

    listed = [f"{typed(w, 'to_command')} @SPACE;" for w in COMMANDS]
    with_option = [f"@WORD' {ahead('@ALL', k)} {hyphen}.f by @WORD_C;" for k in range(1, WINDOW + 1)]
    lookups["commands"] = (
        ["sub @COMMAND @COMMAND_CHAR' by @COMMAND;"]
        + [f"ignore sub {typed(w)} @SPACE;" for w in LEADERS]
        # name=value is an assignment, whatever the case of the name
        + [f"ignore sub @WORD' {ahead('@WORD', k)} {equal};" for k in range(WINDOW)]
        + [f"sub @STARTER {rule}" for rule in listed + with_option]
        + ["ignore sub @ALL @WORD';"]
        + [f"sub {rule}" for rule in listed + with_option]
    )

    rules = [
        # The slash of a closing tag is not a path separator
        f"ignore sub {less}.p {separator}';",
    ]
    # A separator right after another one stays on its level
    for k in range(1, LEVELS + 1):
        rules.append(f"sub {separator}.s{k} {separator}' by {separator}.s{k};")
    # A separator after a segment opens the next level
    for k in range(1, LEVELS + 1):
        rules.append(f"sub @L{k} {separator}' by {separator}.s{k % LEVELS + 1};")
    rules.append(f"sub @PATH {separator}' by {separator}.s1;")
    # A leading separator
    rules.append(f"sub {separator}' [@PATH {separator}] by {separator}.s1;")
    # A segment takes the level its separator opened and passes it on glyph by glyph
    for k in range(1, LEVELS + 1):
        rules.append(f"sub [{separator}.s{k} @L{k}] @PATH' by @L{k};")
    lookups["paths"] = rules

    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;"]
    lines += [f"@{cls} = {group(names)};" for cls, names in classes.items()]
    lines += [
        "lookup to_command { sub @COMMAND_CHAR by @COMMAND; } to_command;",
        f"lookup mark {{ sub {space} by {space}.m; }} mark;",
    ]
    for lookup, rules in lookups.items():
        lines += [f"lookup {lookup} {{", *("  " + rule for rule in rules), f"}} {lookup};"]
    lines += ["feature calt {", *(f"  lookup {lookup};" for lookup in lookups), "} calt;"]
    return "\n".join(lines)


def build(style):
    font = TTFont(FONTS / f"MapleMono-{style}.woff2", recalcTimestamp=False)

    # Maple Mono's own features go: its ligatures have no coloured copies
    options = subset.Options()
    options.layout_features = []
    options.name_IDs = ["*"]
    options.name_languages = ["*"]
    options.notdef_outline = True
    options.glyph_names = True
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=[ord(c) for c in PRINTABLE])
    subsetter.subset(font)

    cmap = font.getBestCmap()
    name = {c: cmap[ord(c)] for c in PRINTABLE}
    entries = list(PALETTE)

    layers = {}
    for suffix, (chars, entry) in COPIES.items():
        for c in chars:
            copy = f"{name[c]}.{suffix}"
            font["glyf"][copy] = copy_of(name[c])
            font["hmtx"][copy] = font["hmtx"][name[c]]
            if entry and c != " ":
                layers[copy] = [(name[c], entries.index(entry))]
    font.setGlyphOrder(font["glyf"].glyphOrder)

    font["COLR"] = buildCOLR(layers, version=0)
    font["CPAL"] = buildCPAL(
        [[tuple(int(c[i : i + 2], 16) / 255 for i in (1, 3, 5)) + (1.0,) for c in PALETTE.values()]]
    )
    addOpenTypeFeaturesFromString(font, features(name))

    for record in font["name"].names:
        if record.nameID in (1, 3, 4, 6, 16, 17):
            text = record.toUnicode().replace("Maple Mono", "Celadon Inline").replace("MapleMono", "CeladonInline")
            font["name"].setName(text, record.nameID, record.platformID, record.platEncID, record.langID)
    font["name"].setName(DESCRIPTION, 10, 3, 1, 0x409)

    font.flavor = "woff2"
    target = FONTS / f"CeladonInline-{style}.woff2"
    font.save(target)
    print(f"{target.name}: {len(font.getGlyphOrder())} glyphs, {target.stat().st_size} bytes")


if __name__ == "__main__":
    for style in STYLES:
        build(style)
