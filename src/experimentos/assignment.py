"""Stable, experiment-scoped deterministic user assignment."""
from __future__ import annotations
import hashlib


def assign_variant(user_id: str, experiment_id: str, treatment_fraction: float = 0.5) -> str:
    """Return control/treatment consistently for a user and experiment."""
    if not user_id or not experiment_id:
        raise ValueError("user_id and experiment_id must be non-empty")
    if not 0.0 < treatment_fraction < 1.0:
        raise ValueError("treatment_fraction must be between 0 and 1")
    key = f"{experiment_id}:{user_id}".encode("utf-8")
    bucket = int(hashlib.sha256(key).hexdigest()[:8], 16) / 0xFFFFFFFF
    return "treatment" if bucket < treatment_fraction else "control"


def assign_users(user_ids: list[str], experiment_id: str,
                 treatment_fraction: float = 0.5) -> list[str]:
    """Vector-friendly wrapper preserving the input order."""
    return [assign_variant(user_id, experiment_id, treatment_fraction) for user_id in user_ids]
