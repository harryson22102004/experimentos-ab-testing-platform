# Experiment design checklist

## Before assignment
- State the product hypothesis and mechanism.
- Define the eligible population and randomization unit.
- Register a single primary metric, its direction and analysis window.
- Define guardrails with non-inferiority tolerances.
- Estimate baseline, minimum detectable effect, alpha, power and duration.
- Decide in advance how multiple comparisons will be handled.
- Validate assignment and exposure logs with an A/A test.

## During the experiment
- Monitor sample-ratio mismatch and data quality.
- Do not repeatedly inspect p-values and stop on a favorable result unless a valid sequential method was specified.
- Monitor product safety, quality and user experience guardrails.
- Track treatment exposure, contamination, outages and novelty effects.

## After the experiment
- Report effect size and confidence interval, not only p-value.
- Segment only according to pre-specified hypotheses or label exploratory analysis clearly.
- Record limitations, missing data and implementation differences.
- Make a documented rollout decision with an owner and rollback plan.

## Statistical notes
Welch's test does not assume equal variances. The two-proportion test uses a pooled standard error under the null. The bootstrap interval is percentile-based. CUPED uses a pre-treatment covariate; post-treatment covariates can introduce bias. SRM checks allocation integrity and cannot tell whether the treatment is useful.
