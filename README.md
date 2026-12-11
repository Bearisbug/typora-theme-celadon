[简体中文](README.zh-CN.md)

# Celadon

A calm Typora theme in light and dark: gray-white paper, a celadon-green accent, Times New Roman and Songti for body text, and restrained syntax highlighting.

![Celadon, a Typora theme in light and dark](screenshots/cover.png)

![Celadon](screenshots/light.png)

![Celadon, alerts and code](screenshots/light-code.png)

![Celadon Dark](screenshots/dark.png)

![Celadon Dark, alerts and code](screenshots/dark-code.png)

![PDF export](screenshots/export-pdf.png)

## Design

- **Surfaces**: neutral gray-white paper (`#f6f7f6`) in Celadon, and slightly blue ink black (`#15161b`) in Celadon Dark.
- **Accent**: teal (`#24766b` in light mode, `#6cccba` in dark mode).
- **Rules and tables**: dividers render as hairline rules (1 physical pixel on high-DPI displays); tables draw horizontal rules only.
- **Alerts**: all five GitHub-style alert types use subtle tinted backgrounds to distinguish categories.
- **Contrast**: body text in both themes meets a minimum contrast ratio of 4.5:1 (WCAG AA).
- **Syntax highlighting**: restrained palette with low visual noise. In dark mode, hues sit around OKLCH lightness 0.80 and chroma 0.07–0.085 (lavender keywords, teal strings, orange numbers, blue functions). In light mode, keywords are red, strings are green, numbers are amber, functions are blue, and types are teal.
- **Chinese typography**: emphasis in Chinese is set in Kai (楷体), as in print, instead of a slanted Songti; Chinese and Latin text or digits typed without a space between them are set slightly apart; a heading that wraps breaks into lines of similar length.
- **Code blocks**: the language is shown in the top right corner, and ligatures are off, so `>=` and `!=` stay as typed.
- **Diagrams**: Mermaid uses its neutral theme in Celadon and its dark theme in Celadon Dark, and the slices of a pie chart take the theme's hues.
- **Inline code**: commands, options, strings, and variables have their own colors (`git commit --amend`, `NODE_ENV=production node app.js`), and so does each level of a path (`brand/source/icons.py`). Other inline code keeps one color.

## Install

