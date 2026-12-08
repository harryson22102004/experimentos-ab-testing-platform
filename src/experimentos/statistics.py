"""Transparent statistical primitives for two-arm product experiments."""
from __future__ import annotations
import numpy as np
from scipy import stats


def _clean(values) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    array = array[np.isfinite(array)]
    if array.size < 2:
        raise ValueError("each sample must contain at least two finite observations")
    return array


def welch_test(control, treatment, alpha: float = 0.05) -> dict:
    """Welch test for a difference in means; effect is treatment minus control."""
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")
    c, t = _clean(control), _clean(treatment)
    effect = float(t.mean() - c.mean())
    se = float(np.sqrt(t.var(ddof=1) / len(t) + c.var(ddof=1) / len(c)))
    df_num = (t.var(ddof=1) / len(t) + c.var(ddof=1) / len(c)) ** 2
    df_den = ((t.var(ddof=1) / len(t)) ** 2 / (len(t) - 1) +
              (c.var(ddof=1) / len(c)) ** 2 / (len(c) - 1))
    df = df_num / df_den if df_den > 0 else len(c) + len(t) - 2
    critical = stats.t.ppf(1 - alpha / 2, df)
    pvalue = float(stats.ttest_ind(t, c, equal_var=False).pvalue)
    return {"control_mean": float(c.mean()), "treatment_mean": float(t.mean()),
            "effect": effect, "standard_error": se, "p_value": pvalue,
            "ci_lower": effect - critical * se, "ci_upper": effect + critical * se,
            "alpha": alpha, "n_control": int(len(c)), "n_treatment": int(len(t))}


def proportion_test(control_successes: int, control_n: int,
                    treatment_successes: int, treatment_n: int,
                    alpha: float = 0.05) -> dict:
    """Two-sided pooled two-proportion z-test."""
    values = [control_successes, treatment_successes, control_n, treatment_n]
    if control_n <= 0 or treatment_n <= 0:
        raise ValueError("sample sizes must be positive")
    if not 0 <= control_successes <= control_n or not 0 <= treatment_successes <= treatment_n:
        raise ValueError("success counts must be between zero and sample size")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")
    p_c, p_t = control_successes / control_n, treatment_successes / treatment_n
    pooled = (control_successes + treatment_successes) / (control_n + treatment_n)
    se = np.sqrt(pooled * (1 - pooled) * (1 / control_n + 1 / treatment_n))
    if se == 0:
        z, pvalue = 0.0, 1.0
    else:
        z = (p_t - p_c) / se
        pvalue = float(2 * stats.norm.sf(abs(z)))
    unpooled_se = np.sqrt(p_c * (1 - p_c) / control_n + p_t * (1 - p_t) / treatment_n)
    critical = stats.norm.ppf(1 - alpha / 2)
    effect = p_t - p_c
    return {"control_rate": float(p_c), "treatment_rate": float(p_t),
            "effect": float(effect), "z_score": float(z), "p_value": pvalue,
            "ci_lower": float(effect - critical * unpooled_se),
            "ci_upper": float(effect + critical * unpooled_se), "alpha": alpha}


def approximate_sample_size_two_proportions(baseline_rate: float, absolute_mde: float,
                                            alpha: float = 0.05, power: float = 0.8) -> int:
    """Approximate per-arm n for equal allocation and a two-sided test."""
    if not 0 < baseline_rate < 1 or not 0 < absolute_mde < 1:
        raise ValueError("baseline_rate and absolute_mde must be in (0, 1)")
    if not 0 < alpha < 1 or not 0 < power < 1:
        raise ValueError("alpha and power must be in (0, 1)")
    p1 = baseline_rate
    p2 = min(max(baseline_rate + absolute_mde, 1e-9), 1 - 1e-9)
    pbar = (p1 + p2) / 2
    z_alpha = stats.norm.ppf(1 - alpha / 2)
    z_power = stats.norm.ppf(power)
    numerator = (z_alpha * np.sqrt(2 * pbar * (1 - pbar)) +
                 z_power * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return int(np.ceil(numerator / (p2 - p1) ** 2))


def srm_chi_square(observed: dict[str, int], expected_shares: dict[str, float] | None = None) -> dict:
    """Sample-ratio mismatch chi-square diagnostic for assignment counts."""
    if not observed or any(count < 0 for count in observed.values()):
        raise ValueError("observed counts must be non-empty and non-negative")
    total = sum(observed.values())
    if total == 0:
        raise ValueError("observed counts must sum to a positive value")
    shares = expected_shares or {key: 1 / len(observed) for key in observed}
    if set(shares) != set(observed) or not np.isclose(sum(shares.values()), 1.0):
        raise ValueError("expected shares must match observed arms and sum to 1")
    expected = np.array([total * shares[key] for key in observed], dtype=float)
    actual = np.array([observed[key] for key in observed], dtype=float)
    statistic = float(np.sum((actual - expected) ** 2 / expected))
    pvalue = float(stats.chi2.sf(statistic, df=len(observed) - 1))
    return {"chi_square": statistic, "p_value": pvalue, "observed": observed,
            "expected": {key: float(value) for key, value in zip(observed, expected)}}


def cuped_adjust(outcome, pre_experiment_covariate) -> tuple[np.ndarray, float]:
    """Return CUPED-adjusted outcome and fitted theta using pre-treatment X."""
    y = np.asarray(outcome, dtype=float)
    x = np.asarray(pre_experiment_covariate, dtype=float)
    if y.ndim != 1 or x.ndim != 1 or len(y) != len(x) or len(y) < 2:
        raise ValueError("outcome and covariate must be equal-length 1D arrays (n >= 2)")
    if not np.isfinite(y).all() or not np.isfinite(x).all():
        raise ValueError("outcome and covariate must be finite")
    variance = np.var(x, ddof=1)
    theta = float(np.cov(x, y, ddof=1)[0, 1] / variance) if variance > 0 else 0.0
    adjusted = y - theta * (x - x.mean())
    return adjusted, theta


def bootstrap_mean_difference(control, treatment, n_boot: int = 2000,
                              alpha: float = 0.05, seed: int = 42) -> dict:
    """Percentile bootstrap CI for treatment-minus-control mean difference."""
    c, t = _clean(control), _clean(treatment)
    if n_boot < 100 or not 0 < alpha < 1:
        raise ValueError("n_boot must be >=100 and alpha must be in (0,1)")
    rng = np.random.default_rng(seed)
    diffs = np.empty(n_boot)
    for i in range(n_boot):
        diffs[i] = rng.choice(t, len(t), replace=True).mean() - rng.choice(c, len(c), replace=True).mean()
    return {"effect": float(t.mean() - c.mean()),
            "ci_lower": float(np.quantile(diffs, alpha / 2)),
            "ci_upper": float(np.quantile(diffs, 1 - alpha / 2)),
            "n_boot": n_boot, "alpha": alpha}
