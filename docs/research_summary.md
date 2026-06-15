# Cheat Sheet 生成方案调研总结

> 调研目标：为 AutoPKU / vibe-cheating-sheet 项目选择合适的技术路线与可借鉴设计。
> 调研范围：GitHub 开源 cheat sheet 模板、生成器、排版工具（LaTeX / Typst / HTML / 通用工具）。

---

## 1. 执行摘要

当前开源社区没有“把任意课程材料自动压成一页 A4”的成熟工具，但有大量**可复用模板**和**排版管线**。对 Agent Skill 而言，最可行的路径是：

```
课程材料 (Markdown / PDF / JSON)
    ↓  Agent 提取与结构化
中间表示 (Markdown / YAML / JSON / Typst)
    ↓  模板渲染
排版源文件 (.typ / .tex / .html)
    ↓  编译 / 打印
A4 PDF（1 页或 2 页）
```

**初步推荐**：以 **Typst** 为默认排版引擎，以 **Markdown + YAML 配置** 为输入层。理由：编译快、语法现代、原生支持公式/图片/中文、模板参数化程度高。

---

## 2. 三条技术路线对比

| 维度 | LaTeX | Typst | HTML/CSS |
|---|---|---|---|
| **输出质量** | 印刷级，学术排版权威 | 接近 LaTeX，矢量字体 | 依赖浏览器/打印驱动 |
| **编译速度** | 慢（数秒到数十秒） | 快（<1s） | 无需编译，渲染快 |
| **环境依赖** | TeX Live / MacTeX，体积大 | 单二进制 ~20MB | Chrome / Playwright / WeasyPrint |
| **公式支持** | 极强 | 原生支持 `$...$` | 弱，需 MathJax/KaTeX |
| **中文支持** | 需 `xeCJK` + 字体配置 | 原生，配置简单 | 依赖系统字体 |
| **Agent 友好度** | 中（语法复杂，报错晦涩） | 高（接近 Markdown） | 高 |
| **一页控制力** | 强（multicol / geometry） | 强（columns / page） | 中等（CSS column / @page） |
| **代表项目** | Chitshit, innovativeinnovation, kickstartcoding | cram-snap, knowledge-key, simple-cheatsheet, boxed-sheet | devhints, groupe-sii, ricoberger |

---

## 3. 重点项目速览

### 3.1 Typst 模板（最推荐优先参考）

