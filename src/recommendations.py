
import pandas as pd


# Suggested solutions for each business rule
corrective_actions = {

    "Non-positive quantity":
        "Verify the original sales record and correct the quantity.",

    "Non-positive unit price":
        "Check the original product price before making corrections.",

    "Non-positive total amount":
        "Investigate the transaction and verify the sales amount.",

    "Incorrect transaction amount":
        "Recalculate the total using verified quantity and unit price.",

    "Invalid email format":
        "Verify the email address with the original customer record.",

    "Duplicate transaction ID":
        "Review duplicate transactions and remove confirmed copies.",

    "Invalid transaction date":
        "Retrieve the correct date from the original transaction record.",

    "Missing customer ID":
        "Retrieve the customer ID from the source system.",

    "Missing transaction amount":
        "Calculate the missing amount using valid quantity and price.",

    "Invalid store name":
        "Standardise recognised store names and review unknown values.",

    "Invalid payment method":
        "Standardise recognised payment methods and review unknown values.",

    "Missing customer email":
        "Retrieve the email if required or preserve the missing value."
}


# Define how urgently each issue should be addressed
priority_levels = {
    "Critical": "Immediate",
    "High": "High",
    "Medium": "Medium",
    "Low": "Low"
}


# Rules that may support automated correction
automation_rules = [
    "Incorrect transaction amount",
    "Missing transaction amount",
    "Duplicate transaction ID",
    "Invalid store name",
    "Invalid payment method"
]


def generate_recommendations(risk_report):

    recommendations = []

    for _, row in risk_report.iterrows():

        rule = row["validation_rule"]
        severity = row["severity"]

        # Decide whether automated correction is possible
        if rule in automation_rules:
            treatment = "Conditional automation"
        else:
            treatment = "Manual review"

        recommendations.append({

            "issue": rule,

            "affected_records": row["invalid_records"],

            "severity": severity,

            "priority": priority_levels.get(
                severity, "Low"
            ),

            "risk_points": row["risk_points"],

            "business_impact": row["business_impact"],

            "recommended_action": corrective_actions.get(
                rule,
                "Investigate the issue before making changes."
            ),

            "treatment_type": treatment,

            "human_approval": "Required"

        })

    columns = [
        "issue",
        "affected_records",
        "severity",
        "priority",
        "risk_points",
        "business_impact",
        "recommended_action",
        "treatment_type",
        "human_approval"
    ]

    return pd.DataFrame(
        recommendations,
        columns=columns
    )


def add_privacy_recommendations(
    recommendations, privacy_report
):

    privacy_actions = []

    for _, row in privacy_report.iterrows():

        if row["exposed_records"] > 0:

            privacy_actions.append({

                "issue": (
                    f"Sensitive data in {row['column']}"
                ),

                "affected_records": row["exposed_records"],

                "severity": "High",

                "priority": "High",

                # Privacy uses a separate assessment
                "risk_points": None,

                "business_impact":
                    "Potential exposure of customer information.",

                "recommended_action":
                    "Mask sensitive values before displaying or sharing data.",

                "treatment_type": "Conditional automation",

                "human_approval": "Required"

            })

    privacy_df = pd.DataFrame(
        privacy_actions,
        columns=recommendations.columns
    )

    combined = pd.concat(
        [recommendations, privacy_df],
        ignore_index=True
    )

    return combined


def prioritise_recommendations(recommendations):

    priority_order = {
        "Immediate": 1,
        "High": 2,
        "Medium": 3,
        "Low": 4
    }

    result = recommendations.copy()

    result["priority_order"] = (
        result["priority"].map(priority_order)
    )

    # Sort urgent issues first
    result = result.sort_values(
        by=["priority_order", "risk_points"],
        ascending=[True, False],
        na_position="last"
    )

    result = result.drop(columns=["priority_order"])

    return result.reset_index(drop=True)


def recommendation_summary(recommendations):

    return {

        "total_recommendations": len(recommendations),

        "immediate_actions": int(
            (recommendations["priority"] == "Immediate").sum()
        ),

        "high_priority_actions": int(
            (recommendations["priority"] == "High").sum()
        ),

        "medium_priority_actions": int(
            (recommendations["priority"] == "Medium").sum()
        ),

        "automation_candidates": int(
            (
                recommendations["treatment_type"]
                == "Conditional automation"
            ).sum()
        ),

        "manual_review_required": int(
            (
                recommendations["treatment_type"]
                == "Manual review"
            ).sum()
        ),

        "human_approval_required": int(
            (
                recommendations["human_approval"]
                == "Required"
            ).sum()
        )

    }
