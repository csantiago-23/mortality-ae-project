import duckdb

duckdb.sql("""
    SELECT Observation_Year,
        SUM(Death_Claim_Amount) AS actual_amt,
        SUM(ExpDth_VBT2015_Amt) AS expected_amt,
        SUM(Death_Claim_Amount) / SUM(ExpDth_VBT2015_Amt) AS ae_ratio_amt
    FROM 'data/processed/ilec.parquet'
    GROUP BY Observation_Year
    ORDER BY Observation_Year
""").show()




