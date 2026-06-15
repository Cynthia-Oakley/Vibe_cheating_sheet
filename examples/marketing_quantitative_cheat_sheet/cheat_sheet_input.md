---
title: 量化营销模型 Cheat Sheet
course: 量化营销模型
pages: 2
orientation: landscape
columns: 3
font_size: 8.5pt
line_skip: 1.12em
margin: 0.45cm
image_width: 50%
theme: default
harness:
  hooks:
    - page_count
  auto_block_tall_math: true
highlights:
  - pattern: "Bass"
    color: "#cc0000"
    bold: true
  - pattern: "CLV"
    color: "#0066cc"
    bold: true
  - pattern: "MNL"
    color: "#009900"
    bold: true
---

# SQL

## 执行顺序
`FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT`

## 语句分类
- **DML**: `SELECT` / `INSERT` / `UPDATE` / `DELETE`
- **DDL**: `CREATE` / `DROP` / `ALTER`（定义结构）
- **DCL**: `GRANT` / `REVOKE`（权限控制）

## 核心操作
- `SELECT DISTINCT col FROM table`
- `WHERE`: `=`, `<>`, `<`, `>`, `LIKE`, `IS NULL`, `IN`, `BETWEEN`
- 逻辑: `AND` / `OR` / `NOT`; **NULL 三值逻辑**: `T/F/UNKNOWN`; 判断 NULL 用 `IS NULL`
- 聚合: `COUNT`, `SUM`, `AVG`, `MAX`, `MIN`; `COUNT(DISTINCT x)`
- 分组筛选: `GROUP BY col HAVING condition`
- 集合: `UNION`（去重）, `UNION ALL`, `INTERSECT`, `EXCEPT`

## JOIN
- `INNER JOIN`: 只保留匹配行
- `LEFT JOIN`: 保留左表全部，右表无匹配填 NULL
- 多表连接时先聚合再 `LEFT JOIN` 可避免重复计算

## 子查询
- `IN`: `WHERE col IN (SELECT ...)`
- `EXISTS`: 通常大数据量效率更高
- 子查询可作数据源: `SELECT * FROM (SELECT DISTINCT userID FROM Order) T`

## 窗口函数
```sql
FUNC() OVER (PARTITION BY col ORDER BY col
             ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
```
- 排名: `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`
- 偏移: `LAG(col, n)`, `LEAD(col, n)`, `FIRST_VALUE`, `LAST_VALUE`

## 典型 Query 示例
- 最大订单: `SELECT * FROM Order ORDER BY total DESC LIMIT 1`
- 未购买用户: `SELECT U.* FROM User U LEFT JOIN Order O ON U.userID=O.userID WHERE O.orderID IS NULL`
- 超阈值分组: `SELECT prodID, COUNT(*) FROM Order GROUP BY prodID HAVING COUNT(*)>10`
- 去重计数: `SELECT COUNT(DISTINCT userID) FROM Order`

# Bass 扩散模型

## 核心思想
两类消费者: **Innovators**（依据自身判断购买）和 **Imitators**（依据口碑/WOM 购买）

## 基本方程
$$\frac{f(t)}{1 - F(t)} = p + qF(t), \quad F(0) = 0$$
- $F(t)$: 累积采用比例（installed base fraction）
- $f(t)$: 密度函数，$f(t) = F'(t)$
- $p$: 创新系数；$q$: 模仿系数（**不可互换**）
- $M$: 市场规模；$n_t = f(t) \cdot M$ 为第 $t$ 期新销量；$N_t = F(t) \cdot M$ 为累计销量

## 销量表达式
NLS 闭合形式:
$$n_t = M \cdot \frac{p(p+q)^2 e^{-(p+q)t}}{\left[p + qe^{-(p+q)t}\right]^2}$$

## OLS 线性化
$$n_t = \theta_0 + \theta_1 N_t + \theta_2 N_t^2$$
其中 $\theta_0 = pM$, $\theta_1 = q-p$, $\theta_2 = -q/M$。估计后反解:
$$p = \frac{-\theta_1 + \sqrt{\theta_1^2 - 4\theta_0\theta_2}}{2}, \quad q = \theta_1 + p, \quad M = -\theta_0/\theta_2$$

## 关键结论
- $F(t) \in [0,1]$; 销量峰值**不一定**在 $t>0$；峰值时间 $t^* = \frac{1}{p+q}\ln\frac{q}{p}$
- 用途: 预测增长、估计市场规模、拆解创新/模仿效应

