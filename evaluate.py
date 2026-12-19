
import pandas as pd
import numpy as np
import time

from pathlib import Path

from src.validator import validate_data

from src.scoring import calculate_quality_score

from src.risk_engine import (
    assess_risks,
    risk_summary,
    financial_risk_analysis
)

from src.cleaner import (
    clean_data,
    cleaning_actions
)


# Locate the project folders
project_path = Path(__file__).resolve().parent

data_path = project_path / "data"

reports_path = project_path / "reports"

reports_path.mkdir(exist_ok=True)


# Load the original and corrupted datasets
reference_df = pd.read_csv(
    data_path / "clean_transactions.csv"
)

corrupted_df = pd.read_csv(
    data_path / "sample_transactions.csv"
)


# Preserve the original corrupted dataset
original_copy = corrupted_df.copy(deep=True)


# Measure cleaning execution time
start_time = time.perf_counter()

cleaned_df, audit_report = clean_data(
    corrupted_df,
    cleaning_actions
)

end_time = time.perf_counter()

processing_time = end_time - start_time


# Evaluate business rule violations
before_validation = validate_data(corrupted_df)

after_validation = validate_data(cleaned_df)

before_violations = int(
    before_validation["invalid_records"].sum()
)

after_violations = int(
    after_validation["invalid_records"].sum()
)


# Calculate percentage reduction
def percentage_reduction(before, after):

    if before == 0:
        return 0.0

    return round(
        (before - after) / before * 100,
        2
    )


violation_reduction = percentage_reduction(
    before_violations,
    after_violations
)


# Evaluate technical data quality
before_quality = calculate_quality_score(
    corrupted_df
)

after_quality = calculate_quality_score(
    cleaned_df
)


# Evaluate business risk
before_risks = assess_risks(before_validation)

after_risks = assess_risks(after_validation)

before_risk = risk_summary(
    before_risks,
    len(corrupted_df)
)

after_risk = risk_summary(
    after_risks,
    len(cleaned_df)
)

risk_reduction = percentage_reduction(
    before_risk["risk_score"],
    after_risk["risk_score"]
)


# Evaluate financial discrepancies
before_financial = financial_risk_analysis(
    corrupted_df
)

after_financial = financial_risk_analysis(
    cleaned_df
)

financial_reduction = percentage_reduction(
    before_financial["total_discrepancy"],
    after_financial["total_discrepancy"]
)


# Align datasets using transaction ID
# Remove exact duplicates before comparison
reference = reference_df.set_index(
    "transaction_id"
)

before = corrupted_df.drop_duplicates().set_index(
    "transaction_id"
)

after = cleaned_df.set_index(
    "transaction_id"
)


# Ensure each transaction has one matching record
if (
    not reference.index.is_unique
    or not before.index.is_unique
    or not after.index.is_unique
):

    raise ValueError(
        "Conflicting transaction IDs require manual review."
    )


# Compare only transactions available in all datasets
common_ids = reference.index.intersection(
    before.index
).intersection(
    after.index
)

reference = reference.loc[common_ids]

before = before.loc[common_ids]

after = after.loc[common_ids]


# Check whether two columns contain matching values
def matching_values(first, second):

    if (
        pd.api.types.is_numeric_dtype(first)
        and pd.api.types.is_numeric_dtype(second)
    ):

        return pd.Series(
            np.isclose(
                first,
                second,
                atol=0.01,
                rtol=0,
                equal_nan=True
            ),
            index=first.index
        )

    return (
        first.eq(second)
        | (first.isna() & second.isna())
    ).fillna(False)


# Compare individual values against the reference
evaluation_results = []

