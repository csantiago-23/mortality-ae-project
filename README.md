# Mortality Actual-to-Expected (A/E) Experience Study

**Interactive dashboard:** [View on Tableau Public](https://public.tableau.com/views/MortalityAEDashboard/MortalityAEDashboard)

![Dashboard](images/dashboard.png)

I built a Python and SQL (DuckDB) pipeline on 29M+ rows of Society of Actuaries industry mortality data (2012–2019) to test how well the 2015 VBT table predicts actual deaths, and validated it by matching the SOA's published A/E results. Deaths ran 3–9% above expected while claim dollars ran 4–14% below, because small policies drive the death count and large policies drive the dollars. I then fit a quasi-Poisson GLM to separate the drivers of A/E: after controlling for mix, **face amount is the largest driver (+37% A/E for policies under $100K)**, while the apparent smoker effect disappears. In an out-of-sample back-test on 2018–2019, the GLM predicted total deaths within **0.9%**, compared with 2.5% for a flat adjustment.

## Key Findings
- **Count vs. amount A/E by year:** count 1.09 → 1.03, amount 0.96 → 0.86
- **Policy size:** A/E falls from ~1.11 under $10K to ~0.76 for $10M+
- **Selection effect:** first-year A/E is 2.88 for policies under $100K vs. 1.13 for $100K+; both converge near 1.0 by duration 26+
- **Smokers (one-way):** male smoker A/E is 1.21, the highest of any group. The GLM shows this is mostly mix (see below).

## GLM: Separating the Drivers of A/E

One-way A/E tables mix effects together. For example, small policies are concentrated in particular durations and ages, so their one-way A/E blends several effects. To separate them, I fit a **Poisson GLM with log(expected deaths) as an offset**, which models A/E directly:

> log(actual / expected) = Sex + Smoker + Size + Duration + Age + Year trend

The model was fit on 4,505 experience segments (2012–2019, Core filter). The Pearson dispersion was **14.3**, so I used **quasi-Poisson** standard errors to avoid overstating significance.

### Results (multipliers on A/E, holding all other variables constant)

| Effect | One-way ratio | GLM multiplier | 95% CI |
|---|---|---|---|
| Face amount: Under $100K vs. $100K+ | 1.17 | **1.374** | 1.356 – 1.393 |
| Duration 1 vs. 11–15 | 1.57 | **1.472** | 1.374 – 1.577 |
| Duration 16–25 vs. 11–15 | 1.12 | **1.040** | 1.020 – 1.060 |
| Smoker vs. non-smoker | 1.08 | **1.012** | 0.997 – 1.026 (not significant) |
| Male vs. female | 1.01 | 1.028 | 1.021 – 1.036 |
| Year trend (per year) | – | 0.995 | 0.994 – 0.997 |

- **Face amount is the largest driver.** After controlling for mix, policies under $100K have about 37% higher A/E, a bigger gap than the one-way tables show.
- **The apparent smoker effect is mix.** Once duration, size and age are controlled for, smoker A/E is not significantly different from non-smoker A/E; the VBT smoker rates already price it.
- **Selection wears off by year 6.** Excess mortality falls from +47% in year 1 to no significant difference by years 6–10.
- **Durations 16–25 run about 4% high.** This is the last stretch of the 2015 VBT's 25-year select period, which suggests the table's late select rates are slightly low. Plan mix (term vs. permanent), which is not in the model, may also contribute.
- **A/E falls about 0.5% per year,** consistent with mortality improvement beyond the 2015 VBT.

### Out-of-Sample Back-Test (fit on 2012–2017, predict 2018–2019)

| Method | Total error | Avg. error across duration bands |
|---|---|---|
| 2015 VBT alone | −5.1% | – |
| Flat A/E adjustment (× 1.08) | +2.5% | 12.0% |
| **GLM** | **+0.9%** | **2.4%** |

The biggest gain is in early durations: the flat adjustment missed year-1 deaths by 33.5%, the GLM by 1.3%. The main limitation is that the GLM overpredicts ages 40–69 by 2–5%, likely because A/E fell faster in 2019 than the fitted trend.

## Data
Society of Actuaries Individual Life Experience Committee (ILEC) data, 2012–2019,
from the [SOA report page](https://www.soa.org/resources/research-reports/2024/ilec-mort-2012-19).
The raw data (12 GB) is not included in this repo.

## Method
- **A/E ratio** = actual deaths ÷ expected deaths under the 2015 VBT (no mortality improvement), on both a count and an amount basis
- **Core filter** (matching the SOA report): issue age 18+, excluding post-level term
- **Validation:** results reconciled to the SOA's published A/E figures
- **GLM:** Poisson GLM with log link and a log(expected) offset, quasi-Poisson standard errors, back-tested out of sample

## How to Run
1. `python3 -m pip install -r requirements.txt`
2. Download the ILEC 2012–19 text file into `data/raw/`
3. `python3 convert.py` converts the raw text to Parquet
4. `python3 build_tables.py` builds all A/E tables into `tableau/`
5. `python3 glm_segments.py` builds the GLM segment table into `glm/`
6. `python3 glm_fit.py` fits the GLM and saves the multipliers
7. `python3 glm_backtest.py` runs the 2018–2019 back-test

## Project Structure
- `convert.py`: raw text → Parquet
- `core.py`: shared file path, Core filter, and duration/size/age band definitions
- `build_tables.py`: builds every A/E table as CSV
- `glm_segments.py`: collapses the data into 4,505 segments for the GLM
- `glm_explore.py`: one-way A/E checks by variable
- `glm_fit.py`: fits Poisson and quasi-Poisson GLMs
- `glm_backtest.py`: out-of-sample back-test
- `explore/`: one-off analysis queries
- `tableau/`: output tables for the dashboard
- `glm/`: GLM inputs and outputs (segments, coefficients, back-test)
- `images/`: dashboard screenshot

## Next Steps
- Bühlmann credibility: blend company experience with the industry table
- Pricing impact of the size and duration findings
- Mortality forecasting (Lee-Carter)