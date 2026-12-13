Property-Price Growth and Social-Housing Delivery Across Irish Counties: An Association Study


# Property-Price Growth and Social-Housing Delivery in Ireland

This project asks a simple, real question: in Ireland, did counties that
got more social housing built also see their property prices grow
differently? It takes two public datasets , one on property sales, one
on social housing construction as it cleans them up, stores them properly in the
databases, and then tests whether the two are actually linked, using the
real statistical tests rather than just eyeballing a chart.

# Research questions: 

RQ1 — Property-price trends
how have house prices, sales volumes, and price growth moved across Irish counties over time?

RQ2 — Social-housing scale and progress
how much social housing has been delivered, county by county, and how far through the pipeline has it gotten (planning → tender → on site → completed)?

RQ3 — Association between prices and social housing
do counties with more social-housing activity also see different property-price growth?

RQ4 — Dublin vs non-Dublin counties
does that relationship look different in Dublin than in the rest of the country?



# Datasets [Two public, government-published sources:]

1. Residential Property Price Register (PSRA) — structured CSV, every
   residential sale in Ireland since Jan 2010, published under the
   Property Services (Regulation) Act 2011, Section 86. Obtained as 12
   yearly CSVs (2010–2021) via data.gov.ie / Smart Dublin. 518,542 rows
   after removing 797 exact duplicates.
2. Social Housing Construction Status Reports — semi-structured JSON,
   published quarterly by the Dept. of Housing, Local Government and
   Heritage via data.gov.ie's Housing theme. 11 quarterly files, Q4 2018
   – Q3 2021 (no standalone Q1 2020 file — folded into Q2 2020 due to
   COVID). 22,336 raw scheme-stage rows.

Both are the open government data, published on the statutory/departmental
basis, used here only in aggregated county-quarter form — no
individual-level data is present or re-identifiable.




# Architecture

raw CSV/JSON
- MongoDB (raw social-housing JSON, kept close to its original shape)
- PostgreSQL staging tables (raw property sales)
- cleaning & transformation (fixing encoding, date/price parsing, entity
  resolution, LA-to-county mapping, gap detection)
- one combined table: county_quarter_summary
  (1,248 rows, 26 counties, 48 price quarters)
- analysis notebooks (07, 08, 09) -> statistical results and charts
- app.py (Streamlit dashboard, reads county_quarter_summary live)
- pipeline.py (optional Prefect orchestration of the above)


 
# Repository Structure

1] src

    -ingestion/ # downloads / loads raw CSV+JSON into Mongo/Postgres                               [Pulls the raw CSV/JSON into Mongo & Postgres]

    -processing/ # cleaning, transformation, entity matching

    -db/ # db_utils.py - get_postgres_engine() etc.

2] notebooks

   -07_association_tests.ipynb # RQ3/RQ4 regression + correlation
   -08_rq3_rq4_charts.ipynb # supporting static charts
   -09_descriptive_eda.ipynb # RQ1/RQ2 price & housing trends
   -data/raw/ # sample/download instructions only - not full data

3] visualizations/ # exported chart images used in the report
   -streamlit/ config.toml # dashboard dark theme - must stay next to app.py
   -app.py # Streamlit dashboard
   -pipeline.py # Prefect orchestration (optional)
   -requirements.txt
   -env.example # copy to .env and fill in real values - never commit .env
   -README.md


# Requirements

- Python 3.10+
- PostgreSQL and MongoDB (locally installed, or via `docker compose up -d`
  if a `docker-compose.yml` is included)
-pandas
-requests
-python-dotenv
-SQLAlchemy
-psycopg2-binary
-pymongo
-rapidfuzz
-jupyter
-ipykernel
-matplotlib
-plotly
-scipy
-statsmodels
-streamlit
-prefect


Install with:
-pip install -r requirements.txt

# Setup

1. Copy .env.example to .env and fill in your real database credentials/connection     strings., .env is git-ignored — never commit it.

2. Start Postgres and MongoDB (Docker Compose, or your own local
   instances).

3. Create and activate a virtual environment, then install dependencies.

4. Run the ingestion scripts / notebooks in order to load raw data into
   Mongo and Postgres, then clean, transform, and integrate into
   county_quarter_summary.

5. Run the notebooks 07, 08, 09 to reproduce the statistical tests and
   charts referenced in the report.


# Running the Dashboard

- streamlit run app.py

- Opens an interactive version of the analysis, built so someone without a stats background can still follow what's going on. Keep the .streamlit folder sitting right next to app.py— that's what gives it the dark theme. It reads live from county_quarter_summary, so it
always reflects whatever's currently in the database, not a frozen copy.

# Running the Orchestrated Pipeline (optional)

- python pipeline.py
- Wraps the load/validate/analysis steps as the Prefect tasks with retries and
logging. Runs as the local/ephemeral Prefect flow — no separate server
required.



# Key Findings (summary — see report for full detail)

- Is there a link , not really, Counties that delivered more social housing didn't see meaningfully different property-price growth — that held up whether housing activity was counted as one combined number or split into planning/on-site/completed stages separately. Dublin didn't stand out as an exception either, though with only 9 data points for Dublin
specifically, a real difference could easily have been missed just from having so little data to work with.

- Price growth was significantly higher during COVID-affected quarters
than before (Mann-Whitney p = 0.020) — the one robust significant result in the study.

# Assumptions and Limitations

- overs Q4 2018 to Q3 2021 only — the one stretch where both datasets
  can be fairly compared. Not extended further.
- Compares by county, not individual local authority — Dublin, Cork,
  and Galway each combine a few local authorities into one county
  figure.
- Shows a statistical relationship, not a cause-and-effect one — nothing
  here proves one causes the other, only whether they move together.
- The significance tests account for some real messiness in the data
  (uneven spread, non-normal patterns), but with only 26 counties, some
  finer-grained corrections weren't reliable enough to apply.
- Dublin has very few data points in the Dublin-vs-rest comparison, so
  that specific test is underpowered — not finding a difference isn't
  the same as proving there isn't one.


# Data Sources

- Residential Property Price Register — Property Services Regulatory
  Authority, via data.gov.ie / Smart Dublin. [CSV]

- Social Housing Construction Status Reports — Dept. of Housing, Local
  Government and Heritage, via data.gov.ie (Housing theme). [JSON]
















