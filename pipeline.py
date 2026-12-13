"""
pipeline.py - Prefect orchestration of the housing/social-housing ETL

workflow: ingest -> raw storage -> clean/transform -> processed storage
-> analysis. This shows the pipeline as defined, dependent, retryable
stages rather than a linear notebook script.

Run with: python pipeline.py
"""

from prefect import flow, task, get_run_logger
import pandas as pd

from db_utils import get_postgres_engine  # reuse your existing helper

# STAGE 1: Ingestion 

@task(retries=2, retry_delay_seconds=10, name="ingest-social-housing")
def ingest_social_housing_raw():
    logger = get_run_logger()
    logger.info("Ingesting social housing data from source...")
    # TODO: 
    raise NotImplementedError("Paste your social housing ingestion + MongoDB insert code here.")


@task(retries=2, retry_delay_seconds=10, name="ingest-property-prices")
def ingest_property_prices_raw():
    logger = get_run_logger()
    logger.info("Ingesting property price data from source...")
    # TODO: paste your existing property price ingestion code here.
    raise NotImplementedError("Paste your property price ingestion code here.")

# STAGE 2: Load and validate the cleaned, integrated table 

@task(name="load-processed-table")
def load_processed_table() -> pd.DataFrame:
    logger = get_run_logger()
    engine = get_postgres_engine()
    df = pd.read_sql("SELECT * FROM county_quarter_summary", engine)
    logger.info(f"Loaded {len(df)} rows from county_quarter_summary.")
    return df


@task(name="validate-processed-table")
def validate_processed_table(df: pd.DataFrame) -> pd.DataFrame:
    logger = get_run_logger()
    expected_counties = 26
    actual_counties = df["county"].nunique()
    if actual_counties != expected_counties:
        raise ValueError(f"Data quality check failed: expected {expected_counties} counties, found {actual_counties}.")
    logger.info(f"Validation passed: {actual_counties} counties present, {len(df)} rows total.")
    return df

# STAGE 3: Analysis smoke test - reruns the core RQ3 correlation as proof
# the full pipeline, end to end, produces data the analysis can actually use.

@task(name="analysis-smoke-test")
def run_analysis_smoke_test(df: pd.DataFrame) -> dict:
    from scipy import stats
    logger = get_run_logger()

    def quarter_to_sortable(year_quarter_string):
        return int(year_quarter_string[:4]) * 4 + int(year_quarter_string[5])

    overlap = df.dropna(subset=["schemes_reported"]).copy()
    overlap["quarter_ordinal"] = overlap["quarter"].apply(quarter_to_sortable)
    overlap = overlap.sort_values(["county", "quarter_ordinal"])
    overlap["quarter_gap"] = overlap.groupby("county")["quarter_ordinal"].diff()
    overlap["price_growth"] = overlap.groupby("county")["median_price"].pct_change()
    growth_data = overlap[(overlap["quarter_gap"] == 1) & overlap["price_growth"].notna()]

    rho, p_value = stats.spearmanr(growth_data["total_units"], growth_data["price_growth"])
    logger.info(f"RQ3 smoke test: rho={rho:.3f}, p={p_value:.3f} on {len(growth_data)} rows.")
    return {"rho": rho, "p_value": p_value, "n": len(growth_data)}

# The flow - it defines how the stages depend on each other.

@flow(name="ireland-housing-etl-pipeline")
def housing_etl_pipeline():
    logger = get_run_logger()
    logger.info("Starting Ireland housing ETL pipeline.")

    # Uncomment once your real ingestion code is pasted into the two
    # tasks above - left off for now so the rest of the pipeline is
    # runnable and demonstrable today without blocking on that code.
    # ingest_social_housing_raw()
    # ingest_property_prices_raw()

    df = load_processed_table()
    df = validate_processed_table(df)
    results = run_analysis_smoke_test(df)

    logger.info(f"Pipeline complete. Results: {results}")
    return results


if __name__ == "__main__":
    housing_etl_pipeline()