for column in reference.columns:

    before_correct = matching_values(
        before[column],
        reference[column]
    )

    after_correct = matching_values(
        after[column],
        reference[column]
    )

    # Values that were incorrect before cleaning
    original_errors = int(
        (~before_correct).sum()
    )

    # Incorrect values successfully restored
    recovered_values = int(
        (~before_correct & after_correct).sum()
    )

    # Previously correct values made incorrect
    introduced_errors = int(
        (before_correct & ~after_correct).sum()
    )

    # Errors still present after cleaning
    remaining_errors = int(
        (~after_correct).sum()
    )

    evaluation_results.append({
        "column": column,
        "original_errors": original_errors,
        "recovered_values": recovered_values,
        "introduced_errors": introduced_errors,
        "remaining_errors": remaining_errors
    })


evaluation_report = pd.DataFrame(
    evaluation_results
)


# Calculate overall recovery performance
total_errors = int(
    evaluation_report["original_errors"].sum()
)

total_recovered = int(
    evaluation_report["recovered_values"].sum()
)

total_introduced = int(
    evaluation_report["introduced_errors"].sum()
)

total_remaining = int(
    evaluation_report["remaining_errors"].sum()
)

if total_errors > 0:

    recovery_rate = round(
        total_recovered / total_errors * 100,
        2
    )

else:

    recovery_rate = 0.0


# Check that the source dataset was preserved
original_preserved = corrupted_df.equals(
    original_copy
)


# Create the overall performance summary
performance_summary = pd.DataFrame({

    "Metric": [
        "Total Records",
        "Duplicate Records",
        "Missing Values",
        "Data Quality Score",
        "Business Rule Violations",
        "Business Risk Score",
        "Business Risk Level",
        "Financial Discrepancy (EUR)"
    ],

    "Before Cleaning": [
        len(corrupted_df),
        int(corrupted_df.duplicated().sum()),
        int(corrupted_df.isna().sum().sum()),
        before_quality["Overall Quality Score"],
        before_violations,
        before_risk["risk_score"],
        before_risk["risk_level"],
        before_financial["total_discrepancy"]
    ],

    "After Cleaning": [
        len(cleaned_df),
        int(cleaned_df.duplicated().sum()),
        int(cleaned_df.isna().sum().sum()),
        after_quality["Overall Quality Score"],
        after_violations,
        after_risk["risk_score"],
        after_risk["risk_level"],
        after_financial["total_discrepancy"]
    ]
})


# Additional evaluation metrics
additional_metrics = pd.DataFrame({

    "Metric": [
        "Violation Reduction (%)",
        "Risk Score Reduction (%)",
        "Financial Discrepancy Reduction (%)",
        "Reference Transactions Compared",
        "Original Corrupted Values",
        "Recovered Values",
        "Introduced Errors",
        "Remaining Incorrect Values",
        "Error Recovery Rate (%)",
        "Processing Time (Seconds)",
        "Original Dataset Preserved"
    ],

    "Value": [
        violation_reduction,
        risk_reduction,
        financial_reduction,
        len(common_ids),
        total_errors,
        total_recovered,
        total_introduced,
        total_remaining,
        recovery_rate,
        round(processing_time, 4),
        original_preserved
    ]
})


# Display evaluation results
print("\n" + "=" * 70)

print("DATADOCTOR AI - PERFORMANCE EVALUATION")

print("=" * 70)

print("\nBEFORE AND AFTER COMPARISON\n")

print(
    performance_summary.to_string(index=False)
)

print("\nCOLUMN LEVEL RECOVERY ANALYSIS\n")

print(
    evaluation_report.to_string(index=False)
)

print("\nADDITIONAL PERFORMANCE METRICS\n")

print(
    additional_metrics.to_string(index=False)
)


# Save aggregate evaluation reports
performance_summary.to_csv(
    reports_path / "performance_summary.csv",
    index=False
)

evaluation_report.to_csv(
    reports_path / "recovery_analysis.csv",
    index=False
)

additional_metrics.to_csv(
    reports_path / "evaluation_metrics.csv",
    index=False
)

print("\nEvaluation reports saved successfully.")
