import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

df = pd.read_csv("glm/segments.csv", dtype={"duration_band": str})
df["year_c"] = df["Observation_Year"] - 2012

train = df[df["Observation_Year"] <= 2017]
test = df[df["Observation_Year"] >= 2018].copy()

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
    data=train,
    family=sm.families.Poisson(),
    offset=np.log(train["expected"]),
).fit(scale="X2")

train_ae = train["deaths"].sum() / train["expected"].sum()
test["pred_flat"] = test["expected"] * train_ae
test["pred_glm"] = model.predict(test, offset=np.log(test["expected"]))

print("train A/E (2012-2017):", round(train_ae, 3))
totals = test[["deaths", "expected", "pred_flat", "pred_glm"]].sum().round(0)
print("\n2018-2019 totals:\n", totals)

for col in ["size_group", "duration_band", "age_band"]:
    g = test.groupby(col)[["deaths", "expected", "pred_flat", "pred_glm"]].sum()
    g["vbt_err_%"] = ((g["expected"] / g["deaths"] - 1) * 100).round(1)
    g["flat_err_%"] = ((g["pred_flat"] / g["deaths"] - 1) * 100).round(1)
    g["glm_err_%"] = ((g["pred_glm"] / g["deaths"] - 1) * 100).round(1)
    print("\n", g[["deaths", "vbt_err_%", "flat_err_%", "glm_err_%"]])

test.to_csv("glm/backtest.csv", index=False)