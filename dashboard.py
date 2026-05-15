import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from sqlalchemy import create_engine

def generate_dashboard():
    print("Generating Analytics Dashboard...")
    
    # Snowflake connection details
    from dotenv import load_dotenv
    load_dotenv()
    
    USER = os.getenv('SNOWFLAKE_USER')
    PASSWORD = os.getenv('SNOWFLAKE_PASSWORD')
    ACCOUNT = os.getenv('SNOWFLAKE_ACCOUNT')
    DATABASE = os.getenv('SNOWFLAKE_DATABASE')
    SCHEMA = os.getenv('SNOWFLAKE_SCHEMA')
    WAREHOUSE = os.getenv('SNOWFLAKE_WAREHOUSE')
    
    # Construct SQLAlchemy Snowflake URL
    SNOWFLAKE_URL = f"snowflake://{USER}:{PASSWORD}@{ACCOUNT}/{DATABASE}/{SCHEMA}?warehouse={WAREHOUSE}"
    
    try:
        engine = create_engine(SNOWFLAKE_URL)
        conn = engine.connect()
    except Exception as e:
        print(f"Failed to connect to Snowflake: {e}")
        print("Please ensure your Snowflake credentials are set as environment variables and 'snowflake-sqlalchemy' is installed.")
        return
    
    # 1. Fetch Category Summary
    query = "SELECT * FROM category_summary ORDER BY product_count DESC LIMIT 10"
    summary_df = pd.read_sql(query, conn)
    
    # Set the style
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(14, 6))
    
    # Plot 1: Average Rating by Category
    plt.subplot(1, 2, 1)
    sns.barplot(data=summary_df, x='rating', y='main_category', hue='main_category', palette='viridis', legend=False)
    plt.title('Average Rating by Category (Top 10)')
    
    # Plot 2: Product Count by Category
    plt.subplot(1, 2, 2)
    plt.pie(summary_df['product_count'], labels=summary_df['main_category'], autopct='%1.1f%%', colors=sns.color_palette('pastel'))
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
    
    conn.close()

if __name__ == "__main__":
    generate_dashboard()
