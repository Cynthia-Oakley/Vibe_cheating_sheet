# vibe-cheating-sheet Hook 化与自适应排版规划

> 目标：把当前 `md2typst.py` 从一个“一次性转换器”升级为可复用的 **Cheat Sheet Harness**，把页数检查、重叠检测、密度诊断、自适应调整等能力抽象为 Hook。
>
> 这份文档先给出架构设计、Hook 接口、检测策略和实现路线图，供你审阅后再进入编码。

---

## 1. 当前痛点

| 问题 | 当前做法 | 期望做法 |
|---|---|---|
| 页数不符 | 编译后手动 `fitz.open(...).page_count` | 自动 Hook 检测 + 自适应调整 |
| 公式重叠 | 人工肉眼检查 + 手动改 Markdown | Hook 检测重叠位置并自动将行内公式块级化 / 增大间距 |
| 图片/文字重叠 | 目前靠固定 55% 宽度规避 | Hook 检测实际 PDF 中图片与文字 bbox 是否相交，自动缩图 |
| 内容太稀疏 | 没有检查 | Hook 统计页面覆盖率，提示增加内容或放大字号 |
| 通用性不足 | 参数写死在代码里 | 通过 `BuildContext` 与配置驱动，不同课程可复用同一 Harness |

---

## 2. 总体架构

```
┌────────────────────────────────────────────────────────────────────┐
│                         BuildContext                               │
│  {meta, ir, typst_src, pdf_path, png_paths, page_count, report}    │
└────────────────────────────────────────────────────────────────────┘
                              │
    ┌─────────────────────────┼─────────────────────────┐
    ▼                         ▼                         ▼
┌─────────┐            ┌─────────────┐           ┌──────────────┐
│ Pre-    │            │ Render +    │           │ Post-        │
│ Render  │───────────▶│ Compile     │──────────▶│ Render       │
│ Hooks   │            │             │           │ Hooks        │
└─────────┘            └─────────────┘           └──────────────┘
    │                                                    │
    │  - 公式复杂度检测                                    │  - 页数检查
    │  - 表格列数超限检测                                  │  - 重叠检测
    │  - 图片路径/尺寸预检                                  │  - 稀疏度检查
    │  - 字体/符号回退检查                                  │  - 可读性评分
    │                                                    │
    ▼                                                    ▼
┌────────────────────────────────────────────────────────────────────┐
│                         Adaptive Engine                            │
│   根据 Hook 报告自动调整参数、剔除低优先级内容或触发 LLM 决策        │
└────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌───────────────────┐
                    │   Final Output    │
                    │ PDF + .typ + PNG  │
                    └───────────────────┘
```

**核心原则**：Hook 只做“观察 + 建议/补丁”，不直接改文件；由 `AdaptiveEngine` 决定应用哪些补丁，从而保持单一责任与可测试性。

---

## 3. Hook 接口设计

```python
from dataclasses import dataclass, field
from typing import Optional, Callable, List
from enum import Enum

class Severity(Enum):
    OK = "ok"
    INFO = "info"
    WARN = "warn"
    ERROR = "error"

class PatchKind(Enum):
    META = "meta"            # 修改 YAML meta，如 font_size、margin
    IR = "ir"                # 修改中间表示，如剔除 item、调整优先级
    TYPST = "typst"          # 修改 Typst 源码片段
    CONTENT = "content"      # 要求增加/删减 Markdown 内容

@dataclass
class Patch:
    kind: PatchKind
    key: str          # 如 "font_size"
    value: any        # 新值
    reason: str       # 为什么修改

@dataclass
class HookResult:
    hook_name: str
    severity: Severity
    message: str
    details: dict = field(default_factory=dict)
    patches: List[Patch] = field(default_factory=list)

class Hook:
    name: str

    def run(self, ctx: "BuildContext") -> HookResult:
        raise NotImplementedError
```

`BuildContext` 至少包含：

```python
@dataclass
class BuildContext:
    meta: dict                      # YAML front matter
    ir: CheatSheet                  # 结构化中间表示
    typst_src: str                  # 最终 Typst 源码
    pdf_path: Path
    png_paths: List[Path]           # 每页预览图
    page_count: int
    iteration: int                  # 当前自适应轮次
    report: List[HookResult]        # 累积报告
```

---

## 4. 第一阶段 Hook 清单

### 4.1 `PageCountHook`（页数检查）—— 最容易做成 Hook

**检测逻辑**：

```python
target = ctx.meta.get("pages", 1)
actual = ctx.page_count
if actual == target:
    return OK
elif actual < target:
    # 页面偏少：建议放大字号/行距/减少栏数/增加留白
    return WARN with patches=[("font_size", +1pt), ("line_skip", +0.1em), ...]
else:
    # 页面偏多：建议压缩密度或剔除内容
    return ERROR with patches=[("font_size", -0.5pt), ("line_skip", -0.05em), ...]
```

**自适应策略**：

