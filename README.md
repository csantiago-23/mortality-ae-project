# Mortality Actual-to-Expected (A/E) Experience Study

**Interactive dashboard:** [View on Tableau Public](https://public.tableau.com/views/MortalityAEDashboard/MortalityAEDashboard)

![Dashboard](images/dashboard.png)

I built a Python and SQL (DuckDB) pipeline on 29M+ rows of Society of Actuaries industry mortality data (2012–2019) to test how well the 2015 VBT table predicts actual deaths, and validated it by matching the SOA's published A/E results. Deaths ran 3–9% above expected while claim dollars ran 4–14% below, because small policies drive the death count and large policies drive the dollars. The biggest gap is right after underwriting: small policies (under $100K) had 2.9× the expected deaths in their first year versus 1.13× for larger ones, which suggests the table's early-year discount is too generous for small policies.

## Key Findings
- [Count vs. amount A/E by year: count 1.09 → 1.03, amount 0.96 → 0.86]
- [Policy size: A/E falls from ~1.11 under $10K to ~0.76 for $10M+]
- [Smokers: male smoker A/E 1.21, highest of any group]
- [Selection effect: first-year A/E 2.88 for policies under $100K vs. 1.13 for $100K+; both converge near 1.0 by duration 26+]

## Data
Society of Actuaries Individual Life Experience Committee (ILEC) data, 2012–2019,
from the [SOA report page](https://www.soa.org/resources/research-reports/2024/ilec-mort-2012-19).
The raw data (12 GB) is not included in this repo.

## Method
- **A/E ratio** = actual deaths ÷ expected deaths under the 2015 VBT (no mortality improvement), on both a count and an amount basis
- **Core filter** (matching the SOA report): issue age 18+, excluding post-level term
- **Validation:** results reconciled to the SOA's published A/E figures

## How to Run
1. `pip3 install -r requirements.txt`
2. Download the ILEC 2012–19 text file into `data/raw/`
3. `python3 convert.py` converts the raw text to Parquet
4. `python3 build_tables.py` builds all A/E tables into `tableau/`

## Project Structure
- `convert.py`: raw text → Parquet
- `core.py`: shared file path and Core filter
- `build_tables.py`: builds every A/E table as CSV
- `explore/`: one-off analysis queries
- `tableau/`: output tables for the dashboard
- `images/`: dashboard screenshot

## Next Steps
Poisson GLM, Bühlmann credibility, and pricing impact, mortality forecasting.
