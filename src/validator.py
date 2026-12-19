
import pandas as pd
import numpy as np


def validate_data(df):

    results = []

    def add_result(rule, mask, severity):
        count = int(mask.sum())

        results.append({
            "validation_rule": rule,
            "invalid_records": count,
            "invalid_percentage": round(
                count / len(df) * 100, 2
            ) if len(df) else 0,
            "severity": severity,
            "status": "Failed" if count > 0 else "Passed"
        })

    # Rule 1: Invalid quantity
    add_result(
        "Non-positive quantity",
        df["quantity"] <= 0,
        "High"
    )

    # Rule 2: Invalid unit price
    add_result(
        "Non-positive unit price",
        df["unit_price"] <= 0,
        "High"
    )

    # Rule 3: Invalid total amount
    add_result(
        "Non-positive total amount",
        df["total_amount"] <= 0,
        "High"
    )

    # Rule 4: Incorrect transaction calculation
    expected_total = df["quantity"] * df["unit_price"]

    incorrect_total = (
        df["total_amount"].notna()
        & ~np.isclose(
            df["total_amount"],
            expected_total,
            atol=0.01,
            rtol=0
        )
    )

    add_result(
        "Incorrect transaction amount",
        incorrect_total,
        "Critical"
    )

    # Rule 5: Invalid email format
    valid_email = df["customer_email"].astype(
        "string"
    ).str.match(
        r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
        na=False
    )

    invalid_email = (
        df["customer_email"].notna()
        & ~valid_email
    )

    add_result(
        "Invalid email format",
        invalid_email,
        "Medium"
    )

    # Rule 6: Duplicate transaction IDs
    add_result(
        "Duplicate transaction ID",
        df["transaction_id"].duplicated(),
        "High"
    )

    # Rule 7: Invalid transaction dates
    dates = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    add_result(
        "Invalid transaction date",
        dates.isna(),
        "High"
    )

    # Rule 8: Missing customer IDs
    add_result(
        "Missing customer ID",
        df["customer_id"].isna(),
        "Medium"
    )

    # Rule 9: Missing transaction amounts
    add_result(
        "Missing transaction amount",
        df["total_amount"].isna(),
        "Critical"
    )
 # Rule 10: Invalid store names
    valid_stores = [
        "Dublin", "Cork", "Galway",
        "Limerick", "Waterford"
    ]

    add_result(
        "Invalid store name",
        ~df["store"].isin(valid_stores),
        "Medium"
    )

    # Rule 11: Invalid payment methods
    valid_payments = ["Card", "Cash", "Online"]

    add_result(
        "Invalid payment method",
        ~df["payment_method"].isin(valid_payments),
        "Medium"
    )

    # Rule 12: Missing customer emails
    add_result(
        "Missing customer email",
        df["customer_email"].isna(),
        "Medium"
    )

    return pd.DataFrame(results)
   