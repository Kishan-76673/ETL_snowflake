import pandas as pd
from sqlalchemy import create_engine, text
import os
from urllib.parse import quote_plus

# --- 1. EXTRACT PHASE ---
def extract_data(csv_path):
    print("--- Phase 1: Extract ---")
    sales_df = pd.read_csv(csv_path)
    print(f"Extracted {len(sales_df)} sales records.")
    return sales_df


# --- 2. TRANSFORM PHASE ---
def transform_data(sales_df):
    print("\n--- Phase 2: Transform ---")
    stats = {'extracted': len(sales_df)}

    # a. Remove Duplicates
    sales_df = sales_df.drop_duplicates(subset=['review_id'])
    stats['after_dedup'] = len(sales_df)

    # b. Handle Null Values
    sales_df['rating'] = pd.to_numeric(sales_df['rating'], errors='coerce').fillna(0)
    sales_df['rating_count'] = pd.to_numeric(
        sales_df['rating_count'].astype(str).str.replace(',', ''), errors='coerce'
    ).fillna(0)

    # c. Currency Conversion & Cleaning
    INR_TO_USD = 0.012  # Conversion rate: 1 INR = 0.012 USD (update as needed)

    def clean_price(price_str):
        if pd.isna(price_str):
            return 0.0
        clean_str = str(price_str).replace('₹', '').replace(',', '').strip()
        try:
            return float(clean_str)
        except:
            return 0.0

    sales_df['discounted_price_inr'] = sales_df['discounted_price'].apply(clean_price)
    sales_df['actual_price_inr']     = sales_df['actual_price'].apply(clean_price)
    sales_df['discounted_price']     = (sales_df['discounted_price_inr'] * INR_TO_USD).round(2)
    sales_df['actual_price']         = (sales_df['actual_price_inr']     * INR_TO_USD).round(2)

    # d. Data Validation
    before = len(sales_df)
    sales_df = sales_df.dropna(subset=['product_id', 'review_id'])
    stats['dropped_nulls'] = before - len(sales_df)

    sales_df['rating']             = sales_df['rating'].clip(0, 5)
    sales_df['discounted_price']   = sales_df['discounted_price'].clip(lower=0)
    sales_df['actual_price']       = sales_df['actual_price'].clip(lower=0)
    sales_df['discount_percentage'] = pd.to_numeric(
        sales_df['discount_percentage'].astype(str).str.replace('%', '').str.strip(),
        errors='coerce'
    ).fillna(0).clip(0, 100)

    # e. Create Derived Columns
    sales_df['discount_amount'] = (sales_df['actual_price'] - sales_df['discounted_price']).round(2)
    sales_df['main_category']   = sales_df['category'].str.split('|').str[0]

    stats['loaded'] = len(sales_df)
    return sales_df, stats

# --- 3. LOAD PHASE ---
def load_data(df, user, password, account, database, schema, warehouse):
    print("\n--- Phase 3: Load ---")

    # 1. Base connection to ensure DB and Schema exist
    base_url   = f"snowflake://{user}:{password}@{account}/?warehouse={warehouse}"
    engine_base = create_engine(base_url)
    try:
        with engine_base.connect() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {database}"))
            conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {database}.{schema}"))
            conn.commit()
    finally:
        engine_base.dispose()

    # 2. Connection with DB and Schema selected
    db_url = f"snowflake://{user}:{password}@{account}/{database}/{schema}?warehouse={warehouse}"
    engine = create_engine(db_url)
    try:
        # Load main products table — append new records, do not drop existing data
        df.to_sql('amazon_products', engine, if_exists='append', index=False)

        # Create a summary table — replace each run as it's an aggregated view
        summary_df = df.groupby('main_category').agg({
            'discounted_price': 'mean',
            'rating': 'mean',
            'review_id': 'count'
        }).rename(columns={'review_id': 'product_count'}).reset_index()
        summary_df.to_sql('category_summary', engine, if_exists='replace', index=False)

        print("Data successfully loaded into Snowflake Data Warehouse")
        print("Tables created/updated: 'amazon_products' and 'category_summary'")
    finally:
        engine.dispose()
        print("Snowflake connection closed.")


def _validate_credentials(**kwargs):
    """Fail fast if any Snowflake env var is missing."""
    missing = [k for k, v in kwargs.items() if not v]
    if missing:
        raise EnvironmentError(
            f"Missing Snowflake credentials: {', '.join(missing)}. "
            "Check your .env file."
        )


def _print_etl_summary(stats: dict):
    duplicates_removed = stats['extracted'] - stats['after_dedup']
    print("\n" + "=" * 45)
    print("          ETL RUN SUMMARY")
    print("=" * 45)
    print(f"  Records Extracted      : {stats['extracted']}")
    print(f"  Duplicates Removed     : {duplicates_removed}")
    print(f"  Null Rows Dropped      : {stats['dropped_nulls']}")
    print(f"  Records Loaded         : {stats['loaded']}")
    print(f"  Records Lost (total)   : {stats['extracted'] - stats['loaded']}")
    print("=" * 45)

if __name__ == "__main__":
    CSV_FILE = 'data/amazon.csv'

    # Pre-step: generate supporting data files
    from scripts.data_generator import generate_sample_data
    generate_sample_data()

    # Snowflake connection details
    from dotenv import load_dotenv
    load_dotenv()

    USER      = os.getenv('SNOWFLAKE_USER')
    PASSWORD  = quote_plus(os.getenv('SNOWFLAKE_PASSWORD'))
    ACCOUNT   = os.getenv('SNOWFLAKE_ACCOUNT')
    DATABASE  = os.getenv('SNOWFLAKE_DATABASE')
    SCHEMA    = os.getenv('SNOWFLAKE_SCHEMA')
    WAREHOUSE = os.getenv('SNOWFLAKE_WAREHOUSE')

    # Validate all credentials before doing any work
    _validate_credentials(
        SNOWFLAKE_USER=USER, SNOWFLAKE_PASSWORD=PASSWORD,
        SNOWFLAKE_ACCOUNT=ACCOUNT, SNOWFLAKE_DATABASE=DATABASE,
        SNOWFLAKE_SCHEMA=SCHEMA, SNOWFLAKE_WAREHOUSE=WAREHOUSE
    )

    # Execute ETL
    s_df              = extract_data(CSV_FILE)
    clean_df, stats   = transform_data(s_df)

    print("\n[INFO] Starting Snowflake load. Ensure 'snowflake-sqlalchemy' is installed.")
    load_data(clean_df, USER, PASSWORD, ACCOUNT, DATABASE, SCHEMA, WAREHOUSE)

    # Print run summary
    _print_etl_summary(stats)
    print("\nETL Job Completed Successfully!")
