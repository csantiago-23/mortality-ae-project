import duckdb

duckdb.sql("""
    SELECT Face_Amount_Band,
           SUM(Death_Count) AS actual_cnt,
           SUM(ExpDth_VBT2015_Cnt) AS expected_cnt,
           SUM(Death_Count) / SUM(ExpDth_VBT2015_Cnt) AS ae_ratio_cnt,
           SUM(Death_Claim_Amount) AS actual_amt,
           SUM(ExpDth_VBT2015_Amt) AS expected_amt,
           SUM(Death_Claim_Amount) / SUM(ExpDth_VBT2015_Amt) AS ae_ratio_amt
    FROM 'data/processed/ilec.parquet'
    WHERE Issue_Age >= 18 AND SOA_Post_Lvl_Ind != 'PLT'
    GROUP BY Face_Amount_Band
    ORDER BY Face_Amount_Band
""").show()