#!/usr/bin/env python3
"""Charts for benchmarks/local-llm-qwen4/README.md.

Writes three static SVGs next to that page. Every number below is copied from
the page's own tables; change both together. Run: python3 _tools/benchmark_charts_qwen4.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "benchmarks" / "local-llm-qwen4"

# Chart ink (light surface).
SURFACE, INK, INK2 = "#ffffff", "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
BLUE, GRAY = "#257de0", "#a8a8a8"  # subject / context
FONT = 'system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif'


def text(x, y, s, size=13, fill=INK, anchor="start", weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{escape(s)}</text>')


def hbar(x0, y, length, h, fill):
    """Horizontal bar: square at the baseline (left), 4px round at the data end."""
    if length <= 0:
        return ""
    r = min(4, length, h / 2)
    x1 = x0 + length
    return (f'<path d="M{x0:.1f},{y:.1f} H{x1 - r:.1f} Q{x1:.1f},{y:.1f} {x1:.1f},{y + r:.1f} '
            f'V{y + h - r:.1f} Q{x1:.1f},{y + h:.1f} {x1 - r:.1f},{y + h:.1f} H{x0:.1f} Z" fill="{fill}"/>')


def svg(width, height, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}" '
            f'font-family=\'{FONT}\'>\n<title>{escape(title)}</title>\n'
            f'<rect width="{width}" height="{height}" fill="{SURFACE}"/>\n' + "\n".join(body) + "\n</svg>\n")


def panel(body, x, y, w, rows, ticks, vmax, title, fmt):
    """One small-multiple panel of horizontal bars. rows: [(y_offset, value, colour)]."""
    body.append(text(x, y - 14, title, 12, INK2))
    plot_h = rows[-1][0] + rows[-1][3] + 6
    for t in ticks:
        tx = x + w * t / vmax
        body.append(f'<line x1="{tx:.1f}" y1="{y - 4}" x2="{tx:.1f}" y2="{y + plot_h:.1f}" stroke="{GRID}" stroke-width="1"/>')
        body.append(text(tx, y + plot_h + 15, fmt["tick"](t), 11, INK2, "middle"))
    body.append(f'<line x1="{x}" y1="{y - 4}" x2="{x}" y2="{y + plot_h:.1f}" stroke="{AXIS}" stroke-width="1"/>')
    for dy, value, colour, h in rows:
        length = w * value / vmax
        body.append(hbar(x, y + dy, length, h, colour))
        body.append(text(x + length + 6, y + dy + h / 2 + 4.5, fmt["label"](value), 12, INK))


def phase1():
    models = [  # rank order of the page's leaderboard
        ("Model A", 68.0, 38 * 60 + 25, 42441),
        ("Model B", 64.0, 28 * 60 + 32, 29444),
        ("Model C", 62.0, 29 * 60 + 14, 32506),
        ("Model D", 59.0, 43 * 60 + 13, 51741),
        ("Model E", 58.0, 13 * 60 + 33, 7750),
    ]
    W, left, top, rowh, barh = 900, 150, 96, 30, 18
    title = "Phase 1: five Qwen4-35B-A3B builds on ai2fm-bench v1"
    body = [text(20, 30, title, 17, INK, weight="600"),
            text(20, 52, "Same workstation and settings, Effort = High. Models anonymised. Blue: Model E, the base we chose to train.", 13, INK2)]
    for i, (name, *_rest) in enumerate(models):
        y = top + i * rowh + barh / 2 + 4.5
        body.append(text(left - 12, y, name, 13, INK, "end", "600" if name == "Model E" else "normal"))

    def rows(idx):
        return [(i * rowh, m[idx], BLUE if m[0] == "Model E" else GRAY, barh) for i, m in enumerate(models)]

    pw, gap = 180, 64
    mmss = lambda s: f"{int(s) // 60}m {int(s) % 60:02d}s"
    panel(body, left, top, pw, rows(1), [0, 25, 50, 75, 100], 100, "Score / 100 (higher is better)",
          {"tick": lambda t: f"{t:g}", "label": lambda v: f"{v:.1f}"})
    panel(body, left + pw + gap, top, pw, rows(2), [0, 15 * 60, 30 * 60, 45 * 60], 45 * 60,
          "Wall-clock, 10 prompts (lower is better)",
          {"tick": lambda t: f"{int(t // 60)}m", "label": mmss})
    panel(body, left + 2 * (pw + gap), top, pw, rows(3), [0, 20000, 40000, 60000], 60000,
          "Thinking tokens (lower is better)",
          {"tick": lambda t: f"{int(t / 1000)}K" if t else "0", "label": lambda v: f"{v:,}"})
    H = top + len(models) * rowh + 40
    (OUT / "phase1_baselines.svg").write_text(svg(W, H, title, body))


def heldout():
    groups = [("Effort = High", (13.0, 68.0), (310.5, 88.8), (4672, 571)),
              ("Effort = Off", (23.0, 52.0), (103.4, 71.4), (0, 0))]
    W, left, top, barh, pairgap, groupgap = 900, 150, 116, 18, 2, 22
    title = "Phase 1b: held-out Execute SQL tasks E1–E5, before and after training on one public step"
    body = [text(20, 30, title, 17, INK, weight="600"),
            text(20, 52, "Model E, untrained vs. trained on one free Agent Pack page only: Execute SQL.", 13, INK2)]
    # legend
    body += [f'<rect x="20" y="68" width="12" height="12" rx="2" fill="{GRAY}"/>', text(38, 79, "Untrained", 12, INK2),
             f'<rect x="112" y="68" width="12" height="12" rx="2" fill="{BLUE}"/>', text(130, 79, "Trained (1-step LoRA)", 12, INK2)]
    offs = []
    y = 0
    for gi, g in enumerate(groups):
        offs.append(y)
        body.append(text(left - 12, top + y + barh + 4.5, g[0], 13, INK, "end"))
        y += 2 * barh + pairgap + groupgap

    def rows(k):
        r = []
        for gi, g in enumerate(groups):
            before, after = g[k]
            r += [(offs[gi], before, GRAY, barh), (offs[gi] + barh + pairgap, after, BLUE, barh)]
        return r

    pw, gap = 180, 64
    panel(body, left, top, pw, rows(1), [0, 25, 50, 75, 100], 100, "Score / 100 (higher is better)",
          {"tick": lambda t: f"{t:g}", "label": lambda v: f"{v:.1f}"})
    panel(body, left + pw + gap, top, pw, rows(2), [0, 100, 200, 300, 400], 400, "Wall-clock, 5 tasks (lower is better)",
          {"tick": lambda t: f"{int(t)}s", "label": lambda v: f"{v:.1f} s"})
    panel(body, left + 2 * (pw + gap), top, pw, rows(3), [0, 2000, 4000, 6000], 6000, "Thinking tokens (lower is better)",
          {"tick": lambda t: f"{int(t / 1000)}K" if t else "0", "label": lambda v: f"{v:,}"})
    H = top + y - groupgap + 46
    (OUT / "phase1b_heldout_execute_sql.svg").write_text(svg(W, H, title, body))


def rerun():
    prompts = [
        ("P1", "Multi-step workflow (Card, Sort, PDF)", 25, 15),
        ("P2", "FM 2026 ODBC Execute SQL, zero-shot", 15, 100),
        ("P3", "Execute SQL grammar, spec supplied", 80, 80),
        ("P4", "New Window + Save Records as PDF", 55, 55),
        ("P5", "Debug Execute SQL, FM 2025 vs. 2026", 35, 40),
        ("P6", "FileMaker 17 version-boundary trap", 45, 20),
        ("P7", "Author a .fmfn custom function", 85, 85),
        ("P8", "Repair ExecuteSQL() escaping", 80, 25),
        ("P9", "Long-context Q&A, ~16.7k tokens", 80, 80),
        ("P10", "Long-context synthesis, ~26k tokens", 80, 100),
    ]
    W, left, top, rowh, pw = 900, 330, 112, 30, 440
    title = "Phase 1b: the full 10-prompt ai2fm-bench v1, before and after the one-step training"
    body = [text(20, 30, title, 17, INK, weight="600"),
            text(20, 52, "Model E, Effort = High. Overall 58.0 → 60.0. P1, P6 and P8 cover steps and functions it was not trained on.", 13, INK2)]
    body += [f'<circle cx="26" cy="74" r="5" fill="{GRAY}"/>', text(38, 79, "Untrained", 12, INK2),
             f'<circle cx="118" cy="74" r="5" fill="{BLUE}"/>', text(130, 79, "Trained (1-step LoRA)", 12, INK2)]
    plot_h = len(prompts) * rowh
    for t in (0, 25, 50, 75, 100):
        tx = left + pw * t / 100
        body.append(f'<line x1="{tx:.1f}" y1="{top - 6}" x2="{tx:.1f}" y2="{top + plot_h:.1f}" stroke="{GRID}" stroke-width="1"/>')
        body.append(text(tx, top + plot_h + 16, f"{t}", 11, INK2, "middle"))
    body.append(text(left + pw / 2, top + plot_h + 34, "Score / 100", 12, INK2, "middle"))
    body.append(text(20, top + plot_h + 34, "One dot only: the same score before and after.", 12, INK2))
    body.append(text(left + pw + 60, top - 12, "Change", 12, INK2, "middle"))
    for i, (p, task, before, after) in enumerate(prompts):
        cy = top + i * rowh + rowh / 2
        body.append(text(20, cy + 4.5, p, 13, INK, weight="600"))
        body.append(text(56, cy + 4.5, task, 13, INK))
        xb, xa = left + pw * before / 100, left + pw * after / 100
        if before != after:
            body.append(f'<line x1="{xb:.1f}" y1="{cy:.1f}" x2="{xa:.1f}" y2="{cy:.1f}" stroke="{AXIS}" stroke-width="2" stroke-linecap="round"/>')
        body.append(f'<circle cx="{xb:.1f}" cy="{cy:.1f}" r="5" fill="{GRAY}" stroke="{SURFACE}" stroke-width="2"/>')
        body.append(f'<circle cx="{xa:.1f}" cy="{cy:.1f}" r="5" fill="{BLUE}" stroke="{SURFACE}" stroke-width="2"/>')
        d = after - before
        body.append(text(left + pw + 60, cy + 4.5, (f"+{d}" if d > 0 else f"\u2212{-d}") if d else "0", 13, INK, "middle", "600" if abs(d) >= 20 else "normal"))
    H = top + plot_h + 52
    (OUT / "phase1b_full_bench_rerun.svg").write_text(svg(W, H, title, body))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    phase1()
    heldout()
    rerun()
    print("charts written to", OUT)
