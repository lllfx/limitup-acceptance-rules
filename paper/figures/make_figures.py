"""Figures drawn from archived summaries (no model is fitted, no event data is read).

  python make_figures.py            # writes overview.pdf/.png and detection.pdf/.png next to this file

detection.*  reads docs/limitup/data_audit/known_truth_002_final_20261118/calibration_summary.json
overview.*   is a schematic; its dates are the registered windows.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
KT = os.path.join(HERE, "..", "..", "docs", "limitup", "data_audit", "known_truth_002_final_20261118",
                  "calibration_summary.json")
for d in ("/usr/share/fonts/opentype/linux-libertine", "/usr/share/texlive/texmf-dist/fonts/opentype/public/libertine"):
    for f in ("LinBiolinum_R.otf", "LinBiolinum_RB.otf", "LinBiolinum_RI.otf"):     # the ACM template's sans face
        if os.path.exists(os.path.join(d, f)):                                       # (apt: fonts-linuxlibertine)
            font_manager.fontManager.addfont(os.path.join(d, f))
HAVE = any(f.name == "Linux Biolinum O" for f in font_manager.fontManager.ttflist)
plt.rcParams.update({"font.family": "Linux Biolinum O" if HAVE else "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6})
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#dddcd6"
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"       # validated together (all pairs, light surface)


def detection():
    r = json.load(open(KT))
    rules = [("naive", "positive gain (naive)", AQUA, "^"), ("ttest", "day-level t-test", ORANGE, "s"),
             ("F", "noise-calibrated (F)", BLUE, "o")]
    groups = ["noise_null", "planted_05", "planted_10", "planted_15", "planted_20", "planted_30"]
    fig, axes = plt.subplots(1, 2, figsize=(3.35, 1.95), sharey=True)
    for ax, root, name in zip(axes, ("R1", "R2"), ("R1: generic factors", "R2: hand-built model")):
        g = r[root]["groups"]
        x = [1000 * g[k]["true_gain_estimate"] for k in groups]
        line = 1000 * r[root]["meta"]["threshold_F"]
        ax.axvline(line, color=MUTED, lw=0.6, ls=(0, (2, 2)), zorder=1)
        ax.text(line + 0.12, 50, "F's line", color=MUTED, fontsize=6.5, rotation=90, va="center")
        for key, label, color, marker in rules:
            y = [100 * g[k]["accepted"][key] / g[k]["n"] for k in groups]
            ax.plot(x, y, color=color, lw=1.4, marker=marker, ms=4, mec="white", mew=0.6, label=label, zorder=3,
                    clip_on=False)
        ax.set_title(name, fontsize=8, color=INK, pad=3)
        ax.set_xlim(-0.3, 6.8)
        ax.set_ylim(0, 100)
        ax.set_xticks([0, 2, 4, 6])
        ax.set_yticks([0, 50, 100])
        ax.grid(axis="y", color=GRID, lw=0.5)
        ax.tick_params(length=2, width=0.5, colors=MUTED, labelsize=7)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("edits accepted (%)", color=MUTED, fontsize=7.5)
    fig.supxlabel("measured gain of the planted edit (log loss × 10⁻³)", fontsize=7.5, color=MUTED, y=0.135)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=7, handlelength=1.6, columnspacing=1.0,
               bbox_to_anchor=(0.53, -0.03))
    fig.subplots_adjust(left=0.13, right=0.985, top=0.9, bottom=0.31, wspace=0.12)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(HERE, "detection." + ext), dpi=300)
    plt.close(fig)


def box(ax, x, y, w, h, title, sub, face="#ffffff", edge=MUTED):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc=face, ec=edge, lw=0.7))
    ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center", fontsize=8, color=INK, fontweight="bold")
    ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=7, color=MUTED, linespacing=1.05)


def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.7, color=MUTED,
                                                                  shrinkA=0, shrinkB=0, mutation_scale=7))


def overview():
    fig, ax = plt.subplots(figsize=(7.0, 1.7))
    ax.set_xlim(0, 14)
    ax.set_ylim(0.3, 3.75)
    ax.axis("off")
    # timeline: the four windows
    spans = [(0.0, 3.6, "#eeeeea", "Training", "expanding, from March 2020"),
             (3.7, 2.9, "#d6e6f8", "Search window: 2023", "gains go back to the proposer"),
             (6.7, 3.6, "#fbe1d6", "Promotion window: 2024–2025", "never shown; the rules decide here"),
             (10.4, 3.6, "#d3f0e5", "Sealed: Feb–Nov 2026", "plan frozen first; scored once")]
    for x, w, c, t, s in spans:
        ax.add_patch(FancyBboxPatch((x, 2.95), w, 0.78, boxstyle="round,pad=0,rounding_size=0.05", fc=c, ec="none"))
        ax.text(x + w / 2, 3.50, t, ha="center", va="center", fontsize=8, color=INK, fontweight="bold")
        ax.text(x + w / 2, 3.15, s, ha="center", va="center", fontsize=7, color=MUTED)
    cut = 10.4 + 3.6 * 5 / 9.4                      # 1 July 2026 inside 1 February to 13 November
    ax.plot([cut, cut], [2.72, 2.95], color=INK, lw=0.8)
    ax.text(cut - 0.08, 2.72, "proposer's training cutoff (July)", ha="right", va="center", fontsize=7, color=INK)
    # the loop
    y, h = 1.2, 1.12
    box(ax, 0.0, y, 2.0, h, "Proposer", "language model,\nor random templates")
    box(ax, 2.4, y, 2.25, h, "8 proposals a round", "expressions in a\nwhitelisted language")
    box(ax, 5.0, y, 2.1, h, "Refit and score", "5 seeds; gain on\nthe search window", face="#d6e6f8", edge=BLUE)
    box(ax, 7.55, y, 2.55, h, "Four acceptance rules", "new head against each\nrule's deployed model", face="#fbe1d6",
        edge=ORANGE)
    box(ax, 10.55, y, 3.45, h, "Deployed model per rule", "gain on sealed data,\nrun by run", face="#d3f0e5",
        edge=AQUA)
    for x0, x1 in ((2.0, 2.4), (4.65, 5.0), (7.1, 7.55), (10.1, 10.55)):
        arrow(ax, x0, y + h / 2, x1, y + h / 2)
    # feedback: the best search gain joins the head and is shown to the proposer
    ax.plot([6.05, 6.05, 1.0], [y, 0.78, 0.78], color=MUTED, lw=0.7)
    arrow(ax, 1.0, 0.78, 1.0, y)
    ax.text(3.52, 0.6, "best proposal joins the exploration head; search gains return as feedback (6 rounds)",
            ha="center", va="top", fontsize=7, color=MUTED)
    ax.text(8.82, 1.08, "F  ·  t-test  ·  sign  ·  naive", ha="center", va="top", fontsize=7, color=MUTED)
    # which window each stage reads
    for x in (5.8, 8.82, 13.1):
        ax.plot([x, x], [y + h, 2.95], color=MUTED, lw=0.5, ls=(0, (1, 2)))
    fig.subplots_adjust(left=0.005, right=0.995, top=0.99, bottom=0.01)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(HERE, "overview." + ext), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    detection()
    overview()
