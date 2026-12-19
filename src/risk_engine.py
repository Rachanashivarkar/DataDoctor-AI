
import numpy as np


# Assign weights based on the severity of each issue
risk_weights = {
    "Critical": 10,
    "High": 5,
    "Medium": 3,
    "Low": 1
}


# Describe how each data issue could affect the business
business_impacts = {
    "Non-positive quantity":
        "May cause incorrect inventory calculations.",

    "Non-positive unit price":
        "May affect pricing and revenue accuracy.",

    "Non-positive total amount":
        "May indicate an invalid sales transaction.",

    "Incorrect transaction amount":
        "May lead to inaccurate financial reporting.",

    "Invalid email format":
        "May affect customer communication.",

    "Duplicate transaction ID":
        "May cause double counting of sales.",

    "Invalid transaction date":
        "May affect monthly and yearly reporting.",

    "Missing customer ID":
        "May reduce the reliability of customer analytics.",

    "Missing transaction amount":
        "May result in incomplete revenue calculations.",

    "Invalid store name":
        "May affect store-level performance analysis.",

    "Invalid payment method":
        "May cause payment reconciliation problems.",

    "Missing customer email":
        "May affect customer engagement."
}


def assess_risks(validation_report):

    risks = validation_report.copy()

    # Only consider rules where errors were found
    risks = risks[risks["invalid_records"] > 0].copy()

    risks["risk_weight"] = risks["severity"].map(
        risk_weights
    ).fillna(1)

    # Calculate risk based on severity and frequency
    risks["risk_points"] = (
        risks["invalid_records"] * risks["risk_weight"]
    )

    risks["business_impact"] = risks["validation_rule"].map(
        business_impacts
    ).fillna("Requires further investigation.")

    return risks.sort_values(
        "risk_points", ascending=False
    ).reset_index(drop=True)


def risk_summary(risk_report, total_records):

    total_points = int(risk_report["risk_points"].sum())

    critical_issues = int(
        risk_report.loc[
            risk_report["severity"] == "Critical",
            "invalid_records"
        ].sum()
    )

    high_issues = int(
        risk_report.loc[
            risk_report["severity"] == "High",
            "invalid_records"
        ].sum()
    )

    risk_score = round(
        min(total_points / max(total_records, 1) * 10, 100),
        2
    )

    # Critical issues need immediate attention
    if critical_issues > 0 or risk_score >= 60:
        risk_level = "High"

    elif risk_score >= 20:
        risk_level = "Medium"

    else:
        risk_level = "Low"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "total_risk_points": total_points,
        "critical_violations": critical_issues,
        "high_violations": high_issues,
        "total_violations": int(
            risk_report["invalid_records"].sum()
        )
    }


def financial_risk_analysis(df):

    expected_total = (
        df["quantity"] * df["unit_price"]
    ).round(2)

    # Exclude records where the price or quantity is invalid
    valid_inputs = (
        df["quantity"].gt(0)
        & df["unit_price"].gt(0)
        & df["total_amount"].notna()
    )

    difference = df["total_amount"] - expected_total

    incorrect = valid_inputs & ~np.isclose(
        df["total_amount"],
        expected_total,
        atol=0.01,
        rtol=0
    )

    discrepancies = df.loc[incorrect].copy()

    discrepancies["expected_amount"] = expected_total[incorrect]
    discrepancies["difference"] = difference[incorrect]

    overstatement = discrepancies.loc[
        discrepancies["difference"] > 0,
        "difference"
    ].sum()

    understatement = discrepancies.loc[
        discrepancies["difference"] < 0,
        "difference"
    ].abs().sum()

    return {
        "affected_records": len(discrepancies),

        "total_discrepancy": round(
            float(discrepancies["difference"].abs().sum()), 2
        ),

        "potential_overstatement": round(
            float(overstatement), 2
        ),

        "potential_understatement": round(
            float(understatement), 2
        ),

        "affected_transactions": discrepancies
    }
