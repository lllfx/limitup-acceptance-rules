"""Independent check of the loop runs. Reads results; never writes into a run directory and never calls the proposer.

Level 1 (ledgers only, runs anywhere):
  python audit_loop.py --runs <dir with run directories> [<dir> ...]
  Replays every ledger: round and proposal counts, the adoption rule, the four verdicts from the stored
  statistics, each rule's deployed head, the summary, the spend.

Level 2 (needs the frozen table and the loss cache of that stage):
  ... --table <events.parquet> --cache <loop_cache>
  Recomputes every stored gain from the cached per-event losses with separately written code (pandas daily
  aggregation, a second HAC implementation), checks the sample, the train/test split and sigma0.

Level 3 (refits; minutes per proposal):
  ... --table ... --cache ... --refit 12
  For a seeded random sample of proposals, rebuilds the features with a pandas evaluator, refits the five seeds
  from scratch and compares the per-event losses with the cache.

Levels 2 and 3 read the promotion window again but select nothing: they only compare with stored numbers.
Exit code 0 only if every check passes.
"""
import argparse
import ast
import glob
import json
import os
import sys

import numpy as np

DELTA, FIRST_TRAIN, HARD_END = 0.0005, "20200301", "20251231"
SEARCH, PROMO = (2023,), (2024, 2025)
RULES = ("F", "naive", "ttest", "sign")
FAIL, NOTE = [], []
TASK, FIT = "hold", "hgb"
LEGACY = True       # stages A-C wrote their caches with sorted keys; pass --ordered-ids for later runs
SMOKE = bool(os.environ.get("AUDIT_SMOKE"))      # synthetic tables only


def bad(run, msg):
    FAIL.append("%s: %s" % (run, msg))


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def verdict(g, s0):
    return {"F": g["lower95"] > DELTA + 2 * s0, "naive": g["mean"] > 0, "ttest": g["t_iid"] > 1.645, "sign": g["sign_p"] < 0.05}


