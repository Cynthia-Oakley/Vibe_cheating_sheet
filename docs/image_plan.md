# Cheating Sheet 图片插入规划

> 说明：当前已保留 3 张示例图（Bass 扩散曲线、ROC/AUC、感知图）。本规划用于后续你挑选/替换课件中的图时参考。

## 1. 当前已插入图片

| 章节 | 图片 | 文件路径 | 当前宽度 | 建议宽度 |
|------|------|----------|----------|----------|
| Bass 扩散模型 | 采用曲线 + 累计采用曲线 | `figures/bass_curve.png` | 55% | 50–55% |
| 逻辑回归与目标客户 | ROC 曲线 / AUC | `figures/roc_curve.png` | 55% | 50–55% |
| 感知图 | 品牌感知图（PCA/MDS 示意） | `figures/perceptual_map.png` | 55% | 55–60% |

## 2. 插入规范

### Markdown 写法
在 `cheat_sheet_input.md` 中需要放图的位置写：

```markdown
![描述文字](figures/图片文件名.png)
```

- 描述文字只用于提示，不会显示在 PDF 上。
- 图片统一放在 `_extracted_slides/figures/` 目录下。

### 尺寸建议
- 三栏 A4 landscape 下单张图宽度建议 **50%–60%**。
- 当前转换器默认输出 `width: 55%`。
- 如果图中有较多文字/坐标轴标签，建议用 **60%**；如果只是简单示意，可用 **50%**。

### 图片格式
- 推荐 **PNG**（透明背景优先）或 **PDF**（矢量）。
- 如果课件截图是 PDF，可先用 `sips` / `pdftoppm` 转成 PNG：
  ```bash
  sips -s format png 课件图.pdf --out figures/xxx.png
  ```
- 分辨率建议 ≥150 dpi，确保打印清晰。

## 3. 可考虑补充/替换的图片

| 章节 | 可选图片 | 作用 |
|------|----------|------|
| SQL | JOIN 示意图（Venn 图） | 帮助记忆 INNER/LEFT/RIGHT/FULL JOIN |
| 聚类分析 | K-means 迭代过程图 / Elbow 曲线 | 直观展示算法与 K 选择 |
| 联合分析 | 属性效用（part-worth）柱状图 | 展示各属性水平效用大小 |
| RFM & CLV | RFM 三维散点图 / 留存曲线 | 可视化客户分群或 CLV 随留存率变化 |
| 决策树 | 树结构分裂示意图 | 展示 Gini/Entropy 分裂过程 |
| SVM | 硬间隔/软间隔示意图 | 展示 margin、支持向量、松弛变量 |
| 神经网络 | 全连接网络结构图 | 展示前向传播/反向传播结构 |
| Transformer | Self-attention 计算流程图 | 展示 Q/K/V 与多头注意力 |

## 4. 操作步骤

1. 从课件或笔记中截取/导出想要的图，保存到 `_extracted_slides/figures/`。
2. 在 `cheat_sheet_input.md` 对应章节下插入 `![描述](figures/图片文件名.png)`。
3. 重新运行 `python vibe_cheating_sheet/harness/md2typst.py ...` 生成 PDF。
4. 检查是否仍是 2 页；如果图导致溢出，可：
   - 把图宽调小到 50%；
   - 删除或合并部分文字；
   - 调整 `line_skip` / `font_size` / `margin`。

## 5. 注意事项

- 图片会占用较多纵向空间，添加后务必检查 PDF 页数。
- 避免在同一段落连续放多张图，容易把文字挤到下一页。
- 如果某张图色彩太深，可先用 Python / Preview 反色或调亮，保证打印可读。
