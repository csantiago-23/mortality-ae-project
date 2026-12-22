import duckdb
import os
from core import PARQUET, CORE

os.makedirs("excel", exist_ok=True)

query = f"""
COPY (
    SELECT
        Sex || '|' || Smoker_Status || '|' || Issue_Age || '|' || Duration AS key,
        Sex,
        Smoker_Status,
        Issue_Age,
        Duration,
        SUM(ExpDth_VBT2015_Cnt) / SUM(Policies_Exposed) AS q
    FROM read_parquet('{PARQUET}')
    WHERE {CORE}
      AND Smoker_Status IN ('NS', 'S')
      AND Issue_Age BETWEEN 25 AND 65
      AND Duration BETWEEN 1 AND 20
    GROUP BY ALL
    HAVING SUM(Policies_Exposed) > 0
    ORDER BY Sex, Smoker_Status, Issue_Age, Duration
) TO 'excel/vbt_rates.csv' (HEADER)
"""

duckdb.sql(query)
print(duckdb.sql("SELECT COUNT(*) AS rows FROM 'excel/vbt_rates.csv'"))
print(duckdb.sql("SELECT * FROM 'excel/vbt_rates.csv' WHERE key = 'M|NS|35|1'"))