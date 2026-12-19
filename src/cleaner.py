
import pandas as pd
import numpy as np
from datetime import datetime, timezone


# Available cleaning operations
cleaning_actions = [
    "Remove exact duplicates",
    "Correct transaction amounts",
    "Fill missing transaction amounts",
    "Standardise store names",
    "Standardise payment methods"
]


def record_change(audit_log, action, affected_records, reason):

    audit_log.append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "affected_records": int(affected_records),
        "reason": reason,
        "status": "Applied" if affected_records > 0 else "No changes"
    })


def clean_data(df, approved_actions=None):

    # Protect the original dataset
    cleaned_df = df.copy(deep=True)

    audit_log = []

    # No approval means no cleaning
    if approved_actions is None:
        approved_actions = []

    # 1. Remove exact duplicate records
    if "Remove exact duplicates" in approved_actions:

        before = len(cleaned_df)

        cleaned_df = cleaned_df.drop_duplicates().copy()

        removed = before - len(cleaned_df)

        record_change(
            audit_log,
            "Remove exact duplicates",
            removed,
            "Prevent duplicate transactions from affecting reporting."
        )

    # Calculate expected transaction amounts
    expected_total = (
        cleaned_df["quantity"] * cleaned_df["unit_price"]
    ).round(2)

    # Only use positive and finite quantities and prices
    valid_inputs = (
        cleaned_df["quantity"].gt(0)
        & cleaned_df["unit_price"].gt(0)
        & np.isfinite(cleaned_df["quantity"])
        & np.isfinite(cleaned_df["unit_price"])
        & np.isfinite(expected_total)
    )

    # 2. Correct incorrect transaction amounts
    if "Correct transaction amounts" in approved_actions:

        incorrect = (
            valid_inputs
            & cleaned_df["total_amount"].notna()
            & ~np.isclose(
                cleaned_df["total_amount"],
                expected_total,
                atol=0.01,
                rtol=0
            )
        )

        cleaned_df.loc[incorrect, "total_amount"] = (
            expected_total[incorrect]
        )

        record_change(
            audit_log,
            "Correct transaction amounts",
            incorrect.sum(),
            "Recalculate inconsistent totals using eligible inputs."
        )

    # 3. Fill missing transaction amounts
    if "Fill missing transaction amounts" in approved_actions:

        missing = (
            cleaned_df["total_amount"].isna()
            & valid_inputs
        )

        cleaned_df.loc[missing, "total_amount"] = (
            expected_total[missing]
        )

        record_change(
            audit_log,
            "Fill missing transaction amounts",
            missing.sum(),
            "Recover missing totals using quantity and unit price."
        )

    # 4. Standardise recognised store names
    if "Standardise store names" in approved_actions:

        store_mapping = {
            "dublin": "Dublin",
            "cork": "Cork",
            "galway": "Galway",
            "limerick": "Limerick",
            "waterford": "Waterford"
        }

        standardised = (
            cleaned_df["store"]
            .astype("string")
            .str.strip()
            .str.lower()
            .map(store_mapping)
        )

        changed = (
            standardised.notna()
            & standardised.ne(cleaned_df["store"])
        ).fillna(False)

        cleaned_df.loc[changed, "store"] = (
            standardised[changed]
        )

        record_change(
            audit_log,
            "Standardise store names",
            changed.sum(),
            "Apply consistent formatting to recognised store names."
        )

    # 5. Standardise recognised payment methods
    if "Standardise payment methods" in approved_actions:

        payment_mapping = {
            "card": "Card",
            "cash": "Cash",
            "online": "Online"
        }

        standardised = (
            cleaned_df["payment_method"]
            .astype("string")
            .str.strip()
            .str.lower()
            .map(payment_mapping)
        )

        changed = (
            standardised.notna()
            & standardised.ne(cleaned_df["payment_method"])
        ).fillna(False)

        cleaned_df.loc[changed, "payment_method"] = (
            standardised[changed]
        )

        record_change(
            audit_log,
            "Standardise payment methods",
            changed.sum(),
            "Apply consistent payment method formatting."
        )

    # Reset row index after cleaning
    cleaned_df = cleaned_df.reset_index(drop=True)

    audit_report = pd.DataFrame(
        audit_log,
        columns=[
            "timestamp",
            "action",
            "affected_records",
            "reason",
            "status"
        ]
    )

    return cleaned_df, audit_report


def cleaning_summary(original_df, cleaned_df, audit_report):

    return {
        "original_records": len(original_df),

        "cleaned_records": len(cleaned_df),

        "records_removed": (
            len(original_df) - len(cleaned_df)
        ),

        "missing_values_before": int(
            original_df.isnull().sum().sum()
        ),

        "missing_values_after": int(
            cleaned_df.isnull().sum().sum()
        ),

        "duplicates_before": int(
            original_df.duplicated().sum()
        ),

        "duplicates_after": int(
            cleaned_df.duplicated().sum()
        ),

        "cleaning_operations_applied": int(
            (audit_report["status"] == "Applied").sum()
        ),

        "total_record_actions": int(
            audit_report["affected_records"].sum()
        )
    }
