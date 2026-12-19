
import pandas as pd


# Known sensitive columns in our retail dataset
sensitive_columns = {
    "customer_id": "Customer Identifier",
    "customer_email": "Email Address"
}


def detect_sensitive_data(df):

    results = []

    for column, data_type in sensitive_columns.items():

        if column in df.columns:

            exposed_records = int(df[column].notna().sum())

            results.append({
                "column": column,
                "sensitive_data_type": data_type,
                "exposed_records": exposed_records,
                "risk_level": (
                    "High" if exposed_records > 0 else "Low"
                ),
                "recommendation": "Mask before sharing"
            })

    return pd.DataFrame(results, columns=[
        "column",
        "sensitive_data_type",
        "exposed_records",
        "risk_level",
        "recommendation"
    ])


def mask_email(email):

    # Preserve missing values
    if pd.isna(email):
        return email

    # Hide the complete email address
    return "[MASKED EMAIL]"


def mask_customer_id(customer_id):

    if pd.isna(customer_id):
        return customer_id

    # Hide the complete customer identifier
    return "[MASKED ID]"


def mask_sensitive_data(df):

    # Create a copy to protect the original dataset
    masked_df = df.copy()

    if "customer_email" in masked_df.columns:

        masked_df["customer_email"] = (
            masked_df["customer_email"].apply(mask_email)
        )

    if "customer_id" in masked_df.columns:

        masked_df["customer_id"] = (
            masked_df["customer_id"].apply(mask_customer_id)
        )

    return masked_df


def privacy_summary(df, privacy_report):

    sensitive_count = len(privacy_report)

    exposed_values = int(
        privacy_report["exposed_records"].sum()
    )

    # Count rows containing at least one sensitive value
    available_columns = [
        column for column in sensitive_columns
        if column in df.columns
    ]

    affected_records = int(
        df[available_columns].notna().any(axis=1).sum()
    )

    exposure_percentage = round(
        affected_records / max(len(df), 1) * 100,
        2
    )

    if exposed_values > 0:
        risk_level = "High"
    else:
        risk_level = "Low"

    return {
        "sensitive_columns": sensitive_count,
        "exposed_values": exposed_values,
        "affected_records": affected_records,
        "exposure_percentage": exposure_percentage,
        "privacy_risk_level": risk_level,
        "masking_recommended": exposed_values > 0
    }
