# vibe-cheating-sheet 设计计划

> 目标：为 AutoPKU 开发一个可复用的 Cheat Sheet（考前一页纸）生成 Skill 与 Harness。
> 工作目录：`./`
> 后续迁移：成熟后合并到 AutoPKU 的 `sub-skills/tasks/make-cheat-sheet.md` 或独立仓库 `vibe-cheating-sheet`。

---

## 1. 项目目标

开发一个 Agent Skill + 本地 Harness，能够从课程材料中：
1. **精准提取**核心公式、概念、算法、易错点；
2. **高密度排版**为 1 页或 2 页 A4 纸；默认尝试 **纵向 3 栏** 与 **横向 4–5 栏** 两种版式，根据实际效果选择最佳方案；
3. 输出可打印的 **PDF**，并保留可人工微调的源文件；
4. 支持**视觉反馈循环**：Agent 可观察渲染效果并迭代调整。

---

## 2. 核心设计决策（已确认）

| 决策项 | 选择 | 说明 |
|---|---|---|
| **默认排版引擎** | **Typst 为主，LaTeX 为备选** | Typst 编译快、Agent 生成友好；LaTeX 用于公式极多或已有 TeX 工作流的场景。 |
| **输入格式** | **Markdown + YAML 配置** | 人类可编辑，Agent 可解析；YAML 头部控制页面、密度、主题。 |
| **页面策略** | **用户显式指定** | 默认 1 页，也可 2 页 A4；方向与栏数由 YAML 配置（参考样例使用横向 3 栏）；不自动扩页，溢出时提示并建议删除。 |
| **视觉风格** | **黑白高对比为主，支持高亮** | 默认黑白打印友好；支持加粗、彩色文字高亮；图片可保留彩色；机器出初稿 + 人类可微调。 |

---

## 3. 总体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        输入层 (Input)                            │
│  Markdown 笔记 / PDF 课件 / YAML 配置 / 用户自然语言指令           │
└───────────────────────────┬─────────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                      提取层 (Extractor)                          │
│  解析 Markdown / PDF → 结构化知识点（定义、定理、公式、注意）       │
│  输出：Intermediate Representation (IR) JSON / YAML              │
└───────────────────────────┬─────────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                      渲染层 (Renderer)                           │
│  IR → Typst 模板（默认） / LaTeX 模板（备选）                     │
└───────────────────────────┬─────────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                      编译层 (Compiler)                           │
│  typst compile → PDF / xelatex → PDF                            │
└───────────────────────────┬─────────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                      反馈层 (Feedback)                           │
│  生成 PNG 预览 → Agent 观察页数/溢出/可读性 → 迭代调整            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. 目录结构

```
vibe_cheating_sheet/
├── README.md                      # 项目说明、安装、使用示例
├── SKILL.md                       # Agent Skill 规范（给 AutoPKU / OpenClaw 使用）
├── pyproject.toml / setup.py      # Python 包配置
├── examples/                      # 示例输入与输出
│   └── quant_marketing/
│       ├── source_notes.md        # 某课程复习笔记
│       ├── sheet_config.yaml      # cheat sheet 配置
│       ├── extracted.json         # 提取后的结构化数据（可选保留）
│       └── output/
│           ├── cheat_sheet.pdf
│           ├── cheat_sheet.typ
│           └── cheat_sheet.png    # 首页预览图
├── harness/                       # 核心 Python 包
│   ├── __init__.py
│   ├── cli.py                     # 命令行入口 `vibe-sheet`
│   ├── config.py                  # 配置模型（Pydantic）
│   ├── ir.py                      # 中间表示数据结构
│   ├── extractor.py               # Markdown / PDF 提取器
│   ├── renderer_typst.py          # Typst 渲染器
│   ├── renderer_latex.py          # LaTeX 渲染器（备选）
│   ├── layout_engine.py           # 页数检测与密度迭代
│   ├── visual_feedback.py         # PNG 预览生成与观察接口
│   └── utils.py
├── templates/                     # 排版模板
│   ├── typst/
│   │   ├── default.typ            # 默认黑白高对比主题
│   │   ├── dense.typ              # 极限密度主题
│   │   └── colored.typ            # 彩色高亮主题
│   └── latex/
│       └── default.tex            # LaTeX 备选模板
├── tests/                         # 测试
│   ├── test_extractor.py
│   ├── test_renderer.py
│   └── fixtures/
└── docs/
    ├── research_summary.md        # 开源方案调研总结（已存在）
    └── design_decisions.md        # 设计决策记录
```

---

## 5. 关键模块设计

### 5.1 输入格式：Markdown + YAML

每个 cheat sheet 对应一个 Markdown 文件，顶部用 YAML front matter 配置：

