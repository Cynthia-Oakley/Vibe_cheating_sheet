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

# Limits

## Common limits
- $\lim_{x \to 0} \frac{\sin x}{x} = 1$
- $\lim_{x \to 0} \frac{1 - \cos x}{x^2} = \frac{1}{2}$
- $\lim_{x \to \infty} (1 + \frac{1}{x})^x = e$
- L'Hôpital: if $\frac{0}{0}$ or $\frac{\infty}{\infty}$, $\lim \frac{f}{g} = \lim \frac{f'}{g'}$

## Continuity
- $f$ continuous at $a$ if $\lim_{x \to a} f(x) = f(a)$
- Types: removable, jump, infinite, oscillatory

# Derivatives

## Definition
$$f'(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h}$$

## Basic rules
- Power: $\frac{d}{dx} x^n = n x^{n-1}$
- Product: $(fg)' = f'g + fg'$
- Quotient: $(\frac{f}{g})' = \frac{f'g - fg'}{g^2}$
- Chain: $\frac{d}{dx} f(g(x)) = f'(g(x)) \cdot g'(x)$

## Common derivatives
- $\frac{d}{dx} e^x = e^x$
- $\frac{d}{dx} \ln x = \frac{1}{x}$
- $\frac{d}{dx} \sin x = \cos x$
- $\frac{d}{dx} \cos x = -\sin x$

![Derivative diagram](figures/derivative.png){width=35%}

# Integration

## Basic integrals
- $\int x^n dx = \frac{x^{n+1}}{n+1} + C$, $n \neq -1$
- $\int e^x dx = e^x + C$
- $\int \frac{1}{x} dx = \ln|x| + C$
- $\int \sin x dx = -\cos x + C$

## Techniques
- Substitution: $u = g(x)$, $du = g'(x) dx$
- By parts: $\int u dv = uv - \int v du$
- Partial fractions for rational functions

# Series

## Common series
| Series | Formula | Convergence |
|--|--|--|
| Geometric | $\sum_{n=0}^{\infty} r^n = \frac{1}{1-r}$ | $|r| < 1$ |
| Taylor | $f(x) = \sum_{n=0}^{\infty} \frac{f^{(n)}(a)}{n!}(x-a)^n$ | radius $R$ |
| $e^x$ | $\sum_{n=0}^{\infty} \frac{x^n}{n!}$ | all $x$ |

## Tests
- Ratio test, root test, integral test, comparison test
