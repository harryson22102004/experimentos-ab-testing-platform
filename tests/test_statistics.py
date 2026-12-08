import numpy as np
import pytest
from experimentos.assignment import assign_variant
from experimentos.statistics import (welch_test, proportion_test, srm_chi_square,
    cuped_adjust, bootstrap_mean_difference, approximate_sample_size_two_proportions)
from experimentos.decision import rollout_recommendation


def test_assignment_is_stable_and_experiment_scoped():
    first = assign_variant("u123", "experiment-a")
    assert first == assign_variant("u123", "experiment-a")
    assert assign_variant("u123", "experiment-b") in {"control", "treatment"}


def test_welch_detects_clear_positive_shift():
    result = welch_test(np.zeros(500), np.ones(500))
    assert result["effect"] == pytest.approx(1.0)
    assert result["p_value"] < 0.001
    assert result["ci_lower"] > 0


def test_proportion_test_returns_rate_difference():
    result = proportion_test(100, 1000, 140, 1000)
    assert result["effect"] == pytest.approx(0.04)
    assert result["p_value"] < 0.05


def test_srm_flags_large_imbalance():
    result = srm_chi_square({"control": 900, "treatment": 100})
    assert result["p_value"] < 1e-10


def test_cuped_returns_adjusted_values_and_theta():
    rng = np.random.default_rng(4)
    x = rng.normal(size=1000)
    y = 2 * x + rng.normal(size=1000)
    adjusted, theta = cuped_adjust(y, x)
    assert theta == pytest.approx(2, abs=0.15)
    assert np.var(adjusted) < np.var(y)


def test_bootstrap_interval_contains_effect_for_identical_samples():
    sample = np.arange(100, dtype=float)
    result = bootstrap_mean_difference(sample, sample, n_boot=300)
    assert result["ci_lower"] <= 0 <= result["ci_upper"]


def test_sample_size_increases_for_smaller_mde():
    n_small = approximate_sample_size_two_proportions(0.1, 0.005)
    n_large = approximate_sample_size_two_proportions(0.1, 0.02)
    assert n_small > n_large


def test_guardrail_blocks_ship():
    primary = {"effect": 0.1, "p_value": 0.001, "ci_lower": 0.02}
    assert rollout_recommendation(primary, guardrail_deteriorated=True)["recommendation"] == "HOLD"