![Bass Diffusion](figures/bass_curve.png){width=30%}

# 逻辑回归与目标客户

## Logit 模型
$$P(Y=1|X) = \frac{\exp(\beta'X)}{1 + \exp(\beta'X)} = \frac{1}{1 + e^{-\beta'X}}$$
$$\text{logit}(p) = \ln\frac{p}{1-p} = \beta'X$$
- $X=(1,X_1,\dots,X_K)'$：解释变量向量；$\beta=(\beta_0,\beta_1,\dots,\beta_K)'$：待估系数
- $p_i = P(Y_i=1|X_i)$：第 $i$ 个样本响应概率；$\hat{p}$：预测概率
- 优势比: $\text{OR}_j = e^{\beta_j}$，$X_j$ 增加 1 单位，odds 变为 $e^{\beta_j}$ 倍
- 似然与对数似然:
$$L(\beta) = \prod_{i=1}^n p_i^{y_i}(1-p_i)^{1-y_i},\quad \ell(\beta)=\sum_{i=1}^n[y_i\ln p_i+(1-y_i)\ln(1-p_i)]$$
- **MLE** 最大化 $\ell(\beta)$；**不适用于连续型因变量**
- 分类规则: $\hat{p} \le 0.5 \Rightarrow \hat{Y}=0$; $\hat{p} > 0.5 \Rightarrow \hat{Y}=1$（阈值可按成本调整）

## 混淆矩阵
| 实际 \ 预测 | 0 | 1 |
|--|--|--|
| 0 | TN | FP |
| 1 | FN | TP |

## 指标
- TP/TN/FP/FN：真正例/真负例/假正例/假负例
- Accuracy = $\frac{TP+TN}{TP+TN+FP+FN}$
- Precision = $\frac{TP}{TP+FP}$
- Recall / TPR = $\frac{TP}{TP+FN}$
- FPR = $\frac{FP}{FP+TN}$
- **AUC**: ROC 曲线下面积
- **Lift**: 按预测概率排序后，$\text{Lift}_k = \text{Precision}_k / \text{Baseline}$

![ROC Curve](figures/roc_curve.png)

![Lift Curve](figures/lift_curve.png)

## 精准营销决策
比较促销成本与预期收益，选择预测响应概率高的客户; 阈值不一定取 0.5

# 聚类分析

## 距离度量
$$d_1(x,y) = \sum_l |x_l - y_l|,\quad d_2(x,y) = \sqrt{\sum_l (x_l - y_l)^2},\quad d_p(x,y) = \left(\sum_l |x_l - y_l|^p\right)^{1/p}$$
- $x,y \in \mathbb{R}^d$：样本向量；$l$：第 $l$ 个特征；$p$：闵可夫斯基阶数

## K-means
目标函数:
$$\min_{\{m_k\},\{c(i)\}} \sum_{k=1}^{K} \sum_{i:c(i)=k} \|x_i - m_k\|^2$$
- $K$：簇数；$c(i)$：样本 $i$ 的簇标签；$m_k$：第 $k$ 簇中心
1. 随机初始化 $K$ 个中心 $m_k$
2. 分配：$c(i)=\arg\min_k \|x_i-m_k\|^2$
3. 更新：$m_k = \frac{1}{|C_k|}\sum_{i\in C_k}x_i$
4. 重复 2–3 至收敛（**可能陷入局部最优**）

## 层次聚类
$$d(A,B) = \min_{i \in A, j \in B} d_{ij}\ \text{(Single)},\quad d(A,B) = \max_{i \in A, j \in B} d_{ij}\ \text{(Complete)}$$
- Average linkage：两簇样本间平均距离
- Agglomerative：自底向上；Divisive：自顶向下

## K 的确定
- **Elbow 法**: 簇内平方和（WCSS）随 K 增大下降，选拐点
- **Pseudo F**: $\frac{B/(K-1)}{W/(n-K)}$，越大越好；$B$：簇间平方和，$W$：簇内平方和

# 感知图

## PCA
$$Y_i = \alpha_i' X,\quad \alpha_i = e_i$$
- $e_i$：协方差矩阵 $\Sigma_X$ 的第 $i$ 大特征向量；$\lambda_i$：对应特征值
- $\text{Var}(Y_i) = \lambda_i$；$Y_i \perp Y_j$（主成分正交）
- **对测量单位敏感**，需先标准化；主成分按 $\lambda_i$ 从大到小排序

## 因子分析 FA
$$X - \mu = LF + \varepsilon$$
- $L$：载荷矩阵；$F$：潜在公因子；$\varepsilon$：特殊因子
- PCA 是线性变换/降维；FA 是生成模型

## MDS
在低维空间中表示对象，使低维距离 $d'_{ij}$ 尽可能匹配原距离 $d_{ij}$
- Classical MDS：基于内积矩阵，等价于 PCA
- Metric MDS：使用定量距离
- Non-metric MDS：仅使用距离排序

# 联合分析

## 评分式
$$\text{Pref}_{ij} = \alpha + \sum_k \beta_k \text{Attr}_{k,ij} + \varepsilon_{ij}$$
- $\text{Pref}_{ij}$：受访者 $i$ 对产品 $j$ 的评分；$\text{Attr}_{k,ij}$：第 $k$ 个属性水平（0/1 或连续）
- $pw_k$：第 $k$ 个属性的 part-worth（效用）；属性重要性:
$$\text{Importance}_k = \frac{\max(pw_k) - \min(pw_k)}{\sum_k [\max(pw_k) - \min(pw_k)]}$$
- 数据：连续评分；方法：OLS

## 选择式 CBC / MNL
$$P_i = \frac{e^{x_i'\beta}}{\sum_j e^{x_j'\beta} + 1}$$
- $x_i$：产品 $i$ 的属性向量；$\beta$：偏好系数；分母 $+1$ 表示含 outside option
- 数据：离散选择；方法：MLE

## 评分式 vs 选择式
| | 评分式 | 选择式 |
|--|--------|--------|
| 数据 | 连续评分 | 离散选择 |
| 方法 | OLS | MNL |
| 市场模拟 | 适合 | 更接近真实 |
| "不买" | 难纳入 | 易纳入 |

## ACBC
流程: BYO（自定义理想产品）→ Screening（筛选）→ Choice（选择）
- 动态调整接近受访者理想产品，提高参与度

# RFM & CLV

## RFM
| 变量 | 含义 | 方向 |
|------|------|------|
| R | 距上次购买天数 | **通常负向** |
| F | 购买频率 | 正向 |
| M | 购买金额 | 正向 |

## CLV 一般形式
$$CLV = \sum_{t=0}^{T} \frac{E[V_t]}{(1+i)^t}$$
- $V_t$：第 $t$ 期预期利润；$i$：折现率；$T$：规划期（可至 $\infty$）

## Simple Retention Model
假设每期留存率 $r$ 恒定，利润 $\pi$ 恒定:
$$CLV = \pi \cdot \frac{1+i}{1+i-r}$$
- $r$：留存率；$\pi$：每期利润；利润乘数 = $(1+i)/(1+i-r)$
- $r$ 越大或 $i$ 越小则 CLV 越高；临界获客成本应 $<$ CLV

## Migration Model
$$CLV = \left(I - \frac{P}{1+i}\right)^{-1} \pi$$
- $P$：状态转移概率矩阵；$\pi$：各状态利润向量；$I$：单位矩阵
- 适用于客户状态会动态迁移的场景

# 推荐系统

## 购物篮分析
- Support = $P(A,B)$
- Confidence = $P(B|A)$
- Lift = $\frac{P(B|A)}{P(B)} = \frac{P(A,B)}{P(A)P(B)}$
- 若 Lift > 1，说明 A、B 正相关

## Apriori 算法
1. 设定 min support，找出所有频繁项集
2. 由频繁项集生成候选规则
3. 筛选 min confidence / min lift 的规则
4. 按业务意义排序推荐

## 协同过滤 vs 内容推荐
- **协同过滤**: 基于用户–物品交互矩阵，发现相似用户或相似物品
- **内容推荐**: 基于商品特征或用户画像
- 协同过滤有冷启动和数据稀疏问题

# 机器学习综述

## 学习类型
- **监督学习**: 回归、分类（有标签）
- **无监督学习**: 聚类、降维、关联规则

## OLS
$$y = X\beta + \varepsilon,\quad \hat{\beta} = (X'X)^{-1}X'y$$
- $X$：$n\times p$ 设计矩阵；$y$：响应向量；$\hat{\beta}$：OLS 估计
- Gauss-Markov 假设下 → **BLUE**（最佳线性无偏估计）

## Bias-Variance 分解
$$E[(y - \hat{f}(x))^2] = \sigma^2 + \text{Var}(\hat{f}(x)) + \text{Bias}^2(\hat{f}(x))$$
- $\sigma^2$：不可约误差；模型越复杂 → 方差大、偏差小；反之亦然

## 内生性
若 $E[x_i \varepsilon_i] \neq 0$，OLS 不一致。解决方法：
- **工具变量 IV**：找与 $X$ 相关、与 $\varepsilon$ 无关的工具 $Z$
- **两阶段最小二乘 2SLS**：第一阶段 $X\sim Z$，第二阶段 $y\sim \hat{X}$

## 梯度下降
$$\theta_j := \theta_j - \alpha \frac{\partial J}{\partial \theta_j}$$
- $\alpha$：学习率；$J$：损失函数
- Batch GD：每次用全部样本；SGD：每次用一个样本；Mini-batch：每次用一小批
- **学习率 $\alpha$ 不用 CV 选**，靠经验/学习曲线

## 正则化
- **Ridge (L2)**：
$$\min_{\theta}\left[ \text{RSS} + \lambda \sum_j \theta_j^2 \right]$$
收缩系数，解决共线性
- **Lasso (L1)**：
$$\min_{\theta}\left[ \text{RSS} + \lambda \sum_j |\theta_j| \right]$$
可产生稀疏解，用于变量选择

## 交叉验证
K-fold: 将数据分 K 份，轮流用 K-1 份训练、1 份验证，取平均 MSE 最小的超参数

## 尺度敏感性
- **不敏感**: 决策树、随机森林
- **敏感**: K-means、KNN、PCA、SVM、神经网络

# ML 算法（一）

## 判别 vs 生成模型
- **判别**: 直接估计 $p(y|x)$，如 Logistic Regression
- **生成**: 估计 $p(x|y)$ 和 $p(y)$，如 LDA、QDA、Naïve Bayes

## LDA
假设 $x|y=k \sim N(\mu_k, \Sigma)$，共享协方差 $\Sigma$；$\phi_k = p(y=k)$
$$\delta_k(x) = x'\Sigma^{-1}\mu_k - \frac{1}{2}\mu_k'\Sigma^{-1}\mu_k + \log \phi_k$$
- $\mu_k$：第 $k$ 类均值；$\Sigma$：共享协方差；$\phi_k$：第 $k$ 类先验概率
- 决策边界为线性；MLE：$\hat{\mu}_k = \bar{x}_k$, $\hat{\Sigma} = \frac{1}{n}\sum_i (x_i - \mu_{y_i})(x_i - \mu_{y_i})'$

## QDA
假设 $x|y=k \sim N(\mu_k, \Sigma_k)$，各类协方差不同
$$\delta_k(x) = -\frac{1}{2}(x-\mu_k)'\Sigma_k^{-1}(x-\mu_k) - \frac{1}{2}\log|\Sigma_k| + \log\phi_k$$
- $\Sigma_k$：第 $k$ 类协方差；判别函数为**二次**

## Naïve Bayes
特征条件独立：
$$p(x|y) = \prod_j p(x_j|y)$$
- 预测：$\arg\max_y p(y|x) = \arg\max_y p(x|y)p(y)$
- **Laplace Smoothing**：
$$\hat{\phi}_{j|y=k} = \frac{\sum_i I\{x_j^{(i)}=1, y^{(i)}=k\} + 1}{\sum_i I\{y^{(i)}=k\} + 2}$$
- 用于避免未出现特征值导致概率为 0

## KNN
- 回归: K 个近邻的均值
- 分类: K 个近邻的多数投票
- $K=n$ 时模型非常简单 → low variance, high bias
- 受**维度灾难**影响

## 决策树
- 回归树: 最小化 RSS
- 分类树: 最小化 Gini 或 Entropy
- Gini = $\sum_k p_k(1-p_k)$
- Entropy = $-\sum_k p_k \log p_k$
- 通常先长成大树，再进行 cost-complexity pruning

## Bagging
- 从原始数据中有放回地抽取 B 个 bootstrap 样本
- 每个样本训练一棵模型，最后平均/投票
- 目的: **降低方差**

## Random Forest
Bagging + 每次分裂随机考虑特征子集 → 进一步降低树间相关性 → 更低方差

## Boosting
顺序训练弱学习器，每棵学习前面模型的残差:
$$h(x) := h(x) + \lambda h_b(x)$$
- 代表: GBDT、XGBoost、LightGBM
- 可降低偏差，但需注意过拟合

# ML 算法（二）

## SVM
- 超平面：$w'x + b = 0$；$w$：法向量；$b$：截距；margin 最大化
- Hard margin：
$$\min_w \frac{1}{2}\|w\|^2 \quad \text{s.t.}\quad y_i(w'x_i+b) \ge 1$$
- Soft margin（允许错分）：
$$\min_{w,b,\xi} \frac{1}{2}\|w\|^2 + C\sum_i \xi_i \quad \text{s.t.}\quad y_i(w'x_i+b) \ge 1-\xi_i,\ \xi_i \ge 0$$
- **核技巧**：用核函数 $K(x_i,x_j)$ 替代内积
  - 线性核：$K=x_i'x_j$；多项式核：$K=(\gamma x_i'x_j + r)^d$
  - **RBF 核**：$K(x_i,x_j)=\exp(-\gamma\|x_i-x_j\|^2)$
- 多分类：One-vs-one 或 One-vs-all

![SVM Margin](figures/SVP.png){width=15%}

## ANN
- 前向传播：
$$z^{[l]} = W^{[l]}a^{[l-1]} + b^{[l]},\quad a^{[l]} = g(z^{[l]})$$
- $W^{[l]}$：第 $l$ 层权重；$b^{[l]}$：偏置；$g$：激活函数
- 损失函数（交叉熵）：
$$J = -\frac{1}{m}\sum_{i=1}^m [y_i \log \hat{y}_i + (1-y_i)\log(1-\hat{y}_i)]$$
- 反向传播：链式法则求 $\partial J/\partial W^{[l]}$，梯度下降更新参数
- 深度学习 = 多层网络 + 大数据；黑盒、可解释性差

## CNN
- 卷积层提取局部特征
- 池化层降维
- 主要用于图像识别

## 强化学习
- 基于 MDP（马尔可夫决策过程）
- 智能体通过试错学习策略，最大化累积奖励
- 应用: 动态定价、推荐系统序列决策

# 自然语言处理

## 文本表示
- **TF-IDF**: TF = 词频 / 文档总词数；IDF = $\log(N/\text{df})$
- **Word2Vec**: 低维稠密词向量
  - CBOW: 用上下文预测中心词
  - Skip-Gram: 用中心词预测上下文
- **GloVe**: 基于全局词共现矩阵

## 语言模型
- Bigram: $P(w_1,\ldots,w_i) \approx P(w_1)\prod_{t=2}^i P(w_t|w_{t-1})$
- 解决梯度问题: GRU、LSTM

## 序列模型
- **RNN / LSTM**: 处理序列数据，捕获时序依赖
- **Transformer**: 基于 Self-attention，Encoder-Decoder，可并行
  $$\text{Attention}(Q,K,V) = \text{softmax}\left(\frac{QK'}{\sqrt{d_k}}\right)V$$
- **BERT**: 双向 Encoder，适合理解任务
- **GPT**: 单向 Decoder，适合生成任务
- 预训练 + 微调范式: 在大规模语料上预训练，再针对下游任务 fine-tune

# 判断 / 应试速记
- 评分式比选择式更适于市场模拟 → **错**（选择式更接近真实）
- RF 对测量单位非常敏感 → **错**（决策树类不敏感）
- 只知道距离排序用 Non-metric MDS → **对**
- Learning rate 需用 CV 决定 → **错**（凭经验/学习曲线）
- Maxdiff 优势是提高参与度 → **对**
- $K=n$ 时 KNN low var high bias → **对**；$K=1$ 时 low bias high variance → **对**
- 留存率影响 CLV → **对**；Lasso 可产生稀疏解 → **对**
- Laplace Smoothing 用于连续型目标 → **错**（用于未出现特征值）
- RFM 全正向影响 → **错**（R 通常负向）
- Bass 模型中 $p$ 和 $q$ 可以互换 → **错**
- PCA 对测量单位不敏感 → **错**（需标准化）
- Bagging 主要降低方差 → **对**；Boosting 主要降低偏差 → **对**
- 异方差不影响 OLS 无偏性 → **对**（影响有效性）