| 项目 | 链接 | 核心特点 | 借鉴点 |
|---|---|---|---|
| **cram-snap** | [kamack38/cram-snap](https://github.com/kamack38/cram-snap) | 表格驱动，`column-number` 可配，A4 横向 | 术语/公式/概念三列表格排版 |
| **knowledge-key** | [ngoetti/knowledge-key](https://github.com/ngoetti/knowledge-key) | 4 栏、6pt、彩色标题块 | 极限密度、标题即色块 |
| **simple-cheatsheet** | Typst Universe | 4 栏、6pt、自动配色容器 | 配置即代码，Agent 易生成 |
| **boxed-sheet** | Typst Universe | 5 栏、5.5pt、彩色边框块 | 一页纸极限排版 |
| **summy** | Typst Universe | 5 栏、5.5pt、子文件组织 | 按章节拆分再合并 |
| **ai-harness-cheatsheets** | [kljensen/ai-harness-cheatsheets](https://github.com/kljensen/ai-harness-cheatsheets) | 23 套主题、组件库、工程化目录 | Skill 工程化结构最佳参考 |
| **typst-formula-sheet** | [hoelzleva/typst-formula-sheet](https://github.com/hoelzleva/typst-formula-sheet) | content-block + arrangement 分离 | 课程材料→公式块→布局的流水线 |

### 3.2 LaTeX 模板

| 项目 | 链接 | 核心特点 | 借鉴点 |
|---|---|---|---|
| **Chitshit** | [Purestone/chitshit](https://github.com/Purestone/chitshit) | 7 栏、5pt、彩色语义命令 | 极限密度排版、语义化上色 |
| **innovativeinnovation-cheatsheet** | [innovativeinnovation/cheatsheet-latex-template](https://github.com/innovativeinnovation/cheatsheet-latex-template) | 3 栏、9pt、TikZ 顶部横幅 | 干净品牌风 |
| **cheatsheet-latex-template** | [joaomarafuzgaspar/cheatsheet-latex-template](https://github.com/joaomarafuzgaspar/cheatsheet-latex-template) | 可配 1–4 栏、圆角 box | 参数化设计（字号+栏数） |
| **kickstartcoding/cheatsheets** | [kickstartcoding/cheatsheets](https://github.com/kickstartcoding/cheatsheets) | Markdown → Pandoc → LaTeX → PDF | Markdown 输入的完整管线 |

### 3.3 HTML / 通用工具

| 项目 | 链接 | 核心特点 | 借鉴点 |
|---|---|---|---|
| **rstacruz/cheatsheets (devhints)** | [rstacruz/cheatsheets](https://github.com/rstacruz/cheatsheets) | Markdown + Jekyll → 响应式网页 | 内容组织范式：命令/概念/示例三段式 |
| **rstudio/cheatsheets** | [rstudio/cheatsheets](https://github.com/rstudio/cheatsheets) | Keynote/PPT/Quarto，设计标杆 | “视觉助记符 + 留白”设计原则 |
| **groupe-sii/cheat-sheets** | [groupe-sii/cheat-sheets](https://github.com/groupe-sii/cheat-sheets) | Markdown → HTML/CSS → 浏览器打印 | A4 打印与栏目化输入 |
| **ricoberger/cheat-sheets** | [ricoberger/cheat-sheets](https://github.com/ricoberger/cheat-sheets) | JSON → Go template → HTML | JSON schema 化中间表示 |
| **cheat/cheatsheets** | [cheat/cheatsheets](https://github.com/cheat/cheatsheets) | 纯文本 + YAML front matter | 社区维护的速查表格式标准 |
| **cosme12/cheatsheet-maker** | [cosme12/cheatsheet-maker](https://github.com/cosme12/cheatsheet-maker) | Python 交互式向导 → HTML | 自动化生成思路 |

---

## 4. 关键设计取舍

### 4.1 排版引擎选择

| 方案 | 优点 | 缺点 | 适用场景 |
|---|---|---|---|
| **Typst（推荐）** | 编译快、语法简洁、公式/图片原生、中文易配 | 生态比 LaTeX 小 | 大多数课程，尤其含公式、代码 |
| **LaTeX（备选）** | 学术排版最成熟、中文宏包完善 | 环境大、编译慢、报错难读 | 公式极多、已有 TeX 工作流 |
| **HTML/CSS（备选）** | 灵活、易预览 | 打印/分页控制力弱、公式支持差 | 强调在线预览而非印刷精度 |

### 4.2 输入格式选择

| 方案 | 优点 | 缺点 | 建议 |
|---|---|---|---|
| **Markdown + YAML 前置配置** | 人可读、Agent 易生成、生态广 | 复杂结构需约定 | **首选输入层** |
| **JSON / YAML 结构化** | 机器友好、易校验 | 不适合长文本 | 适合作为 Agent 内部中间表示 |
| **直接生成 .typ / .tex** | 控制力最强 | 用户门槛高 | 作为底层，用户不直接编辑 |

### 4.3 一页纸 vs 多页

- **默认目标**：A4 单页，横向（landscape），可容纳比纵向多 30–40% 内容。
- **溢出策略**：
  1. 先尝试降低字号 / 增加栏数；
  2. 仍溢出则按优先级剔除 item，并告知用户；
  3. 允许用户显式指定 2 页。

### 4.4 排版密度参数

| 参数 | 宽松版 | 标准版 | 紧凑版 |
|---|---|---|---|
| 纸张方向 | landscape | landscape | landscape |
| 分栏数 | 3 | 4 | 5–6 |
| 正文字号 | 8–9pt | 6–7pt | 5–5.5pt |
| 行距 | 1.1 | 0.95 | 0.8 |
| 边距 | 1cm | 0.8cm | 0.5cm |
| 适用 | 可读性优先 | 平衡 | 极限密度 |

### 4.5 内容提取策略

从开源项目总结两条路线：

1. **模板驱动**：Agent 直接读取课程材料（PDF/Markdown），按固定 schema 抽取知识点，生成 `.typ`。
2. **示例驱动**：Agent 先产出生成“中间 Markdown”，再经 Pandoc/Jinja2 转为排版源文件。

建议采用**中间表示层**：先抽取为结构化数据（JSON/YAML），再渲染到不同后端（Typst / LaTeX / HTML），便于后续扩展。

---

## 5. 对我们项目的建议

### 5.1 推荐架构

```
vibe_cheating_sheet/
├── README.md                    # 项目说明与使用方式
├── examples/                    # 示例输入与输出
│   ├── quant_marketing/
│   │   ├── source_notes.md      # 原始课程笔记（用户可编辑）
│   │   ├── sheet_config.yaml    # 页面、密度、主题配置
│   │   └── output/
│   │       ├── cheat_sheet.pdf
│   │       └── cheat_sheet.typ
├── harness/                     # 核心生成器
│   ├── __init__.py
│   ├── extractor.py             # 从 Markdown/PDF 提取知识点
│   ├── models.py                # 中间数据结构
│   ├── renderer_typst.py        # Typst 渲染器
│   ├── renderer_latex.py        # LaTeX 渲染器（可选）
│   ├── layout_engine.py         # 溢出检测与参数迭代
│   └── cli.py                   # 命令行入口
├── templates/                   # 排版模板
│   ├── typst/
│   │   ├── default.typ          # 默认主题模板
│   │   ├── dense.typ            # 高密度主题
│   │   └── academic.typ         # 学术公式主题
│   └── latex/
│       └── default.tex
├── tests/                       # 单元测试与示例测试
└── SKILL.md                     # 给 Agent 使用的 Skill 规范
```

### 5.2 最小可行产品（MVP）

1. **输入**：Markdown 笔记 + YAML 配置（标题、栏数、字号、主题）。
2. **处理**：Python 脚本解析 Markdown，生成 `cheat_sheet.typ`。
3. **渲染**：调用 `typst compile` 生成 PDF。
4. **溢出处理**：编译后检测页数，若超过目标页数，自动尝试降低密度并重新编译。
5. **输出**：PDF + 源文件（`.typ`），方便用户微调。

### 5.3 后续可扩展

- 多后端支持（Typst / LaTeX / HTML）。
- 从 PDF 课件直接提取知识点（结合 pdfplumber / marker / AutoPKU 的 pdf-reader）。
- 视觉反馈循环：生成 PNG 预览 → Agent 观察 → 调整布局/颜色/优先级。
- 与 AutoPKU Agent Team 集成：每个章节由独立 Agent 并行提取，再合并排版。

---

## 6. 待决策问题

在继续设计前，需要明确以下几点：

1. **默认排版引擎**：Typst（推荐）还是 LaTeX？
2. **默认输入格式**：Markdown + YAML（推荐）还是纯 JSON/YAML？
3. **默认页面策略**：A4 横向单页，还是允许自动扩展到 2 页？
4. **视觉风格**：黑白高对比（推荐考试场景）还是彩色主题？
5. **与 AutoPKU 集成方式**：作为独立 skill 仓库，还是直接嵌入 AutoPKU 的 `sub-skills/tasks/`？
