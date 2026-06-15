"""Markdown + YAML -> Typst source conversion."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Tuple

import yaml

from harness.config import SheetConfig


def parse_md_with_yaml(md_path: str | Path) -> Tuple[dict, str]:
    """Parse Markdown file with YAML front matter."""
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    if content.startswith("---"):
        parts = content.split("---", 2)
        meta = yaml.safe_load(parts[1])
        body = parts[2].strip() if len(parts) > 2 else ""
    else:
        meta = {}
        body = content

    return meta, body


# Inline math containing these LaTeX commands tends to overlap in narrow columns.
_TALL_MATH_PATTERNS = [
    r"\\frac", r"\\dfrac", r"\\sum", r"\\prod", r"\\int", r"\\oint",
    r"\\sqrt", r"\\lim", r"\\binom", r"\\substack", r"\\overset", r"\\underset",
]
_TALL_MATH_RE = re.compile("|".join(_TALL_MATH_PATTERNS))


def _parse_image_line(line: str) -> tuple[str | None, str | None, str | None]:
    """Return (alt, path, custom_width) if line is a Markdown image, else (None, None, None).

    Supports optional width attribute: ![alt](path){width=30%}
    """
    m = re.match(r"!\[(.*?)\]\((.*?)\)\s*(?:\{\s*width\s*=\s*([^}]+)\s*\})?", line.strip())
    if m:
        return m.group(1), m.group(2), m.group(3)
    return None, None, None


def md_to_typst_body(body: str, auto_block_tall_math: bool = False) -> str:
    """Convert Markdown body to Typst markup."""
    lines = body.split("\n")
    out = []
    in_table = False
    table_lines = []

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            if in_table:
                out.append(render_table(table_lines))
                table_lines = []
                in_table = False
            i += 1
            continue

        is_table_line = (
            "|" in stripped
            and (stripped.startswith("|") or stripped.endswith("|"))
            and stripped.count("|") >= 2
            and not stripped.startswith("#")
        )
        if is_table_line:
            if not in_table:
                in_table = True
            table_lines.append(stripped)
            i += 1
            continue
        elif in_table:
            out.append(render_table(table_lines))
            table_lines = []
            in_table = False

        if stripped.startswith("# "):
            title = stripped[2:].strip()
            out.append(
                f'#block(width: 100%, fill: rgb("#e8e8e8"), stroke: 0.5pt + black, inset: 2pt, radius: 2pt)['
                f'#text(weight: "bold", size: 1.15em)[{title}]]'
            )
            out.append("")
        elif stripped.startswith("## "):
            title = stripped[3:].strip()
            out.append(f"*{title}*")
        elif stripped.startswith("### "):
            title = stripped[4:].strip()
            out.append(f"**{title}**")
        elif stripped.startswith("- "):
            text = stripped[2:].strip()
            text = process_inline(text, auto_block_tall_math=auto_block_tall_math)
            out.append(f"- {text}")
        elif re.match(r"^\d+\.\s", stripped):
            text = re.sub(r"^\d+\.\s", "", stripped)
            text = process_inline(text, auto_block_tall_math=auto_block_tall_math)
            out.append(f"+ {text}")
        elif stripped.startswith("$$") and stripped.endswith("$$"):
            math = stripped[2:-2].strip()
            converted = latex_to_typst_math(math)
            out.append(f"#block(spacing: 0.32em)[#align(center)[$ {converted} $]]")
        elif stripped.startswith("!["):
            alt, path, custom_width = _parse_image_line(stripped)
            if alt is not None:
                # Look ahead for a consecutive image line (ignoring blank lines)
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                alt2, path2, _ = _parse_image_line(lines[j]) if j < len(lines) else (None, None, None)
                if alt2 is not None:
                    # Side-by-side images in a two-column grid
                    out.append('#block(spacing: 0.35em)[#grid(columns: (1fr, 1fr), gutter: 0.25cm,')
                    out.append(f'  align(center)[#image("{path}", width: 75%)],')
                    out.append(f'  align(center)[#image("{path2}", width: 75%)],')
                    out.append(')]')
                    i = j  # skip the paired image line
                else:
                    width = custom_width if custom_width else "{image_width}"
                    out.append(f'#align(center)[#image("{path}", width: {width})]')
            else:
                text = process_inline(stripped, auto_block_tall_math=auto_block_tall_math)
                out.append(text)
        else:
            text = process_inline(stripped, auto_block_tall_math=auto_block_tall_math)
            out.append(text)

        i += 1

    if in_table and table_lines:
        out.append(render_table(table_lines))

    return "\n".join(out)


def extract_balanced(text: str, start_idx: int, open_char: str = "{", close_char: str = "}"):
    """Extract balanced-brace content starting at start_idx."""
    if start_idx >= len(text) or text[start_idx] != open_char:
        return None, start_idx
    depth = 1
    i = start_idx + 1
    while i < len(text) and depth > 0:
        if text[i] == open_char:
            depth += 1
        elif text[i] == close_char:
            depth -= 1
        i += 1
    if depth != 0:
        return None, start_idx
    return text[start_idx + 1 : i - 1], i


def latex_to_typst_math(expr: str) -> str:
    """Convert LaTeX math syntax to Typst math syntax."""
    expr = re.sub(
        r"([a-zA-Z0-9])(_\{[^}]+\}|_[a-zA-Z0-9]+)?(\\[a-zA-Z]+)",
        lambda m: m.group(1) + (m.group(2) or "") + " " + m.group(3),
        expr,
    )

    greeks = {
        r"\alpha": "alpha",
        r"\beta": "beta",
        r"\gamma": "gamma",
        r"\delta": "delta",
        r"\epsilon": "epsilon",
        r"\varepsilon": "epsilon",
        r"\zeta": "zeta",
        r"\eta": "eta",
        r"\theta": "theta",
        r"\vartheta": "theta",
        r"\iota": "iota",
        r"\kappa": "kappa",
        r"\lambda": "lambda",
        r"\mu": "mu",
        r"\nu": "nu",
        r"\xi": "xi",
        r"\pi": "pi",
        r"\varpi": "pi",
        r"\rho": "rho",
        r"\sigma": "sigma",
        r"\varsigma": "sigma",
        r"\tau": "tau",
        r"\upsilon": "upsilon",
        r"\phi": "phi",
        r"\varphi": "phi",
        r"\chi": "chi",
        r"\psi": "psi",
        r"\omega": "omega",
        r"\Gamma": "Gamma",
        r"\Delta": "Delta",
        r"\Theta": "Theta",
        r"\Lambda": "Lambda",
        r"\Xi": "Xi",
        r"\Pi": "Pi",
        r"\Sigma": "Sigma",
        r"\Upsilon": "Upsilon",
        r"\Phi": "Phi",
        r"\Psi": "Psi",
        r"\Omega": "Omega",
    }
    for latex, typst in greeks.items():
        expr = expr.replace(latex, typst)

    i = 0
    while True:
        idx = expr.find(r"\text{", i)
        if idx == -1:
            break
        content, end = extract_balanced(expr, idx + len(r"\text"))
        if content is None:
            i = idx + 1
            continue
        expr = expr[:idx] + f'"{content}"' + expr[end:]
        i = idx

    i = 0
    while True:
        idx = expr.find(r"\frac{", i)
        if idx == -1:
            break
        num, end1 = extract_balanced(expr, idx + len(r"\frac"))
        if num is None:
            i = idx + 1
            continue
        den, end2 = extract_balanced(expr, end1)
        if den is None:
            i = idx + 1
            continue
        expr = expr[:idx] + f"frac({num}, {den})" + expr[end2:]
        i = idx

    i = 0
    while True:
        idx = expr.find(r"\sqrt{", i)
        if idx == -1:
            break
        arg, end = extract_balanced(expr, idx + len(r"\sqrt"))
        if arg is None:
            i = idx + 1
            continue
        expr = expr[:idx] + f"sqrt({arg})" + expr[end:]
        i = idx

    expr = re.sub(r"\\sum_{([^}]+)}\^{([^}]+)}", r"sum_(\1)^(\2)", expr)
    expr = re.sub(r"\\sum_{([^}]+)}", r"sum_(\1)", expr)
    expr = re.sub(r"\\sum", r"sum", expr)
    expr = re.sub(r"\\prod_{([^}]+)}\^{([^}]+)}", r"product_(\1)^(\2)", expr)
    expr = re.sub(r"\\prod", r"product", expr)
    expr = re.sub(r"\\int_{([^}]+)}\^{([^}]+)}", r"integral_(\1)^(\2)", expr)
    expr = re.sub(r"\\int", r"integral", expr)
    expr = re.sub(r"\\lim_{([^}]+)}", r"lim_(\1)", expr)
    expr = re.sub(r"(sum|product|integral|lim)(_[a-zA-Z0-9,\\s]+)(?=[a-zA-Z])", r"\1\2 ", expr)
    expr = re.sub(r"\\log", r"log", expr)
    expr = re.sub(r"\\ln", r"ln", expr)
    expr = re.sub(r"\\exp", r"exp", expr)
    expr = re.sub(r"\\min", r"min", expr)
    expr = re.sub(r"\\max", r"max", expr)
    expr = re.sub(r"\\arg", r"arg", expr)
    expr = re.sub(r"\\sin", r"sin", expr)
    expr = re.sub(r"\\cos", r"cos", expr)
    expr = re.sub(r"\\tan", r"tan", expr)

    expr = re.sub(r"\\hat\s*([a-zA-Z]+)", r"hat(\1)", expr)
    expr = re.sub(r"\\hat\{([^}]+)\}", r"hat(\1)", expr)
    expr = re.sub(r"\\bar\s*([a-zA-Z]+)", r"overline(\1)", expr)
    expr = re.sub(r"\\bar\{([^}]+)\}", r"overline(\1)", expr)
    expr = re.sub(r"\\vec\s*([a-zA-Z]+)", r"vec(\1)", expr)
    expr = re.sub(r"\\vec\{([^}]+)\}", r"vec(\1)", expr)
    expr = re.sub(r"\\tilde\s*([a-zA-Z]+)", r"tilde(\1)", expr)
    expr = re.sub(r"\\tilde\{([^}]+)\}", r"tilde(\1)", expr)
    expr = re.sub(r"\\dot\s*([a-zA-Z]+)", r"dot(\1)", expr)
    expr = re.sub(r"\\dot\{([^}]+)\}", r"dot(\1)", expr)
    expr = re.sub(r"\\ddot\s*([a-zA-Z]+)", r"ddot(\1)", expr)
    expr = re.sub(r"\\ddot\{([^}]+)\}", r"ddot(\1)", expr)
    expr = re.sub(r"\\mathcal\{([^}]+)\}", r"cal(\1)", expr)
    expr = re.sub(r"\\mathscr\{([^}]+)\}", r"scr(\1)", expr)
    expr = re.sub(r"\\mathbb\{([^}]+)\}", r"bb(\1)", expr)

    expr = expr.replace(r"\left(", "(")
    expr = expr.replace(r"\right)", ")")
    expr = expr.replace(r"\left[", "[")
    expr = expr.replace(r"\right]", "]")
    expr = expr.replace(r"\left\{", "{")
    expr = expr.replace(r"\right\}", "}")
    expr = expr.replace(r"\{", "{")
    expr = expr.replace(r"\}", "}")

    expr = expr.replace(r"\quad", "quad")
    expr = expr.replace(r"\qquad", "quad quad")
    expr = expr.replace(r"\;", " ")
    expr = expr.replace(r"\,", " ")
    expr = expr.replace(r"\:", " ")
    expr = expr.replace(r"\!", "")

    expr = expr.replace(r"\cdots", "dots.h")
    expr = expr.replace(r"\ldots", "dots.h")
    expr = expr.replace(r"\dots", "dots.h")
    expr = expr.replace(r"\vdots", "dots.v")
    expr = expr.replace(r"\ddots", "dots.down")

    expr = expr.replace(r"\cdot", "dot.op")
    expr = expr.replace(r"\times", "times")
    expr = expr.replace(r"\div", "div")
    expr = expr.replace(r"\pm", "plus.minus")
    expr = expr.replace(r"\mp", "minus.plus")
    expr = expr.replace(r"\leq", "<=")
    expr = expr.replace(r"\le", "<=")
    expr = expr.replace(r"\geq", ">=")
    expr = expr.replace(r"\ge", ">=")
    expr = expr.replace(r"\neq", "!=")
    expr = expr.replace(r"\ne", "!=")
    expr = expr.replace(r"\approx", "approx")
    expr = expr.replace(r"\equiv", "equiv")
    expr = expr.replace(r"\sim", "tilde.op")
    expr = expr.replace(r"\propto", "prop")
    expr = expr.replace(r"\perp", "perp")
    expr = expr.replace(r"\parallel", "parallel")
    expr = expr.replace(r"\in", "in")
    expr = expr.replace(r"\notin", "notin")
    expr = expr.replace(r"\subset", "subset")
    expr = expr.replace(r"\subseteq", "subset.eq")
    expr = expr.replace(r"\supset", "supset")
    expr = expr.replace(r"\supseteq", "supset.eq")
    expr = expr.replace(r"\cup", "union")
    expr = expr.replace(r"\cap", "sect")
    expr = expr.replace(r"\emptyset", "nothing")
    expr = expr.replace(r"\infty", "infinity")
    expr = expr.replace(r"\nabla", "nabla")
    expr = expr.replace(r"\partial", "partial")
    expr = expr.replace(r"\forall", "forall")
    expr = expr.replace(r"\exists", "exists")
    expr = expr.replace(r"\neg", "not")
    expr = expr.replace(r"\wedge", "and")
    expr = expr.replace(r"\vee", "or")
    expr = expr.replace(r"\rightarrow", "arrow.r")
    expr = expr.replace(r"\leftarrow", "arrow.l")
    expr = expr.replace(r"\Rightarrow", "arrow.r.double")
    expr = expr.replace(r"\Leftarrow", "arrow.l.double")
    expr = expr.replace(r"\mapsto", "arrow.r.bar")

    expr = re.sub(r"\\([^a-zA-Z])", r"\1", expr)

    known_keywords = [
        "frac", "sqrt", "sum", "product", "integral", "lim", "log", "ln", "exp",
        "sin", "cos", "tan", "min", "max", "arg", "hat", "overline", "vec", "tilde",
        "partial", "dot", "ddot", "cal", "scr", "bb", "alpha", "beta", "gamma",
        "delta", "epsilon", "varepsilon", "zeta", "eta", "theta", "vartheta",
        "iota", "kappa", "lambda", "mu", "nu", "xi", "pi", "varpi", "rho", "sigma",
        "varsigma", "tau", "upsilon", "phi", "varphi", "chi", "psi", "omega",
        "Gamma", "Delta", "Theta", "Lambda", "Xi", "Pi", "Sigma", "Upsilon",
        "Phi", "Psi", "Omega", "infinity", "nothing", "dots", "quad", "and", "or",
        "not", "in", "notin", "subset", "supset", "union", "sect", "prop",
        "parallel", "perp", "equiv", "approx", "arrow", "arrow.r", "arrow.l",
        "arrow.r.double", "arrow.l.double", "arrow.r.bar", "plus.minus",
        "minus.plus", "compose", "times", "div", "dot.op", "tilde.op", "mod",
        "abs", "floor", "ceil", "round", "norm",
    ]
    known_keywords.sort(key=len, reverse=True)

    protected = []
    quote_ph_idx = 0
    while True:
        start = expr.find('"', quote_ph_idx)
        if start == -1:
            break
        end = expr.find('"', start + 1)
        if end == -1:
            break
        ph = f"§Q{len(protected):04d}§"
        protected.append((ph, expr[start : end + 1]))
        expr = expr[:start] + ph + expr[end + 1 :]
        quote_ph_idx = start + len(ph)

    for i, kw in enumerate(known_keywords):
        ph = f"§{i:04d}§"
        if kw in expr:
            expr = expr.replace(kw, ph)
            protected.append((ph, kw))

    expr = re.sub(r"(?<=[a-zA-Z])(?=[a-zA-Z])", " ", expr)

    for ph, kw in protected:
        expr = expr.replace(ph, kw)

    for kw1 in known_keywords:
        for kw2 in known_keywords:
            if kw1 != kw2:
                expr = expr.replace(kw1 + kw2, kw1 + " " + kw2)

    return expr


def _math_has_tall_commands(expr: str) -> bool:
    return bool(_TALL_MATH_RE.search(expr))


def process_inline(text: str, auto_block_tall_math: bool = False) -> str:
    """Process inline markdown: code, bold, italic, inline math."""

    # Protect inline code spans so asterisks inside them are not escaped
    code_matches = []
    def protect_code(m):
        ph = f"§CODE{len(code_matches):04d}§"
        code_matches.append((ph, m.group(0)))
        return ph
    text = re.sub(r"`[^`]+`", protect_code, text)

    def convert_math(match):
        expr = match.group(1)
        converted = latex_to_typst_math(expr)
        if auto_block_tall_math and _math_has_tall_commands(expr):
            # Promote tall inline math to a block equation to avoid overlap
            return f"#block(spacing: 0.32em)[#align(center)[$ {converted} $]]"
        return f"${converted}$"

    text = re.sub(r"(?<!\$)\$\s*(.+?)\s*\$(?!\$)", convert_math, text)

    # Bold: **...** -> *...* (protect markers while escaping stray asterisks)
    bold_matches = []
    def protect_bold(m):
        ph = f"§BOLD{len(bold_matches):04d}§"
        bold_matches.append((ph, f"*{m.group(1)}*"))
        return ph
    text = re.sub(r"\*\*(.+?)\*\*", protect_bold, text)
    text = text.replace("*", r"\*")
    for ph, replacement in bold_matches:
        text = text.replace(ph, replacement)

    for ph, replacement in code_matches:
        text = text.replace(ph, replacement)

    return text


def split_table_cells(line: str) -> list[str]:
    """Split table line on | but not inside math mode ($...$)."""
    cells = []
    current = []
    in_math = False
    for ch in line:
        if ch == "$":
            in_math = not in_math
            current.append(ch)
        elif ch == "|" and not in_math:
            cells.append("".join(current))
            current = []
        else:
            current.append(ch)
    cells.append("".join(current))
    return [c.strip() for c in cells if c.strip()]


def render_table(table_lines: list[str]) -> str:
    """Convert markdown table to typst table."""
    rows = []
    for line in table_lines:
        cells = split_table_cells(line)
        if cells and all(set(c) <= set(" -:|") for c in cells):
            continue
        if cells:
            rows.append(cells)

    if not rows:
        return ""

    n_cols = max(len(r) for r in rows)
    for r in rows:
        while len(r) < n_cols:
            r.append("")

    cells_flat = []
    for r in rows:
        for c in r:
            cells_flat.append(f"[{process_inline(c)}]")

    cells_str = ", ".join(cells_flat)
    return (
        f"#table(columns: ({','.join(['1fr'] * n_cols)}), stroke: 0.25pt, inset: 0.8pt, {cells_str})"
    )


def build_typst(cfg: SheetConfig, body_typst: str, title: str | None = None) -> str:
    """Build complete Typst source file from config."""
    orientation = cfg.orientation
    flipped = "true" if orientation == "landscape" else "false"
    font_size = f"{cfg.font_size}pt"
    line_skip = f"{cfg.line_skip}em"
    margin = f"{cfg.margin}cm"
    image_width = f"{cfg.image_width}%"
    body_typst = body_typst.replace("{image_width}", image_width)

    typst_src = f"""#set page(
  paper: "a4",
  flipped: {flipped},
  margin: {margin},
  columns: {cfg.columns},
)
#set text(
  font: ("Kaiti SC", "STKaiti", "Times New Roman"),
  size: {font_size},
)
#set par(leading: {line_skip}, justify: true, spacing: 0.22em)
#set list(tight: true, spacing: 0.12em)
#show math.equation: set text(size: 0.9em)
#show raw: set text(font: ("Menlo", "Courier New", "Times New Roman"))
#show list: set block(spacing: 0.12em)
#show heading: set block(spacing: 0.18em)
#show table.cell: set text(size: {cfg.table_font_scale}em)
#show figure: set block(spacing: 0.18em)

#place(top + center, dy: -0.2cm)[
  #text(weight: "bold", size: 1.1em)[{title or cfg.title}]
]
#v(0.1cm)

{body_typst}
"""
    return typst_src
