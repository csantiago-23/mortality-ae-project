# Mortality Actual-to-Expected (A/E) Experience Study

## Why I Built This

I'm a Statistics & Data Science student at UC Santa Barbara preparing for an actuarial career. I wanted to work with real industry data instead of textbook examples, so I took on the SOA's full 2012–2019 mortality dataset while I was still learning SQL and Python. The goal was simple: test whether the industry's standard mortality table actually matches what happens, and if not, why.

**Interactive dashboard:** [View on Tableau Public](https://public.tableau.com/views/MortalityAEDashboard/MortalityAEDashboard)

![Dashboard](images/dashboard.png)

I built a Python and SQL (DuckDB) pipeline on 29M+ rows of Society of Actuaries industry mortality data (2012–2019) to test how well the 2015 VBT table predicts actual deaths, and validated it by matching the SOA's published A/E results. Deaths ran 3–9% above expected while claim dollars ran 4–14% below, because small policies drive the death count and large policies drive the dollars. I then fit a quasi-Poisson GLM to separate the drivers of A/E: after controlling for mix, **face amount is the largest driver (+37% A/E for policies under $100K)**, while the apparent smoker effect disappears. In an out-of-sample back-test on 2018–2019, the GLM predicted total deaths within **0.9%**, compared with 2.5% for a flat adjustment. Finally, I built an Excel pricing model showing that the 2015 VBT would **underprice 20-year term policies under $100K by 21–57%**.

## Key Findings
- **Count vs. amount A/E by year:** count 1.09 → 1.03, amount 0.96 → 0.86
- **Policy size:** A/E falls from ~1.11 under $10K to ~0.76 for $10M+
- **Selection effect:** first-year A/E is 2.88 for policies under $100K vs. 1.13 for $100K+; both converge near 1.0 by duration 26+
- **Smokers (one-way):** male smoker A/E is 1.21, the highest of any group. The GLM shows this is mostly mix (see below).
- **Pricing impact:** applying the GLM to a 20-year term policy raises premiums 21–57% for small policies, while large-policy errors range from +14% to −10% depending on issue age.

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

## Excel Pricing Model: What the A/E Findings Mean for Price

![Excel pricing summary](images/excel_summary.png)

`excel/term_pricing_model.xlsx` prices a 20-year term policy from 2015 VBT select rates, exported from the ILEC data with `export_rates.py`. It uses the **equivalence principle**: net premium = PV of death benefits ÷ PV of a $1 annual premium. It then applies the GLM's A/E multipliers (sex, smoker, size, policy year and attained age) year by year, to show how the experience study changes the price. Users change the inputs (age, sex, smoker status, face amount, interest rate) and every premium, table and chart updates automatically.

**Findings (male non-smoker, 20-year term):**
- The 2015 VBT underprices policies under $100K by **21–57%** at every issue age, with the largest gap at young ages.
- For $100K+ policies, the error runs from **+14% (age 25) to −10% (age 65)**, so the table overcharges older, larger policies.
- The main driver is early-duration mortality: year-1 A/E is about 2.3× for small policies.
- Sex and smoker status change results by under 3 points, since the VBT already prices them well.

**Assumptions:** 4% interest, 20% expense and profit load, no lapses; A/E factors from the quasi-Poisson GLM applied multiplicatively.

## Decisions & What I Learned

- **DuckDB over pandas.** The raw file is 12 GB, more than my laptop's memory. DuckDB queries Parquet files directly from disk, so I could run SQL on 29M+ rows without loading them all at once.
- **Parquet over the raw text file.** Converting once made every later query much faster, and it let me delete the 12 GB text file after my disk filled up.
- **Validate before analyzing.** I didn't trust any result until my A/E ratios matched the SOA's published report. That check caught several filter mistakes early.
- **One source of truth.** When the same duration, size and age groupings were needed in several scripts, I moved them into `core.py` so every output used identical definitions.
- **Quasi-Poisson instead of plain Poisson.** My first GLM looked extremely precise, but the dispersion test showed the data varied 14× more than Poisson assumes. Correcting for that made the smoker effect no longer significant, the most important lesson of the project.
- **A back-test, not just a good fit.** A model that only describes data it has seen proves little, so I held out 2018–2019 and predicted it.
- **Excel for pricing.** Actuaries price in Excel, so I built the pricing model there to show how the GLM findings turn into a premium.

**What I'd do next:** add lapses to the pricing model, apply Bühlmann credibility, and compare the GLM against gradient boosting.

## Data
Society of Actuaries Individual Life Experience Committee (ILEC) data, 2012–2019,
from the [SOA report page](https://www.soa.org/resources/research-reports/2024/ilec-mort-2012-19).
The raw data (12 GB) is not included in this repo.

## Method
- **A/E ratio** = actual deaths ÷ expected deaths under the 2015 VBT (no mortality improvement), on both a count and an amount basis
- **Core filter** (matching the SOA report): issue age 18+, excluding post-level term
- **Validation:** results reconciled to the SOA's published A/E figures
- **GLM:** Poisson GLM with log link and a log(expected) offset, quasi-Poisson standard errors, back-tested out of sample
- **Pricing:** equivalence-principle net premiums from VBT select rates, adjusted by GLM A/E factors, with sensitivity tables by issue age and policy size


## How to Run
1. `python3 -m pip install -r requirements.txt`
2. Download the ILEC 2012–19 text file into `data/raw/`
3. `python3 convert.py` converts the raw text to Parquet
4. `python3 build_tables.py` builds all A/E tables into `tableau/`
5. `python3 glm_segments.py` builds the GLM segment table into `glm/`
6. `python3 glm_fit.py` fits the GLM and saves the multipliers
7. `python3 glm_backtest.py` runs the 2018–2019 back-test
8. `python3 export_rates.py` exports VBT rates to `excel/vbt_rates.csv`; open `excel/term_pricing_model.xlsx` to price policies


## Project Structure
- `convert.py`: raw text → Parquet
- `core.py`: shared file path, Core filter, and duration/size/age band definitions
- `build_tables.py`: builds every A/E table as CSV
- `glm_segments.py`: collapses the data into 4,505 segments for the GLM
- `glm_explore.py`: one-way A/E checks by variable
- `glm_fit.py`: fits Poisson and quasi-Poisson GLMs
- `glm_backtest.py`: out-of-sample back-test
- `export_rates.py`: exports 2015 VBT select rates for the Excel model
- `explore/`: one-off analysis queries
- `tableau/`: output tables for the dashboard
- `glm/`: GLM inputs and outputs (segments, coefficients, back-test)
- `excel/`: term pricing model and VBT rate table
- `images/`: dashboard and pricing model screenshots

## Next Steps
- Bühlmann credibility: blend company experience with the industry table
- Add lapses to the pricing model to capture anti-selective lapse
- Mortality forecasting (Lee-Carter)