1. **密度旋钮优先**（不改变内容）：
   - 字体 `font_size`：范围 `5.5pt ~ 10pt`
   - 行距 `line_skip`：范围 `0.75em ~ 1.2em`
   - 边距 `margin`：范围 `0.35cm ~ 1.0cm`
   - 图片宽度 `image_width`：范围 `40% ~ 70%`
   - 列表/标题/段落间距：范围 `0.08em ~ 0.35em`
2. **结构旋钮**：
   - 增加/减少 `columns`（受可读性约束）
   - 切换 `orientation`（portrait/landscape，需用户显式允许）
3. **内容裁剪**（最后手段）：
   - 按 `priority` 从低到高剔除 item，直到页数达标。
   - 每次剔除前把候选清单写入报告，供用户确认（批处理模式可自动）。

**避免震荡**：记录历次尝试过的 (font_size, line_skip, margin, image_width) 组合，使用二分/爬山搜索，而不是随机微调。

---

### 4.2 `FormulaOverlapHook`（公式重叠检测）

**输入**：渲染后的 PDF + `.typ` 源码。

**检测策略（多层级，从 cheap 到 expensive）**：

| 层级 | 方法 | 精度 | 成本 |
|---|---|---|---|
| L1 | 文本分析：扫描 `.typ` 源码，发现复杂公式仍在行内（`$...$` 且包含 `frac/sum/sqrt/stackrel`） | 中 | 极低 |
| L2 | 行高异常：把每页 PDF 转成 PNG，按行切分计算行高，若某行高度显著高于相邻行，提示重叠 | 中 | 低 |
| L3 | bbox 相交：用 PyMuPDF 提取文字块坐标，计算同一列内相邻文字块的 IoU；若 IoU > 阈值则判定重叠 | 高 | 中 |
| L4 | LLM Vision：把 PNG 传给多模态模型，问“是否有公式上下重叠” | 很高 | 高 |

**建议补丁**：

- 把检测到的行内复杂公式改成块级：
  ```typst
  #block(spacing: 0.32em)[#align(center)[$ ... $]]
  ```
- 局部增大 `line_skip` 或块公式 `spacing`。
- 若公式实在太长，建议拆成多行或改用变量定义列表。

---

### 4.3 `ImageTextOverlapHook`（图片与文字重叠检测）

**检测逻辑**：

1. 用 `fitz` 提取 PDF 每页中的图片 bbox 和文字 bbox。
2. 计算图片 bbox 与周围文字 bbox 的 IoU 或垂直间距。
3. 若间距小于阈值或存在相交，判定为重叠/贴边。

**自适应策略**：

- 降低该图片宽度（每次 `-5%`）。
- 若仍重叠，尝试把图片改为 `float` 或单独占一行（牺牲一些紧凑度）。
- 极端情况下把图片移出该栏或提示用户换图。

---

### 4.4 `TableOverflowHook`（表格溢出检测）

**检测逻辑**：

- 用 PyMuPDF 检查表格单元格是否超出页面/栏边界。
- 或检测 `.typ` 中 `table(columns: n)` 的 `n` 是否超过当前 `columns` 配置可容纳的合理值。

**自适应策略**：

- 减少表格列数（合并相邻列）。
- 降低表格字号 `table_font_scale`。
- 把横向表格旋转或单独放到栏宽较大的页面布局。

---

### 4.5 `SparseContentHook`（内容稀疏检测）

**检测逻辑**：

- 计算每页“文字覆盖面积 / 可打印面积”。
- 阈值：若覆盖率 < 50%（landscape 2 页）或 < 60%（portrait 1 页），判定偏稀疏。
- 也可统计每栏平均行数；若显著低于期望，提示稀疏。

**自适应策略**：

- 增大 `font_size`、`line_skip`、列表间距。
- 减少 `columns` 数量。
- 提示用户增加内容、示例或变量定义。
- 若用户明确只要 1 页且内容确实太少，允许留白并标记为“轻量版”。

---

### 4.6 `CompilationErrorHook`（编译错误拦截）

**检测逻辑**：捕获 `typst compile` 的 stderr，分类错误：

- 未闭合数学定界符 `unclosed delimiter`
- 未识别命令/符号
- 图片路径不存在
- 字体缺失

**自适应策略**：

- 自动修复简单错误（如把 `$$...$$` 替换为 `#block...`）。
- 对未识别符号给出替换建议。
- 对字体缺失回退到系统默认字体。

---

## 5. 自适应引擎（AdaptiveEngine）

### 5.1 工作流

```python
for iteration in range(MAX_ITER):
    # 1. 运行所有 Pre-render Hooks
    pre_results = [hook.run(ctx) for hook in pre_hooks]
    apply_safe_patches(pre_results)

    # 2. 渲染并编译
    render(ctx)
    compile(ctx)

    # 3. 运行 Post-render Hooks
    post_results = [hook.run(ctx) for hook in post_hooks]

    # 4. 若没有 ERROR/WARN，结束
    if all(r.severity in (Severity.OK, Severity.INFO) for r in post_results):
        break

    # 5. 生成候选补丁，按安全优先级排序应用
    patches = rank_patches(post_results)
    if not patches:
        break
    apply_patches(ctx, patches)

# 最终报告
return ctx.pdf_path, build_report(ctx)
```

