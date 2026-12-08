"""Guardrail-aware illustrative rollout decision helper."""


def rollout_recommendation(primary_result: dict, guardrail_deteriorated: bool = False,
                           alpha: float = 0.05) -> dict:
    """Conservative rule: ship only for positive significant effect and clean guardrail."""
    if guardrail_deteriorated:
        return {"recommendation": "HOLD", "reason": "A pre-specified guardrail deteriorated."}
    required = {"effect", "p_value", "ci_lower"}
    missing = required - set(primary_result)
    if missing:
        raise ValueError(f"primary_result missing: {sorted(missing)}")
    if primary_result["p_value"] < alpha and primary_result["ci_lower"] > 0 and primary_result["effect"] > 0:
        return {"recommendation": "SHIP", "reason": "Positive primary effect is statistically significant and guardrail is clear."}
    return {"recommendation": "HOLD", "reason": "Evidence is insufficient for a positive, statistically significant primary effect."}
