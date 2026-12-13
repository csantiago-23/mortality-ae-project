import duckdb

duckdb.sql("""
    SELECT
        CASE
            WHEN Duration = 1 THEN '01'
            WHEN Duration = 2 THEN '02'
            WHEN Duration = 3 THEN '03'
            WHEN Duration <= 5 then '04-05'
            WHEN Duration <= 10 THEN '06-10'
            WHEN Duration <= 15 THEN '11-15'
            WHEN Duration <= 25 THEN '16-25'
            ELSE '26+'
        END AS duration_band, 
        CASE WHEN Face_Amount_Band < '05' THEN 'Under 100K' ELSE '100K+' END AS size_group,
        SUM(Death_Count) AS actual_cnt,
        SUM(ExpDth_VBT2015_Cnt) AS expected_cnt,
        SUM(Death_Count) / SUM(ExpDth_VBT2015_Cnt) AS ae_ratio_cnt,
        SUM(Death_Claim_Amount) / SUM(ExpDth_Vbt2015_Amt) AS ae_ratio_amt
    FROM 'data/processed/ilec.parquet'
    WHERE Issue_Age >= 18 AND SOA_Post_Lvl_Ind != 'PLT'
    GROUP BY duration_band, size_group
    ORDER BY size_group, duration_band
""").show(max_width=250)


