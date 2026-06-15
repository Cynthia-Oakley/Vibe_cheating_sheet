# 某课程 Cheat Sheet 生成经验教训

## 1. 整体流程

1. **提取课程内容**：本地 OCR（marker / PyMuPDF）提取 PDF 课件 → 人工/Agent 汇总为课程级 Markdown。
2. **提炼知识点**：根据教学大纲、样卷、课件重点，整理成 Cheat Sheet 输入 Markdown（`cheat_sheet_input.md`）。
3. **渲染**：使用 `md2typst.py` 将 Markdown + YAML 转换为 Typst，再编译为 PDF。
4. **预览**：用 PyMuPDF 生成 PNG，用肉眼检查密度、分栏、图片、公式是否重叠。
5. **迭代**：调节 `font_size`、`line_skip`、`margin`、内容量，使其恰好填满 2 页 A4 横版。

## 2. Typst 排版关键教训

### 2.1 多栏必须用 `page(columns:)`

- **错误**：`#set columns(3)` 会导致整页文字全部挤在左侧一栏，后续栏空白。
- **正确**：在 `#set page(...)` 中直接设置 `columns: 3`：
  ```typst
  #set page(
    paper: "a4",
    flipped: true,
    margin: 0.5cm,
    columns: 3,
  )
  ```

### 2.2 字体配置

- 中文使用楷体：`font: ("Kaiti SC", "STKaiti", "Times New Roman")`。
- 英文/数字使用 Times New Roman 作为 fallback。
- 数学符号使用 Typst 默认数学字体，避免“字体不是为数学设计”的警告；不要强制把中文字体用于 math。

### 2.3 行距与页数之间的权衡

| 参数 | 初版 | 修正后 | 说明 |
|------|------|--------|------|
| `font_size` | 7.5pt | 8.5pt | 再大会溢出 2 页 |
| `line_skip` | 0.85em | 1.02em | 行距太小公式会贴在一起；太大易超 2 页 |
| `margin` | 0.8cm | 0.45cm | 增大内容区 |
| 列表 `spacing` | 0.22em | 0.12em | 紧凑但不重叠 |
| 段落 `spacing` | 0.35em | 0.22em | 同上 |
| 标题 `block(spacing)` | 0.3em | 0.18em | 节与节之间更紧凑 |
| 块公式 `block(spacing)` | — | 0.32em | 给分式/求和式留足够纵向空间 |
| 图片宽度 | 60% | 55% | 三栏下 55% 足够看清且省空间 |

- 复杂公式（含分式、求和、根号）**必须做成块级公式**，否则在 8.5pt/三栏下会上下重叠。
- 字号超过 9pt 很难压回 2 页；当前用 8.5pt + 1.02em 行距是较优平衡。

### 2.4 块级公式的实现方式

- Typst 的 `$$...$$` 在某些上下文中会出现 `unclosed delimiter` 错误（与前面的行内公式/字符串互相干扰）。
- 更稳妥的做法是用显式块包装：
  ```typst
  #block(spacing: 0.32em)[#align(center)[$ ... $]]
  ```
- 这样既保证了块级间距，又避免了 `$$` 解析歧义。

## 3. Markdown → Typst 转换器要点

### 3.1 图片插入

- Markdown 图片语法 `![alt](figures/xxx.png)` 被映射为：
  ```typst
  #align(center)[#image("figures/xxx.png", width: 60%)]
  ```
- 路径相对于 `.typ` 文件位置；本项目中 `.typ` 与 `figures/` 同处 `_extracted_slides/` 目录。
- 图片宽度建议 55%–65%；100% 会占满整栏，导致排版断裂；太小则看不清。
- 生成的小图使用 matplotlib，保持 4:3 或接近正方形，dpi 150 足够打印。

### 3.2 表格

- Markdown 表格转为 Typst `#table(columns: (1fr, ...))`。
- 表格列数不宜超过 3 列；超过 3 列在窄栏中会溢出或文字换行严重。
- 表头下方的 `|---|---|` 分隔行会被自动忽略。

### 3.3 数学公式