### 5.2 补丁优先级

1. **不损内容的参数调整**：`margin`、`line_skip`、`image_width`、列表间距。
2. **轻微损可读性的参数调整**：`font_size` 下调、`columns` 增加。
3. **内容裁剪**：按 `priority` 删除 item（需报告给用户）。
4. **结构性大改**：切换 orientation（需用户确认）。

### 5.3 防抖动与终止条件

- 记录每次迭代后的 `(meta, page_count)`，若出现循环组合则终止并提示。
- 设置 `font_size_min = 5.5pt`、`margin_min = 0.35cm` 等硬下限，避免过度压缩。
- 内容裁剪最多进行 N 次，超过则要求用户介入。

---

## 6. 配置化：把经验值变成可调参数

在 YAML front matter 中新增 `harness` 段：

```yaml
---
title: 某课程 Cheat Sheet
pages: 2
orientation: landscape
columns: 3
font_size: 8.5pt
line_skip: 1.02em
margin: 0.45cm

harness:
  max_iterations: 5
  density_search: true
  hooks:
    - page_count
    - formula_overlap
    - image_text_overlap
    - sparse_content
    - table_overflow
  limits:
    font_size_min: 5.5pt
    font_size_max: 10pt
    line_skip_min: 0.75em
    line_skip_max: 1.2em
    margin_min: 0.35cm
    margin_max: 1.0cm
    image_width_min: 40%
    image_width_max: 70%
  overlap:
    iou_threshold: 0.05
    min_vertical_gap_pt: 2
  sparse:
    coverage_threshold: 0.55
---
```

这样不同课程、不同纸张要求都能复用同一套 Harness。

---

## 7. 实现路线图

### Phase 1：Hook 基础设施 + 页数 Hook（1–2 天）

1. 创建 `harness/hooks/` 目录。
2. 定义 `BuildContext`、`HookResult`、`Patch` 数据类。
3. 把现有 `md2typst.py` 拆成：
   - `cli.py`
   - `extractor.py`
   - `renderer_typst.py`
   - `compiler.py`
   - `adaptive_engine.py`
4. 实现 `PageCountHook` 与密度搜索（参数二分）。
5. 保持现有某课程 cheat sheet 输出不变，作为回归测试。

### Phase 2：重叠检测 Hook（2–3 天）

1. 实现 `FormulaOverlapHook` 的 L1/L2/L3。
2. 实现 `ImageTextOverlapHook`（基于 PyMuPDF bbox）。
3. 实现 `TableOverflowHook`。
4. 在某课程用例上验证：块公式不再重叠、图片不贴文字。

### Phase 3：稀疏检测与内容自适应（1–2 天）

1. 实现 `SparseContentHook`。
2. 实现基于 `priority` 的低优先级 item 剔除逻辑。
3. 增加“自动放大字号/减少栏数”的稀疏修复策略。

### Phase 4：最终审查 Hook 与 Skill 文档（1–2 天）

1. 可选：集成 LLM Vision 做最终排版质量报告。
2. 更新 `SKILL.md`，把 Hook 列表与配置示例写进去。
3. 更新 `lessons_learned.md` 记录 Hook 化经验。
4. 编写单元测试：fixture 包括“页数超限”“公式重叠”“图片过大”等场景。

---

## 8. 技术选型

| 功能 | 工具 | 备注 |
|---|---|---|
| PDF 页数 / bbox 提取 | PyMuPDF (`fitz`) | 已在使用 |
| PNG 渲染 | `typst compile --format png` | 已在使用 |
| 图片/文字 bbox 相交 | PyMuPDF + 自定义 IoU | 不引入新依赖 |
| 行高异常检测 | Pillow / numpy | 可选，先用手写切片统计 |
| 复杂视觉判断 | 多模态 LLM | 仅作为最终审查，默认关闭 |
| 配置校验 | Pydantic | 设计计划中已规划 |

**新增依赖控制在最小**：`pydantic`（已有规划）、`Pillow`/`numpy`（第二阶段按需加入）。

---

## 9. 风险与应对

| 风险 | 应对 |
|---|---|
| Hook 误报（把正常紧凑当重叠） | 阈值可调；报告里给出置信度，不自动修复高误判风险项 |
| 自适应搜索震荡 | 记录历史状态；出现循环立即退出并给出报告 |
| 过度删除内容 | 只删除 `priority >= 7` 的 item；保留关键定义与公式 |
| LLM Vision 成本高/慢 | 默认关闭，仅作为可选 final review |
| 不同课程 meta 差异大 | 通过 YAML `harness` 段覆盖默认值 |

---

## 10. 下一步需要你确认

1. **是否按 Phase 1 → Phase 4 顺序推进？** 还是先只做 Phase 1（Hook 基础设施 + 页数 Hook）？
2. **是否允许自动删除低优先级内容**，还是每次删除前必须提示用户？
3. **是否接入 LLM Vision** 做最终视觉审查？（默认关闭）
4. **是否希望保留当前 `md2typst.py` 作为独立脚本**，还是直接重构为包结构？

确认后我可以开始 Phase 1 的实现。
