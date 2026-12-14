import duckdb
import os
from core import PARQUET, CORE, DURATION_BAND, SIZE_GROUP

os.makedirs("tableau", exist_ok=True)

DURATION_BAND = """
    CASE
        WHEN Duration = 1 THEN '01'
        WHEN Duration = 2 THEN '02'
        WHEN Duration = 3 THEN '03'
        WHEN Duration <= 5 THEN '04-05'
        WHEN Duration <= 10 THEN '06-10'
        WHEN Duration <= 15 THEN '11-15'
        WHEN Duration <= 25 THEN '16-25'
        ELSE '26+'
    END
"""
SIZE_GROUP = "CASE WHEN Face_Amount_Band < '05' THEN 'Under 100K' ELSE '100K+' END"


def save_ae(name, group_cols):
    sql = f"""
        SELECT {group_cols},
               SUM(Death_Count) AS actual_cnt,
               SUM(ExpDth_VBT2015_Cnt) AS expected_cnt,
               SUM(Death_Count) / SUM(ExpDth_VBT2015_Cnt) AS ae_ratio_cnt,
               SUM(Death_Claim_Amount) AS actual_amt,
               SUM(ExpDth_VBT2015_Amt) AS expected_amt,
               SUM(Death_Claim_Amount) / SUM(ExpDth_VBT2015_Amt) AS ae_ratio_amt
        FROM '{PARQUET}'
        WHERE {CORE}
        GROUP BY ALL
        ORDER BY ALL
    """
    duckdb.sql(f"COPY ({sql}) TO 'tableau/{name}.csv' (HEADER)")
    print("Saved", name)


save_ae("ae_by_year", "Observation_Year")
save_ae("ae_by_face", "Face_Amount_Band")
save_ae("ae_by_sex_smoker", "Sex, Smoker_Status")
save_ae("ae_by_duration_size",
        f"{DURATION_BAND} AS duration_band, {SIZE_GROUP} AS size_group")