- LaTeX → Typst 转换器覆盖：希腊字母、分数 `\frac`、根号 `\sqrt`、上下标、求和/积/极限、常见关系符等。
- 仍有边界情况需要手动检查：
  - `\uparrow` / `\downarrow` 等箭头在 Typst 中可能不认识，建议用文字描述替代。
  - `\text{...}` 会被保留为 `"..."`，可正常显示。
  - 复杂下标链如 `\hat{\phi}_{j|y=k}` 需确保花括号配对正确。

## 4. 内容编排经验

### 4.1 内容密度

- 初版太概括（约 1.33 页），后来补充了：
  - 各章节核心公式的**变量定义**（如 Logit 的 $X,\beta,p_i$、K-means 的 $c(i),m_k$、SVM 的 $w,b,\xi_i$ 等）；
  - Logit 的 odds ratio、似然/对数似然函数；
  - CLV 的临界获客成本、迁移模型说明；
  - SVM 硬/软间隔优化目标；
  - Transformer Attention 公式；
  - ANN 前向传播、交叉熵损失与反向传播；
  - 三个示意图：Bass 扩散、ROC、感知图。
- 把原来的“样卷 重点 + 判断题速记”合并为更精简的“判断 / 应试速记”，避免重复占页。
- 加入图片和定义后总页数易超 2 页，需同步调小 list/heading 间距、图片宽度和块公式间距。

### 4.2 图片使用

- 选择“看一眼就能想起整个知识点”的图：
  - Bass：S 型累积 + 钟形新增采用量曲线；
  - ROC：TPR-FPR 曲线与对角线；
  - Perceptual Map：品牌在二维空间的定位。
- 避免过多图片；本项目 3 张小图已接近 2 页 A4 的承载上限。
- 后续如需新增/替换图片，参考 `image_plan.md` 中的命名、尺寸与可补充图清单。

### 4.3 样卷题目

- 把 样卷 中“易错/常考”的题目抽出，做成“判断题速记 + 常考选择 + 简答速答”。
- 每道题只保留结论和一句话解释，节省空间。

## 5. 调试工具

- **页数检查**：`fitz.open('cheat_sheet.pdf').page_count`
- **PNG 预览**：`page.get_pixmap(dpi=150).save('page.png')`
- **Typst 编译错误**：通常由未识别的数学变量/命令引起；查看 `.typ` 行号后回查对应 Markdown 公式。

## 6. 可复用到 Skill 的 checklist

- [x] 输入 Markdown 使用 YAML front matter 控制 page/columns/font/line_skip/margin。
- [x] 自动检测 `pages` 字段，若编译后页数不符则提示调整参数。
- [x] Markdown 图片自动映射为 `#align(center)[#image(..., width: 55%)]`。
- [x] 默认使用 Kaiti + Times；math 使用默认数学字体。
- [x] 提供 `dpi=150` 的 PNG 预览生成。
- [x] 输出目录保留 `.typ` 源文件，便于手动精修。

## 7. 本轮修改经验总结（2026-06-14）

### 7.1 用户反馈与问题定位

本轮主要针对排版问题：
1. **LaTeX 公式重叠**：在“逻辑回归”“聚类分析”“联合分析”“ML 算法”等章节中，行内复杂公式上下重叠，肉眼难辨。
2. **知识点不够细**：公式中变量缺少定义，难以复习。
3. **图片管理**：用户后续会自己挑选图加入，需要预留规范。

### 7.2 公式重叠的根本原因

- Markdown 中的块级公式 `$$...$$` 在 `md2typst.py` 早期实现中被转成了 Typst 行内公式 `$...$`。
- 在 3 栏、8.5pt 的小栏宽下，行内分式/求和/根号会突破行高，与下一行文字重叠。
- 单纯拉大整段行距会导致页面快速膨胀到 3 页。

### 7.3 解决方案

1. **复杂公式全部块级化**
   - 用 `#block(spacing: 0.32em)[#align(center)[$ ... $]]` 包装块级公式。
   - 避免使用 Typst `$$...$$`，因为它在某些上下文中会报 `unclosed delimiter`。
