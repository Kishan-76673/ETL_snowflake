import pandas as pd
import numpy as np
import re
from sqlalchemy import create_engine, text
import json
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
    
    # a. Remove Duplicates
    initial_count = len(sales_df)
    sales_df = sales_df.drop_duplicates(subset=['review_id'])
    print(f"Removed {initial_count - len(sales_df)} duplicate records.")

    # b. Handle Null Values
    sales_df['rating'] = pd.to_numeric(sales_df['rating'], errors='coerce').fillna(0)
    sales_df['rating_count'] = pd.to_numeric(
        sales_df['rating_count'].astype(str).str.replace(',', ''), errors='coerce'
    ).fillna(0)
    print("Handled missing values for ratings.")

    # c. Currency Conversion & Cleaning
    def clean_price(price_str):
        if pd.isna(price_str):
            return 0.0
        # Remove currency symbol and commas
        clean_str = str(price_str).replace('₹', '').replace(',', '')
        try:
            return float(clean_str)
        except:
            return 0.0

    sales_df['discounted_price'] = sales_df['discounted_price'].apply(clean_price)
    sales_df['actual_price'] = sales_df['actual_price'].apply(clean_price)
    print("Cleaned and converted currency columns.")

    # d. Data Validation
    # Ensure ratings are within 0-5 bounds
    sales_df['rating'] = sales_df['rating'].clip(0, 5)
    print("Validated ratings bounds.")

    # e. Create Derived Columns
    sales_df['discount_amount'] = (sales_df['actual_price'] - sales_df['discounted_price']).round(2)
    print("Calculated 'discount_amount' column.")

    print("Prepared transformed data for loading.")
    return sales_df

# --- 3. LOAD PHASE ---
def load_data(df, user, password, account, database, schema, warehouse):
    print("\n--- Phase 3: Load ---")
    
    # 1. Base connection to ensure DB and Schema exist
    base_url = f"snowflake://{user}:{password}@{account}/?warehouse={warehouse}"
    engine_base = create_engine(base_url)
    
    with engine_base.connect() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {database}"))
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {database}.{schema}"))
        conn.commit()
    engine_base.dispose()
    
    # 2. Connection with DB and Schema selected
    db_url = f"snowflake://{user}:{password}@{account}/{database}/{schema}?warehouse={warehouse}"
    engine = create_engine(db_url)
    
    # Load into SQL Table
    df.to_sql('amazon_products', engine, if_exists='replace', index=False)
    
    # Create a summary table
    # Extract main category from the pipe-separated category string
    df['main_category'] = df['category'].str.split('|').str[0]
    summary_df = df.groupby('main_category').agg({
        'discounted_price': 'mean',
        'rating': 'mean',
        'review_id': 'count'
    }).rename(columns={'review_id': 'product_count'}).reset_index()
    
    summary_df.to_sql('category_summary', engine, if_exists='replace', index=False)
    
    print("Data successfully loaded into Snowflake Data Warehouse")
    print("Tables created: 'amazon_products' and 'category_summary'")

if __name__ == "__main__":
    CSV_FILE = 'data/amazon.csv'
    
    # Snowflake connection details
    from dotenv import load_dotenv
    load_dotenv()
    
    USER = os.getenv('SNOWFLAKE_USER')
    PASSWORD = quote_plus(os.getenv('SNOWFLAKE_PASSWORD'))
    ACCOUNT = os.getenv('SNOWFLAKE_ACCOUNT')  # e.g. ufh81884.ap-south-1
    DATABASE = os.getenv('SNOWFLAKE_DATABASE')
    SCHEMA = os.getenv('SNOWFLAKE_SCHEMA')
    WAREHOUSE = os.getenv('SNOWFLAKE_WAREHOUSE')
    
    # Execute ETL
    s_df = extract_data(CSV_FILE)
    clean_df = transform_data(s_df)
    
    # Note: To run this, you need to install the connector: pip install snowflake-sqlalchemy
    print("\n[INFO] Starting Snowflake load. Ensure credentials are set and 'snowflake-sqlalchemy' is installed.")
    load_data(clean_df, USER, PASSWORD, ACCOUNT, DATABASE, SCHEMA, WAREHOUSE) # Uncomment to execute real load
    
    print("\nETL Job Completed Successfully!")
