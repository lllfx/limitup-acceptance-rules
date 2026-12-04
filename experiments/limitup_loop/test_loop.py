"""Known-answer tests of the expression language and the acceptance rules (no data needed)."""
import numpy as np

import core
import dsl
import proposer as P

day = np.array([0, 0, 0, 1, 1])
cols = {"a": np.array([1., 2., 2., 5., np.nan]), "b": np.array([0., 1., 2., 0., 1.])}
run = lambda e: dsl.evaluate(dsl.parse(e, set(cols)), cols, day)
eq = lambda x, y: np.allclose(x, y, equal_nan=True)
assert eq(run("a/b"), [np.nan, 2, 1, np.nan, np.nan])                       # division by zero is missing, not inf
assert eq(run("rank(a)"), [1 / 3, 2.5 / 3, 2.5 / 3, 1, np.nan])            # ties share a rank; days are separate
assert eq(run("dmean(a)-a"), [2 / 3, -1 / 3, -1 / 3, 0, np.nan])
assert eq(run("where(a>1.5, 1, 0)"), [0, 1, 1, 1, np.nan])
for bad in ["__import__('os')", "a.b", "cont", "next_open_ret", "a if b else a", "rank(a,b)", "a**2", "'x'", "[a]",
            "lambda: a", "a;b", "open('x')", "a" * 400]:
    try:
        dsl.parse(bad, set(cols))
        raise AssertionError("accepted: " + bad)
    except dsl.ExprError:
        pass
assert dsl.canonical(dsl.parse("a /  b", set(cols))) == dsl.canonical(dsl.parse("a/b", set(cols)))
# no label or next-day column is reachable from either root
banned = {"cont", "hold_ret", "seal_ret", "sealed", "next_open_ret", "next_intraday", "next_px_u", "next_ok", "next_date",
          "hold_sample", "year", "dpos", "spos"}
assert not banned & set(core.RAW + core.ENGINEERED + core.HOLD_BASE)
# rule F: lower bound must clear delta + 2 sigma0
g = {"mean": 0.0030, "lower95": 0.0012, "t_iid": 3.0, "sign_p": 0.01}
assert core.verdicts(g, 0.0003) == {"F": True, "naive": True, "ttest": True, "sign": True}
assert core.verdicts(g, 0.0004)["F"] is False
assert core.verdicts({"mean": 0.0001, "lower95": -0.001, "t_iid": 0.2, "sign_p": 0.4}, 0.0003) == \
    {"F": False, "naive": True, "ttest": False, "sign": False}
m, se = core.hac(np.r_[np.ones(50), -np.ones(50)])
assert abs(m) < 1e-12 and se > 0
assert len(P.parse_reply('x {"proposals":[{"name":"p","features":[{"expr":"a/b"}]},{"features":[]}]} y', 8)) == 1
print("loop: expression language, input whitelist and rules OK")