# ---------------------------------------------------------------- level 1
def replay(path):
    run = os.path.basename(os.path.dirname(path))
    recs = [json.loads(x) for x in open(path)]
    start = recs[0]
    summ = recs[-1] if recs[-1]["type"] == "summary" else None
    if start["type"] != "start" or summ is None:
        return bad(run, "ledger has no start or no summary record (incomplete run)")
    a, s0 = start["args"], start["sigma0"]
    promo = not a["no_promotion"]
    if start["delta"] != DELTA:
        bad(run, "delta %s" % start["delta"])
    calls = [r for r in recs if r["type"] == "call"]
    props = [r for r in recs if r["type"] == "proposal"]
    tests = {r["round"]: r for r in recs if r["type"] == "head_test"}
    if len(calls) != a["rounds"]:
        bad(run, "%d proposer calls for %d rounds" % (len(calls), a["rounds"]))
    head, deployed, spend = [], {r: [] for r in RULES}, 0.0
    for c in calls:
        rnd = c["round"]
        spend += c["meta"].get("usd", 0.0)
        ps = [p for p in props if p["round"] == rnd]
        if len(ps) != c["returned"] or len(ps) > a["per_round"]:
            bad(run, "round %d: %d proposal records, %d returned, limit %d" % (rnd, len(ps), c["returned"], a["per_round"]))
        if a["proposer"] == "llm":
            m = c["meta"]
            want = (m["input_tokens"] * a["price_in"] + m["output_tokens"] * a["price_out"]) / 1e6
            if not close(m["usd"], want):
                bad(run, "round %d: cost %.6f differs from tokens x price %.6f" % (rnd, m["usd"], want))
            if m.get("model") and not str(m["model"]).startswith(a["model"]):
                bad(run, "round %d: answered by model %s" % (rnd, m["model"]))
        valid = []
        for p in ps:
            if p["parent"] != head:
                bad(run, "round %d proposal %d: parent is not the exploration head" % (rnd, p["index"]))
            if p["reject"] is not None:
                if "search" in p or "promo" in p:
                    bad(run, "round %d proposal %d: rejected but evaluated" % (rnd, p["index"]))
                continue
            valid.append(p)
            if not 1 <= len(p["features"]) <= 3:
                bad(run, "round %d proposal %d: %d features" % (rnd, p["index"], len(p["features"])))
            for w in ("search",) + (("promo",) if promo else ()):
                g = p[w]
                if not close(g["lower95"], g["mean"] - 1.645 * g["se"]) or (g["se"] > 0 and not close(g["z"], g["mean"] / g["se"], 1e-7)):
                    bad(run, "round %d proposal %d: %s statistics are not self-consistent" % (rnd, p["index"], w))
            if promo and p["accept"] != verdict(p["promo"], s0):
                bad(run, "round %d proposal %d: stored verdicts differ from the rules" % (rnd, p["index"]))
            if not promo and ("promo" in p or "accept" in p):
                bad(run, "round %d proposal %d: promotion results in a --no-promotion run" % (rnd, p["index"]))
        keys = [tuple(sorted(p["keys"])) for p in valid]
        if len(set(keys)) != len(keys) and a.get("rounds") and "duplicate of another proposal in this round" in open(path).read():
            bad(run, "round %d: duplicate proposals evaluated" % rnd)
        best = max(valid, key=lambda p: p["search"]["mean"], default=None)
        adopt = best if best is not None and best["search"]["mean"] > 0 else None
        flagged = [p for p in ps if p.get("adopted")]
        if (adopt is None) != (not flagged) or (adopt is not None and flagged != [adopt]):
            bad(run, "round %d: adopted proposal is not the one with the largest positive search gain" % rnd)
        if adopt is not None:
            head = head + [f["expr"] for f in adopt["features"]]
            if promo:
                t = tests.get(rnd)
                if t is None or t["head"] != head:
                    bad(run, "round %d: head test missing or for another head" % rnd)
                    continue
                for rule in RULES:
                    x = t["tests"][rule]
                    if x["against"] != deployed[rule]:
                        bad(run, "round %d rule %s: tested against a head that is not the deployed one" % (rnd, rule))
                    want = {"F": x["lower95"] > DELTA + 2 * s0, "naive": x["mean"] > 0}.get(rule, x["accepted"])
                    if x["accepted"] != want or not close(x["lower95"], x["mean"] - 1.645 * x["se"]):
                        bad(run, "round %d rule %s: stored acceptance differs from the rule" % (rnd, rule))
                    if x["accepted"]:
                        deployed[rule] = list(head)
        elif rnd in tests:
            bad(run, "round %d: head test without an adoption" % rnd)
    if summ["head"] != head:
        bad(run, "summary head differs from the replayed head")
    if summ["returned"] != len(props) or summ["valid"] != sum(p["reject"] is None for p in props):
        bad(run, "summary counts differ from the ledger")
    if not close(summ["spend_usd"], spend):
        bad(run, "summary spend %.6f differs from the calls %.6f" % (summ["spend_usd"], spend))
    if promo:
        for rule in RULES:
            if summ["deployed"][rule]["features"] != deployed[rule]:
                bad(run, "rule %s: summary deployed head differs from the replay" % rule)
            if not deployed[rule] and summ["deployed"][rule]["promo_gain_over_root"] != 0.0:
                bad(run, "rule %s: non-zero gain for a deployed head at the root" % rule)
    return {"run": run, "root": a["root"], "proposer": a["proposer"], "promo": promo, "sigma0": s0, "props": props,
            "tests": tests, "deployed": deployed, "summary": summ, "spend": spend, "valid": summ["valid"]}


# ---------------------------------------------------------------- level 2
def hac2(x):
    """Second implementation of the prewhitened HAC standard error (AR(1), Bartlett 10)."""
    x = np.asarray(x, float)
    c = x - x.mean()
    den = sum(v * v for v in c[:-1])
    phi = min(0.97, max(-0.97, sum(a * b for a, b in zip(c[:-1], c[1:])) / den)) if den > 1e-24 else 0.0
    u = np.array([c[i] - phi * c[i - 1] for i in range(1, len(c))])
    u = u - u.mean()
    m = len(u)
    v = float(np.dot(u, u))
    for k in range(1, 11):
        v += 2.0 * (1.0 - k / 11.0) * float(np.dot(u[:m - k], u[k:]))
    return float(x.mean()), float(np.sqrt(max(v, 0.0) / (m * (m - 1))) / (1.0 - phi))


