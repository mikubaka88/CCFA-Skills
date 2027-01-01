"""One explicit result grid for editable LaTeX and a compact, aligned dot plot."""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import shutil
from decimal import Decimal
from itertools import groupby
import json
import math
import os
from pathlib import Path
import re
import tempfile


def _unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate key {key}")
        result[key] = value
    return result


def _text(value):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError("expected a nonempty single line of plain text")
    return value


def _number(value):
    if isinstance(value, bool) or not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", str(value)):
        raise ValueError(f"expected finite measured decimal, got {value!r}")
    result = Decimal(str(value))
    if not math.isfinite(float(result)) or (result and float(result) == 0):
        raise ValueError("number outside supported rendering range")
    return result


def _cell(cell, metric):
    if cell in (None, "N/A"):
        return None
    if isinstance(cell, dict):
        if set(cell) != {"value", "low", "high"} or "interval" not in metric:
            raise ValueError("interval cells require value, low, high and a named metric interval")
        center, low, high = (_number(cell[k]) for k in ("value", "low", "high"))
        if not low <= center <= high:
            raise ValueError("interval endpoints must bracket the supplied estimate")
    else:
        center = low = high = _number(cell)
    if "domain" in metric:
        left, right = map(_number, metric["domain"])
        if low < left or high > right:
            raise ValueError(f"domain clips {metric['name']}")
    return center, low, high


def validate(grid):
    """Each block is one comparison protocol. Never rank across blocks."""
    if not isinstance(grid, dict) or set(grid) - {"metrics", "blocks", "stub", "note"}:
        raise ValueError("expected metrics and blocks with optional stub and note")
    for key in ("metrics", "blocks"):
        if not isinstance(grid.get(key), list) or not grid[key]:
            raise ValueError(f"empty or invalid {key}")
    for key in ("stub", "note"):
        if key in grid:
            _text(grid[key])
    labels = set()
    for m in grid["metrics"]:
        if not isinstance(m, dict) or set(m) - {"name", "group", "direction", "domain", "interval"}:
            raise ValueError("invalid metric fields")
        for key in ("group", "interval"):
            if key in m:
                _text(m[key])
        identity = (m.get("group"), _text(m.get("name")))
        if identity in labels or m.get("direction") not in ("up", "down", "none"):
            raise ValueError(f"duplicate metric or missing direction for {identity}")
        labels.add(identity)
        if "domain" in m:
            bounds = m["domain"]
            if not isinstance(bounds, list) or len(bounds) != 2 or not _number(bounds[0]) < _number(bounds[1]):
                raise ValueError("domain requires two increasing numbers")
    names = set()
    for block in grid["blocks"]:
        if not isinstance(block, dict) or set(block) - {"name", "rank", "rows"}:
            raise ValueError("invalid protocol block")
        if _text(block.get("name")) in names or type(block.get("rank", True)) is not bool:
            raise ValueError("duplicate protocol name or invalid rank flag")
        names.add(block["name"])
        if not isinstance(block.get("rows"), list) or not block["rows"]:
            raise ValueError("empty block")
        methods = set()
        for row in block["rows"]:
            if not isinstance(row, list) or len(row) != len(grid["metrics"]) + 1:
                raise ValueError("each row needs a label and one explicit cell per metric")
            if _text(row[0]) in methods:
                raise ValueError(f"duplicate row {row[0]}")
            methods.add(row[0])
            for m, cell in zip(grid["metrics"], row[1:]):
                _cell(cell, m)
    for i, metric in enumerate(grid["metrics"], 1):
        if "interval" in metric and not any(isinstance(row[i], dict)
                                            for b in grid["blocks"] for row in b["rows"]):
            raise ValueError(f"no supplied intervals for {metric['name']}")
    return grid


def read_grid(path):
    source = Path(path).read_text(encoding="utf-8-sig")
    return validate(json.loads(source, parse_float=Decimal, object_pairs_hook=_unique))


