# Vibe Cheat Sheet Generator

一个把 Markdown 笔记快速渲染成 **2 页 A4 横版 Cheating Sheet PDF** 的工具。

适合期末复习、资格考试、面试速查等场景：你把知识点写成 Markdown，Harness 负责排版、公式转换、图片插入，并自动控制页数。

---

## 1. 能力范围

- ✅ Markdown + YAML front matter → Typst → PDF
- ✅ LaTeX 数学公式自动转换为 Typst 语法
- ✅ 多栏 A4 landscape 紧凑排版
- ✅ 图片自动居中、缩放、并排
- ✅ 表格、列表、粗体、行内代码
- ✅ 页数检查与 PNG 预览
- ✅ 自适应密度引擎（自动调字号、行距、边距、图宽、栏数）
- ❌ 不自带 OCR（需先把课件/资料转成 Markdown，见第 9 节）
- ❌ 不自动挑选重点（需人工/Agent 共同决定内容）

---

## 2. 目录结构

```
vibe_cheating_sheet/
├── SKILL.md                    # 本使用文档
├── README.md                   # 项目首页
├── LICENSE                     # MIT
├── pyproject.toml              # Python 包配置
├── requirements.txt            # 依赖
├── harness/                    # 渲染 / 编译 / 编排
│   ├── cli.py                  # 命令行入口
│   ├── pipeline.py             # 渲染 → 编译 → Hook → 自适应循环
│   ├── adaptive.py             # 自适应引擎
│   ├── config.py               # Pydantic 配置模型
│   ├── renderer.py             # Markdown → Typst
│   ├── compiler.py             # Typst 调用包装
│   ├── md2typst.py             # 兼容旧 CLI 的薄包装
│   └── review_loop.py          # Agent 看图闭环
├── hooks/                      # 独立的检查 / 自适应 Hook 包
│   ├── base.py                 # Hook 接口、Patch、Severity
│   ├── context.py              # BuildContext
│   ├── registry.py             # Hook 注册表
│   ├── _geometry.py            # PyMuPDF 几何工具
│   ├── _vision_client.py       # VLM 客户端
│   ├── page_count.py           # 页数检查
│   ├── formula_overlap.py      # 公式/文字重叠检测
│   ├── image_text_overlap.py   # 图片/文字重叠检测
│   ├── table_overflow.py       # 表格/宽内容溢出检测
│   ├── sparse_content.py       # 内容稀疏检测
│   ├── content_pruning.py      # 内容裁剪建议
│   ├── vision_review.py        # VLM 兜底审查
│   └── final_review.py         # 最终汇总报告
├── examples/                   # 示例 Cheat Sheet
│   ├── calculus_cheat_sheet/   # 微积分示例（通用）
│   ├── ml_cheat_sheet/         # 机器学习示例（通用）
│   └── marketing_quantitative_cheat_sheet/  # 量化营销模型示例（真实课程笔记）
├── tests/                      # 冒烟测试
│   └── test_smoke.py
└── docs/                       # 设计文档与经验总结
    ├── source_material_extraction.md  # 如何从课件提取 Markdown
    ├── design_plan.md
    ├── hook_design_plan.md
    ├── research_summary.md
    ├── image_plan.md
    └── lessons_learned.md
```

实际使用时，内容 Markdown 和图片放在项目任意目录即可，推荐：

```
my_notes/
├── cheat_sheet_input.md
├── cheat_sheet.pdf
├── cheat_sheet_input.typ
├── cheat_sheet_p1.png
├── cheat_sheet_p2.png
└── figures/
    ├── derivative.png
    └── integral.png
```

---

## 3. 环境要求

