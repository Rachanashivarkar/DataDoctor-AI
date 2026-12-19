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


from src.recommendations import (
    generate_recommendations,
    add_privacy_recommendations,
    prioritise_recommendations,
    recommendation_summary
)


# Generate recommendations for business risks
recommendations = generate_recommendations(
    risk_report
)


# Include privacy-related recommendations
recommendations = add_privacy_recommendations(
    recommendations,
    privacy_report
)


# Arrange recommendations according to priority
recommendations = prioritise_recommendations(
    recommendations
)


print("\nINTELLIGENT RECOMMENDATION REPORT")

print(recommendations[
    [
        "issue",
        "affected_records",
        "priority",
        "treatment_type",
        "human_approval"
    ]
].to_string(index=False))


# Display recommendation summary
recommendation_results = recommendation_summary(
    recommendations
)

print("\nRECOMMENDATION SUMMARY")

for key, value in recommendation_results.items():
    print(f"{key}: {value}")


# Display the five most important recommendations
print("\nTOP 5 RECOMMENDED ACTIONS")

for index, row in recommendations.head(5).iterrows():

    print(f"\nAction {index + 1}")

    print(f"Issue: {row['issue']}")

    print(f"Priority: {row['priority']}")

    print(f"Business impact: {row['business_impact']}")

    print(f"Recommendation: {row['recommended_action']}")

    print(f"Human approval: {row['human_approval']}")



from src.cleaner import (
    cleaning_actions,
    clean_data,
    cleaning_summary
)


# Display available cleaning operations
print("\nAVAILABLE CLEANING ACTIONS")

for index, action in enumerate(cleaning_actions, start=1):
    print(f"{index}. {action}")


# Request human approval before cleaning
print("\nHUMAN APPROVAL REQUIRED")

approval = input(
    "Approve all listed cleaning actions? (yes/no): "
).strip().lower()


if approval in ["yes", "y"]:

    approved_actions = cleaning_actions.copy()

else:

    approved_actions = []


# Preserve the original dataset for verification
before_cleaning = df.copy(deep=True)


# Apply only approved operations
cleaned_df, audit_report = clean_data(
    df,
    approved_actions
)


print("\nCLEANING AUDIT TRAIL")

print(audit_report.to_string(index=False))


# Generate cleaning summary
cleaning_results = cleaning_summary(
    df,
    cleaned_df,
    audit_report
)


print("\nCLEANING SUMMARY")

for key, value in cleaning_results.items():
    print(f"{key}: {value}")


# Calculate data quality after cleaning
cleaned_scores = calculate_quality_score(cleaned_df)


print("\nBEFORE AND AFTER QUALITY COMPARISON")

for metric in scores:

    print(
        f"{metric}: "
        f"{scores[metric]}% -> "
        f"{cleaned_scores[metric]}%"
    )


# Validate the cleaned dataset
cleaned_validation = validate_data(cleaned_df)


# Compare business rule violations
violations_before = int(
    validation_report["invalid_records"].sum()
)

violations_after = int(
    cleaned_validation["invalid_records"].sum()
)


print("\nBUSINESS VALIDATION COMPARISON")

print(f"Violations before: {violations_before}")

print(f"Violations after: {violations_after}")

print(
    f"Violations reduced: "
    f"{violations_before - violations_after}"
)


# Compare business risk
cleaned_risk_report = assess_risks(cleaned_validation)

cleaned_risk_summary = risk_summary(
    cleaned_risk_report,
    len(cleaned_df)
)


print("\nBUSINESS RISK COMPARISON")

print(f"Risk score before: {summary['risk_score']}")

print(
    f"Risk score after: "
    f"{cleaned_risk_summary['risk_score']}"
)

print(f"Risk level before: {summary['risk_level']}")

print(
    f"Risk level after: "
    f"{cleaned_risk_summary['risk_level']}"
)


# Compare financial discrepancies
cleaned_financial_risk = financial_risk_analysis(
    cleaned_df
)


print("\nFINANCIAL RISK COMPARISON")

print(
    f"Discrepancy before: "
    f"EUR {financial_risk['total_discrepancy']:,.2f}"
)

print(
    f"Discrepancy after: "
    f"EUR {cleaned_financial_risk['total_discrepancy']:,.2f}"
)


# Verify that the original dataset remains unchanged
print("\nORIGINAL DATA PRESERVED")

print(df.equals(before_cleaning))