```markdown
---
title: 某课程 Cheat Sheet
course: 某课程
pages: 2                # 1 或 2
orientation: landscape  # landscape / portrait
columns: 3              # 横向推荐 3 栏
font_size: 8pt          # 正文字号
line_skip: 0.92em       # 行距
margin: 0.65cm          # 页面边距
theme: default          # default / dense / colored
highlights:             # 全局高亮规则
  - pattern: "Bass 模型"
    color: "#0066cc"
    bold: true
---

# 一、RFM 模型

## RFM 定义
- R：Recency，最近一次购买距今天数
- F：Frequency，购买频次
- M：Monetary，购买金额

## RFM 分层公式
$$ CLV = \sum_{t=0}^{T} \frac{E[R_t]}{(1+d)^t} $$

# 二、Bass 扩散模型

## Bass 模型公式
$$ f(t) = \frac{p(p+q)^2 e^{-(p+q)t}}{(q + p e^{-(p+q)t})^2} $$
- $p$：创新系数；$q$：模仿系数

# 三、机器学习评估

## 混淆矩阵
|          | Pred 1 | Pred 0 |
|----------|--------|--------|
| Actual 1 | TP     | FN     |
| Actual 0 | FP     | TN     |

## 准确率 / 召回率
$$ Accuracy = \frac{TP+TN}{TP+TN+FP+FN} $$
```

### 5.2 中间表示（IR）

用 Pydantic 模型定义：

```python
class CheatItem(BaseModel):
    kind: Literal["definition", "theorem", "formula", "note", "table", "code", "image"]
    title: str | None
    body: str | None           # Markdown 文本
    latex: str | None          # 公式（保留 LaTeX）
    table: list[list[str]] | None
    priority: int = 5          # 1-10，越低越重要
    highlight: str | None      # 高亮颜色
    tags: list[str] = []

class CheatSection(BaseModel):
    title: str
    color: str | None
    items: list[CheatItem]

class CheatSheet(BaseModel):
    meta: SheetMeta
    sections: list[CheatSection]
```

### 5.3 提取器（Extractor）

- **Markdown 提取**：基于标题层级切分 section，列表项→item，表格→table，行内/块级公式→latex。
- **PDF 提取（二期）**：基于 pdfplumber / marker 提取文本与公式，再经 LLM 提炼为 IR。
- **优先级标记**：用户可用 `!important` 标签或 YAML 规则标记高优先级。

### 5.4 Typst 渲染器（默认）

模板核心功能：

```typst
#let config = json("sheet.json")  // 从 IR 导出

// 根据方向设置页面：portrait 纵向，landscape 横向
#set page(
  paper: "a4",
  flipped: config.orientation == "landscape",
  margin: config.margin,
  columns: config.columns,    // 使用 page(columns:) 实现整页分栏
)
#set text(font: ("Kaiti SC", "STKaiti", "Times New Roman"), size: config.font_size)
#set par(leading: config.line_skip, justify: true)

#for section in config.sections {
  block(
    width: 100%,
    inset: 3pt,
    stroke: 0.5pt + black,
    radius: 2pt,
  )[
    #text(weight: "bold", size: 1.2em, section.title)
    #for item in section.items {
      render_item(item)
    }
  ]
}
```

渲染规则：
- 定义/定理：加粗标题 + 缩进 body
- 公式：保留 LaTeX，经 Pandoc 或手写规则转为 Typst math
- 表格：直接用 `#table`
- 图片：缩放至栏宽
- 高亮：按 `highlight` 字段上色/加粗

### 5.5 LaTeX 渲染器（备选）

- 使用 `ctexart` / `article` + `geometry` + `multicol` + `amsmath`
- 生成 `.tex` 文件，调用 `xelatex` 编译
- 与 Typst 共享 IR，仅模板不同

### 5.6 布局引擎（Layout Engine）

页数检测与迭代策略：

```python
for density in ["normal", "dense", "ultra"]:
    typst_source = renderer.render(ir, density_config[density])
    pdf_path = compiler.compile(typst_source)
    page_count = get_pdf_page_count(pdf_path)
    if page_count <= target_pages:
        return pdf_path
raise OverflowError("内容超出目标页数，请删减低优先级内容")
```

密度配置（方向与栏数联动）：

| 密度 | orientation | columns | font_size | line_skip | margin |
|---|---|---|---|---|---|
| portrait-normal | portrait | 3 | 8pt | 1.0em | 1.0cm |
| portrait-dense | portrait | 3 | 6.5pt | 0.85em | 0.8cm |
| landscape-normal | landscape | 4 | 8pt | 1.0em | 1.0cm |
| landscape-dense | landscape | 5 | 6.5pt | 0.85em | 0.8cm |
| landscape-ultra | landscape | 5 | 5.5pt | 0.75em | 0.5cm |

默认优先尝试 **portrait 3 栏** 与 **landscape 4–5 栏**，根据实际渲染效果选择最清晰、最紧凑的方案。

### 5.7 视觉反馈（Visual Feedback）

- 用 `typst compile --format png` 或 `pdftoppm` 生成首页 PNG。
- Agent 可读取 PNG，观察：
  - 是否只有目标页数；
  - 是否有明显溢出/截断；
  - 文字是否过小/过密；
  - 标题层级是否清晰。
- 根据观察结果调整：分栏数、字号、优先级剔除、高亮规则。

---