- Python 3.10+
- [Typst](https://github.com/typst/typst) 0.12+
- PyMuPDF（用于页数检查 / PNG 预览）
- Pydantic 2、PyYAML
- 可选：`openai`（仅当启用 `vision_review` Hook 时）

安装：

```bash
# macOS
brew install typst

# Python 依赖
pip install -r requirements.txt
```

---

## 4. 快速开始

### 4.1 准备 Markdown

创建 `cheat_sheet_input.md`：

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

### 4.2 生成 PDF

```bash
python -m harness.cli cheat_sheet_input.md cheat_sheet.pdf
```

或旧版入口：

```bash
python vibe_cheating_sheet/harness/md2typst.py cheat_sheet_input.md cheat_sheet.pdf
```

输出：

- `cheat_sheet.pdf`
- `cheat_sheet_input.typ`（Typst 源文件，可手动精修）
- `cheat_sheet_input_p1.png`、`cheat_sheet_input_p2.png`（每页预览）

### 4.3 检查页数

```python
import fitz
print(fitz.open('cheat_sheet.pdf').page_count)
# 应输出 2
```

---

## 5. YAML front matter 配置

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `title` | str | `"Cheat Sheet"` | 顶部标题 |
| `course` | str | `null` | 课程名（可选） |
| `pages` | int | `1` | 目标页数，作为 Hook 参考 |
| `orientation` | str | `"landscape"` | `landscape` 或 `portrait` |
| `columns` | int | `3` | 分栏数，横版推荐 3 |
| `font_size` | str/num | `"8.0pt"` | 正文字号 |
| `line_skip` | str/num | `"1.0em"` | 行距 |
| `margin` | str/num | `"0.65cm"` | 页边距 |
| `image_width` | str/num | `"55%"` | 图片默认宽度（占栏宽百分比） |
| `table_font_scale` | float | `0.88` | 表格字号相对正文字号的比例 |
| `theme` | str | `"default"` | 预留 |
| `harness` | dict | 见下文 | Hook 与自适应参数 |

示例：

```yaml
---
title: Machine Learning Cheat Sheet
pages: 2
orientation: landscape
columns: 3
font_size: 8.5pt
line_skip: 1.02em
margin: 0.45cm
image_width: 55%

harness:
  max_iterations: 5
  density_search: true
  auto_block_tall_math: false   # 设为 true 会自动把含分式/求和/根号的行内公式提升为块级
  hooks:
    - page_count
    - formula_overlap
    - image_text_overlap
    - table_overflow
    # - vision_review          # 需要配置 API key
  limits:
    font_size_min: 5.5
    font_size_max: 10.0
    line_skip_min: 0.75
    line_skip_max: 1.2
    margin_min: 0.35
    margin_max: 1.0
    image_width_min: 30.0
    image_width_max: 80.0
    columns_min: 1
    columns_max: 6
  overlap:
    iou_threshold: 0.20
    overlap_area_threshold: 100.0
  vision:
    enabled: false
    provider: openai
    model: gpt-4o-mini
    # api_key: sk-...           # 或设置环境变量 OPENAI_API_KEY
---
```

`harness` 字段说明：

| 字段 | 说明 |
|---|---|
| `max_iterations` | 最大自适应迭代次数 |
| `density_search` | 是否自动调整密度参数 |
| `auto_block_tall_math` | 是否自动把含 tall 命令的行内公式提升为块级公式 |
| `hooks` | 启用的 Hook 列表 |
| `limits` | 各密度旋钮的上下界，防止过度压缩；包含 `columns_max` 可固定最大栏数 |
| `overlap` | 重叠检测阈值（`iou_threshold`、`overlap_area_threshold`） |
| `vision` | VLM 兜底审查配置（`enabled`、`provider`、`api_key`、`model`） |

当前内置 Hook：

- `page_count`：检查渲染页数是否等于 `pages`，超出时自动收紧密度参数（字号、行距、边距、图宽、栏数），不足时自动放宽。
- `formula_overlap`：检测行内公式与文字的重叠；发现时自动增大 `line_skip`，或提示把行内公式改成 `$$...$$`。
- `image_text_overlap`：检测图片与文字 bbox 是否相交；自动缩小 `image_width`，到最小值后提示用户移动图片。
- `table_overflow`：检测表格/宽内容是否超出栏宽；自动缩小 `table_font_scale`。
- `sparse_content`：检测页面文字覆盖率是否过低；自动放大字号/行距/图宽或提示补充内容。
- `content_pruning`：当密度旋钮耗尽仍超页时，提示可删除的低优先级章节。
- `vision_review`：把 PNG 预览发给 VLM 做最终视觉审查；未配置 API key 时，会提示调用该工具的 Agent（你）人工查看。
- `final_review`：汇总所有 Hook 结果，给出最终可读报告。

---

---

## 6. 设计与实现原理

本节介绍生成器内部的工作流程、关键模块的职责，以及自适应排版的实现逻辑。理解这些内容后，你可以更安全地修改代码、添加新 Hook 或适配新的输出格式。

### 6.1 整体流程

```mermaid
flowchart LR
    A[Markdown + YAML] --> B[harness/renderer.py]
    B --> C[Typst Source]
    C --> D[harness/compiler.py]
    D --> E[PDF + PNG Preview]
    E --> F[hooks/*.py]
    F -->|Patches| G[harness/adaptive.py]
    G --> B
    E --> H[harness/review_loop.py]
    H -->|Agent Review| G
```

一次完整构建的流程如下：

1. **解析输入**：`harness/renderer.py::parse_md_with_yaml()` 读取 Markdown，拆分 YAML front matter 和正文。
2. **配置建模**：`harness/config.py::SheetConfig.from_meta()` 用 Pydantic 校验并统一单位（`8.5pt` → `8.5`、`1.02em` → `1.02`）。
3. **正文转换**：`harness/renderer.py::md_to_typst_body()` 把 Markdown 语法映射到 Typst  markup。
4. **模板组装**：`harness/renderer.py::build_typst()` 把配置（字号、栏数、边距、字体）和正文包装成完整 Typst 文档。
5. **编译输出**：`harness/compiler.py::compile_pdf()` 调用系统 `typst compile` 生成 PDF；`compile_png()` 生成每页 PNG 预览。
6. **Hook 检测**：`harness/pipeline.py` 按 YAML 中 `harness.hooks` 的顺序运行每个 Hook。
7. **自适应调整**：如果 Hook 报告问题，`harness/adaptive.py` 生成 Patch 并修改配置，回到步骤 3 重新渲染。
8. **Agent 审查（可选）**：如果启用 `--review-pause`，渲染完成后会写出 `review_request.json`，等待 Agent 填写 `review_response.json` 后继续。

### 6.2 模块职责

| 文件 | 职责 |
|------|------|
| `harness/renderer.py` | Markdown + YAML → Typst 源码；LaTeX 公式、表格、图片、列表转换 |
| `harness/compiler.py` | 调用外部 Typst 编译器，生成 PDF/PNG，处理错误输出 |
| `harness/config.py` | Pydantic 配置模型，统一解析带单位的字段 |
| `harness/pipeline.py` |  orchestrate 渲染、编译、Hook、自适应循环 |
| `harness/adaptive.py` | 根据 Hook 输出生成并应用 Patch，防止参数震荡 |
| `harness/cli.py` | 命令行参数解析，入口函数 |
| `harness/md2typst.py` | 旧版 CLI 兼容包装 |
| `harness/review_loop.py` | Agent 看图闭环的 request/response 数据模型 |
| `hooks/base.py` | Hook 接口、Patch/Severity 定义 |
| `hooks/registry.py` | Hook 注册表，按名称查找 Hook 类 |
| `hooks/context.py` | `BuildContext`，在 Hook 之间传递状态 |
| `hooks/*.py` | 具体布局检测 Hook |

### 6.3 Markdown → Typst 转换细节

`md_to_typst_body()` 按行扫描 Markdown 正文，逐条识别语法：

| Markdown | Typst 输出 | 说明 |
|----------|-----------|------|
| `# Title` | `#block(width: 100%, fill: rgb("#e8e8e8"), ...)` | 一级标题渲染为灰色章节条 |
| `## Title` | `*Title*` | 二级标题斜体 |
| `### Title` | `**Title**` | 三级标题加粗 |
| `- item` | `- item` | 无序列表 |
| `1. item` | `+ item` | 有序列表 |
| `\[...\]` / `$$...$$` | `#block(...)[#align(center)[$ ... $]]` | 块级公式 |
| `$...$` | `$...$` | 行内公式；若含 `\frac` 等 tall 命令且开启 `auto_block_tall_math`，会提升为块级 |
| `\|...\|` | `#table(...)` | Markdown 表格 |
| `![alt](path){width=30%}` | `#align(center)[#image("path", width: 30%)]` | 图片，支持自定义宽度 |
| 连续两个 `![...](...)` | `#grid(columns: (1fr, 1fr), ...)` | 自动并排 |

**公式转换**：行内公式直接交给 Typst 的 math 模式处理。LaTeX 语法中部分符号与 Typst 不同（如 `\frac` 在 Typst 中也是 `frac`，但 `\left`/ `\right` 需要特殊处理）。当前实现没有完整 LaTeX parser，复杂公式建议先在 Typst 在线编辑器里验证，再写回 Markdown。

### 6.4 Typst 模板结构

`build_typst()` 生成的 Typst 文档主要包含：

```typst
#set page(paper: "a4", flipped: true, margin: 0.45cm)
#set columns(3, gutter: 0.35cm)
#set text(font: ("Kaiti SC", "STKaiti", "Times New Roman"), size: 8.5pt)
#set par(leading: 1.02em)
#set align(top)

#block(width: 100%, ...)[Title]

// 正文内容 ...
```

- `page(paper: "a4", flipped: true)` 开启 A4 横版。
- `columns(3, ...)` 设置分栏。
- 一级标题通过 `width: 100%` 的灰色块实现跨栏效果。

### 6.5 自适应循环

`harness/pipeline.py::build()` 是主循环：

```python
for iteration in range(cfg.harness.max_iterations + 1):
    render()          # Markdown → Typst → PDF/PNG
    ok = run_hooks()  # 检测问题
    if ok: break
    engine.apply_patches(ctx, result)  # 应用 Patch
```

`harness/adaptive.py` 维护一个 Patch 队列：

- **META Patch**：修改 `font_size`、`line_skip`、`margin`、`image_width`、`columns` 等配置参数。
- **CONTENT Patch**：建议删除/移动/合并内容；默认不自动应用，需要用户或 Agent 确认。
- **Loop 保护**：如果同一参数反复震荡（如字号增大又减小），`check_loop()` 会终止循环并给出报告。

### 6.6 Hook 机制

所有 Hook 继承自 `hooks/base.py::Hook`，接口统一：

```python
class MyHook(Hook):
    name = "my_hook"

    def run(self, ctx: BuildContext) -> HookResult:
        issues = self._detect(ctx)
        if issues:
            return HookResult(
                hook_name=self.name,
                severity=Severity.WARN,
                message="Detected ...",
                patches=[...],
            )
        return HookResult.ok(self.name)
```

- Hook 通过 `ctx.pdf_path` / `ctx.png_paths` / `ctx.config` 获取当前状态。
- 返回的 `Patch` 会被自适应引擎消费。
- 新 Hook 只需：继承 `Hook`、定义 `name`、实现 `run()`、在 `hooks/registry.py` 注册。

### 6.7 Agent 看图闭环

当使用 `--review-pause` 时，流程变成：

1. 生成 PDF/PNG。
2. 写出 `{input}.review_request.json`，包含当前配置、Hook 摘要、PNG 路径和审查 prompt。
3. 暂停，等待人工/Agent 查看 PNG。
4. Agent 填写 `{input}.review_response.json`。
5. 使用 `--review-apply response.json` 重新渲染。

这个流程不调用外部 VLM，完全依赖调用工具的 Agent 的视觉判断。

### 6.8 代码调整速查

| 想改什么 | 看哪里 |
|----------|--------|
| 改默认字体 | `harness/renderer.py` 中 `build_typst()` 的 `font:` 列表 |
| 改一级标题颜色 | `md_to_typst_body()` 中的 `fill: rgb("#e8e8e8")` |
| 改块级公式间距 | `md_to_typst_body()` 中的 `#block(spacing: 0.32em)` |
| 加新的 YAML 配置字段 | `harness/config.py::SheetConfig` 或 `HarnessConfig` |
| 加新的布局检测 | 新建 `hooks/my_hook.py` 并在 `hooks/registry.py` 注册 |
| 改自适应策略 | `harness/adaptive.py::AdaptiveEngine` |

---

## 7. Markdown 写作规范

### 7.1 标题

- `# 一级标题`：生成带灰色底纹的章节条，占整栏宽。
- `## 二级标题`：斜体小节名。
- `### 三级标题`：加粗小标题。

建议每章一个 `#`，下面用 `##` 分小节。

### 7.2 列表

```markdown
- 知识点 A
- 知识点 B
  - 子知识点
```

### 7.3 数学公式

**行内公式**：`$E=mc^2$`

**块级公式**（推荐用于复杂公式）：

```markdown
$$P(Y=1|X) = \frac{1}{1 + e^{-\beta'X}}$$
```

转换器会把块级公式渲染为居中的显示公式，并自动增加上下间距。

支持的 LaTeX：希腊字母、分数、根号、上下标、求和/积/极限、`\text{}`、常见关系符、矩阵等。若遇到未识别符号，可查看 `.typ` 文件手动修复。

### 7.4 图片

```markdown
![Power Rule](figures/derivative.png)
```

- 图片自动居中，默认宽度由 YAML 的 `image_width` 控制（默认 55%）。
- 路径相对于 `.typ` 文件位置。
- 推荐尺寸：150 dpi 以上 PNG，4:3 或接近正方形。

**单独控制某张图的宽度**：在图片行末尾加 `{width=XX%}`：

```markdown
![Power Rule](figures/derivative.png){width=30%}
![Margin Diagram](figures/margin.png){width=15%}
```

**并排图片**：如果两个 `![...](...)` 图片行连续出现（中间可空行），Harness 会自动把它们放在同一行的两栏网格中：

```markdown
![ROC Curve](figures/roc_curve.png)

![Lift Curve](figures/lift_curve.png)
```

### 7.5 表格

```markdown
| 实际 \ 预测 | 0 | 1 |
|--|--|--|
| 0 | TN | FP |
| 1 | FN | TP |
```

- 列数建议 ≤3，否则窄栏内会拥挤。
- 表头下方分隔行会被自动忽略。

### 7.6 代码

行内代码：`` `SELECT * FROM table` ``

代码块：

```markdown
```sql
SELECT * FROM orders LIMIT 10
```
```

---

## 8. 排版调优指南

### 8.1 公式重叠怎么办？

1. 把复杂公式写成块级 `$$...$$`。
2. 启用 `formula_overlap` Hook：它会自动检测并增大 `line_skip`。
3. 或在 YAML 中设置 `harness.auto_block_tall_math: true`，Harness 会自动把含 `\frac`/ `\sum`/ `\sqrt` 等 tall 命令的行内公式提升为块级公式。
4. 注意不要过度增大行距，否则容易超 2 页。

### 8.2 内容超 2 页怎么办？

Harness 会优先自动调整密度参数：

1. 减小 `line_skip`（行距）。
2. 减小 `margin`（边距）。
3. 降低 `image_width`（图宽）。
4. 减小 `font_size`（字号）。
5. 增加 `columns`（栏数）。

如果所有密度旋钮都已到达 `harness.limits` 下界仍无法压回目标页数，Harness 会停止并列出可删减的低优先级内容，等待你确认，不会自动删除。

手动微调时仍可按以下顺序操作：

1. 删除重复或次要内容。
2. 把两个短句合并成一条。
3. 把图片宽度降到 `50%`。
4. 降低字号到 `8pt`。

### 8.3 页内留白太多怎么办？

1. 补充变量定义、例题、易错点。
2. 适当增加图片。
3. 增大 `font_size` 或 `line_skip`。

### 8.4 字体

默认使用：

```typst
font: ("Kaiti SC", "STKaiti", "Times New Roman")
```

- macOS 通常自带 `Kaiti SC`。
- Windows 可使用 `STKaiti` 或 `KaiTi`。
- Linux 推荐安装 [Source Han Serif](https://github.com/adobe-fonts/source-han-serif) 或 [LXGW WenKai](https://github.com/lxgw/LxgwWenKai)，并修改 `harness/renderer.py` 中的字体列表。

> ⚠️ 请勿在仓库中重新分发商业字体文件。

---

## 9. 如何从课件/资料生成 Markdown？

本工具**不自带 OCR**，输入必须是已经整理好的 Markdown。把课件、讲义、PDF 转成 Markdown 的推荐流程见：

**[`docs/source_material_extraction.md`](docs/source_material_extraction.md)**

核心建议：

- **不推荐**传统开源 OCR（Tesseract 等）处理中英文混排、公式、图表密集的课件，效果通常不佳，后期清洗成本高。
- **推荐**使用具备强 OCR 和视觉理解能力的网页版 AI / Agent Team，或 Coding Agent 的 VLM Subagent 来提取文字。
- 最佳实践：对可选中文字的 PDF 先提取文本层，再对公式/图表页调用 VLM 补充。

---

## 10. Agent 看图闭环（无需外部 API）

如果你不想配 OpenAI/Kimi API key，可以让调用该 Skill 的 Agent（也就是你/我）直接看 PNG 并给出调整意见：

```bash
# 1. 渲染并在第一次生成后暂停，等待 Agent 审查
python -m harness.cli cheat_sheet_input.md --review-pause

# 输出会告诉你 PNG 路径，并生成两个文件：
#   cheat_sheet_input.review_request.json   # 当前配置、Hook 摘要、审查 prompt
#   cheat_sheet_input.review_response.json  # 模板，让 Agent 填写

# 2. Agent 查看 PNG 后，填写 response 文件，例如：
# {
#   "decision": "apply",
#   "patches": [
#     {"kind": "meta", "key": "line_skip", "value": 1.05,
#      "reason": "inline formulas slightly tight"}
#   ],
#   "notes": "Overall good, minor line spacing increase."
# }

# 3. Harness 读取 response，应用 patch，重新渲染
python -m harness.cli cheat_sheet_input.md \
  --review-apply cheat_sheet_input.review_response.json \
  cheat_sheet_reviewed.pdf
```

- 这个流程**不调用外部 VLM**，完全依赖 Agent 自己看图。
- Patch 只影响当前这次渲染；除非你把参数写回 Markdown YAML，否则不会污染原文件。

---

## 11. 与其他文档的关系

- `README.md`：项目首页、安装、快速开始。
- `docs/source_material_extraction.md`：如何从课件/资料提取 Markdown。
- `docs/design_plan.md`：最初的架构设计与工具选型。
- `docs/research_summary.md`：对 OCR / 排版工具的市场调研。
- `docs/image_plan.md`：图片插入规范与可补充图清单。
- `docs/hook_design_plan.md`：Hook 化与自适应排版规划。
- `docs/lessons_learned.md`：每一轮迭代踩过的坑和解决方案。

本 `SKILL.md` 是面向使用者的入口文档。

---

## 12. 常见问题（FAQ）

**Q1：Typst 报 `unclosed delimiter` 怎么办？**

通常是复杂数学公式中花括号不配对，或 `$$...$$` 与前面行内公式冲突。查看 `.typ` 文件对应行号，回查 Markdown 公式；必要时把公式拆成更简单的形式。

**Q2：PDF 有 3 页怎么办？**

启用 `page_count` Hook 后，Harness 会自动收紧密度参数（字号、行距、边距、图宽、栏数）尝试压回 2 页。如果密度参数已到底，Harness 会报告需要删减的内容清单，等待你确认。见 8.2 节。

**Q3：块级公式想单独占一行且上下留白更大？**

编辑 `harness/renderer.py` 中生成块级公式的行：

```python
out.append(f'#block(spacing: 0.32em)[#align(center)[$ {converted} $]]')
```

把 `0.32em` 调大，同时留意页数。

**Q4：如何换主题色？**

当前主题色主要控制在一级标题的底纹：

```typst
#block(width: 100%, fill: rgb("#e8e8e8"), ...)
```

可在 `harness/renderer.py` 的 `md_to_typst_body` 函数中修改 `fill` 颜色。

---

## 13. 扩展方向

- [x] 自动检测 PDF 页数并自适应调整密度参数（`page_count` Hook）。
- [x] 公式重叠检测 Hook（源码级 tall inline math + bbox 相交）。
- [x] 图片/文字重叠检测 Hook。
- [x] 表格溢出检测 Hook。
- [x] 集成多模态 LLM 做最终视觉审查（`vision_review` Hook，默认关闭，未配置 key 时由调用 Agent 人工查看）。
- [x] 内容稀疏度检测 Hook（`sparse_content`）。
- [x] 内容裁剪建议 Hook（`content_pruning`，不自动删除，只提示用户）。
- [x] 图片宽度单独控制与并排图片。
- [ ] 支持多套主题（深色/浅色/学院风）。
- [ ] 提供 Web UI 或 VS Code 插件，所见即所得调整内容。
- [ ] 支持导出为 PNG、SVG 或 Anki 卡片。

---

## 14. 贡献与开源

欢迎提交 Issue / PR：

- 改进 `harness/renderer.py` 的 LaTeX → Typst 转换覆盖度。
- 补充更多学科的示例 Cheat Sheet。
- 优化默认排版参数。
- 完善多平台字体回退。

License：[MIT](../LICENSE)

---

## 15. 核心命令速查

```bash
# 生成 PDF
python -m harness.cli input.md output.pdf

# 生成多页 PNG 预览
typst compile --format png --ppi 150 input.typ output_p{n}.png

# 检查页数
python -c "import fitz; print(fitz.open('output.pdf').page_count)"
```
