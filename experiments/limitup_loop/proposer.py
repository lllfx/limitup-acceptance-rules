"""Proposers. Both return a list of proposals: {"name", "rationale", "features": [{"name", "expr"}]}.

llm:    one call per round to the official Anthropic Messages API. The key is read from ANTHROPIC_API_KEY and is
        never printed, logged or written. Spend is tracked from the usage the API returns.
random: draws expressions from fixed templates; costs nothing; the control for "does the language model add
        anything over undirected search in the same expression language".
"""
import json
import os
import urllib.error
import urllib.request

import numpy as np

import dsl

API_URL = "https://api.anthropic.com/v1/messages"
MAX_FEATURES = 3

GLOSSARY = {
    "pct_chg": "day-t percentage change", "limit_amount": "turnover at the limit price (yuan), may be missing",
    "float_mv": "free-float market value", "total_mv": "total market value", "turnover_ratio": "day-t turnover ratio (%)",
    "fd_amount": "order value resting at the limit price at the close (seal amount, yuan)",
    "first_secs": "seconds after midnight of the first seal", "last_secs": "seconds after midnight of the last seal",
    "open_times": "number of times the board opened during the day", "limit_times": "consecutive limit-up count reported by the vendor",
    "n_sealed_before": "number of boards touched earlier the same day", "open": "day-t open", "high": "day-t high", "low": "day-t low",
    "close": "day-t close", "pre_close": "previous close", "vol": "day-t volume (lots)", "amount": "day-t turnover (thousand yuan)",
    "up_limit": "limit-up price", "mkt_u": "number of sealed boards in the market on day t", "mkt_z": "number of broken boards on day t",
    "mkt_break": "share of touched boards that broke on day t", "mkt_u_prev": "mkt_u of day t-1", "mkt_z_prev": "mkt_z of day t-1",
    "mkt_break_prev": "mkt_break of day t-1", "ret5": "return over days t-5..t-1", "ret20": "return over days t-20..t-1",
    "vol20": "std of daily returns over t-20..t-1", "log_amt20": "log mean turnover over t-20..t-1", "gap_open": "open/pre_close - 1",
    "prev_streak": "consecutive limit-up closes ending t-1", "prev_touched": "1 if the stock touched the limit on t-1",
    "streak": "consecutive limit-up closes ending t", "board20": "1 for 20% boards", "board30": "1 for 30% boards",
    "log_float_cap": "log free-float market value", "log_float_cap_prev": "log free-float market value at the close of day t-1", "fd_to_cap": "fd_amount / float_mv", "fd_to_amount": "fd_amount / day turnover",
}

SYSTEM = """You improve a tabular model by proposing new input features.

Task. Each row is a Chinese A-share stock that closed at its daily limit-up price on day t. The model predicts
whether the stock closes at limit-up again on day t+1 (binary; log loss). The model is a fixed gradient-boosted
tree classifier; you cannot change it. You can only add features.

A feature is one expression over the columns listed below. Allowed: + - * /, unary minus, comparisons
(> >= < <=, giving 1/0), numeric constants, and the functions
log(x) slog(x)=sign(x)*log(1+|x|) abs(x) sqrt(x) sign(x) isnan(x) minimum(a,b) maximum(a,b) clip(x,lo,hi)
where(cond,a,b), and the same-day cross-sectional functions rank(x) zscore(x) dmean(x) dmax(x) dmin(x), which
are computed over all limit-touching stocks of day t. Nothing else is accepted: no other functions, no powers,
no attribute access, no strings. Division by zero and invalid logs become missing values, which the model handles.
Trees are invariant to monotone transforms of a single column, so slog(x) of an existing column adds nothing;
ratios, differences, interactions and cross-sectional transforms can.

Feedback. After each round you see, for every proposal, its gain in log loss on a development year (positive is
better), with a z-score and gains by quarter. Gains near zero with |z| < 2 are indistinguishable from retraining noise.

Reply with JSON only, no prose before or after:
{"proposals": [{"name": "...", "rationale": "one sentence", "features": [{"name": "...", "expr": "..."}]}]}
Each proposal has 1 to %d features and is evaluated on its own against the current model. After each round the
single best proposal is added to the model; the others are not, and may be proposed again.""" % MAX_FEATURES


SEAL_TASK = """Task. Each row is a Chinese A-share stock at the moment its price is first sealed at the daily limit-up price
on day t (buy orders resting at the limit, no sell orders left). The model predicts whether the stock still closes
at the limit that day (binary; log loss). The model is a fixed classifier; you cannot change it. You can only add
features. Every column is known at the first seal: nothing from later in day t exists."""