## 6. Skill 规范（SKILL.md）

`SKILL.md` 面向 Agent，规定：

- **触发指令**：
  - "给【课程名】生成 cheat sheet"
  - "把【课程名】的笔记整理成一页 A4 复习纸"
  - "为【课程名】制作期末 cheat sheet"
- **输入来源**：课程 Markdown 笔记、PDF 课件、AutoPKU 已生成的笔记。
- **执行流程**：
  1. 查找或生成课程笔记（Markdown）；
  2. 读取/生成 `sheet_config.yaml`；
  3. 提取结构化知识点；
  4. 渲染为 Typst；
  5. 编译并检测页数；
  6. 生成 PNG 预览；
  7. 观察并迭代（最多 3 轮）；
  8. 输出 PDF + `.typ` 源文件。
- **输出目录**：`autopku-output/{course}/cheat_sheet/` 或用户指定目录。
- **用户确认点**：
  - 在生成前确认目标页数（1 页或 2 页）；
  - 若内容溢出，列出可删除的低优先级 item 供用户选择。
- **安全声明**：仅本地执行，不自动提交到教学网。

---

## 7. 实现路线图

### Phase 1：MVP（本期目标）

1. 搭建目录结构与 Python 包；
2. 实现 Markdown → IR 提取器；
3. 实现 Typst 默认模板（黑白高对比；默认尝试 A4 纵向 3 栏与横向 4–5 栏，根据效果选择）；
4. 实现 CLI：`vibe-sheet build examples/quant_marketing/source_notes.md`；
5. 实现页数检测与密度迭代；
6. 添加一个完整示例（某课程 cheat sheet）；
7. 编写 README 与 SKILL.md。

### Phase 2：增强

1. PDF 课件直接提取；
2. LaTeX 备选渲染器；
3. 彩色主题与自定义高亮；
4. 视觉反馈循环（Agent 观察 PNG 调整）；
5. 与 AutoPKU Agent Team 集成（每章节独立 Agent 并行提取）。

### Phase 3：迁移到 AutoPKU

1. 将 `SKILL.md` 与 harness 放入 AutoPKU `sub-skills/tasks/make-cheat-sheet.md`；
2. 在 AutoPKU 主 skill 中注册新任务；
3. 贡献 PR 到 `ICUlizhi/AutoPku`。

---

## 8. 与 AutoPKU 的集成方式

由于当前 skill 目录在 `~/.config/agents/skills/AutoPKU/`，最终形态有两种可选：

### 方案 A：作为 AutoPKU 子任务（推荐初期）

- 在 AutoPKU 现有仓库中新增：
  - `sub-skills/tasks/make-cheat-sheet.md`
  - `sub-skills/tools/cheat-sheet-renderer.md`
- 优点：与 AutoPKU 已有笔记、PDF 解析能力无缝衔接。
- 缺点：强依赖 AutoPKU 仓库结构。

### 方案 B：独立仓库 skill

- 新建 `vibe-cheating-sheet` 仓库，包含完整 harness + templates + SKILL.md。
- AutoPKU 通过 skill 引用或子模块调用。
- 优点：可独立使用，不绑定 AutoPKU；便于非北大学生/非教学网场景使用。
- 缺点：需要用户额外安装。

**建议**：先在 `vibe_cheating_sheet/` 目录下作为独立项目打磨 MVP，成熟后再以 PR 形式合并到 AutoPKU（方案 A 的子任务），同时保留独立仓库（方案 B）。

---

## 9. 某课程示例设计

示例输入：`examples/quant_marketing/source_notes.md`

内容分区（与复习笔记对应）：
1. RFM 与 CLV
2. Bass 扩散模型
3. 联合分析（Conjoint）
4. 逻辑回归 / 机器学习评估
5. 聚类与 STP
6. SQL / 数据库营销
7. 常见判断题陷阱

每个分区包含：核心公式、关键定义、易错点、1–2 个速记表格。

输出：
- `cheat_sheet.pdf`（A4 纵向 3 栏或横向 4–5 栏，1 页或 2 页，根据效果选择）
- `cheat_sheet.typ`（用户可手动微调）
- `cheat_sheet.png`（预览）

---

## 10. 风险与应对

| 风险 | 应对 |
|---|---|
| Typst 中文公式混排出问题 | 模板中配置 CJK 字体回退链；LaTeX 备选。 |
| 内容超出 1 页 | 密度迭代 + 优先级剔除 + 明确提示用户。 |
| Agent 生成内容过多/过少 | SKILL.md 中规定每 section 最多 N 个 item，每 item 最多 3–5 行。 |
| 图片插入后布局崩坏 | 限制图片最大宽度；提供黑白/彩色图切换。 |
| 用户环境无 Typst | 提供 `brew install typst` 一键安装；LaTeX 备选。 |

---

## 11. 下一步行动

1. 用户批准本计划；
2. 实现 Phase 1 MVP；
3. 用某课程笔记验证效果；
4. 迭代排版与提取策略；
5. 撰写 SKILL.md 并集成到 AutoPKU。