2. **压缩非公式区域的间距**
   - 列表间距 `0.12em`、段落间距 `0.22em`、标题间距 `0.18em`。
   - 图片宽度从 60% 降到 55%。
   - 边距从 0.5cm 降到 0.45cm。
3. **在块级公式旁边补充变量定义**
   - 例如 Logit 的 $X,\beta,p_i$、K-means 的 $c(i),m_k$、SVM 的 $w,b,\xi_i$ 等。
   - 既解决了“公式看不懂”，又不过度增加行数。
4. **合并重复内容**
   - 把“样卷 重点 + 判断题速记”合并为“判断 / 应试速记”。
   - 删除与正文重复的简答/选择题，腾出空间给定义和公式。

### 7.4 验证结果

- PDF 最终稳定在 **2 页 A4 landscape**。
- 块级公式在视觉上有明显上下留白，关键章节不再重叠。
- 页数检查命令：
  ```python
  import fitz
  print(fitz.open('cheat_sheet.pdf').page_count)
  ```

### 7.5 图片后续管理

- 建立 `image_plan.md`，规定：
  - 图片放 `figures/` 目录；
  - Markdown 插入语法 `![描述](figures/xxx.png)`；
  - 推荐宽度 50%–60%；
  - 给出 SQL JOIN、K-means、SVM、神经网络等可选补充图清单。

### 7.6 人机协作心得

- AI 适合批量转换公式、生成初版排版、快速调整全局参数。
- 但要达到“优秀”排版，还需要人工：
  - 挑选最核心、最精华的知识点；
  - 判断哪些公式必须展开、哪些可以省略；
  - 选择/制作最直观的小图；
  - 逐页肉眼检查阅读节奏和留白。
- 因此把本项目沉淀为一个可复用的 **Skill**，让 AI 负责“骨架 + 批量渲染”，人工负责“内容精修 + 视觉微调”，是合理的开源方向。

---

## 8. Phase 1：Hook 化重构经验（2026-06-15）

### 8.1 目标

将原本单文件的 `md2typst.py` 拆分为可复用的 Harness + 独立的 Hooks 包：

- `hooks/`：负责**检查与诊断**（页数、重叠、稀疏等）。
- `harness/`：负责**渲染、编译、编排、自适应**。
- 通过 `BuildContext`、`HookResult`、`Patch` 三个抽象保持解耦。

### 8.2 架构决策

| 决策 | 选择 | 原因 |
|---|---|---|
| Hook 包是否独立 | **是**，`vibe_cheating_sheet/hooks/` 与 `harness/` 同级 | 检查逻辑可独立迭代、独立测试 |
| Hook 能否直接修改配置 | **否**，只返回 Patch | 保持单一责任，AdaptiveEngine 统一决策 |
| 内容删除是否自动 | **否**，CONTENT Patch 默认 `auto_apply=false` | 符合用户要求：删除前必须提示 |
| 密度搜索策略 | 优先调 line_skip/margin/image_width/font_size，最后加 columns | 前四项对视觉影响可控；加栏会显著改变阅读节奏 |
| 终止条件 | max_iterations + 参数快照去重 | 防止震荡 |

### 8.3 关键实现细节

- **配置解析**：用 Pydantic v2 解析 YAML，自动剥离 `pt`/`em`/`cm`/`%` 单位，避免字符串污染渲染逻辑。
- **页数 Hook**：
  - 渲染后用 PyMuPDF 读 `page_count`。
  - 若 `actual > target`，按风险从低到高提出 META Patch。
  - 若旋钮到底仍溢出，提出 `prune_low_priority` CONTENT Patch，等待用户确认。
- **AdaptiveEngine**：
  - 应用 Patch 时同步 clamp 到 `harness.limits`。
  - 每轮记录 `(pages, columns, font_size, line_skip, margin, image_width)` 快照，重复即停止。
- **CLI 兼容**：保留 `harness/md2typst.py` 作为薄包装，旧命令行完全可用。

### 8.4 验证结果

- 原某课程 cheat sheet：2 页，0 次迭代，参数保持不变。
- 人为把 `font_size` 调到 `12pt` 制造溢出：Harness 在 2 次迭代内把 `font_size` 压回 `9.5pt`、`columns` 提到 5，最终仍稳定到 2 页。

