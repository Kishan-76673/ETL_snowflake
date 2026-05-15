import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_sample_data():
    print("Generating sample API data...")
    api_data = [
        {"id": 1, "customer_id": 1001, "status": "Shipped", "payment_method": "Credit Card"},
        {"id": 2, "customer_id": 1002, "status": "Pending", "payment_method": "PayPal"},
        {"id": 3, "customer_id": 1003, "status": "Shipped", "payment_method": "Cash"}
    ]
    import json
    json_path = 'data/api_response.json'
    with open(json_path, 'w') as f:
        json.dump(api_data, f)
    print(f"JSON created: {json_path}")

if __name__ == "__main__":
    generate_sample_data()
