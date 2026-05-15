# Amazon Sales Data ETL & Analytics Pipeline

## 🚀 Project Overview
This project implements a production-grade ETL (Extract, Transform, Load) pipeline designed to migrate Amazon product and sales data into a Snowflake Data Warehouse. It further provides a visual dashboard for business intelligence insights, focusing on product ratings and category performance.

---

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Data Manipulation:** Pandas, NumPy
- **Database Logic:** SQLAlchemy, Snowflake-SQLAlchemy
- **Data Warehouse:** Snowflake
- **Visualization:** Matplotlib, Seaborn
- **Environment Management:** Python-dotenv

---

## ⚙️ ETL Flow
### 1. Extract
- Ingests raw product data from `data/amazon.csv`.
- Scalable design to support multiple sources (CSV, JSON, APIs).

### 2. Transform
- **Data Cleaning:** Removes duplicate records based on unique identifiers.
- **Null Handling:** Imputes missing values for ratings and product counts.
- **Currency Processing:** Converts currency strings (e.g., ₹ symbols) into numeric floats for calculation.
- **Business Logic:** Calculates derived columns such as `discount_amount`.
- **Validation:** Ensures data integrity (e.g., ratings clipped to 0-5 range).

### 3. Load
- Connects to **Snowflake** using secure credentials.
- Automatically creates necessary Databases and Schemas if they do not exist.
- Populates two main reporting tables:
    - `amazon_products`: Full cleaned dataset.
    - `category_summary`: Aggregated category-wise performance metrics.

---

## 📊 Analytics Dashboard
The project includes a visualization script that generates an automated report (`output/amazon_analytics_report.png`) showing:
1. **Average Rating by Category:** Identifying top-performing product segments.
2. **Product Distribution:** Market share visualization across different categories.

---

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/Kishan-76673/ETL_snowflake.git
cd ETL_snowflake
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the root directory with your Snowflake credentials:
```env
SNOWFLAKE_USER="your_username"
SNOWFLAKE_PASSWORD="your_password"
SNOWFLAKE_ACCOUNT="your_account_identifier"
SNOWFLAKE_DATABASE="amazon_analytics"
SNOWFLAKE_SCHEMA="SNOWFLAKE"
SNOWFLAKE_WAREHOUSE="COMPUTE_WH"
```

### 4. Run the Pipeline
```bash
python etl_pipeline.py
```

### 5. Generate Dashboard
```bash
python dashboard.py
```

---

## 📁 Project Structure
- `etl_pipeline.py`: Main ETL logic.
- `dashboard.py`: Visualization and reporting.
- `data/`: Source datasets.
- `output/`: Generated reports and logs.
- `scripts/`: Helper utilities and data generators.
- `.env`: (Ignored) Configuration for sensitive credentials.

---

## 🤝 Contributing
Contributions are welcome! Please fork the repository and create a pull request with your changes.

## 📄 License
This project is licensed under the MIT License.
