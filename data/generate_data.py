import pandas as pd
import numpy as np
import random

from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)
np.random.seed(42)

stores = ["Dublin", "Cork", "Galway", "Limerick", "Waterford"]

products = {
    "Electronics": {
        "Headphones": 29.99,
        "Keyboard": 39.99,
        "Mouse": 19.99,
        "Speaker": 59.99
    },
    "Clothing": {
        "T-Shirt": 14.99,
        "Jeans": 39.99,
        "Jacket": 69.99
    },
    "Groceries": {
        "Milk": 2.49,
        "Bread": 1.99,
        "Rice": 4.99
    },
    "Homeware": {
        "Lamp": 24.99,
        "Cushion": 12.99,
        "Dinner Set": 49.99
    }
}

payment_methods = ["Card", "Cash", "Online"]

start_date = datetime(2026, 9, 1)

transactions = []

for i in range(5000):

    category = random.choice(list(products.keys()))
    product = random.choice(list(products[category].keys()))

    unit_price = products[category][product]
    quantity = random.randint(1, 5)

    customer_id = random.randint(1000, 2500)

    transaction_date = start_date + timedelta(
        days=random.randint(0, 89)
    )

    transactions.append({
        "transaction_id": f"TX{10001 + i}",
        "transaction_date": transaction_date.strftime("%Y-%m-%d"),
        "store": random.choice(stores),
        "customer_id": f"C{customer_id}",
        "customer_email": f"customer{customer_id}@example.com",
        "category": category,
        "product": product,
        "quantity": quantity,
        "unit_price": unit_price,
        "total_amount": round(quantity * unit_price, 2),
        "payment_method": random.choice(payment_methods),
        "transaction_status": "Completed"
    })

clean_df = pd.DataFrame(transactions)

print("Clean dataset created:", clean_df.shape)

# Keep the original data for comparison
df = clean_df.copy()

# Select different rows for each type of error
error_rows = random.sample(range(len(df)), 580)

# Missing values
df.loc[error_rows[0:100], "customer_id"] = None
df.loc[error_rows[100:150], "customer_email"] = None

# Invalid prices and quantities
df.loc[error_rows[150:200], "unit_price"] = -50
df.loc[error_rows[200:240], "quantity"] = -3

# Inconsistent store names
df.loc[error_rows[240:300], "store"] = "dublin"

# Invalid transaction dates
df.loc[error_rows[300:340], "transaction_date"] = "2026-15-40"

# Unusually large transactions
df.loc[error_rows[340:360], "total_amount"] = 50000

# Incorrect transaction totals
df.loc[error_rows[360:440], "total_amount"] += 100

# Invalid email addresses
df.loc[error_rows[440:500], "customer_email"] = "invalid_email"

# Inconsistent payment methods
df.loc[error_rows[500:540], "payment_method"] = "card"

# Missing transaction amounts
df.loc[error_rows[540:580], "total_amount"] = np.nan

# Add duplicate transactions
duplicates = df.sample(n=100, random_state=42)

df = pd.concat([df, duplicates], ignore_index=True)

# Save both datasets inside the data folder
data_folder = Path(__file__).resolve().parent

clean_df.to_csv(
    data_folder / "clean_transactions.csv",
    index=False
)

df.to_csv(
    data_folder / "sample_transactions.csv",
    index=False
)

print("\nDatasets saved successfully!")
print("Original records:", len(clean_df))
print("Total records after corruption:", len(df))
print("Missing values:", df.isnull().sum().sum())
print("Duplicate rows:", df.duplicated().sum())

print("\nDataset preview:")
print(df.head())