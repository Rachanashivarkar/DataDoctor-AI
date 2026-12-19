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