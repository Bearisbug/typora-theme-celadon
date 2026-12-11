[English](README.md)

# Celadon

一套浅色与深色双版本的 Typora 主题：灰白纸面，青瓷色的强调色，正文用 Times New Roman 配宋体，语法高亮不刺眼。

![Celadon：浅色与深色双版本的 Typora 主题](screenshots/cover.png)

![Celadon](screenshots/light.png)

![Celadon：提示块与代码](screenshots/light-code.png)

![Celadon Dark](screenshots/dark.png)

![Celadon Dark：提示块与代码](screenshots/dark-code.png)

![PDF export](screenshots/export-pdf.png)

## 设计

- **底色**：浅色版 Celadon 使用中性灰白纸面（`#f6f7f6`），深色版 Celadon Dark 使用带一点蓝的墨黑（`#15161b`）。
- **强调色**：青绿，浅色版为 `#24766b`，深色版为 `#6cccba`。
- **分割线与表格**：分割线为发丝线（高分屏上为 1 物理像素）；表格只画横线。
- **提示块**：五种提示块（alerts）用不同浅色底区分。
- **对比度**：两套主题正文文字对比度都不低于 4.5:1（WCAG AA）。
- **代码高亮**：配色克制。深色版各色相在 OKLCH 中亮度约 0.80、彩度 0.07–0.085，关键字淡紫、字符串青绿、数字橙、函数蓝；浅色版关键字红、字符串绿、数字琥珀、函数蓝、类型青绿。
- **中文排版**：中文强调用楷体（印刷品的做法），不把宋体拉斜；中文和西文、数字之间没打空格时，自动留出一点间距；标题折行时各行长度相近。
- **代码块**：右上角显示语言名；关闭连字，`>=`、`!=` 保持输入时的样子。
- **图表**：Mermaid 在浅色版用它的 neutral 主题、深色版用 dark 主题，饼图的扇区用主题的色相。
- **行内代码**：命令、选项、字符串、变量各有颜色（`git commit --amend`、`NODE_ENV=production node app.js`），路径每一层一个颜色（`brand/source/icons.py`）；其余行内代码仍是一个颜色。

## 安装

