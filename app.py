import pandas as pd
from src.scoring import calculate_quality_score, quality_grade
from src.profiler import (
    dataset_overview,
    missing_value_report,
    duplicate_report,
    column_report,
    numerical_summary,
    detect_outliers
)
from src.validator import validate_data

df = pd.read_csv("data/sample_transactions.csv")

print("\nDATASET OVERVIEW")
print(dataset_overview(df))

print("\nMISSING VALUE REPORT")
print(missing_value_report(df))

print("\nDUPLICATE RECORDS")
print(duplicate_report(df).head())

print("\nCOLUMN INFORMATION")
print(column_report(df))

print("\nNUMERICAL SUMMARY")
print(numerical_summary(df))

print("\nOUTLIER REPORT")
print(detect_outliers(df))

print("\nDATA QUALITY SCORE")

scores = calculate_quality_score(df)

for metric, score in scores.items():
    print(f"{metric}: {score}%")

print("\nQUALITY GRADE")
print(quality_grade(scores["Overall Quality Score"]))

print("\nDATA VALIDATION REPORT")

validation_results = validate_data(df)

print(validation_results.to_string(index=False))
from src.validator import validate_data

validation_report = validate_data(df)

print("\nBUSINESS VALIDATION REPORT")
print(validation_report.to_string(index=False))


from src.risk_engine import (
    assess_risks,
    risk_summary,
    financial_risk_analysis
)


# Business risk assessment
risk_report = assess_risks(validation_report)

print("\nBUSINESS RISK REPORT")

print(risk_report[
    [
        "validation_rule",
        "severity",
        "invalid_records",
        "risk_points"
    ]
].to_string(index=False))


# Overall risk summary
summary = risk_summary(risk_report, len(df))

print("\nRISK SUMMARY")

for key, value in summary.items():
    print(f"{key}: {value}")


# Financial discrepancy analysis
financial_risk = financial_risk_analysis(df)

print("\nFINANCIAL RISK ANALYSIS")

for key, value in financial_risk.items():
    if key != "affected_transactions":
        print(f"{key}: {value}")


from src.privacy import (
    detect_sensitive_data,
    mask_sensitive_data,
    privacy_summary
)


# Detect sensitive customer information
privacy_report = detect_sensitive_data(df)

print("\nPRIVACY RISK REPORT")

print(privacy_report.to_string(index=False))


# Calculate overall privacy exposure
privacy_results = privacy_summary(df, privacy_report)

print("\nPRIVACY SUMMARY")

for key, value in privacy_results.items():
    print(f"{key}: {value}")


# Create a masked version of the dataset
# Keep a copy of the original dataset
original_df = df.copy(deep=True)

# Create a privacy-safe version
masked_df = mask_sensitive_data(df)

print("\nMASKED DATA PREVIEW")

print(masked_df[
    [
        "transaction_id",
        "customer_id",
        "customer_email"
    ]
].head().to_string(index=False))


# Verify that the original dataset remains unchanged
print("\nORIGINAL DATA PRESERVED")

print(df.equals(original_df))