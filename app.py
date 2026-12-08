"""Interactive simulated A/B test workbench."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))
import plotly.express as px
import streamlit as st
from experimentos.simulator import simulate_experiment
from experimentos.statistics import welch_test, proportion_test, srm_chi_square, cuped_adjust, approximate_sample_size_two_proportions
from experimentos.decision import rollout_recommendation

st.set_page_config(page_title="Experimento", layout="wide")
st.title("Experimento")
st.caption("Synthetic randomized experiment. Illustrative output only.")
with st.sidebar:
    n = st.slider("Users", 2000, 50000, 12000, 1000)
    seed = st.number_input("Random seed", 0, 100000, 42)
    guardrail = st.checkbox("Simulate a deteriorating guardrail", value=False)
data = simulate_experiment(int(n), int(seed))
control = data[data.treatment.eq(0)]
treatment = data[data.treatment.eq(1)]
primary = welch_test(control.engagement_score, treatment.engagement_score)
binary = proportion_test(int(control.converted.sum()), len(control),
                         int(treatment.converted.sum()), len(treatment))
srm = srm_chi_square(data.variant.value_counts().to_dict())
adjusted, theta = cuped_adjust(data.engagement_score, data.pre_experiment_engagement)
data["engagement_cuped"] = adjusted
cuped_primary = welch_test(data.loc[data.treatment.eq(0), "engagement_cuped"],
                           data.loc[data.treatment.eq(1), "engagement_cuped"])
decision = rollout_recommendation(primary, guardrail)
a, b, c, d = st.columns(4)
a.metric("Control engagement", f"{primary['control_mean']:.2f}")
b.metric("Treatment engagement", f"{primary['treatment_mean']:.2f}")
c.metric("Absolute effect", f"{primary['effect']:.3f}")
d.metric("Primary p-value", f"{primary['p_value']:.4f}")
st.subheader("Assignment integrity")
st.json(srm)
st.subheader("Primary metric: engagement score")
st.plotly_chart(px.histogram(data, x="engagement_score", color="variant", barmode="overlay",
                             histnorm="probability", opacity=0.65), use_container_width=True)
left, right = st.columns(2)
with left:
    st.subheader("Binary conversion")
    st.json(binary)
with right:
    st.subheader("CUPED comparison")
    st.write({"theta": theta, "unadjusted_standard_error": primary["standard_error"],
              "adjusted_standard_error": cuped_primary["standard_error"]})
st.subheader("Sample size planning")
baseline = st.number_input("Baseline conversion rate", 0.01, 0.95, 0.10, 0.01)
mde = st.number_input("Absolute minimum detectable effect", 0.001, 0.20, 0.01, 0.001)
st.metric("Approximate users per arm", f"{approximate_sample_size_two_proportions(baseline, mde):,}")
st.subheader("Illustrative decision")
st.warning(f"{decision['recommendation']}: {decision['reason']}")
st.download_button("Download experiment assignments and outcomes", data.to_csv(index=False),
                   "synthetic_experiment.csv", "text/csv")