def system_prompt(bench):
    text = SYSTEM
    if bench.task == "seal":
        a, b = text.index("Task. Each row"), text.index("A feature is one expression")
        text = text[:a] + SEAL_TASK + "\n\n" + text[b:]
        a, b = text.index(", and the same-day cross-sectional functions"), text.index("Nothing else is accepted")
        text = text[:a] + ". Same-day cross-sectional functions are not available, because the rest of the day is unknown.\n" + text[b:]
        text = text.replace("ratios, differences, interactions and cross-sectional transforms can.", "ratios, differences and interactions can.")
    if bench.model == "mlp":
        text = text.replace("The model is a fixed gradient-boosted\ntree classifier; you cannot change it.", "The model is a fixed small neural network on standardized, winsorized inputs; you cannot change it.")
        a, b = text.index("Trees are invariant"), text.index("Feedback.")
        text = text[:a] + "The network can learn nonlinear functions of its inputs, but ratios, interactions and cross-sectional transforms may still be easier for it to use when given directly.\n\n" + text[b:]
    if bench.model == "logit":
        text = text.replace("The model is a fixed gradient-boosted\ntree classifier; you cannot change it.", "The model is a fixed logistic regression on standardized, winsorized inputs; you cannot change it.")
        text = text.replace("The model is a fixed classifier; you cannot change it.", "The model is a fixed logistic regression on standardized, winsorized inputs; you cannot change it.")
        a, b = text.index("Trees are invariant"), text.index("Feedback.")
        text = text[:a] + "The model is linear in its inputs, so nonlinear transforms, ratios and interactions can all add information.\n\n" + text[b:]
    return text


def describe_columns(bench):
    lines = ["%s: %s" % (c, GLOSSARY[c]) for c in bench.inputs if c in GLOSSARY]
    alpha = [c for c in bench.inputs if c.startswith("a_")]
    if alpha:
        lines.append("Qlib Alpha158 factors computed on adjusted daily bars up to day %s (prefix %s): " % (
            ("t", "a_") if bench.task == "hold" else ("t-1", "a_prev_")) + " ".join(alpha))
    return "\n".join(lines)


def user_message(bench, head_exprs, history, n):
    in_model = "the Alpha158 factors only" if bench.root == "R1" else \
        "the Alpha158 factors and these columns: " + " ".join(c for c in bench.base if not c.startswith("a_"))
    if bench.task == "seal":
        GLOSSARY.update(open="open of day t", pre_close="close of day t-1", ret5="return over days t-5..t-1")
    parts = ["Columns you may use:\n" + describe_columns(bench), "The current model already uses " + in_model + "."]
    if head_exprs:
        parts.append("Features added so far (already in the current model):\n" + "\n".join(head_exprs))
    if history:
        rows = []
        for h in history:
            fb = h["reject"] if h["reject"] else "gain %+.5f, z %+.1f, by quarter %s%s" % (
                h["search"]["mean"], h["search"]["z"],
                " ".join("%+.4f" % v for v in h["search"]["by_quarter"].values()), "  [adopted]" if h.get("adopted") else "")
            rows.append("round %d: %s -> %s" % (h["round"], "; ".join(f["expr"] for f in h["features"]), fb))
        parts.append("Earlier proposals in this run:\n" + "\n".join(rows))
    parts.append("Propose %d new, mutually different proposals." % n)
    return "\n\n".join(parts)


def parse_reply(text, n):
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b <= a:
        raise ValueError("no JSON object in the reply")
    out = []
    for p in json.loads(text[a:b + 1]).get("proposals", [])[:n]:
        feats = [{"name": str(f.get("name", ""))[:60], "expr": str(f.get("expr", ""))} for f in p.get("features", [])
                 if isinstance(f, dict)][:MAX_FEATURES]
        if feats:
            out.append({"name": str(p.get("name", ""))[:80], "rationale": str(p.get("rationale", ""))[:400], "features": feats})
    return out