### 8.5 下一步

按 `hook_design_plan.md` 继续 Phase 2：

1. `FormulaOverlapHook`（L1 源码级 + L2 行高异常 + L3 bbox 相交）。
2. `ImageTextOverlapHook`（PyMuPDF bbox 相交）。
3. `TableOverflowHook`。
4. Phase 3 加入 `SparseContentHook` 与 LLM Vision 最终审查。

---

## 9. Phase 2：重叠检测 Hook 经验（2026-06-15）

### 9.1 目标

实现基于规则/VLM 的重叠检测 Hook：

- `FormulaOverlapHook`：检测行内公式与文字重叠。
- `ImageTextOverlapHook`：检测图片与文字 bbox 相交。
- `TableOverflowHook`：检测表格/宽内容溢出栏宽。
- `VisionReviewHook`：VLM 兜底，捕获规则遗漏的视觉问题。

### 9.2 实现策略

采用“**规则先行、VLM 兜底**”的两层架构：

| 层级 | 方法 | 触发条件 |
|---|---|---|
| 规则层 | PyMuPDF bbox 几何分析 | 默认启用，零成本 |
| VLM 层 | OpenAI 兼容视觉模型 | 用户配置 API key 后启用 |

### 9.3 关键设计决策

1. **用 line-level 而非 block-level 检测公式重叠**
   - block-level 会把整个段落当作一个块，导致相邻段落被误判为重叠。
   - line-level 只比较单行文字框，更精确。
2. **避免相邻行误报：高度启发式 + overlap_ratio**
   - 对每页计算行高中位数，只关注“至少一条线明显高于中位数 1.4 倍”的线对。
   - 用 `overlap_area / min(area_a, area_b)` 而非原始 IoU，避免小框带来的噪声。
3. **自动修复策略**
   - `formula_overlap`：优先自动增大 `line_skip`；到上限后提示把公式改成 `$$...$$`。
   - `image_text_overlap`：自动缩小 `image_width`；到最小值后提示移动图片。
   - `table_overflow`：自动缩小 `table_font_scale`。
4. **VLM 兜底**
   - 默认关闭（`harness.vision.enabled=false`），避免无 API key 时报错。
   - 支持环境变量 `OPENAI_API_KEY` / `KIMI_API_KEY` 或 YAML 显式配置。
   - 返回结构化 issue list，映射为保守的 META Patch。

### 9.4 遇到的坑与调参

| 问题 | 原因 | 解决 |
|---|---|---|
| 行内 tall math 被过度提升为块级，导致页数暴增 | 默认 `auto_block_tall_math=true` | 改为默认 `false`，用户显式开启 |
| 相邻列表项被大量误判为公式重叠 | line-level bbox 在 tight list spacing 下轻微相交 | 加入“行高 > 1.4×中位数”的过滤器 |
| 图片与文字“贴边”被误判为重叠 | threshold 太敏感 | 同时要求 `IoU > 0.2` 或 `overlap_area > 100 pt²` |
| 正常段落文字块被误判为表格溢出 | 列宽容差太紧 | 阈值从 `1.05×列宽` 放宽到 `1.25×列宽 + 30pt` |

### 9.5 验证结果

- 默认配置（仅 `page_count`）：某课程 cheat sheet 保持 2 页，参数未变。
- 启用全部规则 Hook：
  - 能检测到原始 cheat sheet 中少量 inline tall math 与图片贴近问题。
  - 通过自适应压缩（columns 4、image_width 40%、line_skip 1.12em）仍稳定到 2 页。
- 人工异常样本（inline fraction）：`formula_overlap` Hook 正确检测到重叠并提升 `line_skip` 直到上限，最后提示用户修改公式。

### 9.6 下一步

Phase 3：

1. `SparseContentHook`：检测页面覆盖率过低，自动放大字号/减少栏数。
2. 低优先级 item 裁剪：在密度旋钮耗尽且页数仍超时，给出候选删除清单并等待用户确认。
3. 继续打磨重叠阈值，使其对“已经及格”的密集排版更友好。

