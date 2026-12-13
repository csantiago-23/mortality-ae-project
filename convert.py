import duckdb

path = "data/raw/ILEC_2012_19 - 20240429.txt"

duckdb.sql(f"""
    COPY (
        SELECT * FROM read_csv('{path}',
            types={{'Preferred_Indicator': 'VARCHAR'}})
    )
    TO 'data/processed/ilec.parquet' (FORMAT parquet)
""")

print("Done!")