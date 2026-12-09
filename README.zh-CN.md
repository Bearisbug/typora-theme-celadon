[English](README.md)

# Celadon

一套浅色与深色双版本的 Typora 主题：灰白纸面，青瓷色的强调色，正文用 Times New Roman 配宋体，语法高亮不刺眼。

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

## 安装

1. 从 [Releases 页面](https://github.com/Bearisbug/typora-theme-celadon/releases/latest) 下载 `typora-theme-celadon.zip`。
2. 在 Typora 中打开 **Preferences → Appearance → Open Theme Folder**。
3. 把 `celadon.css`、`celadon-dark.css` 和 `celadon` 文件夹三样一起放进主题目录。
4. 重启 Typora。
5. 在 **Themes** 菜单中选择 **Celadon** 或 **Celadon Dark**。

要在系统切换深色模式时自动启用 Celadon Dark，在 **Preferences → Appearance** 里给深色模式单独指定主题即可。

## 字体

正文和标题：西文用 Times New Roman，中文用宋体（macOS 为 Songti SC，Windows 为 SimSun，Linux 为 Noto Serif CJK SC 或思源宋体）。系统没有 Times New Roman 时，西文依次回退到 Times 和系统衬线字体。侧栏、菜单等界面文字仍用系统无衬线字体。

代码使用 Maple Mono，随主题打包了 Regular、Italic、Bold、BoldItalic 四个 WOFF2 文件，共 323 KB，取自 Maple Mono v7.9 官方发布包且未改动。本机装有 Maple Mono NF CN 或 Maple Mono CN 时会优先使用本机版本（自带中文字形，中英文按 2:1 等宽对齐）；未安装时，代码里的中文回退到系统中文字体。

## 自定义

- **颜色**：全部色板变量定义在 `celadon.css` 和 `celadon-dark.css` 的 `:root` 中。
- **字体与行宽**：修改 `celadon/base.css` 顶部的 `--celadon-font-body`、`--celadon-font-ui`、`--monospace` 和 `--celadon-measure`（默认 `860px`）。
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

PDF 页面沿用当前主题底色（Celadon 为 `#f6f7f6`，Celadon Dark 为墨黑）。平时用深色主题写作、希望导出浅色 PDF 时，在 **Preferences → Export → PDF** 的 **Theme** 里选 **Celadon**。打包的 Maple Mono 字体会嵌入导出的 PDF 文件。

导出 HTML 时，Typora 会去掉主题自带的字体声明，代码字体取决于读者机器上安装的字体；本机未装 Maple Mono 时，依次回退到 JetBrains Mono、SF Mono、Menlo、Cascadia Mono、Consolas。

## 平台支持

- **macOS**：在 macOS（Typora 1.14.18）上设计。
- **Linux**：在 Linux 上用 Typora 1.14.9 实测过主题加载、侧栏、右键菜单、查找、字数浮层、导出 HTML 和导出 PDF。
- **Windows**：已包含 unibody 窗口样式的标题栏与文件菜单样式，按 Typora 自带样式表的选择器编写，但尚未在真实 Windows 机器上测试。

## 示例文档

装好主题后，在 Typora 中打开仓库里的 `demo.md`，即可预览全部排版元素。

## 许可

主题的 CSS 以 MIT 许可发布，见 `LICENSE`。

Maple Mono 字体版权归 The Maple Mono Project Authors（https://github.com/subframe7536/maple-font），以 SIL Open Font License 1.1 许可发布，许可全文在 `celadon/fonts/OFL.txt`。