class Budget:
    """Running spend in a json file shared by all runs; refuses a call that could pass the cap."""

    def __init__(self, path, cap, price_in, price_out):
        self.path, self.cap, self.pin, self.pout = path, cap, price_in, price_out

    def spent(self):
        return json.load(open(self.path))["usd"] if os.path.exists(self.path) else 0.0

    def can_afford(self, max_in, max_out):
        return self.spent() + (max_in * self.pin + max_out * self.pout) / 1e6 <= self.cap

    def add(self, tokens_in, tokens_out):
        rec = json.load(open(self.path)) if os.path.exists(self.path) else {"usd": 0.0, "calls": 0, "in": 0, "out": 0}
        usd = (tokens_in * self.pin + tokens_out * self.pout) / 1e6
        rec = {"usd": rec["usd"] + usd, "calls": rec["calls"] + 1, "in": rec["in"] + tokens_in, "out": rec["out"] + tokens_out}
        with open(self.path, "w") as f:
            json.dump(rec, f)
        return usd


class LLM:
    def __init__(self, model, budget, max_tokens=4000):
        self.model, self.budget, self.max_tokens = model, budget, max_tokens
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit("ANTHROPIC_API_KEY is not set")

    def propose(self, bench, head_exprs, history, n):
        msg = user_message(bench, head_exprs, history, n)
        system = system_prompt(bench)
        if not self.budget.can_afford((len(system) + len(msg)) // 2, self.max_tokens):     # crude upper bound on input tokens
            raise SystemExit("budget cap reached: spent %.2f of %.2f USD" % (self.budget.spent(), self.budget.cap))
        body = json.dumps({"model": self.model, "max_tokens": self.max_tokens, "system": system,
                           "messages": [{"role": "user", "content": msg}]}).encode()
        req = urllib.request.Request(API_URL, data=body, headers={
            "content-type": "application/json", "anthropic-version": "2023-06-01",
            "x-api-key": os.environ["ANTHROPIC_API_KEY"]})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                reply = json.loads(r.read())
        except urllib.error.HTTPError as e:           # status only: nothing of the request is echoed
            raise SystemExit("API call failed with HTTP status %d" % e.code)
        except Exception as e:
            raise SystemExit("API call failed: %s" % type(e).__name__)
        text = "".join(b.get("text", "") for b in reply.get("content", []) if b.get("type") == "text")
        use = reply.get("usage", {})
        usd = self.budget.add(use.get("input_tokens", 0), use.get("output_tokens", 0))
        meta = {"model": reply.get("model"), "input_tokens": use.get("input_tokens"), "output_tokens": use.get("output_tokens"),
                "usd": usd, "stop_reason": reply.get("stop_reason"), "prompt_chars": len(msg)}
        try:
            return parse_reply(text, n), meta, text
        except ValueError as e:
            meta["parse_error"] = str(e)
            return [], meta, text


class Random:
    """Undirected search in the same language."""
    TEMPLATES = ("{a}/{b}", "{a}-{b}", "{a}*{b}", "rank({a})", "zscore({a})", "rank({a})-rank({b})", "{a}/dmean({a})",
                 "({a}-{b})/{c}", "where({a}>dmean({a}),{b},0)", "{a}")

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)

    def propose(self, bench, head_exprs, history, n):
        out = []
        for i in range(n):
            feats = []
            for _ in range(int(self.rng.integers(1, MAX_FEATURES + 1))):
                a, b, c = self.rng.choice(bench.inputs, 3, replace=False)
                templates = self.TEMPLATES if bench.task == "hold" else \
                    tuple(t for t in self.TEMPLATES if not any(f in t for f in ("rank(", "zscore(", "dmean(")))
                feats.append({"name": "f", "expr": str(self.rng.choice(templates)).format(a=a, b=b, c=c)})
            out.append({"name": "random_%d" % i, "rationale": "", "features": feats})
        return out, {"usd": 0.0}, ""


class PlantedStream:
    """Known-truth proposal stream: each round offers single-column proposals, all null except (when strength > 0)
    one planted signal column of the given strength, at a random position. Column indices never repeat within a run."""

    def __init__(self, strength_pct, run_id):
        self.pct, self.run_id, self.rng, self.round = strength_pct, run_id, np.random.default_rng(900000 + run_id), 0

    def propose(self, bench, head_exprs, history, n):
        self.round += 1
        real = int(self.rng.integers(0, n)) if self.pct > 0 else -1
        out = []
        for i in range(n):
            j = self.run_id * 10000 + self.round * 100 + i
            col = "zs%02d_%d" % (self.pct, j) if i == real else "zn_%d" % j
            out.append({"name": col, "rationale": "", "features": [{"name": col, "expr": col}]})
        return out, {"usd": 0.0}, ""
