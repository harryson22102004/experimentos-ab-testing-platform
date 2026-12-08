# Experimento — Product Experimentation Platform

A reproducible experimentation workbench for a fictional consumer app. It demonstrates deterministic experiment assignment, sample-ratio-mismatch checks, statistical inference, pre-experiment covariate adjustment (CUPED), bootstrap confidence intervals and guardrail-aware decisions.

> This is an educational reference implementation. All data are synthetic. It is not Meta infrastructure and should not be used to make decisions about real users without independent statistical and engineering review.

## Why this project exists
A product team needs more than a p-value. It needs reliable assignment, trustworthy exposure data, a pre-registered primary metric, guardrails, adequate power, and a written decision that weighs uncertainty and user impact.

## Included capabilities
- Stable SHA-256 user bucketing with experiment-specific salt.
- Traffic allocation across control and treatment.
- A/A-compatible assignment design and SRM chi-square check.
- Welch two-sample test with confidence interval.
- Two-proportion z-test and approximate sample-size planning.
- CUPED adjustment using a pre-experiment covariate.
- Bootstrap confidence interval for a difference in means.
- Decision helper that blocks rollout when a guardrail deteriorates.
- Streamlit app that runs a simulated experiment.

## Quick start
Python 3.10+:

    git clone https://github.com/harryson22102004/experimentos-ab-testing-platform
    cd experimentos-ab-testing-platform
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    pip install -e .
    streamlit run app.py

Run tests:

    pytest

## Statistical conventions
- Randomization unit: user.
- Assignment: deterministic hash bucket using experiment_id and user_id.
- Primary continuous metric: example app engagement score.
- Primary binary metric: example conversion indicator.
- Confidence level: 95% by default.
- CUPED covariate must be measured before treatment exposure.
- SRM is a diagnostic for assignment/exposure integrity, not a test of product impact.

## Decision framework
The demo recommends SHIP only when the primary metric is statistically positive and the configured guardrail has not deteriorated. Otherwise it returns HOLD. This conservative illustrative rule does not replace product, safety, privacy, legal or experiment-owner review.

## Critical checks before a real experiment
1. Define one primary metric and its direction before launch.
2. Validate eligibility, assignment, exposure logging and deduplication.
3. Run an A/A test and investigate SRM before trusting outcomes.
4. Confirm power, duration, novelty effects and sample-ratio integrity.
5. Predefine guardrails and multiple-testing treatment.
6. Avoid peeking-driven decisions; use a valid sequential design if continuous monitoring is required.
7. Audit heterogeneous impact and user harm, not only average lift.

## Limitations and next steps
The sample-size calculator uses a normal approximation. CUPED assumes a valid pre-treatment covariate and does not cure confounding. The app simulates a randomized test; observational comparisons require a different design. Production extensions should add persistent experiment registry, event validation, sequential-testing controls, experiment lifecycle permissions and audit logs.
