"""Deterministic synthetic randomized experiment data."""
from __future__ import annotations
import numpy as np
import pandas as pd
from .assignment import assign_users


def simulate_experiment(n_users: int = 12000, seed: int = 42,
                        treatment_fraction: float = 0.5) -> pd.DataFrame:
    if n_users < 100:
        raise ValueError("n_users must be at least 100 for a useful demo")
    rng = np.random.default_rng(seed)
    ids = [f"user_{i:07d}" for i in range(n_users)]
    arm = assign_users(ids, "feed-ranking-v1", treatment_fraction)
    treatment = np.array([value == "treatment" for value in arm], dtype=int)
    pre_metric = rng.normal(10.0, 3.0, n_users)
    latent = -1.1 + 0.055 * pre_metric + rng.normal(0, 0.45, n_users)
    base_probability = 1 / (1 + np.exp(-latent))
    conversion_probability = np.clip(base_probability + treatment * 0.025, 0.01, 0.95)
    converted = rng.binomial(1, conversion_probability)
    engagement = 5 + 0.65 * pre_metric + treatment * 0.18 + rng.normal(0, 2.0, n_users)
    return pd.DataFrame({"user_id": ids, "variant": arm, "treatment": treatment,
                         "pre_experiment_engagement": pre_metric,
                         "engagement_score": engagement, "converted": converted})
