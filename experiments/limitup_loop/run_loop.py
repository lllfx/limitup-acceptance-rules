"""One run of the loop on the hold forecast task (plan: docs/limitup/LOOP_PLAN_20261115.md).

  python run_loop.py --table <events.parquet> --cache <dir> --out <new dir> --root R1 --proposer llm --run-id 0 \
      --model claude-opus-5-5 --price-in <USD per million input tokens> --price-out <...> --budget 200 \
      --budget-file <shared json>

Each round: the proposer sees the current exploration head and the search-window (2023) feedback of earlier
proposals, and returns proposals. Each valid proposal is fitted as head + its features and compared with the head.
The proposal with the largest positive search-window gain becomes the new head. The promotion window (2024-2025)
is never shown to the proposer; it is used for (i) the four acceptance rules on every proposal against its
parent and (ii) each rule's deployed head, tested once per new exploration head. --no-promotion (cost trial)
computes nothing on the promotion window.
"""
import argparse
import json
import os
import time

import core
import proposer as P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--root", choices=("R1", "R2"), required=True)
    ap.add_argument("--proposer", choices=("llm", "random", "planted"), required=True)
    ap.add_argument("--strength", type=int, default=0, help="planted proposer: signal strength in hundredths (0 = all null)")
    ap.add_argument("--run-id", type=int, required=True)
    ap.add_argument("--rounds", type=int, default=6)
    ap.add_argument("--per-round", type=int, default=8)
    ap.add_argument("--n-jobs", type=int, default=32)
    ap.add_argument("--no-promotion", action="store_true", help="cost trial: the promotion window is not computed")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--price-in", type=float)
    ap.add_argument("--price-out", type=float)
    ap.add_argument("--budget", type=float, default=200.0)
    ap.add_argument("--budget-file")
    ap.add_argument("--task", choices=("hold", "seal"), default="hold")
    ap.add_argument("--fit", choices=core.MODELS, default="hgb", help="model class (the LLM name is --model)")
    ap.add_argument("--smoke", action="store_true", help="synthetic tables only")
    args = ap.parse_args()
    if args.proposer == "llm" and None in (args.price_in, args.price_out, args.budget_file):
        raise SystemExit("--proposer llm needs --price-in, --price-out (official list prices) and --budget-file")
    if os.path.exists(args.out):
        raise FileExistsError(args.out)
    bench = core.Bench(args.table, args.cache, args.n_jobs, args.root, args.smoke, planted=args.proposer == "planted",
                       task=args.task, model=args.fit)
    if not args.smoke:
        import root_gate
        root_gate.verify(bench)
    os.makedirs(args.out, exist_ok=False)
    prop = P.Random(args.run_id) if args.proposer == "random" else \
        P.PlantedStream(args.strength, args.run_id) if args.proposer == "planted" else \
        P.LLM(args.model, P.Budget(args.budget_file, args.budget, args.price_in, args.price_out))
    years = core.SEARCH_YEARS + (() if args.no_promotion else core.PROMO_YEARS)
    promo = not args.no_promotion
    t0 = time.time()
    sigma0 = bench.sigma0()[0] if promo else None
    ledger = open(os.path.join(args.out, "ledger.jsonl"), "w")

    def log(rec):
        ledger.write(json.dumps(rec) + "\n")
        ledger.flush()

    log({"type": "start", "args": {k: v for k, v in vars(args).items()}, "sigma0": sigma0, "delta": core.DELTA,
         "rows": len(bench.rows), "base_features": len(bench.base), "inputs": len(bench.inputs),
         "implementation": core.model_cache_spec(args.task, args.fit)})
    head, head_keys = [], set()                       # exploration head: expressions added to the root
    deployed = {r: [] for r in core.RULES}            # each rule's deployed head
    history, spend = [], 0.0
    for rnd in range(1, args.rounds + 1):
        proposals, meta, raw = prop.propose(bench, head, history, args.per_round)
        spend += meta.get("usd", 0.0)
        log({"type": "call", "round": rnd, "meta": meta, "reply": raw[:20000], "returned": len(proposals)})
        parent = bench.losses(head, years)
        # a proposal is a duplicate only against the same head: one that lost a round may be offered again later
        seen = set()
        round_recs = []
        for i, p in enumerate(proposals):
            exprs = [f["expr"] for f in p["features"]]
            rec = {"type": "proposal", "round": rnd, "index": i, "name": p["name"], "rationale": p["rationale"],
                   "features": p["features"], "parent": list(head), "reject": bench.check(exprs, head_keys)}
            if rec["reject"] is None:
                rec["keys"] = [bench.expr_column(e)[0] for e in exprs]
                if tuple(sorted(rec["keys"])) in seen:
                    rec["reject"] = "duplicate of another proposal in this round"
            if rec["reject"] is None:
                seen.add(tuple(sorted(rec["keys"])))
                child = bench.losses(head + exprs, years)
                rec["search"] = bench.gain(parent, child, "search")
                if promo:
                    rec["promo"] = bench.gain(parent, child, "promo")
                    rec["accept"] = core.verdicts(rec["promo"], sigma0)
            round_recs.append(rec)
        valid = [r for r in round_recs if r["reject"] is None]
        best = max(valid, key=lambda r: r["search"]["mean"], default=None)
        if best is not None and best["search"]["mean"] > 0:
            best["adopted"] = True
            head = head + [f["expr"] for f in best["features"]]
            head_keys |= set(best["keys"])
            if promo:      # each rule tests the new exploration head against its own deployed head, once
                new = bench.losses(head, core.PROMO_YEARS)
                tests = {}
                for rule in core.RULES:
                    g = bench.gain(bench.losses(deployed[rule], core.PROMO_YEARS), new, "promo")
                    ok = core.verdicts(g, sigma0)[rule]
                    tests[rule] = {"accepted": ok, "mean": g["mean"], "se": g["se"], "lower95": g["lower95"],
                                   "against": list(deployed[rule])}
                    if ok:
                        deployed[rule] = list(head)
                log({"type": "head_test", "round": rnd, "head": list(head), "tests": tests})
        for r in round_recs:
            log(r)
            history.append({k: r[k] for k in ("round", "features", "reject", "keys", "search", "adopted") if k in r})
        print("round %d: %d returned, %d valid, best search gain %s, head size %d, spend %.3f USD" % (
            rnd, len(proposals), len(valid), "%+.5f (z %+.1f)" % (best["search"]["mean"], best["search"]["z"]) if best else "-",
            len(head), spend), flush=True)
    props = [h for h in history]
    summary = {"root": args.root, "proposer": args.proposer, "run_id": args.run_id, "rounds": args.rounds,
               "returned": len(props), "valid": sum(h["reject"] is None for h in props),
               "rejected": {}, "head": head, "spend_usd": spend, "seconds": time.time() - t0, "sigma0": sigma0}
    for h in props:
        if h["reject"]:
            summary["rejected"][h["reject"].split(":")[0]] = summary["rejected"].get(h["reject"].split(":")[0], 0) + 1
    if promo:
        root_l = bench.losses([], core.PROMO_YEARS)
        summary["deployed"] = {r: {"features": deployed[r],
                                   "promo_gain_over_root": bench.gain(root_l, bench.losses(deployed[r], core.PROMO_YEARS), "promo")["mean"]}
                               for r in core.RULES}
    log({"type": "summary", **summary})
    with open(os.path.join(args.out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
