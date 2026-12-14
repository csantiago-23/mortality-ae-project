import duckdb
from core import PARQUET, CORE, DURATION_BAND, SIZE_GROUP, AGE_BAND

con = duckdb.connect()

query = f"""
SELECT
    Sex,
    Smoker_Status,
    {SIZE_GROUP}    AS size_group,
    {DURATION_BAND} AS duration_band,
    {AGE_BAND}      AS age_band,
    Observation_Year,
    SUM(Death_Count)   AS deaths,
    SUM(ExpDth_VBT2015_Cnt) AS expected
FROM read_parquet('{PARQUET}')
WHERE {CORE}
GROUP BY ALL
HAVING SUM(ExpDth_VBT2015_Cnt) > 0
ORDER BY ALL
"""
#sum > 0 drops segments with zero expected deaths
df = con.execute(query).df()
df.to_csv("glm/segments.csv", index=False)

print("rows:", len(df))
print("total deaths:", round(df["deaths"].sum()))
print("total expected:", round(df["expected"].sum()))
print(df.head())