1. 从 [Releases 页面](https://github.com/Bearisbug/typora-theme-celadon/releases/latest) 下载 `typora-theme-celadon.zip`。
2. 在 Typora 中打开 **Preferences → Appearance → Open Theme Folder**。
3. 把四个 `.css` 文件和 `celadon` 文件夹一起放进主题目录。
4. 重启 Typora。
5. 在 **Themes** 菜单中选择 **Celadon** 或 **Celadon Dark**。

要在系统切换深色模式时自动启用 Celadon Dark，在 **Preferences → Appearance** 里给深色模式单独指定主题即可。

## 标题编号

**Themes** 菜单里的 **Celadon Numbered** 和 **Celadon Dark Numbered** 是同样的两套主题，另给二到四级标题加上编号（1、1.1、1.1.1），正文、`[toc]` 目录和大纲栏里都有。一级标题是文档标题，不编号；每个一级标题之后编号重新从 1 开始。编号用 CSS 计数器生成，不写进 Markdown 文件，导出的 HTML 和 PDF 里也有。

## 字体

正文和标题：西文用 Times New Roman，中文用宋体（macOS 为 Songti SC，Windows 为 SimSun，Linux 为 Noto Serif CJK SC 或思源宋体）。系统没有 Times New Roman 时，西文依次回退到 Times 和系统衬线字体。侧栏、菜单等界面文字仍用系统无衬线字体。

中文强调用系统自带的楷体：macOS 为 Kaiti SC，Windows 为 KaiTi，Linux 为 AR PL UKai 或霞鹜文楷。Kaiti SC 的字面比 Songti SC 小（墨迹高 0.82 em，宋体 0.91 em），主题把它放大 8%。系统没有楷体时，仍是拉斜的宋体。

代码使用 Maple Mono，随主题打包了 Regular、Italic、Bold、BoldItalic 四个 WOFF2 文件，共 323 KB，取自 Maple Mono v7.9 官方发布包且未改动。本机装有 Maple Mono NF CN 或 Maple Mono CN 时会优先使用本机版本（自带中文字形，中英文按 2:1 等宽对齐）；未安装时，代码里的中文回退到系统中文字体。

行内代码在 Maple Mono 前面多排了一个随主题打包的字体 Celadon Inline（四个 WOFF2 文件，共 92 KB），由 `tools/build_inline_font.py` 从 Maple Mono 的基本拉丁字符生成。Typora 把行内代码渲染成一整段文字，CSS 没法给其中一截上色，所以上色规则写在字体的上下文替换里：

- **命令**：第一个词，或 `|`、`&&`、`;`、`$(`、`NAME=value` 之后的词；它在 151 个常见命令的名单里并且带参数（`git status`），或者后面跟着选项（`mytool --fix`）时上色。
- **选项**：词首的 `-x` 和 `--long`。
- **字符串**：`"..."` 和 `'...'`。
- **变量**：`$NAME`，以及 `NAME=value` 里的 `NAME`。
- **标点**：`|`、`&&`、`;`、`<`、`>` 和路径里的斜杠为灰色。
- **路径**：第一层沿用行内代码的颜色，后三层依次为赭黄、绿、蓝，第五层回到赭黄。

`tools/test_inline_font.py` 按这些规则检查字体。改颜色时改 `celadon.css` 和 `celadon-dark.css` 末尾的 `@font-palette-values --celadon-inline`。两个限制：折到下一行的文字按从那里开始重新上色；夹着中文等非拉丁字符的行内代码，在这些字符两侧分段上色。

shell 代码块（`bash`、`sh`、`shell`、`zsh`）用同一套颜色。Typora 自带的高亮没有上色的词在这里改用 Celadon Inline 显示，所以它的短名单之外的命令（`pnpm`、`docker`、`uv`）、管道符和路径的各层也有颜色。

## 自定义

- **颜色**：全部色板变量定义在 `celadon.css` 和 `celadon-dark.css` 的 `:root` 中。
- **字体与行宽**：修改 `celadon/base.css` 顶部的 `--celadon-font-body`、`--celadon-font-ui`、`--monospace` 和 `--celadon-measure`（默认 `860px`）。
- **代码块连字**：删掉 `celadon/base.css` 里 `#write .md-fences` 的 `font-variant-ligatures: none` 即可重新打开。
- **图表**：两份调色板文件里的 `--mermaid-theme` 指定 Mermaid 主题（`neutral` 和 `dark`）。
- **语法配色**：同样在这两份调色板文件里，各类语法 token 的颜色由 `--celadon-syn-keyword`、`--celadon-syn-string`、`--celadon-syn-number`、`--celadon-syn-function`、`--celadon-syn-type` 等变量指定。

## 导出

导出 PDF 时启用专门的打印规则：

- 标题不会落单留在页底。
- 引出列表、表格、代码的那句话与对应内容留在同一页。
- 表格允许跨页，按行断开，每页重复表头。
- 提示块、图片、图表和单个表格行不被拆开。
- 被分页切开的代码块在两侧都保留完整边框。
- 过长的代码行和链接自动换行。
- 脚注的返回链接不打印。
- 打印基准字号为 `14px`。

PDF 页面沿用当前主题底色（Celadon 为 `#f6f7f6`，Celadon Dark 为墨黑）。平时用深色主题写作、希望导出浅色 PDF 时，在 **Preferences → Export → PDF** 的 **Theme** 里选 **Celadon**。打包的 Maple Mono 字体会嵌入导出的 PDF 文件。macOS 版 Typora 导出 PDF 时，行内代码改用 Maple Mono、只有一个颜色，shell 代码块只保留 Typora 自带高亮的颜色：它的 PDF 引擎不会把 Celadon Inline 上了色的字写进可搜索、可复制的文字层。Windows 和 Linux 版导出的 PDF 保留这些颜色。

导出 HTML 时，Typora 会去掉主题自带的字体声明，代码字体取决于读者机器上安装的字体；本机未装 Maple Mono 时，依次回退到 JetBrains Mono、SF Mono、Menlo、Cascadia Mono、Consolas。此时行内代码只有一个颜色，并带上回退字体自己的连字，shell 代码块只保留 Typora 自带高亮的颜色，中文强调是拉斜的宋体。

## 平台支持

- **macOS**：在 macOS（Typora 1.14.18）上设计。
- **Linux**：在 Linux 上用 Typora 1.14.9 实测过主题加载、侧栏、右键菜单、查找、字数浮层、专注模式、标题编号、导出 HTML 和导出 PDF。
- **Windows**：已包含 unibody 窗口样式的标题栏与文件菜单样式，按 Typora 自带样式表的选择器编写，但尚未在真实 Windows 机器上测试。

## 示例文档

装好主题后，在 Typora 中打开仓库里的 `demo.md`，即可预览全部排版元素。

## 许可

主题的 CSS 以 MIT 许可发布，见 `LICENSE`。

Maple Mono 字体版权归 The Maple Mono Project Authors（https://github.com/subframe7536/maple-font），以 SIL Open Font License 1.1 许可发布，许可全文在 `celadon/fonts/OFL.txt`。Celadon Inline 由 Maple Mono 修改而来，沿用同一许可。
