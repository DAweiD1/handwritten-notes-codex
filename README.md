# handwritten-notes-codex

把中英文笔记、说明文字和 LaTeX 公式转换成手写风格 PDF。支持 Codex、Claude Code 和其他能读取 `SKILL.md` 的 Agent，也可以直接用 Python 渲染。

[下载 v0.5.1 安装包](dist/handwritten-notes-codex-0.5.1.zip?raw=1) · [Agent 使用说明](SKILL.md) · [输入格式与排版参数](references/input.md)

[![Codex 将双语笔记排成三栏手写风格 PDF，含笔迹局部放大](examples/rendered-preview.png)](examples/rendered-preview.png)

样图来自本仓库 v0.3.0 的实际 PDF 输出，使用自带笔迹渲染、文楷字体和公式指南布局。点击图片可放大查看字形、分式和上下标。[样例输入](examples/showcase.json)

支持 A4 横向或竖向、一至三栏和自动分页。笔迹使用矢量轮廓，标题可搜索。

## v0.5.1 多行公式边界

多行归组支持嵌套矩阵、嵌套分段、`align`/`gather` 环境、尾随换行和可选参数；`\qquad` 不进入方括号可选参数或定界符内部误拆。

## v0.5.0 多行公式归组

公式指南用一个手写左大括号标出同一条公式的各行。适用于同时列出的方程，以及因栏宽分行的推导。使用 `aligned` 显式分行，或在可换行处使用 `\qquad`。详见[公式指南排版](references/study-guide.md)。

## v0.4.0 公式指南布局与笔迹

公式指南按内容错开栏首、行距和横向位置。主标题保留两位章号，小节省略前导零。融合模式包含多种英文字母轮廓、常用手写数字和四种分段大括号。

## v0.3.0 公式指南排版

`--style fusion --layout study-guide` 让双语公式名在左、公式在右。章节用亮红，公式名用亮蓝，公式和说明用近黑。按小节集中解释符号时，将说明安排在各节末尾。详见[布局和配色](references/study-guide.md)。

## v0.2.0 融合笔迹与三色错位排版

新增 `--style fusion`，可从本地加载 holograph 和 MarkdownToHandwrite 笔迹。章节用深红，公式与公式名用近黑，注释用深蓝。每组内容在栏内轻微错开。融合模式需要另行准备笔迹数据，见[配置、校验与授权说明](references/fusion.md)。

仅需自绘字母与数学笔画时，用 `--style bicolor`。两种模式都支持 `--palette duo|trio` 与 `--layout aligned|staggered`，保留原有命令的默认效果。安装包不含上游笔迹库、缓存或课程资料。

## v0.1.2 荧光笔对比

上方是 v0.1.1 的纯色高亮，下方是 v0.1.2 的扁头荧光笔效果。笔头斜着落纸，行笔时边缘略有起伏，顿笔处颜色加深，提笔时末端自然收窄。半透明色层位于标题下方，不改变文字和公式的排版。

![运动学章节标题的荧光笔起笔、顿笔和收笔对比](examples/marker-comparison.png)

## v0.1.1 笔迹对比

左栏为 v0.1.0，右栏为 v0.1.1。新版根据横线长度和上下留白调整分数线的弧度，根号顶线和长箭头也会轻微起伏。笔画粗细随模拟的运笔速度和压力变化，收笔逐渐变细。此效果由算法生成，无需采集个人笔迹。

![新旧版分数线、根号、积分与箭头对比](examples/pen-comparison.png)

## 让 Agent 使用

将安装包解压到 Agent 的技能目录，确保目录结构为 `handwritten-notes-codex/SKILL.md`。也可以从 GitHub 克隆到本机。以下命令适用于 macOS 和 Linux 的首次安装。

```sh
git clone https://github.com/DAweiD1/handwritten-notes-codex.git ~/.agents/skills/handwritten-notes-codex
cd ~/.agents/skills/handwritten-notes-codex
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
```

Claude Code 用户可以在 `~/.claude/skills/` 下链接同一份文件。

```sh
mkdir -p ~/.claude/skills
ln -s ~/.agents/skills/handwritten-notes-codex ~/.claude/skills/handwritten-notes-codex
```

在新会话里试试这句提示词。

> 使用 handwritten-notes-codex，把这份笔记的第一页做成手写风格的 PDF。保留公式和注释，英文标题后紧接括号中的中文。请用技能目录内的 .venv 运行脚本，同时输出 PNG 预览。

没有自动发现功能的 Agent 可以直接读取 [SKILL.md](SKILL.md)，从仓库根目录调用脚本。

## 直接生成示例

用本地文楷字体复现上方样图。

```sh
.venv/bin/python scripts/render.py examples/showcase.json showcase.pdf \
  --style bicolor --layout study-guide --ends 10,20,30 \
  --column-scales 1.10 --font /path/to/LXGWWenKai.ttf
```

也可以试试竖版双栏。

```sh
.venv/bin/python scripts/render.py assets/example.json output/motion.pdf --portrait --columns 2 --preview
```

使用 Python 3.9 或更高版本。macOS 会自动查找 HanziPen SC。其他系统请通过 `--font` 指定包含所需文字和数学符号的本地手写字体。仓库未分发 Apple 字体。切换字体后请检查字宽和换行。

## 输入与限制

- **JSON 或兼容的 HTML** 可以直接渲染。公式由随包提供的 KaTeX 在无头 Chromium 中离线排版。
- **PDF 或扫描件** 需要先由 Agent 核对文字与公式并整理成 JSON。`scripts/prepare_pdf.py` 可导出指定页面的 PNG 和文本，无法自动还原任意公式。
- **复杂数学符号和图表** 需要单独校对。请保留 JSON 源文件供修改。

KaTeX 的代码和字体位于 [assets/katex](assets/katex)，附有[原项目许可](assets/katex/LICENSE)。
