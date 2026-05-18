import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from urllib.parse import quote_plus
from sqlalchemy import create_engine

def generate_dashboard():
    print("Generating Analytics Dashboard...")

    # Snowflake connection details
    from dotenv import load_dotenv
    load_dotenv()

    USER      = os.getenv('SNOWFLAKE_USER')
    PASSWORD  = quote_plus(os.getenv('SNOWFLAKE_PASSWORD'))  # D1: encode special chars like @
    ACCOUNT   = os.getenv('SNOWFLAKE_ACCOUNT')
    DATABASE  = os.getenv('SNOWFLAKE_DATABASE')
    SCHEMA    = os.getenv('SNOWFLAKE_SCHEMA')
    WAREHOUSE = os.getenv('SNOWFLAKE_WAREHOUSE')

    # D2: Ensure output directory exists before saving any file
    os.makedirs('output', exist_ok=True)

    # Construct SQLAlchemy Snowflake URL
    SNOWFLAKE_URL = f"snowflake://{USER}:{PASSWORD}@{ACCOUNT}/{DATABASE}/{SCHEMA}?warehouse={WAREHOUSE}"

    engine = None
    try:
        engine = create_engine(SNOWFLAKE_URL)
        conn   = engine.connect()

        # 1. Fetch Category Summary
        query      = "SELECT * FROM category_summary ORDER BY product_count DESC LIMIT 10"
        summary_df = pd.read_sql(query, conn)
        conn.close()  # close cursor-level connection after query is done

        # Set the style
        sns.set_theme(style="whitegrid")
        plt.figure(figsize=(14, 6))

        # Plot 1: Average Rating by Category
        plt.subplot(1, 2, 1)
        sns.barplot(data=summary_df, x='rating', y='main_category',
                    hue='main_category', palette='viridis', legend=False)
        plt.title('Average Rating by Category (Top 10)')

        # Plot 2: Product Count by Category
        plt.subplot(1, 2, 2)
        plt.pie(summary_df['product_count'], labels=summary_df['main_category'],
                autopct='%1.1f%%', colors=sns.color_palette('pastel'))
        plt.title('Product Distribution by Category')

        # Save the dashboard
        report_path = 'output/amazon_analytics_report.png'
        plt.tight_layout()
        plt.savefig(report_path)
        plt.close()

        print(f"Dashboard Image Generated: {report_path}")

        # Print a text summary for the console
        print("\n" + "="*50)
        print("   AMAZON PRODUCTS SUMMARY (Top 10 Categories)")
        print("="*50)
        print(summary_df.to_string(index=False))
        print("="*50)

    except Exception as e:
        print(f"Failed to generate dashboard: {e}")
        print("Ensure Snowflake credentials are set and 'snowflake-sqlalchemy' is installed.")
    finally:
        if engine:
            engine.dispose()  # D3: always release the connection pool

if __name__ == "__main__":
    generate_dashboard()