class Data:
    """The frozen table read with pandas only; sample and split written out again from the plan."""

    def __init__(self, table):
        import pandas as pd
        self.pd = pd
        ev = pd.read_parquet(table).sort_values(["trade_date", "ts_code"]).reset_index(drop=True)
        if ev["trade_date"].max() > HARD_END:
            bad("table", "holds days after %s" % HARD_END)
        self.ev = ev
        self.label = "cont" if TASK == "hold" else "sealed"
        self.hold = ev[ev["hold_sample"].astype(bool) & ev["next_ok"].astype(bool)] if TASK == "hold" else ev[ev["sealed"].notna()]
        self.days = {w: sorted(ev.loc[ev["year"].isin(ys), "trade_date"].unique()) for w, ys in (("search", SEARCH), ("promo", PROMO))}
        self.test, self.train = {}, {}
        for Y in SEARCH + PROMO:
            h = self.hold
            self.test[Y] = h[h["year"] == Y]
            label_year = h["next_date"].str[:4].astype(int) if TASK == "hold" else h["year"]
            self.train[Y] = h[(h["trade_date"] >= FIRST_TRAIN) & (h["year"] < Y) & (label_year < Y)]
            if self.train[Y]["trade_date"].max() >= str(Y) or (TASK == "hold" and self.train[Y]["next_date"].max() >= str(Y)):
                bad("table", "year %d: a training event or its label date reaches the test year" % Y)
            if set(self.train[Y].index) & set(self.test[Y].index):
                bad("table", "year %d: train and test overlap" % Y)
        NOTE.append("hold forecast sample: " + ", ".join("%d: train %d, test %d" % (Y, len(self.train[Y]), len(self.test[Y])) for Y in SEARCH + PROMO))

    def gain(self, parent, child, window):
        years = SEARCH if window == "search" else PROMO
        d = np.concatenate([parent[Y] - child[Y] for Y in years])
        dates = np.concatenate([self.test[Y]["trade_date"].to_numpy() for Y in years])
        days = self.days[window]
        s = self.pd.Series(d).groupby(dates).sum().reindex(days).fillna(0.0).to_numpy() * len(days) / len(d)
        mean, se = hac2(s)
        return {"mean": mean, "se": se, "events_better": int((d > 0).sum()), "events_worse": int((d < 0).sum()),
                "t_iid": float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))) if s.std() > 0 else 0.0}


def level2(runs, table, cache, n_refit, seed):
    import core
    data = Data(table)
    benches, checked, missing = {}, 0, 0

    def load(bench, exprs, years, seeds=None):
        mid, out = bench.model_id(exprs, bench.seeds if seeds is None else seeds), {}
        for Y in years:
            p = os.path.join(cache, "%s_%d.npy" % (mid, Y))
            if not os.path.exists(p):
                return None
            out[Y] = np.load(p)
            if len(out[Y]) != len(data.test[Y]):
                bad("cache", "%s: %d losses for %d test events" % (os.path.basename(p), len(out[Y]), len(data.test[Y])))
        return out

    def compare(run, what, stored, got):
        for k in ("mean", "se", "events_better", "events_worse", "t_iid"):
            if k in stored and not close(stored[k], got[k], 1e-8):
                bad(run, "%s: stored %s %.10g, recomputed %.10g" % (what, k, stored[k], got[k]))

    pool = []
    for r in runs:
        root = r["root"]
        if root not in benches:
            benches[root] = core.Bench(table, cache, 32, root, SMOKE, legacy_ids=LEGACY, task=TASK, model=FIT,
                                       planted=any(x["proposer"] == "planted" for x in runs))
            b = benches[root]
            for Y in SEARCH + PROMO:      # the Bench's own split against the one written here
                tr, te = b.split[Y]
                if len(tr) != len(data.train[Y]) or len(te) != len(data.test[Y]) or \
                        not np.array_equal(b.y[te], data.test[Y][data.label].to_numpy(float)):
                    bad("split", "%s year %d: the loop's sample differs from the plan's definition" % (root, Y))
            if r["promo"] and FIT != "logit":
                base = load(b, [], PROMO)
                gs = [load(b, [], PROMO, tuple(range(5 * k, 5 * k + 5))) for k in range(1, 9)]
                if base is None or any(g is None for g in gs):
                    NOTE.append("%s: sigma0 not rechecked (seed-set losses not in this cache)" % root)
                else:
                    s0 = float(np.sqrt(np.mean([data.gain(base, g, "promo")["mean"] ** 2 for g in gs])))
                    if not close(s0, r["sigma0"], 1e-8):
                        bad(root, "sigma0 stored %.10g, recomputed %.10g" % (r["sigma0"], s0))
                    NOTE.append("%s: sigma0 recomputed %.9f" % (root, s0))
        b = benches[root]
        years = SEARCH + (PROMO if r["promo"] else ())
        for p in r["props"]:
            if p["reject"] is not None:
                continue
            exprs = [f["expr"] for f in p["features"]]
            par, ch = load(b, p["parent"], years), load(b, p["parent"] + exprs, years)
            if par is None or ch is None:
                missing += 1
                continue
            compare(r["run"], "round %d proposal %d search" % (p["round"], p["index"]), p["search"], data.gain(par, ch, "search"))
            if r["promo"]:
                compare(r["run"], "round %d proposal %d promo" % (p["round"], p["index"]), p["promo"], data.gain(par, ch, "promo"))
            checked += 1
            pool.append((r["run"], root, p["parent"] + exprs))
        for rnd, t in r["tests"].items():
            new = load(b, t["head"], PROMO)
            for rule in RULES:
                old = load(b, t["tests"][rule]["against"], PROMO)
                if new is not None and old is not None:
                    compare(r["run"], "round %d head test %s" % (rnd, rule), t["tests"][rule], data.gain(old, new, "promo"))
        if r["promo"]:
            rootl = load(b, [], PROMO)
            for rule in RULES:
                dl = load(b, r["deployed"][rule], PROMO)
                if rootl is not None and dl is not None:
                    compare(r["run"], "deployed gain %s" % rule, {"mean": r["summary"]["deployed"][rule]["promo_gain_over_root"]},
                            data.gain(rootl, dl, "promo"))
    NOTE.append("level 2: %d evaluated proposals recomputed from cached losses, %d without cache files" % (checked, missing))
    if missing:
        bad("cache", "%d evaluated proposals have no cached losses in %s" % (missing, cache))
    if n_refit:
        level3(data, benches, pool, cache, n_refit, seed)


