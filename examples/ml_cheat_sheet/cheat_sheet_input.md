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
  auto_block_tall_math: true
  hooks:
    - page_count
    - formula_overlap
    - image_text_overlap
    - table_overflow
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
    columns_max: 4
---

# Supervised Learning

## Regression
- Linear: $\hat{y} = \beta_0 + \beta^T x$
- Loss: $MSE = \frac{1}{n} \sum_{i=1}^{n} (y_i - \hat{y}_i)^2$
- Closed form: $\hat{\beta} = (X^T X)^{-1} X^T y$

## Classification
- Logistic: $P(Y=1|X) = \frac{1}{1 + e^{-\beta^T X}}$
- Loss: cross-entropy $-\sum y \log \hat{y}$
- Confusion matrix: TP, FP, TN, FN

| Actual \ Pred | 0 | 1 |
|--|--|--|
| 0 | TN | FP |
| 1 | FN | TP |

- Accuracy = $\frac{TP+TN}{TP+TN+FP+FN}$
- Precision = $\frac{TP}{TP+FP}$
- Recall = $\frac{TP}{TP+FN}$

# Unsupervised Learning

## K-Means
1. Initialize $K$ centroids
2. Assign each point to nearest centroid
3. Update centroids as cluster means
4. Repeat until convergence

## PCA
- Find directions of maximum variance
- Project data onto top-$k$ eigenvectors of covariance matrix

# Model Evaluation

## Bias-Variance tradeoff
$$E[(y - \hat{f}(x))^2] = \text{Bias}^2 + \text{Variance} + \text{Noise}$$

## Regularization
- L1 (Lasso): $\lambda \sum |\beta_j|$
- L2 (Ridge): $\lambda \sum \beta_j^2$
- L1 encourages sparse weights

## Validation
- Train / validation / test split
- $k$-fold cross-validation
- Avoid data leakage

![Bias-variance diagram](figures/bias_variance.png){width=40%}

# Neural Networks

## Perceptron
$$z = \sum_j w_j x_j + b, \quad a = \sigma(z)$$

## Backpropagation
- Compute gradients of loss w.r.t. each parameter
- Update weights with gradient descent

## Common activations
- ReLU: $\max(0, z)$
- Sigmoid: $\frac{1}{1 + e^{-z}}$
- Tanh: $\frac{e^z - e^{-z}}{e^z + e^{-z}}$
