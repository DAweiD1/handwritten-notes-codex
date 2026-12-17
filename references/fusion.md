# 融合笔迹与分组排版

## 选择模式

| 参数 | 笔迹 | 默认颜色及布局 |
|---|---|---|
| `--style classic` | 原有字体和矢量笔画 | 保留荧光笔与原有分栏 |
| `--style bicolor` | 自绘字母、数字、数学符号及本机中文字体 | 双色、对齐 |
| `--style fusion` | 两套上游的本地笔画数据，加自绘小字及数学符号 | 三色、分组错位 |

后两种模式都在页脚居中绘制手写数字，支持以下选项。

- `--palette trio` 使用深红章节、近黑公式名与公式、深蓝说明和注释。独立成行的纯数学注释随公式色。
- `--layout study-guide` 采用[公式指南排版](study-guide.md)。只需要亮红章节、亮蓝公式名和近黑正文时，也可以单独指定 `--palette study-guide`。
- `--palette duo` 使用深蓝标题、近黑公式和正文。
- `--layout staggered` 在栏宽和可用高度内轻微调整每组起点、栏首位置和间距。组内标题、公式、注释同步移动。用 `--layout aligned` 恢复对齐。
- `--column-scales 1.16` 为默认字号倍率。可用范围为 0.85 至 1.45。指定 `--ends` 后可以按栏给出逗号分隔的倍率。手工栏界过密时先调整分栏，保留字号和全部公式。标题过长需检查中英文字是否同行。章节编号按输入保留，如需 L01 请在 section 的 id 写 L01。

## 本地笔迹数据

融合模式额外需要 NumPy 及两套笔迹数据。可先运行 `python3 scripts/stroke_data.py` 检查本机是否已经准备好。通过校验后无需重复下载或运行上游工程。另需常规渲染器依赖和支持所需字符的本机字体。

首次安装请准备 [holograph](https://github.com/Feynman724/holograph/tree/7fbcc3b5f348efe24975d41db6e64ebba867b465) 及其 `holograph download` 提供的 data-v1 数据，另准备 [MarkdownToHandwrite](https://github.com/lyc07/MarkdownToHandwrite/tree/634cf07987a9c84c59f808e03f879c9d93485374) 的对应检出目录。在 Skill 根目录运行下列命令，把示意路径替换成本机实际路径。

```sh
python3 -m pip install 'numpy>=1.23,<3'
HOLOGRAPH_REPO=/path/to/holograph MTWH_REPO=/path/to/MarkdownToHandwrite python3 scripts/stroke_data.py --cache
python3 scripts/render.py assets/example.json output/fusion.pdf --style fusion --portrait --columns 1 --preview
```

`--cache` 只将核验过的三份数据写入本用户的 `~/.cache/handwritten-notes-codex/data-v1`。也可仅在渲染命令前设置上述两个环境变量，直接从源目录读取。环境变量优先。脚本在读取预设前校验 SHA-256，数据缺失或不匹配时会明确报错。不要关闭校验。若用户仅需三色错位布局，可用 `--style bicolor --palette trio --layout staggered`，交付时注明笔迹来源不同。

## 数据与标注

- Holograph, using MathWriting (Google, CC BY-NC-SA 4.0). 预设手迹用于中文标题、部分英文和主变量，调整了笔画尺寸、粗细及布局。按[上游数据说明](https://github.com/Feynman724/holograph/blob/main/DATA_LICENSE.md)，采用这些预设的页面遵循 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)。保留署名、非商业和相同方式共享要求。PDF 属性包含标注，单独展示图片时也要附上。
- MarkdownToHandwrite 的 SDT 轨迹用于中文说明。其 [ASSET_LICENSES.md](https://github.com/lyc07/MarkdownToHandwrite/blob/main/ASSET_LICENSES.md) 将轨迹库的再分发权限列为待核实。勿将缓存、轨迹包和本机字体打入 Skill 或公开仓库。