# ---------------------------------------------------------------- level 3
def pandas_eval(expr, ev):
    """Feature values from the expression, by-day functions through pandas groupby."""
    import dsl
    dsl.parse(expr, set(ev.columns), by_day=TASK == "hold")      # only validated expressions reach eval
    day = ev["trade_date"]
    fin = lambda x: np.where(np.isfinite(x), x, np.nan)
    grp = lambda x: ev.assign(_x=fin(np.asarray(x, float))).groupby("trade_date")["_x"]
    cmpf = lambda op: (lambda a, b: np.where(np.isfinite(a) & np.isfinite(b), op(a, b).astype(float), np.nan))

    def zscore(x):
        g = grp(x)
        mu, sd = g.transform("mean").to_numpy(), g.transform(lambda v: v.std(ddof=0)).to_numpy()
        v = fin(np.asarray(x, float))
        return np.where(np.isnan(v), np.nan, np.where(sd > 0, (v - mu) / np.where(sd > 0, sd, 1.0), 0.0))

    def bcast(f):
        return lambda x: np.where(np.isfinite(grp(x).transform("count").to_numpy() * 1.0) & (grp(x).transform("count").to_numpy() > 0),
                                  grp(x).transform(f).to_numpy(), np.nan)

    env = {c: ev[c].to_numpy(float) for c in ev.columns if ev[c].dtype.kind in "fiub"}
    env.update(log=lambda x: np.log(np.where(x > 0, x, np.nan)), slog=lambda x: np.sign(x) * np.log1p(np.abs(x)), abs=np.abs,
               sqrt=lambda x: np.sqrt(np.where(x >= 0, x, np.nan)), sign=np.sign, isnan=lambda x: (~np.isfinite(x)).astype(float),
               minimum=np.minimum, maximum=np.maximum, clip=lambda x, lo, hi: np.minimum(np.maximum(x, lo), hi),
               where=lambda c, a, b: np.where(np.isfinite(c), np.where(c > 0, a, b), np.nan),
               rank=lambda x: grp(x).rank(method="average", pct=True).to_numpy(), zscore=zscore,
               dmean=bcast("mean"), dmax=bcast("max"), dmin=bcast("min"))

    class Cmp(ast.NodeTransformer):                   # comparisons with the language's missing-value rule
        def visit_Compare(self, node):
            self.generic_visit(node)
            name = {ast.Gt: "_gt", ast.GtE: "_ge", ast.Lt: "_lt", ast.LtE: "_le"}[type(node.ops[0])]
            return ast.copy_location(ast.Call(ast.Name(name, ast.Load()), [node.left, node.comparators[0]], []), node)

    env.update(_gt=cmpf(np.greater), _ge=cmpf(np.greater_equal), _lt=cmpf(np.less), _le=cmpf(np.less_equal))
    tree = ast.fix_missing_locations(Cmp().visit(ast.parse(expr, mode="eval")))
    with np.errstate(all="ignore"):
        out = np.broadcast_to(np.asarray(eval(compile(tree, "<expr>", "eval"), {"__builtins__": {}}, env), float), (len(ev),))
    return fin(out)


