import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

df = pd.read_csv("glm/segments.csv", dtype={"duration_band": str})
df["year_c"] = df["Observation_Year"] - 2012

formula = (
    "deaths ~ C(Sex)"
    " + C(Smoker_Status, Treatment('NS'))"
    " + C(size_group, Treatment('100K+'))"
    " + C(duration_band, Treatment('11-15'))"
    " + C(age_band, Treatment('60-69'))"
    " + year_c"
)

model = smf.glm(
    formula,
    data=df,
    family=sm.families.Poisson(),
    offset=np.log(df["expected"]),
).fit()

print(model.summary())

ci = model.conf_int()
table = pd.DataFrame({
    "multiplier": np.exp(model.params),
    "lower_95": np.exp(ci[0]),
    "upper_95": np.exp(ci[1]),
}).round(3)

print("\n", table)
table.to_csv("glm/coefficients.csv")

dispersion = model.pearson_chi2 / model.df_resid
print("\ndispersion:", round(dispersion, 2))

model_q = smf.glm(
    formula,
    data=df,
    family=sm.families.Poisson(),
    offset=np.log(df["expected"]),
).fit(scale="X2")

ci_q = model_q.conf_int()
table_q = pd.DataFrame({
    "multiplier": np.exp(model_q.params),
    "lower_95": np.exp(ci_q[0]),
    "upper_95": np.exp(ci_q[1]),
    "p_value": model_q.pvalues.round(4),
}).round(3)

print("\nQuasi-Poisson:\n", table_q)
table_q.to_csv("glm/coefficients_quasi.csv")