def _ranks(block, metrics):
    ranks = []
    for col, m in enumerate(metrics, 1):
        values = {_cell(r[col], m)[0] for r in block["rows"] if r[col] not in (None, "N/A")}
        ordered = sorted(values, reverse=m["direction"] == "up")
        if not block.get("rank", True) or m["direction"] == "none" or len(values) < 2:
            ranks.append({})
        else:
            ranks.append({v: i + 1 for i, v in enumerate(ordered[:2 if len(values) > 2 else 1])})
    return ranks


def _tex(text):
    escapes = {"\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(escapes.get(c, "\\" + c if c in "$%#&{}_" else c) for c in str(text))


def _display(cell):
    if isinstance(cell, dict):
        return f"{cell['value']} [{cell['low']}, {cell['high']}]"
    return str(cell)


def _format_cell(cell, metric, ranks, style):
    bar = style == "bars" and "domain" in metric
    if cell is None or cell == "N/A":
        marker = r"\textemdash{}" if cell is None else "N/A"
        return (" & " if bar else "") + marker
    value = _cell(cell, metric)[0]
    rank = ranks.get(value)
    label = _tex(_display(cell))
    if rank:
        label = (r"\textbf{" if rank == 1 else r"\underline{") + label + "}"
        if style == "ribbon":
            label = (r"\cellcolor[HTML]{D8EEE9}" if rank == 1 else r"\cellcolor[HTML]{FBEBD8}") + label
    if bar:
        right = _number(metric["domain"][1])
        length = float(2 * value / right)
        label = (r"\makebox[2em][l]{\textcolor[HTML]{36847B}{\rule{" + f"{length:.5f}"
                 + r"em}{.43em}}} & " + label)
    return label


def latex(grid, style="ribbon"):
    """A scoped tabular fragment for placement in the author's own float."""
    validate(grid)
    if style not in ("ribbon", "ink", "bars"):
        raise ValueError("unknown table style")
    metrics = grid["metrics"]
    if style == "bars" and not any("domain" in m for m in metrics):
        raise ValueError("bars need at least one explicit zero-based domain")
    if style == "bars" and any(_number(m["domain"][0]) != 0 for m in metrics if "domain" in m):
        raise ValueError("inline bars need a zero-based domain")
    # A bar and its number get separate columns so unequal digits never move the zero.
    def columns(m):
        return 2 if style == "bars" and "domain" in m else 1

    spec = "".join(r"l@{\hspace{.35em}}r" if columns(m) == 2 else "r" for m in metrics)
    count = 1 + sum(map(columns, metrics))
    color = style != "ink"
    end = r" \\"
    rows = ["% Requires booktabs" + (" and xcolor with table support" if color else ""),
            r"\begingroup", r"\setlength{\tabcolsep}{.55em}", r"\renewcommand{\arraystretch}{1.16}",
            r"\begin{tabular}{l" + spec + "}", r"\toprule"]
    if any(m.get("group") for m in metrics):
        group_row, rules, start = [""], [], 2
        for key, members in groupby(metrics, lambda m: m.get("group", "")):
            size = sum(map(columns, members))
            group_row.append(r"\multicolumn{" + str(size) + r"}{c}{\textbf{" + _tex(key) + "}}")
            if key:
                rules.append(r"\cmidrule(lr){" + f"{start}-{start + size - 1}" + "}")
            start += size
        rows.extend([" & ".join(group_row) + end, "".join(rules)])
    arrows = {"up": r" $\uparrow$", "down": r" $\downarrow$", "none": ""}
    heads = [r"\textbf{" + _tex(grid.get("stub", "Method")) + "}"]
    for m in metrics:
        label = _tex(m["name"]) + arrows[m["direction"]]
        if "interval" in m:
            label += r" [\textit{" + _tex(m["interval"]) + "}]"
        heads.append(r"\multicolumn{2}{c}{" + label + "}" if columns(m) == 2 else label)
    rows.append(" & ".join(heads) + end)
    for block in grid["blocks"]:
        rows.append(r"\midrule")
        group = _tex(block["name"])
        if color:
            group = r"\textcolor[HTML]{145A57}{" + group + "}"
        rows.append(r"\multicolumn{" + str(count) + r"}{l}{\textbf{" + group + "}}" + end)
        ranks = _ranks(block, metrics)
        for row in block["rows"]:
            values = [_format_cell(c, m, rank, style) for c, m, rank in zip(row[1:], metrics, ranks)]
            rows.append(" & ".join([_tex(row[0]), *values]) + end)
    rows.extend([r"\bottomrule", r"\end{tabular}", r"\endgroup"])
    if grid.get("note"):
        rows.append(r"\par\smallskip{\footnotesize " + _tex(grid["note"]) + r"\par}")
    return "\n".join(rows) + "\n"


def dot_plot(grid, width_mm=183, font="serif"):
    """Use independent, labeled scales per metric, aligned to the method rows."""
    import matplotlib.pyplot as plt
    from ccfa_analysis_panels import paper_style, INK, paired_edge
    validate(grid)
    metrics, blocks = grid["metrics"], grid["blocks"]
    row_count = sum(len(b["rows"]) + 1 for b in blocks)
    labels = {"up": " ↑", "down": " ↓", "none": ""}
    width = float(width_mm) * 72 / 25.4
    if not 0 < width < math.inf:
        raise ValueError("width_mm must be positive and finite")
    height = 44 + 15 * row_count + (15 if "note" in grid else 0)
    with paper_style(font=font):
        fig = plt.figure(figsize=(width / 72, height / 72), dpi=144)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set(xlim=(0, width), ylim=(height, 0))
        ax.axis("off")
        renderer = fig.canvas.get_renderer()

        def label(x, y, value, max_width, size=8.2, color=INK, bold=True, align="left"):
            tag = ax.text(x, y, value, ha=align, va="center", color=color, fontsize=size,
                          weight="bold" if bold else "normal", parse_math=False)
            if tag.get_window_extent(renderer).width * 72 / fig.dpi > max_width:
                plt.close(fig)
                raise ValueError(f"widen the slot or shorten the label {value!r}")

        from matplotlib.font_manager import FontProperties
        prop = FontProperties(size=8.2, weight="bold")
        names = [grid.get("stub", "Method"), *(r[0] for b in blocks for r in b["rows"])]
        stub = 14 + max(renderer.get_text_width_height_descent(n, prop, False)[0]
                        for n in names) * 72 / fig.dpi
        span = (width - stub - 2) / len(metrics)
        label(5, 18, names[0], stub - 7)
        # Match the table's spanning headers. Keep intervals attached to their own columns.
        offset = 0
        def header(m):
            return " · ".join(filter(None, [m.get("group"), m.get("interval")]))
        for title, group in groupby(metrics, header):
            count = len(list(group))
            if title:
                left, right = stub + offset * span + 5, stub + (offset + count) * span - 5
                label((left + right) / 2, 6, title, right - left, size=7.4, color="#2F616C", align="center")
                ax.plot([left, right], [11.5, 11.5], lw=.55, color="#9FB6BB")
            offset += count
        scales = []
        for col, m in enumerate(metrics, 1):
            x = stub + (col - 1) * span + 5
            cells = [r[col] for b in blocks for r in b["rows"] if r[col] not in (None, "N/A")]
            values = [_cell(c, m) for c in cells]
            domain = m.get("domain")
            if not domain and values:
                domain = [min(v[1] for v in values), max(v[2] for v in values)]
            shown = [str(c["value"] if isinstance(c, dict) else c) for c in cells] + ["N/A"]
            numeric_width = max(renderer.get_text_width_height_descent(s, prop, False)[0]
                                for s in shown) * 72 / fig.dpi
            track = span - numeric_width - 20
            if track < 23:
                plt.close(fig)
                raise ValueError("widen the slot for the data columns")
            label(x, 18, m["name"] + labels[m["direction"]], span - 8, size=8.8)
            scales.append((x, track, numeric_width, domain))
            if domain:
                lo, hi = map(_number, domain)
                if lo != hi:
                    label(x, 30, str(domain[0]), track / 2, size=7.2)
                    label(x + track, 30, str(domain[1]), track / 2, size=7.2, align="right")
                else:
                    label(x + track / 2, 30, str(domain[0]), track, size=7.2, align="center")
        y = 45
        for block in blocks:
            ranks = _ranks(block, metrics)
            ax.axhspan(y - 7, y + 7, color="#E7F0EF", lw=0)
            label(5, y, block["name"], width - 10, color="#174D49")
            y += 15
            for row in block["rows"]:
                label(5, y, row[0], stub - 7)
                for cell, m, rank, (x, track, numeric_width, dom) in zip(row[1:], metrics, ranks, scales):
                    stats = _cell(cell, m)
                    tx = x + span - 10
                    if stats is None:
                        label(tx, y, "—" if cell is None else "N/A", numeric_width + 1, align="right")
                        continue
                    mid, left, right = stats
                    lo, hi = map(_number, dom)

                    def mark(v):
                        return x + track * (.5 if hi == lo else float((v - lo) / (hi - lo)))

                    winner = rank.get(mid) == 1
                    color = "#0A7166" if winner else "#385F83"
                    if lo != hi:
                        ax.plot([x, x + track], [y, y], lw=.7, color="#CCD7DE", zorder=1)
                    if isinstance(cell, dict):
                        ax.plot([mark(left), mark(right)], [y, y], lw=1.4, color=color, marker="|", ms=5)
                    ax.plot(mark(mid), y, marker="D" if winner else "o", ms=4.8, mec=paired_edge(color),
                            mfc=color if winner else "white", mew=1.1)
                    label(tx, y, str(cell["value"] if isinstance(cell, dict) else cell),
                          numeric_width + 2, color=color, bold=winner, align="right")
                y += 15
        if "note" in grid:
            label(5, y, grid["note"], width - 10, size=7.6, bold=False)
    return fig


def export(data, tex=None, plot=None, style="ribbon", width_mm=183, font="serif"):
    """Prepare both outputs before publishing either. Restore the first if the second fails."""
    grid = read_grid(data)
    if not (tex or plot):
        raise ValueError("choose --tex and/or --plot")
    with ExitStack() as stack:
        stages = {}
        for path, ext in ((tex, ".tex"), (plot, ".png")):
            if not path:
                continue
            if (path.suffix != ext or path.resolve() == Path(data).resolve() or path.is_symlink()
                    or path.exists() and not path.is_file()):
                raise ValueError(f"choose a separate regular {ext} path")
            path.parent.mkdir(parents=True, exist_ok=True)
            temp = stack.enter_context(tempfile.TemporaryDirectory(dir=path.parent))
            stages[path] = Path(temp) / path.name
        if tex:
            stages[tex].write_text(latex(grid, style), encoding="utf-8", newline="\n")
        if plot:
            from ccfa_analysis_panels import save_figure
            import matplotlib.pyplot as plt
            fig = dot_plot(grid, width_mm, font)
            try:
                save_figure(fig, stages[plot], dpi=360)
            finally:
                plt.close(fig)
        previous = {}
        try:
            for dest, staged in stages.items():
                backup = staged.with_name("previous") if dest.exists() and dest == tex and plot else None
                if backup:
                    shutil.copy2(dest, backup)
                os.replace(staged, dest)
                previous[dest] = backup
        except OSError:
            for dest, backup in previous.items():
                if backup:
                    os.replace(backup, dest)
                else:
                    dest.unlink()
            raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--tex", type=Path)
    p.add_argument("--style", choices=("ribbon", "ink", "bars"), default="ribbon")
    p.add_argument("--plot", type=Path, help="PNG path for an aligned dot plot")
    p.add_argument("--width-mm", type=float, default=183)
    p.add_argument("--font", choices=("serif", "comic"), default="serif")
    args = p.parse_args()
    try:
        export(args.data, args.tex, args.plot, args.style, args.width_mm, args.font)
    except (ValueError, OSError, ImportError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
