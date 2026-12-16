# 输入与排版

先看 [可运行示例](../assets/example.json)。JSON 根是按阅读顺序排列的数组，每一项表示一个排版块。不要在文字里手工补齐空格来定位。

| type | 内容 |
|---|---|
| section | 章节。可选 id，如 L01。en 和 zh 至少一个。 |
| formula | 公式。en、zh 分开填写，不加外层括号。tex 是单条 KaTeX 数学表达式，不写美元定界符。可选 note、tag、stack。 |
| paragraph | 正文，填 text。 |
| callout | 带蓝色括线的总结，填 text。 |

- note 和 text 可写 `$x_0$` 行内公式及 `**重点**`。两者分开使用。普通货币符号用全角 ＄。JSON 中 TeX 的反斜线必须双写，建议用 JSON 库生成文件。拆段请新建块。
- 中英文标题各自只有一行，只有一种语言时可只填该字段。设 `"stack": true` 将公式放在标题下。超宽公式可用更少的栏或按等号拆成清晰的步骤。复杂矩阵、跨行伸缩符号、特殊字体及向量装饰需逐个核对，部分写法会报错。表格、图和照片请另行处理，不可静默省略。
- 默认公式 10.1 pt，英文标题 9.55 pt，中文标题 8.68 pt，注释 8.54 pt。可用 `note_size` 微调单条公式的注释。正文和数学符号为矢量轮廓，公式标题附搜索层。保留 JSON 方便编辑。

## 命令行

在 Skill 根目录调用，输出必须是新文件。脚本逐栏排满后自动分页。手工断栏时计入章节、正文和总结，用从 1 开始的累计块数。每一栏最多放一页高度。

```sh
python3 scripts/render.py notes.json notes.pdf --preview
python3 scripts/render.py notes.json sample.pdf --limit 10 --columns 2 --ends 5,10 --preview
```

- `--portrait` 选 A4 竖版，默认两栏。可用 `--columns 1`、`2` 或 `3` 覆盖。
- `--limit N` 取前 N 块，与原文页码无关。`--ends` 指定各栏最后一个块，末尾余下的块会进入一个新栏。手工断栏时避免章节名落在栏尾。
- `--stack 3,6` 指定第 3、6 块的公式另起一行。`--compact-notes 4,8` 将对应注释微调至 8.35 pt。两者只接受公式块序号。
- `--seed 5290` 为默认值。`--face` 与 `--bold-face` 选择字体集合内从 0 开始的字面。`--preview` 同时输出每页 216 dpi 的 PNG。
- 兼容的 HTML 使用 `.cols` 直接子元素 `.lec`、`.frow`、`.concl`、`.plain`。章节含 `.lecid`、中文文本、`.lec-en`。公式行含 `.en-title`、带括号的 `.zh-paren` 和一个 `.fml .math[data-tex]`，显示公式标记 `data-display="1"`。可附 `.note` 和 `.tag`。只解析数据，不执行外部 HTML 中的脚本。
