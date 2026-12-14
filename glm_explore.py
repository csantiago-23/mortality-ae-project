import pandas as pd

df = pd.read_csv("glm/segments.csv")

print("overall A/E:", round(df["deaths"].sum() / df["expected"].sum(), 3))

for col in ["Sex", "Smoker_Status", "size_group", "duration_band", "age_band", "Observation_Year"]:
    g = df.groupby(col)[["deaths", "expected"]].sum()
    g["ae"] = (g["deaths"] / g["expected"]).round(3)
    print("\n", g)

print("\nsegments with expected < 1:", (df["expected"] < 1).sum())