"""Reproduce manuscript checks/figure from archived outputs; never fit or query a model.

Run from any directory: python paper/tools/review_limitup.py
Requires matplotlib for the figure. Reads only committed ledgers, summaries and sealed JSON.
"""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json


REPO = Path(__file__).resolve().parents[2]
ARCHIVE = REPO / "docs/limitup/data_audit"
OUT = ARCHIVE / "manuscript_review_001_20261117"
FIG = REPO / "paper/figures"
RULES = ("F", "naive", "ttest", "sign")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    inputs = {}

    def read(path):
        content = path.read_bytes()
        inputs[str(path.relative_to(REPO))] = hashlib.sha256(content).hexdigest()
        return content.decode()

    sealed_path = ARCHIVE / "sealed_eval_001_20261117/sealed_eval_001/sealed_eval.json"
    sealed = json.loads(read(sealed_path))
    assert len(sealed["runs"]) == 40
    groups, paths, selected_rows = {}, {}, []
    for stage, root in (("B", "R1"), ("C", "R2")):
        for proposer in ("llm", "random"):
            counts, rounds, moves, first_heads = Counter(), Counter(), {}, []
            for run_id in range(10):
                name = f"loop_{root}_{proposer}_{run_id}"
                run_dir = ARCHIVE / f"loop_{stage}_001_20261117" / name
                ledger = [json.loads(line) for line in read(run_dir / "ledger.jsonl").splitlines()]
                summary = json.loads(read(run_dir / "summary.json"))
                heads = next(r for r in sealed["runs"] if r["run"] == name)["heads"]
                accepted_heads = []
                for row in ledger:
                    if row["type"] == "proposal" and row.get("promo") is not None:
                        counts["valid"] += 1
                        counts.update(k for k, v in row["accept"].items() if v)
                        if row["accept"]["F"]:
                            rounds[row["round"]] += 1
                            selected_rows.append({"run": name, "round": row["round"],
                                                  "index": row["index"], "name": row["name"],
                                                  "features": row["features"], "promo": row["promo"]})
                    if row["type"] == "head_test":
                        if row["round"] == 1:
                            first_heads.append({"run": name, "head": row["head"], "test": row["tests"]["F"]})
                        if row["tests"]["F"]["accepted"]:
                            test = row["tests"]["F"]
                            assert test["against"] != row["head"]
                            accepted_heads.append({"round": row["round"], "head": row["head"], "test": test})
                moves[name] = [r["round"] for r in accepted_heads]
                paths[name] = accepted_heads
                for rule in RULES:
                    assert heads[rule]["moved"] == bool(summary["deployed"][rule]["features"])
                    assert heads[rule]["promo_gain"] == summary["deployed"][rule]["promo_gain_over_root"]
            groups[f"{root}/{proposer}"] = {
                "proposal_counts": dict(counts), "F_accepted_proposals_by_round": dict(sorted(rounds.items())),
                "F_deployment_rounds": moves,
                "F_move_count_distribution": dict(sorted(Counter(map(len, moves.values())).items())),
                "first_round_heads": first_heads,
            }

    assert groups["R1/llm"]["proposal_counts"]["F"] == 17
    assert groups["R1/llm"]["F_accepted_proposals_by_round"] == {1: 11, 2: 4, 3: 2}
    assert groups["R1/llm"]["F_move_count_distribution"] == {0: 2, 1: 7, 2: 1}
    assert sum(v["proposal_counts"]["valid"] for v in groups.values()) == 1672
    assert sealed["pooled"]["R2/llm/naive/all_runs"]["sealed"]["full"]["lower95"] < 0

    # All 40 runs x four deployed rules; exploration heads have no promotion gain.
    # No filtering by movement, significance or sealed outcome; coincident points remain coincident.
    rows = []
    for run in sealed["runs"]:
        for rule in RULES:
            head = run["heads"][rule]
            full, strict = head["sealed"]["full"], head["sealed"]["post_cutoff"]
            rows.append({"run": run["run"], "root": run["root"], "proposer": run["proposer"],
                         "rule": rule, "moved": head["moved"], "features": head["features"],
                         "promotion_gain": head["promo_gain"], "sealed_gain": full["mean"],
                         "sealed_se": full["se"], "sealed_z": full["z"],
                         "sealed_lower95": full["lower95"], "strict_gain": strict["mean"]})
    assert len(rows) == 160
    with (FIG / "promotion_sealed.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (OUT / "ledger_checks.json").write_text(json.dumps({
        "scope": "Read-only accounting of archived results; no refits, model calls or new selection.",
        "groups": groups, "F_deployment_tests": paths, "F_accepted_proposals": selected_rows,
        "sealed_R2_llm_naive_full": sealed["pooled"]["R2/llm/naive/all_runs"],
        "input_sha256": inputs,
    }, indent=2) + "\n")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MultipleLocator, FormatStrFormatter

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8,
                         "axes.titlesize": 9, "axes.labelsize": 9,
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    colors = {"F": "#0072B2", "naive": "#D55E00", "ttest": "#009E73", "sign": "#CC79A7"}
    markers = {"F": "o", "naive": "s", "ttest": "^", "sign": "x"}
    labels = {"F": "F", "naive": "Naive", "ttest": "t-test", "sign": "Sign"}
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 4.65))
    for i, root in enumerate(("R1", "R2")):
        for j, proposer in enumerate(("llm", "random")):
            ax = axes[i, j]
            sub = [r for r in rows if r["root"] == root and r["proposer"] == proposer]
            # Within each root both panels use identical limits, units and aspect.
            limits = (-0.001, 0.0165) if root == "R1" else (-0.001, 0.012)
            ax.plot(limits, limits, color="0.55", linestyle="--", linewidth=0.8, zorder=1)
            ax.axhline(0, color="0.8", linewidth=0.6, zorder=0)
            ax.axvline(0, color="0.8", linewidth=0.6, zorder=0)
            for rule in RULES:
                pts = [r for r in sub if r["rule"] == rule]
                ax.scatter([r["promotion_gain"] for r in pts], [r["sealed_gain"] for r in pts],
                           color=colors[rule], marker=markers[rule], s=24, alpha=0.75,
                           linewidths=0.7, zorder=3)
            # Explicitly account for overlaps, without moving points or adding artificial jitter.
            unmoved = sum(not r["moved"] for r in sub)
            ax.text(.97, .06, f"Unmoved: {unmoved}/40", ha="right", transform=ax.transAxes,
                    fontsize=7, color="0.25")
            ax.set_title(f"{root} / {'LLM' if proposer == 'llm' else 'random'}")
            ax.set_xlim(limits)
            # Guard against future source changes being clipped rather than silently dropping observations.
            assert all(limits[0] <= r[k] <= limits[1] for r in sub for k in ("promotion_gain", "sealed_gain"))
            ax.set_ylim(limits)
            ax.xaxis.set_major_locator(MultipleLocator(0.005))
            ax.yaxis.set_major_locator(MultipleLocator(0.005))
            ax.xaxis.set_major_formatter(FormatStrFormatter("%.3f"))
            ax.yaxis.set_major_formatter(FormatStrFormatter("%.3f"))
            ax.spines[["top", "right"]].set_visible(False)
    fig.supxlabel("Promotion-window log-loss reduction (2024–2025)", y=.04)
    fig.supylabel("Sealed-window log-loss reduction (Feb–Nov 2026)", x=.01)
    legend = [Line2D([0], [0], color=colors[r], marker=markers[r], linestyle="None",
                     markersize=5, label=labels[r]) for r in RULES]
    legend.append(Line2D([0], [0], color="0.55", linestyle="--", linewidth=.8, label="Equal gain"))
    fig.legend(handles=legend, loc="upper center", ncol=5, frameon=False, bbox_to_anchor=(.53, 1.01))
    fig.subplots_adjust(left=.12, right=.99, top=.88, bottom=.17, hspace=.45, wspace=.24)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(FIG / f"promotion_sealed.{ext}", dpi=220,
                    metadata={"Creator": "review_limitup.py"} if ext == "pdf" else None)
    plt.close(fig)
    (OUT / "CHECKS.md").write_text(
        "# 初稿数字核对\n\n"
        "只读 Git 中的 40 份真实账本、汇总和已完成的封存评价 JSON；未读取原始行情，未拟合模型，未调用 API。\n\n"
        "- 1,672 个有效提议；四组接受数与初稿表格一致。\n"
        "- R1 语言模型：F 接受提议按第 1–6 轮为 **11、4、2、0、0、0**。\n"
        "- R1 语言模型：F 部署头前移次数分布为 **0 次：2 个运行；1 次：7 个；2 次：1 个**。\n"
        "- `loop_R1_llm_7` 在第 4、6 轮分别前移；第二次是对已部署头的检验，增益 0.0025244206791810186，"
        "SE 0.0005673425731054619，下界 0.0015911421464225336，大于接受线 0.001064348235332922。\n"
        "- R1 随机对照：0 次：4 个运行；1 次：5 个；2 次：1 个（`loop_R1_random_3` 第 1、4 轮）。\n"
        "- 第 3、6 号语言模型运行第一轮：增益 0.006348405957174816，SE 0.004968005756909254。"
        "第 0 号的排名组合为 0.011148100966768725，SE 0.0015208126782422337；两者并非受控的单因素比较。\n"
        "- R2 语言模型朴素规则全窗下界 **−0.000008974930159877425**，必须保留负号。\n"
        "- 散点图纳入 40 个运行 × 4 条规则的全部 160 个部署头；未前移者仍保留在原点，重合点不抖动。"
        "图只是既有结果的描述性展示，不新增终点或判定。\n\n"
        "详细数字、部署路径和输入 SHA256 在 `ledger_checks.json`；图源数据在 `paper/figures/promotion_sealed.csv`。\n"
    )


if __name__ == "__main__":
    main()
