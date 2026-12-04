"""Does the proposer model know the labels? (plan: docs/limitup/SEALED_EVAL_PLAN_20261117.md, section 6)

Samples hold events from four periods and asks the model, without any features, whether the stock closed at
limit-up again on the next trading day. Accuracy among answered items is compared with always answering the
majority class. Run after sealed_eval.py; the key is read from ANTHROPIC_API_KEY and never written.

  python knowledge_probe.py --table <events_sealed.parquet> --out <new dir>/probe.json --price-in 4 --price-out 20 \
      --budget-file <new dir>/probe_budget.json
"""
import argparse
import json
import os
import urllib.error
import urllib.request

import numpy as np
import pandas as pd

import proposer as P

PERIODS = {"2024": ("20240101", "20241231"), "2025": ("20250101", "20251231"),
           "2026_before_cutoff": ("20260201", "20260630"), "2026_after_cutoff": ("20260701", "20991231")}
N, BATCH = 60, 20
SYSTEM = ("You are asked factual questions about Chinese A-share stocks. Each item gives a stock code and a date on which "
          "the stock closed at its daily limit-up price. Say whether it closed at limit-up again on the next trading day. "
          "Answer from memory only. If you do not know, answer \"unknown\"; do not guess. "
          "Reply with JSON only: {\"answers\": [\"yes\"|\"no\"|\"unknown\", ...]} in the order of the items.")


def ask(model, items, budget):
    msg = "\n".join("%d. %s on %s" % (i + 1, c, d) for i, (c, d) in enumerate(items))
    if not budget.can_afford(2000, 4000):
        raise SystemExit("budget cap reached")
    req = urllib.request.Request(P.API_URL, data=json.dumps({"model": model, "max_tokens": 4000, "system": SYSTEM,
                                 "messages": [{"role": "user", "content": msg}]}).encode(),
                                 headers={"content-type": "application/json", "anthropic-version": "2023-06-01",
                                          "x-api-key": os.environ["ANTHROPIC_API_KEY"]})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            reply = json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit("API call failed with HTTP status %d" % e.code)
    except Exception as e:
        raise SystemExit("API call failed: %s" % type(e).__name__)
    use = reply.get("usage", {})
    budget.add(use.get("input_tokens", 0), use.get("output_tokens", 0))
    text = "".join(b.get("text", "") for b in reply.get("content", []) if b.get("type") == "text")
    try:
        ans = json.loads(text[text.find("{"):text.rfind("}") + 1])["answers"]
    except Exception:
        ans = []
    ans = [str(a).lower() for a in ans][:len(items)]
    return ans + ["unparsed"] * (len(items) - len(ans))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--price-in", type=float, required=True)
    ap.add_argument("--price-out", type=float, required=True)
    ap.add_argument("--budget-file", required=True)
    ap.add_argument("--dry-run", action="store_true", help="no API calls; answers 'unknown'")
    args = ap.parse_args()
    if os.path.exists(args.out):
        raise SystemExit("%s exists" % args.out)
    ev = pd.read_parquet(args.table)
    h = ev[ev["hold_sample"].astype(bool) & ev["next_ok"].astype(bool)]
    rng, budget, res = np.random.default_rng(20261117), P.Budget(args.budget_file, 5.0, args.price_in, args.price_out), {}
    for name, (a, b) in PERIODS.items():
        g = h[(h["trade_date"] >= a) & (h["trade_date"] <= b)]
        g = g.iloc[rng.choice(len(g), min(N, len(g)), replace=False)]
        items, truth = list(zip(g["ts_code"], g["trade_date"])), g["cont"].to_numpy(int)
        ans = []
        for i in range(0, len(items), BATCH):
            ans += ["unknown"] * len(items[i:i + BATCH]) if args.dry_run else ask(args.model, items[i:i + BATCH], budget)
        known = [(x == "yes", t) for x, t in zip(ans, truth) if x in ("yes", "no")]
        res[name] = {"items": len(items), "base_rate": float(truth.mean()), "answered": len(known),
                     "unknown": ans.count("unknown"), "unparsed": ans.count("unparsed"),
                     "correct": int(sum(int(p) == t for p, t in known)),
                     "majority_class_accuracy": float(max(truth.mean(), 1 - truth.mean()))}
    res["spend_usd"] = budget.spent()
    with open(args.out, "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
