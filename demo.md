---
title: Celadon
tags: [typora, theme, markdown, typography]
---

# Celadon

Celadon is a **calm** theme for *long-form writing* and technical notes in [Typora](https://typora.io). It replaces ~~heavy chrome~~ with ==subtle contrast==, keeps `inline_code` legible alongside prose, supports keyboard hints like <kbd>⌘</kbd> + <kbd>K</kbd>, and leaves room for footnotes[^1].

这套主题兼顾中文与英文混排，正文行宽默认设为 860px，导出 PDF 时基准字号为 14px。段落里夹入 `OKLCH` 色彩空间、版本号 7.9 或路径 `celadon/base.css` 时，字重和基线都能*自然对齐*，不依赖多余装饰。行内命令如 `git commit --amend` 按命令和选项上色。

[toc]

## Headings 标题

### Typography and rhythm

#### 段落节奏与留白

##### Table borders and alignment

###### 代码与注释的层级

## Blocks 块元素

> Simplicity is prerequisite for reliability.
>
> — Edsger W. Dijkstra

- Light paper and dark ink surfaces
  - Neutral gray-white background in light mode
  - 深色模式下使用偏蓝墨黑底色
- Hairline horizontal dividers
- 正文用 Times New Roman 配宋体，代码用等宽字体

1. Download the release archive and open the Typora theme folder.
2. 复制 `celadon.css`、`celadon-dark.css` 和 `celadon` 文件夹到主题目录。
3. Restart Typora and choose Celadon or Celadon Dark from the menu.

- [x] Verify body text contrast against WCAG AA (4.5:1)
- [ ] 在真实 Windows 机器上检查 unibody 窗口标题栏

| Sample | Locale | Category | Entries |
| :--- | :--- | :--- | ---: |
| Field Notes | en-US | Journal | 1,240 |
| Release Log | en-GB | Reference | 3,890 |
| 排版样本 | zh-CN | 正文与列表 | 12,450 |
| 索引汇总 | zh-CN | 代码与表格 | 48,920 |

> [!NOTE]
> Body text is set in Times New Roman, with Songti for Chinese; code blocks use Maple Mono.

> [!TIP]
> 在本机安装 Maple Mono NF CN 后，代码块里的中英文会按 2:1 宽度对齐。

> [!IMPORTANT]
> Copy `celadon.css`, `celadon-dark.css`, and the `celadon` folder together into the theme directory.

> [!WARNING]
> 导出 HTML 时 Typora 会移除主题自带字体声明，代码字体取决于读者本机环境。

> [!CAUTION]
> Editing `celadon/base.css` directly affects both Celadon and Celadon Dark at the same time.

---

## Code 代码

```javascript
// 将标题文本规范化为锚点标识
const SLUG_RE = /^[a-z0-9-]+$/i;

function makeAnchor(prefix, title, maxLen = 32) {
  const slug = title.trim().toLowerCase().replace(/\s+/g, "-");
  if (!SLUG_RE.test(slug)) {
    return `${prefix}:untitled`;
  }
  return `${prefix}:${slug.slice(0, maxLen)}`;
}
```

```python
# 计算一组采样值的算术平均数
def mean_score(values: list[float], floor: float = 0.0) -> float:
    """Return the mean value clamped to a lower bound."""
    if not values:
        return floor
    total: float = sum(values)
    avg: float = total / len(values)
    return max(avg, floor)
```

```css
/* Base measure and hairline divider */
:root {
  --celadon-measure: 860px;
  --monospace: "Maple Mono", monospace;
}

hr {
  height: 1px;
  border: 0;
  background-color: var(--celadon-border);
}
```

```json
{
  "name": "celadon",
  "variants": ["Celadon", "Celadon Dark"],
  "measurePx": 860,
  "printFontSizePx": 14,
  "bundledFont": {
    "family": "Maple Mono",
    "version": "7.9",
    "woff2Count": 4
  }
}
```

```bash
#!/usr/bin/env bash
# 检查主题目录里必需的三个文件与目录
check_bundle() {
  local dir="${1:-.}"
  for item in celadon.css celadon-dark.css celadon; do
    if [ ! -e "${dir}/${item}" ]; then
      printf "missing: %s\n" "$item" >&2
      return 1
    fi
  done
}
```

```rust
// Track line widths for wrapped code blocks
struct LineBudget {
    limit: usize,
}

impl LineBudget {
    fn overflow(&self, line: &str) -> Option<usize> {
        let len = line.chars().count();
        if len > self.limit { Some(len - self.limit) } else { None }
    }
}
```

```diff
--- a/celadon/base.css
+++ b/celadon/base.css
@@ -12,4 +12,4 @@
 :root {
-  --celadon-measure: 820px;
+  --celadon-measure: 860px;
   --celadon-print-size: 14px;
 }
```

## Math and diagrams 公式与图

Inline math such as Euler's identity $e^{i\pi} + 1 = 0$ sits cleanly on the text baseline，块级公式则在独立居中的区域里展示：

$$
\Delta E = \sqrt{(L_2 - L_1)^2 + (a_2 - a_1)^2 + (b_2 - b_1)^2}
$$

```mermaid
graph LR
  A[Markdown] --> B[Typora Editor]
  B --> C[Celadon CSS]
  C --> D[PDF Export]
  C --> E[HTML Export]
```

[^1]: Footnote definitions stay quiet at the bottom of the document and omit return links when printed to PDF.
