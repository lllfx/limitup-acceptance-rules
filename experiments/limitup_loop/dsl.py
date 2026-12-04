"""Feature expressions for the loop: a small whitelisted language, parsed with ast, never executed as code.

An expression reads columns of the frozen event table that are known at the close of day t, and may use
arithmetic, comparisons and the functions below. Day functions (rank, zscore, dmean, dmax, dmin) work across
all events of the same trade date. Nothing dated after day t is reachable.
"""
import ast

import numpy as np
from scipy.stats import rankdata

MAX_CHARS, MAX_NODES, MAX_DEPTH = 300, 60, 12
_BIN = {ast.Add: np.add, ast.Sub: np.subtract, ast.Mult: np.multiply, ast.Div: np.divide}
_CMP = {ast.Gt: np.greater, ast.GtE: np.greater_equal, ast.Lt: np.less, ast.LtE: np.less_equal}
ELEMENTWISE = {"log": 1, "slog": 1, "abs": 1, "sqrt": 1, "sign": 1, "isnan": 1, "minimum": 2, "maximum": 2,
               "clip": 3, "where": 3}
BY_DAY = {"rank": 1, "zscore": 1, "dmean": 1, "dmax": 1, "dmin": 1}


class ExprError(ValueError):
    pass


def parse(expr, allowed, by_day=True):
    """Validated ast of one expression. Raises ExprError with a short reason."""
    if not isinstance(expr, str) or not expr.strip() or len(expr) > MAX_CHARS:
        raise ExprError("expression must be a non-empty string of at most %d characters" % MAX_CHARS)
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        raise ExprError("syntax error")
    count = [0]

    def check(node, depth):
        count[0] += 1
        if depth > MAX_DEPTH or count[0] > MAX_NODES:
            raise ExprError("expression too large")
        if isinstance(node, ast.Expression):
            return check(node.body, depth)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
                raise ExprError("only numeric constants are allowed")
            return
        if isinstance(node, ast.Name):
            if node.id not in allowed:
                raise ExprError("unknown or forbidden column: %s" % node.id)
            return
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
            check(node.left, depth + 1), check(node.right, depth + 1)
            return
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return check(node.operand, depth + 1)
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in _CMP:
            check(node.left, depth + 1), check(node.comparators[0], depth + 1)
            return
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            arity = {**ELEMENTWISE, **(BY_DAY if by_day else {})}.get(node.func.id)
            if arity is None or len(node.args) != arity:
                raise ExprError("unknown function or wrong number of arguments: %s" % node.func.id)
            for a in node.args:
                check(a, depth + 1)
            return
        raise ExprError("construct not allowed: %s" % type(node).__name__)

    check(tree, 0)
    return tree


def canonical(tree):
    return ast.dump(tree)


def _by_day(name, x, day):
    """day: integer day index per row, rows sorted by day."""
    out = np.full(len(x), np.nan)
    starts = np.flatnonzero(np.r_[True, day[1:] != day[:-1]])
    for a, b in zip(starts, np.r_[starts[1:], len(x)]):
        v = x[a:b]
        ok = np.isfinite(v)
        if not ok.any():
            continue
        if name == "rank":            # average ranks of ties, so row order cannot matter
            r = np.full(len(v), np.nan)
            r[ok] = rankdata(v[ok], method="average") / ok.sum()
            out[a:b] = r
        elif name == "zscore":
            sd = v[ok].std()
            out[a:b] = np.where(ok, (v - v[ok].mean()) / sd, np.nan) if sd > 0 else np.where(ok, 0.0, np.nan)
        else:
            out[a:b] = {"dmean": np.mean, "dmax": np.max, "dmin": np.min}[name](v[ok])
    return out


def evaluate(tree, cols, day):
    """cols: name -> float array over all events (sorted by day); returns a float array, non-finite as nan."""
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant):
            return np.full(len(day), float(node.value))
        if isinstance(node, ast.Name):
            return cols[node.id]
        if isinstance(node, ast.BinOp):
            return _BIN[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp):
            return -ev(node.operand)
        if isinstance(node, ast.Compare):
            a, b = ev(node.left), ev(node.comparators[0])
            return np.where(np.isfinite(a) & np.isfinite(b), _CMP[type(node.ops[0])](a, b).astype(float), np.nan)
        f, args = node.func.id, [ev(a) for a in node.args]
        if f in BY_DAY:
            return _by_day(f, np.where(np.isfinite(args[0]), args[0], np.nan), day)
        x = args[0]
        if f == "log":
            return np.log(np.where(x > 0, x, np.nan))
        if f == "slog":
            return np.sign(x) * np.log1p(np.abs(x))
        if f == "abs":
            return np.abs(x)
        if f == "sqrt":
            return np.sqrt(np.where(x >= 0, x, np.nan))
        if f == "sign":
            return np.sign(x)
        if f == "isnan":
            return (~np.isfinite(x)).astype(float)
        if f == "minimum":
            return np.minimum(x, args[1])
        if f == "maximum":
            return np.maximum(x, args[1])
        if f == "clip":
            return np.minimum(np.maximum(x, args[1]), args[2])
        return np.where(np.isfinite(x), np.where(x > 0, args[1], args[2]), np.nan)      # where(cond, a, b)

    with np.errstate(all="ignore"):
        out = np.asarray(ev(tree), float)
    return np.where(np.isfinite(out), out, np.nan)