def level3(data, benches, pool, cache, n, seed):
    import core
    from joblib import Parallel, delayed
    rng = np.random.default_rng(seed)
    picks = [pool[i] for i in rng.choice(len(pool), min(n, len(pool)), replace=False)]
    worst = 0.0
    for run, root, exprs in picks:
        b = benches[root]
        cols = {e: pandas_eval(e, data.ev) for e in exprs}
        for e in exprs:                                # the two evaluators must agree on every event
            mine = b.expr_column(e)[1]
            if not np.allclose(mine, cols[e][data.hold.index], rtol=1e-12, atol=1e-12, equal_nan=True):
                bad(run, "expression evaluates differently in pandas: %s" % e)
        X = np.column_stack([data.ev[c].to_numpy(float) for c in b.base] + [cols[e] for e in exprs])
        y = data.ev[data.label].to_numpy(float)
        mid = b.model_id(exprs, b.seeds)
        for Y in SEARCH + PROMO:
            path = os.path.join(cache, "%s_%d.npy" % (mid, Y))
            if not os.path.exists(path):
                continue
            tr, te = data.train[Y].index.to_numpy(), data.test[Y].index.to_numpy()
            ps = Parallel(n_jobs=5)(delayed(core._fit)(X[tr], y[tr], X[te], s, FIT, root) for s in b.seeds)
            ll = np.mean([-(y[te] * np.log(p) + (1 - y[te]) * np.log(1 - p)) for p in ps], axis=0)
            diff = float(np.abs(ll - np.load(path)).max())
            worst = max(worst, diff)
            if diff > core.REFIT_LOSS_ATOL[FIT]:
                bad(run, "refit of %s year %d differs from the cache by %.3g" % (exprs[-1][:40], Y, diff))
    NOTE.append("level 3: %d models refitted from scratch; largest per-event loss difference %.3g; registered %s tolerance %.3g" % (len(picks), worst, FIT, core.REFIT_LOSS_ATOL[FIT]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--table")
    ap.add_argument("--cache")
    ap.add_argument("--refit", type=int, default=0)
    ap.add_argument("--seed", type=int, default=20261117)
    ap.add_argument("--ordered-ids", action="store_true", help="for caches written after the column-order fix")
    ap.add_argument("--task", choices=("hold", "seal"), default="hold")
    ap.add_argument("--fit", choices=("hgb", "logit", "lgbm", "mlp", "lgbm_cpu"), default="hgb")
    args = ap.parse_args()
    global LEGACY, TASK, FIT
    LEGACY, TASK, FIT = not args.ordered_ids, args.task, args.fit
    paths = sorted({p for d in args.runs for p in glob.glob(os.path.join(d, "**", "ledger.jsonl"), recursive=True)})
    import root_gate
    for directory in args.runs:
        root_gate.assert_not_voided(directory)
    root_gate.verify_ledger_paths(paths)
    runs = [r for r in (replay(p) for p in paths) if r]
    print("%-22s %4s %5s %5s  %s" % ("run", "ret", "valid", "USD", "deployed head moved (F naive ttest sign)"))
    for r in runs:
        print("%-22s %4d %5d %5.2f  %s" % (r["run"], len(r["props"]), r["valid"], r["spend"],
                                           " ".join("yes" if r["deployed"][x] else "no" for x in RULES) if r["promo"] else "(no promotion window)"))
    for root in sorted({r["root"] for r in runs}):
        for prop in ("llm", "random"):
            rs = [r for r in runs if r["root"] == root and r["proposer"] == prop and r["promo"]]
            if rs:
                acc = sum(p["accept"]["F"] for r in rs for p in r["props"] if p["reject"] is None)
                print("%s %-6s: %d runs, rule F deployed head moved in %d, rule F accepted %d of %d valid proposals, spend %.4f USD"
                      % (root, prop, len(rs), sum(bool(r["deployed"]["F"]) for r in rs), acc, sum(r["valid"] for r in rs), sum(r["spend"] for r in rs)))
    if args.table and args.cache:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        level2(runs, args.table, args.cache, args.refit, args.seed)
    for n in NOTE:
        print("note:", n)
    print("\n%d ledgers replayed, %d failed checks" % (len(runs), len(FAIL)))
    for f in FAIL[:100]:
        print("FAIL", f)
    sys.exit(1 if FAIL or not runs else 0)


if __name__ == "__main__":
    main()
