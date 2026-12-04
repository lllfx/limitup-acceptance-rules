"""Decision-layer metrics shared by all experiments (Exp0, Exp1, ...).

Every decision head is a fixed rule with constants declared here (no tuning). Inputs are forecast
quantiles and realised outcomes for one cross-section (one forecast origin); helpers aggregate over
origins. All functions are pure numpy.

Heads
  vol_target      volatility-target position w = min(LEV_CAP, SIGMA_TARGET / sigma_hat); judged by how well the
                  realised position volatility w * sigma_real tracks the target (amplitude / realized-vol tasks)
  liquidity       order sized as a fixed participation of forecast turnover; judged by over- / under-trading
                  relative to the realised turnover, with an asymmetric cost (turnover task)
  long_decile     equal-weight top-decile long portfolio on forecast median (return tasks; see eval_decisions)
Deflated Sharpe (Bailey & Lopez de Prado, 2014) accounts for the number of strategies tried.
"""
import math

import numpy as np
from scipy.stats import norm

# ---- fixed decision constants (declared, not tuned) ----
SIGMA_TARGET = 0.02          # daily volatility target of a single-name position
LEV_CAP = 2.0                # max position (x capital)
BREACH_MULT = 1.5            # risk-limit breach: realised position vol > 1.5 x target
PARKINSON = 1.0 / (2.0 * math.sqrt(math.log(2.0)))   # sigma ~= range * 0.6006 (Parkinson)
LIQ_OVER_COST, LIQ_UNDER_COST = 3.0, 1.0             # over-trading (impact) vs under-trading (opportunity)


def sigma_from_forecast(target, q_median, horizon):
    """Daily volatility implied by the median forecast of the task's target."""
    q = np.asarray(q_median, float)
    if target == 'amplitude':
        return PARKINSON * q
    if target == 'realized_vol':
        return q / math.sqrt(horizon)           # rv over `horizon` days -> daily sigma
    raise ValueError(target)


def vol_target(sigma_hat, sigma_real):
    """Per-name vol-target decision for one origin. Returns per-name arrays and a summary dict."""
    sh, sr = np.asarray(sigma_hat, float), np.asarray(sigma_real, float)
    ok = np.isfinite(sh) & np.isfinite(sr) & (sh > 0) & (sr >= 0)
    w = np.minimum(LEV_CAP, SIGMA_TARGET / sh[ok])
    realised = w * sr[ok]                         # realised volatility of the position
    ratio = realised / SIGMA_TARGET
    with np.errstate(divide='ignore'):
        logr = np.log(np.where(ratio > 0, ratio, np.nan))
    return {'n': int(ok.sum()),
            'abs_dev': float(np.mean(np.abs(ratio - 1))),             # mean |realised/target - 1|
            'rms_log': float(np.sqrt(np.nanmean(logr ** 2))),
            'breach_rate': float(np.mean(ratio > BREACH_MULT)),       # risk-limit breaches
            'under_rate': float(np.mean(ratio < 1 / BREACH_MULT)),    # badly under-risked
            'mean_lev': float(np.mean(w))}


def liquidity(amount_hat, amount_real):
    """Order = participation x forecast turnover; allowed = participation x realised turnover.
    The participation rate cancels: planned/allowed = amount_hat/amount_real."""
    ah, ar = np.asarray(amount_hat, float), np.asarray(amount_real, float)
    ok = np.isfinite(ah) & np.isfinite(ar) & (ar > 0)
    r = ah[ok] / ar[ok]
    over, under = np.maximum(0, r - 1), np.maximum(0, 1 - r)
    return {'n': int(ok.sum()),
            'excess_ratio': float(np.mean(over)),                    # mean over-trading beyond the cap
            'breach_rate': float(np.mean(r > 1)),
            'shortfall': float(np.mean(under)),
            'asym_cost': float(np.mean(LIQ_OVER_COST * over + LIQ_UNDER_COST * under))}


def sharpe(x, periods_per_year):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 2 or x.std(ddof=1) == 0:
        return np.nan
    return x.mean() / x.std(ddof=1) * math.sqrt(periods_per_year)


def deflated_sharpe(x, n_trials, trial_sr_var=None):
    """Probability that the true (per-period) Sharpe exceeds the expected maximum Sharpe of n_trials
    null strategies (Bailey & Lopez de Prado 2014). x: per-period returns. n_trials = 1 gives the
    probabilistic Sharpe ratio against 0. trial_sr_var: variance of per-period Sharpe across trials;
    if None, the null sampling variance 1/(T-1) is used (conservative when few trials are known)."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    T = len(x)
    if T < 3 or x.std(ddof=1) == 0:
        return np.nan
    sr = x.mean() / x.std(ddof=1)
    g3 = float(((x - x.mean()) ** 3).mean() / x.std(ddof=0) ** 3)
    g4 = float(((x - x.mean()) ** 4).mean() / x.std(ddof=0) ** 4)
    n = max(1, int(n_trials))
    if n == 1:
        sr0 = 0.0
    else:
        v = trial_sr_var if trial_sr_var is not None else 1.0 / (T - 1)
        em = 0.5772156649
        sr0 = math.sqrt(v) * ((1 - em) * norm.ppf(1 - 1 / n) + em * norm.ppf(1 - 1 / (n * math.e)))
    denom = math.sqrt(max(1e-12, 1 - g3 * sr + (g4 - 1) / 4 * sr ** 2))
    return float(norm.cdf((sr - sr0) * math.sqrt(T - 1) / denom))
