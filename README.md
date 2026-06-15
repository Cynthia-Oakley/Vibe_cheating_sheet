# Vibe Cheat Sheet Generator

> **EN** Turn Markdown study notes into a tight, readable **2-page A4 landscape cheat-sheet PDF**.  
> **ZH** 将 Markdown 学习笔记渲染成紧凑、可读的 **2 页 A4 横版 Cheat Sheet PDF**。

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![Typst 0.12+](https://img.shields.io/badge/typst-0.12+-239dad.svg)](https://typst.app/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**EN** This project takes a Markdown file (with YAML front matter), converts it to [Typst](https://typst.app/), and renders a compact multi-column PDF. It is designed for exam review, interview quick-reference, and any scenario where you want to fit a lot of structured knowledge onto a single sheet of paper.

**ZH** 本项目读取带有 YAML front matter 的 Markdown 文件，将其转换为 [Typst](https://typst.app/) 源码，并渲染成紧凑的多栏 PDF。它适用于期末复习、面试速查，以及任何需要把大量结构化知识浓缩到一页纸上的场景。

The generator includes an **adaptive layout engine**: if the content overflows the target page count, it automatically tightens font size, line spacing, margins, image widths, and column count; if the page is too sparse, it loosens them. Optional hooks detect formula overlap, image/text overlap, and table overflow.

生成器内置**自适应排版引擎**：当内容超出目标页数时，会自动收紧字号、行距、边距、图片宽度和栏数；当页面过空时，会自动放宽。可选的 Hook 可检测公式重叠、图文重叠和表格溢出。

---

## Features / 功能特性

**EN**

- **Markdown + YAML front matter → Typst → PDF**
- **LaTeX math formula** conversion to Typst syntax
- **Multi-column A4 landscape** layout (default 3 columns)
- **Automatic image scaling**, with per-image width override and side-by-side grids
- **Tables, lists, bold/italic, inline code**, and code blocks
- **Adaptive density engine** with configurable limits
- **Layout hooks** (optional):
  - `page_count` – keep output at the target page count
  - `formula_overlap` – detect inline formula/text overlap
  - `image_text_overlap` – detect image/text bbox overlap
  - `table_overflow` – detect tables wider than a column
  - `sparse_content` – detect under-filled pages
  - `content_pruning` – suggest low-priority sections to remove
  - `vision_review` – send PNG previews to a VLM (requires API key)
  - `final_review` – summarize all hook results

**ZH**

- **Markdown + YAML front matter → Typst → PDF**
- **LaTeX 数学公式**自动转换为 Typst 语法
- **多栏 A4 横版**排版（默认 3 栏）
- **图片自动缩放**，支持单图宽度覆盖和并排网格
- **表格、列表、粗体/斜体、行内代码**与代码块
- **自适应密度引擎**，上下界可配置
- **布局 Hook**（可选）：
  - `page_count` – 控制输出页数
  - `formula_overlap` – 检测行内公式与文字重叠
  - `image_text_overlap` – 检测图片与文字 bbox 重叠
  - `table_overflow` – 检测表格是否超出栏宽
  - `sparse_content` – 检测页面是否过空
  - `content_pruning` – 建议可删除的低优先级章节
  - `vision_review` – 将 PNG 预览发给 VLM 审查（需 API key）
  - `final_review` – 汇总所有 Hook 结果

---

## Installation / 安装

### 1. Install Typst / 安装 Typst

**EN** macOS:

```bash
brew install typst
```

**ZH** 其他平台请参考 [Typst 安装文档](https://github.com/typst/typst#installation)。

### 2. Install Python dependencies / 安装 Python 依赖

```bash
pip install -r requirements.txt
```

or / 或

```bash
pip install -e .
```

### 3. Install a Chinese font (optional) / 安装中文字体（可选）

**EN** The default Typst template falls back to `"Kaiti SC"`, `"STKaiti"`, `"Times New Roman"`. These are common on macOS but may not exist on Linux/Windows.

**ZH** 默认模板会回退到 `"Kaiti SC"`、`"STKaiti"`、`"Times New Roman"`。这些字体在 macOS 上常见，但 Linux/Windows 上可能没有。

**EN** Recommended free alternatives:

- [Source Han Serif / Noto Serif CJK](https://github.com/adobe-fonts/source-han-serif) (SIL Open Font License)
- [LXGW WenKai](https://github.com/lxgw/LxgwWenKai) (SIL Open Font License)

**ZH** 推荐免费替代字体：

- [思源宋体 / Noto Serif CJK](https://github.com/adobe-fonts/source-han-serif)（SIL 开源字体协议）
- [霞鹜文楷](https://github.com/lxgw/LxgwWenKai)（SIL 开源字体协议）

**EN** Edit the font list in `harness/renderer.py` if you want to use a different font.

**ZH** 如需使用其他字体，请修改 `harness/renderer.py` 中的字体列表。

> ⚠️ Do **not** redistribute commercial font files in this repository.  
> ⚠️ 请勿在仓库中重新分发商业字体文件。

---

## Quick Start / 快速开始

**EN** Create a Markdown file `my_sheet.md`:

**ZH** 创建一个 Markdown 文件 `my_sheet.md`：

```markdown
---
title: Calculus Cheat Sheet
pages: 2
orientation: landscape
columns: 3
font_size: 8.5pt
line_skip: 1.02em
margin: 0.45cm
image_width: 55%
harness:
  hooks:
    - page_count
---

# Limits

## Common limits
- $\lim_{x \to 0} \frac{\sin x}{x} = 1$
- $\lim_{x \to \infty} (1 + \frac{1}{x})^x = e$

# Derivatives

## Power rule
$$\frac{d}{dx} x^n = n x^{n-1}$$

# Integration

## By parts
$$\int u \, dv = uv - \int v \, du$$
```

**EN** Render it:

**ZH** 渲染为 PDF：

```bash
python -m harness.cli my_sheet.md my_sheet.pdf
```

**EN** Legacy CLI wrapper is also available:

**ZH** 也可以使用旧版 CLI 入口：

```bash
python harness/md2typst.py my_sheet.md my_sheet.pdf
```

**EN** Outputs:

**ZH** 输出文件：

- `my_sheet.pdf`
- `my_sheet.typ` (Typst source, useful for manual fine-tuning) / （Typst 源文件，便于手动精修）
- `my_sheet_p1.png`, `my_sheet_p2.png` (page previews) / （页面预览图）

---

## Project Structure / 项目结构

```text
vibe_cheating_sheet/
├── README.md              # This file / 本文件
├── SKILL.md               # Detailed usage guide / 详细使用文档
├── LICENSE                # MIT
├── pyproject.toml         # Python packaging / Python 包配置
├── requirements.txt       # Runtime dependencies / 运行时依赖
├── harness/               # Rendering, compilation, adaptive loop / 渲染、编译、自适应循环
│   ├── cli.py             # CLI entry point / 命令行入口
│   ├── pipeline.py        # Build pipeline / 构建流水线
│   ├── adaptive.py        # Adaptive density engine / 自适应密度引擎
│   ├── config.py          # Pydantic config models / 配置模型
│   ├── renderer.py        # Markdown → Typst converter / Markdown 转 Typst
│   ├── compiler.py        # Typst invocation wrapper / Typst 调用包装
│   ├── md2typst.py        # Legacy CLI wrapper / 旧版 CLI 兼容包装
│   └── review_loop.py     # Agent review request/response / Agent 审查请求与响应
├── hooks/                 # Layout diagnostic hooks / 布局诊断 Hook
│   ├── base.py            # Hook interface and Patch model / Hook 接口与 Patch 模型
│   ├── registry.py        # Hook registry / Hook 注册表
│   ├── context.py         # BuildContext / 构建上下文
│   ├── page_count.py
│   ├── formula_overlap.py
│   ├── image_text_overlap.py
│   ├── table_overflow.py
│   ├── sparse_content.py
│   ├── content_pruning.py
│   ├── vision_review.py
│   ├── final_review.py
│   ├── _geometry.py
│   └── _vision_client.py
├── examples/              # Demo cheat sheets / 示例 Cheat Sheet
│   ├── calculus_cheat_sheet/       # course-agnostic / 通用
│   ├── ml_cheat_sheet/             # course-agnostic / 通用
│   └── marketing_quantitative_cheat_sheet/  # real course example / 真实课程示例
└── docs/                  # Design notes and lessons learned / 设计文档与经验总结
    ├── source_material_extraction.md  # How to extract text from slide decks / 如何从课件提取文字
    ├── design_plan.md
    ├── hook_design_plan.md
    ├── research_summary.md
    ├── image_plan.md
    └── lessons_learned.md
```

---

## Extracting Text from Slides / 从课件提取文字

**EN** This tool does **not** include OCR. It expects you to provide the Markdown content yourself.

**ZH** 本工具**不自带 OCR**，需要你自行提供整理好的 Markdown。

**EN** For slide decks (PDFs or PPTX), we recommend using a modern multimodal AI/Agent workflow rather than traditional open-source OCR, because mixed Chinese/English slides with formulas and diagrams are hard for OCR alone.

**ZH** 对于幻灯片（PDF 或 PPTX），我们推荐使用现代多模态 AI / Agent 工作流，而不是传统开源 OCR，因为中英文混排、公式和图表密集的课件对 OCR 来说太难了。

**EN** See [`docs/source_material_extraction.md`](docs/source_material_extraction.md) for detailed recommendations and prompt templates.

**ZH** 详细建议与 Prompt 模板请见 [`docs/source_material_extraction.md`](docs/source_material_extraction.md)。

---

## Configuration / 配置

**EN** All layout options live in the YAML front matter of your Markdown file. See [`SKILL.md`](SKILL.md) for the full option table and writing conventions.

**ZH** 所有排版选项都写在 Markdown 文件的 YAML front matter 中。完整选项表和写作规范请见 [`SKILL.md`](SKILL.md)。

---

## Contributing / 参与贡献

**EN** Contributions are welcome! Areas that need help:

- More complete LaTeX → Typst coverage
- Additional subject examples
- Better cross-platform font defaults
- Theme system

**ZH** 欢迎提交 Issue / PR！需要帮助的方向：

- 更完整的 LaTeX → Typst 转换覆盖
- 更多学科的示例
- 更好的跨平台字体默认配置
- 主题系统

**EN** Please open an issue or pull request.

**ZH** 请通过 Issue 或 Pull Request 参与。

---

## License / 许可证

[MIT](LICENSE)