1. Download `typora-theme-celadon.zip` from the [Releases page](https://github.com/Bearisbug/typora-theme-celadon/releases/latest).
2. In Typora, go to **Preferences → Appearance → Open Theme Folder**.
3. Copy the four `.css` files and the `celadon` folder into the theme folder.
4. Restart Typora.
5. Select **Celadon** or **Celadon Dark** from the **Themes** menu.

To use Celadon Dark automatically when your system is in dark mode, assign a separate dark-mode theme in **Preferences → Appearance**.

## Numbered headings

**Celadon Numbered** and **Celadon Dark Numbered** in the **Themes** menu are the same two themes with numbers on the second to fourth heading levels (1, 1.1, 1.1.1), in the text, in `[toc]`, and in the outline sidebar. The first level is the title of the document and has no number; the numbers start over after each first-level heading. They are CSS counters: nothing is written into the Markdown file, and exported HTML and PDF carry them.

## Fonts

Body text and headings use Times New Roman for Latin text and Songti (宋体) for Chinese: Songti SC on macOS, SimSun on Windows, and Noto Serif CJK SC or Source Han Serif SC on Linux. Without Times New Roman, Latin text falls back to Times and then the system serif font. The sidebar, menus, and other window chrome keep the system sans-serif font.

Emphasis in Chinese uses the Kai font of the system: Kaiti SC on macOS, KaiTi on Windows, and AR PL UKai or LXGW WenKai on Linux. Kaiti SC is drawn smaller than Songti SC (0.82 em of ink against 0.91 em), so the theme enlarges it by 8%. Without a Kai font, Songti is slanted as before.

Code uses Maple Mono, bundled directly with the theme as four unmodified WOFF2 files (Regular, Italic, Bold, BoldItalic; 323 KB total) from the official Maple Mono v7.9 release. If Maple Mono NF CN or Maple Mono CN is installed on your machine, the theme prefers it so CJK characters inside code align at a 2:1 width ratio with Latin glyphs. Without a local CN build installed, CJK characters in code fall back to the system CJK font.

For inline code, the theme puts Celadon Inline in front of Maple Mono: a second bundled font (four WOFF2 files, 92 KB total) that `tools/build_inline_font.py` builds from the Basic Latin glyphs of Maple Mono. Typora renders inline code as one run of text that CSS cannot color in parts, so the colors are contextual rules inside the font:

- **Commands**: the first word, or the word after `|`, `&&`, `;`, `$(`, or `NAME=value`, when it is one of 151 common commands and has an argument (`git status`), or when an option follows it (`mytool --fix`).
- **Options**: `-x` and `--long` at the start of a word.
- **Strings**: `"..."` and `'...'`.
- **Variables**: `$NAME`, and `NAME` in `NAME=value`.
- **Punctuation**: `|`, `&&`, `;`, `<`, `>`, and the slashes of a path are gray.
- **Paths**: the first level keeps the inline code color, the next three are ochre, green, and blue, and the fifth starts over at ochre.

`tools/test_inline_font.py` checks the fonts against these rules. To change the colors, edit `@font-palette-values --celadon-inline` at the end of `celadon.css` and `celadon-dark.css`. Two limits: text that wraps onto a second line is colored as if it started there, and inline code with non-Latin characters in it is colored piece by piece around them.

Shell code blocks (`bash`, `sh`, `shell`, `zsh`) use the same colors. The words that Typora's own highlighter leaves plain are set in Celadon Inline there, so commands outside its short list (`pnpm`, `docker`, `uv`), pipes, and the levels of a path are colored as well.

## Customize

- **Colors**: all palette variables live in `:root` inside `celadon.css` and `celadon-dark.css`.
- **Typography and line width**: edit `--celadon-font-body`, `--celadon-font-ui`, `--monospace`, and `--celadon-measure` (default `860px`) at the top of `celadon/base.css`.
- **Ligatures in code blocks**: remove `font-variant-ligatures: none` from `#write .md-fences` in `celadon/base.css` to turn them back on.
- **Diagrams**: `--mermaid-theme` in the two palette files selects the Mermaid theme (`neutral` and `dark`).
- **Syntax roles**: in the same two palette files, token colors are mapped through variables such as `--celadon-syn-keyword`, `--celadon-syn-string`, `--celadon-syn-number`, `--celadon-syn-function`, and `--celadon-syn-type`.

## Export

PDF export includes dedicated print rules:

- Headings do not sit orphaned at the bottom of a page.
- A lead-in sentence stays on the same page as the list, table, or code block it introduces.
- Tables can break across pages by row, with the header row repeated on each page.
- Alerts, images, diagrams, and individual table rows are kept intact without splitting.
- Code blocks split across a page break keep complete borders on both sides.
- Long code lines and links wrap automatically.
- Footnote return links are hidden in print.
- Base print font size is `14px`.

PDF pages keep the active theme's background color (`#f6f7f6` for Celadon, ink black for Celadon Dark). If you write in dark mode and want a light PDF, choose **Celadon** under **Preferences → Export → PDF → Theme**. The bundled Maple Mono font is embedded in exported PDFs. Typora for macOS prints inline code in Maple Mono with a single color, and shell code blocks with the colors of its own highlighter only: its PDF engine would leave the parts colored by Celadon Inline out of the text that can be searched and copied. On Windows and Linux the colors carry over to the PDF.

When exporting HTML, Typora strips bundled `@font-face` declarations from themes. Code font rendering in exported HTML therefore depends on the fonts installed on the reader's machine; if Maple Mono is unavailable, it falls back in order to JetBrains Mono, SF Mono, Menlo, Cascadia Mono, and Consolas. Inline code shows a single color there and takes the ligatures of the font it falls back to, shell code blocks keep the colors of Typora's own highlighter only, and emphasis in Chinese is a slanted Songti.

## Platforms

- **macOS**: designed on macOS with Typora 1.14.18.
- **Linux**: tested on Linux with Typora 1.14.9, covering theme loading, sidebar, context menu, find bar, word count popover, focus mode, numbered headings, HTML export, and PDF export.
- **Windows**: styles for the unibody window title bar and file menu are included, written against selectors from Typora's built-in stylesheets, but have not been tested on a real Windows machine.

## Demo

Open `demo.md` in Typora after installing the theme to preview all supported elements in one document.

## License

The theme CSS is released under the MIT License (see `LICENSE`).

Maple Mono is copyright The Maple Mono Project Authors (https://github.com/subframe7536/maple-font) and licensed under the SIL Open Font License 1.1. The full license text is included in `celadon/fonts/OFL.txt`. Celadon Inline is a modified version of Maple Mono under the same license.
