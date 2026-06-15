# Examples

This directory contains demo cheat sheets. They show how to use the generator with formulas, tables, images, and YAML configuration.

## Running an example

```bash
cd examples/calculus_cheat_sheet
python -m harness.cli cheat_sheet_input.md cheat_sheet.pdf
```

> Note: examples may reference images in `figures/`. If the image files do not exist, Typst will report a file-not-found error. To see the full layout features, add your own PNG diagrams or remove the `![...](...)` lines.

## Available examples

- `calculus_cheat_sheet/` – limits, derivatives, integrals, series (course-agnostic)
- `ml_cheat_sheet/` – supervised/unsupervised learning, evaluation, neural networks (course-agnostic)
- `marketing_quantitative_cheat_sheet/` – a real course cheat sheet covering SQL, Bass diffusion, logistic regression, clustering, conjoint analysis, RFM & CLV, recommendation systems, machine learning, and NLP

### About `marketing_quantitative_cheat_sheet`

This example is included with the author's permission. The content was personally compiled from lecture materials and does not contain private personal information. It demonstrates a realistic, dense 2-page cheat sheet with:

- 11 topic sections
- Multi-line equations and tables
- Side-by-side ROC / Lift curves
- Per-image width overrides (`{width=30%}`, `{width=15%}`)

```bash
cd examples/marketing_quantitative_cheat_sheet
python -m harness.cli cheat_sheet_input.md cheat_sheet.pdf
```

You can also view the pre-rendered outputs directly:

- [`cheat_sheet.pdf`](marketing_quantitative_cheat_sheet/cheat_sheet.pdf)
- [`cheat_sheet_p1.png`](marketing_quantitative_cheat_sheet/cheat_sheet_p1.png)
- [`cheat_sheet_p2.png`](marketing_quantitative_cheat_sheet/cheat_sheet_p2.png)
