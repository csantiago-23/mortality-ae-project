PARQUET = "data/processed/ilec.parquet"
CORE = "Issue_Age >= 18 AND SOA_Post_Lvl_Ind != 'PLT'"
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
AGE_BAND = """
CASE
    WHEN Attained_Age < 40 THEN '<40'
    WHEN Attained_Age < 50 THEN '40-49'
    WHEN Attained_Age < 60 THEN '50-59'
    WHEN Attained_Age < 70 THEN '60-69'
    WHEN Attained_Age < 80 THEN '70-79'
    ELSE '80+'
END
"""