---

## 10. Phase 3 & 4：稀疏检测、裁剪建议与 VLM/Agent 兜底（2026-06-15）

### 10.1 新增 Hook

- `SparseContentHook`：用 PyMuPDF 估算每页文字块面积占可打印面积的比例，低于阈值时自动放宽密度参数（放大字号、行距、图宽，减少栏数）。
- `ContentPruningHook`：当页数仍超目标且所有密度旋钮已到底时，扫描 Markdown 一级标题，按“判断/应试/样卷/optional/附录/练习”等关键词和章节长度给出可删除候选，等待用户确认。
- `FinalReviewHook`：在所有 Hook 运行结束后聚合最新结果，生成最终报告；若仍有未解决的问题，提醒调用者做视觉检查。
- `VisionReviewHook` 改进：未显式配置外部 API key 时，不再尝试调用外部模型（避免误用环境变量 key 导致超时），而是提示“请让调用该 Skill 的 Agent（也就是你）查看 PNG 预览”。

### 10.2 关键设计决策

1. **稀疏与页数不足的区分**
   - `page_count` 只关心 `actual < target`。
   - `sparse_content` 关心页面覆盖率；两者同时启用时会共同推动字号/行距放大，最终要么填满目标页数，要么在最终报告中提示内容不足。
2. **内容裁剪不自动执行**
   - `ContentPruningHook` 返回 `CONTENT` Patch 且 `auto_apply=false`，必须用户确认后才删除。
3. **VLM 兜底改为 Agent 兜底**
   - 外部 VLM 需要显式 `api_key`；否则由调用 Agent 人工查看。
   - 这样更便宜、更可控，也符合“你自己就是一个 VLM”的观察。

### 10.3 验证结果

- 默认配置：某课程 cheat sheet 仍保持 2 页，参数不变。
- 全 Hook 启用的小样本文档：
  - `sparse_content` 正确报告覆盖率过低。
  - `formula_overlap` 正确检测 inline tall math 重叠并尝试修复。
  - `vision_review` 正确提示 Agent 人工审查，而非超时调用外部 API。
  - `final_review` 汇总最新结果，避免重复计数。
- 将原 cheat sheet 目标改为 1 页：Harness 自动压缩到 `font_size=6.5pt`、`columns=6`，成功压到 1 页，无需裁剪。

### 10.4 Agent 看图闭环实现

为了让 Agent/Subagent 能真正“看图并决策”，实现了 `--review-pause` / `--review-apply` 流程：

1. `--review-pause`：Harness 渲染出 PDF/PNG 后停止，生成 `<stem>.review_request.json`（含配置、Hook 摘要、PNG 路径、prompt）和 `<stem>.review_response.json`（模板）。
2. Agent 读取 PNG 后，把判断填入 response 文件，例如决定增大 `line_skip`。
3. `--review-apply <response.json>`：Harness 读取 response 中的 patch，应用到内存配置，重新渲染，输出最终 PDF。

关键点：

- **无需外部 VLM API**：完全靠 Agent 自己看图。
- **不污染原文件**：patch 只影响当前构建；除非手动写回 Markdown YAML，否则不会改到源文件或其他任务。
- **可扩展**：未来可以让一个专门的 Subagent 负责读图填 response，实现“子 Agent 看图 → 父 Harness 执行”的流水线。

### 10.5 验证结果补充

- `--review-pause` 成功生成 request/response 文件并暂停。
- Agent 填写 `{"kind": "meta", "key": "line_skip", "value": 1.05}` 后，`--review-apply` 正确应用 patch，输出了 `line_skip=1.05em` 的新 PDF。

### 10.6 待完善

- 重叠阈值对“已经及格”的密集排版仍偏敏感；建议未来引入 `strictness` 配置（loose/normal/strict）。
- `ContentPruningHook` 目前是按章节级别建议，未来可细化到 item 级别，并与 YAML `priority` 标记联动。
- Agent 看图闭环目前需要 Agent 手动填 response 文件；未来可让子 Agent 直接输出结构化 JSON，甚至通过 stdin/pipe 直接喂给 Harness。
