import pandas as pd


def dataset_overview(df):

    overview = {
        "total_rows": df.shape[0],
        "total_columns": df.shape[1],
        "missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_columns": len(df.select_dtypes(include="number").columns)
    }

    return overview

def missing_value_report(df):

    missing = df.isnull().sum()

    report = pd.DataFrame({
        "column": missing.index,
        "missing_count": missing.values
    })

    report["missing_percentage"] = (
        report["missing_count"] / max(len(df), 1) * 100
    ).round(2)

    report = report[report["missing_count"] > 0]

    return report.sort_values(
        "missing_count", ascending=False
    )

def duplicate_report(df):

    duplicates = df[df.duplicated(keep=False)]

    return duplicates

def column_report(df):

    report = []

    for column in df.columns:

        report.append({
            "column": column,
            "data_type": str(df[column].dtype),
            "unique_values": df[column].nunique(),
            "missing_values": df[column].isnull().sum()
        })

    return pd.DataFrame(report)

def numerical_summary(df):

    numeric_data = df.select_dtypes(include="number")

    if numeric_data.empty:
        return pd.DataFrame()

    return numeric_data.describe().T.round(2)

def detect_outliers(df):

    results = []

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:

        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)

        iqr = q3 - q1

        # Skip columns with no meaningful IQR
        if pd.isna(iqr) or iqr == 0:
            continue

        lower_limit = q1 - 1.5 * iqr
        upper_limit = q3 + 1.5 * iqr

        outliers = df[
            (df[column] < lower_limit) |
            (df[column] > upper_limit)
        ]

        results.append({
            "column": column,
            "lower_limit": round(lower_limit, 2),
            "upper_limit": round(upper_limit, 2),
            "outlier_count": len(outliers),
            "outlier_percentage": round(
                len(outliers) / max(len(df), 1) * 100, 2
            )
        })

    return pd.DataFrame(results)
