
import pandas as pd
import pytest

from src.profiler import (
    dataset_overview,
    missing_value_report,
    duplicate_report
)

from src.validator import validate_data

from src.scoring import calculate_quality_score

from src.risk_engine import (
    assess_risks,
    risk_summary,
    financial_risk_analysis
)

from src.privacy import (
    detect_sensitive_data,
    mask_sensitive_data
)

from src.recommendations import (
    generate_recommendations,
    prioritise_recommendations
)

from src.cleaner import (
    clean_data,
    cleaning_actions
)


# Create a small dataset with known data quality problems
@pytest.fixture
def sample_data():

    data = {
        "transaction_id": ["TX001", "TX002", "TX003", "TX004"],
        "transaction_date": [
            "2026-09-01",
            "2026-09-02",
            "2026-09-03",
            "2026-09-04"
        ],
        "store": ["Dublin", "dublin", "Cork", "Galway"],
        "customer_id": ["C001", None, "C003", "C004"],
        "customer_email": [
            "a@example.com",
            "invalid_email",
            "c@example.com",
            "d@example.com"
        ],
        "category": ["Electronics"] * 4,
        "product": ["Headphones"] * 4,
        "quantity": [2, 1, -3, 2],
        "unit_price": [10.0, 20.0, 15.0, 25.0],
        "total_amount": [20.0, 100.0, 45.0, None],
        "payment_method": ["Card", "card", "Cash", "Online"],
        "transaction_status": ["Completed"] * 4
    }

    return pd.DataFrame(data)


# TEST 1 - Check dataset dimensions
def test_dataset_overview(sample_data):

    result = dataset_overview(sample_data)

    assert result["total_rows"] == 4

    assert result["total_columns"] == 12


# TEST 2 - Detect missing values
def test_missing_values(sample_data):

    report = missing_value_report(sample_data)

    assert report["missing_count"].sum() == 2


# TEST 3 - Detect exact duplicates
def test_duplicate_detection(sample_data):

    duplicate_data = pd.concat(
        [sample_data, sample_data.iloc[[0]]],
        ignore_index=True
    )

    result = dataset_overview(duplicate_data)

    assert result["duplicate_rows"] == 1

    assert len(duplicate_report(duplicate_data)) == 2


# TEST 4 - Detect negative quantities
def test_negative_quantity(sample_data):

    report = validate_data(sample_data)

    result = report[
        report["validation_rule"] == "Non-positive quantity"
    ]

    assert result["invalid_records"].iloc[0] == 1


# TEST 5 - Detect invalid email addresses
def test_invalid_email(sample_data):

    report = validate_data(sample_data)

    result = report[
        report["validation_rule"] == "Invalid email format"
    ]

    assert result["invalid_records"].iloc[0] == 1


# TEST 6 - Detect incorrect transaction amounts
def test_incorrect_transaction_amount(sample_data):

    report = validate_data(sample_data)

    result = report[
        report["validation_rule"]
        == "Incorrect transaction amount"
    ]

    assert result["invalid_records"].iloc[0] == 2


# TEST 7 - Check quality score range
def test_quality_score(sample_data):

    scores = calculate_quality_score(sample_data)

    overall_score = scores["Overall Quality Score"]

    assert 0 <= overall_score <= 100


# TEST 8 - Check business risk classification
def test_business_risk(sample_data):

    validation = validate_data(sample_data)

    risks = assess_risks(validation)

    summary = risk_summary(risks, len(sample_data))

    assert summary["risk_level"] == "High"

    assert summary["critical_violations"] > 0


# TEST 9 - Check financial discrepancy calculation
def test_financial_discrepancy(sample_data):

    result = financial_risk_analysis(sample_data)

    assert result["affected_records"] == 1

    assert result["total_discrepancy"] == pytest.approx(80.0)


# TEST 10 - Detect sensitive columns
def test_sensitive_data_detection(sample_data):

    report = detect_sensitive_data(sample_data)

    assert len(report) == 2

    assert "customer_email" in report["column"].values

    assert "customer_id" in report["column"].values


# TEST 11 - Verify privacy masking
def test_privacy_masking(sample_data):

    masked_data = mask_sensitive_data(sample_data)

    assert masked_data.loc[0, "customer_email"] == "[MASKED EMAIL]"

    assert masked_data.loc[0, "customer_id"] == "[MASKED ID]"

    assert pd.isna(masked_data.loc[1, "customer_id"])


# TEST 12 - Verify recommendation generation
def test_recommendations(sample_data):

    validation = validate_data(sample_data)

    risks = assess_risks(validation)

    recommendations = generate_recommendations(risks)

    recommendations = prioritise_recommendations(
        recommendations
    )

    assert not recommendations.empty

    assert recommendations.iloc[0]["priority"] == "Immediate"

    assert (
        recommendations["human_approval"] == "Required"
    ).all()


# TEST 13 - Verify that no cleaning happens without actions
def test_no_approved_cleaning(sample_data):

    cleaned_data, audit = clean_data(sample_data, [])

    pd.testing.assert_frame_equal(
        sample_data,
        cleaned_data
    )

    assert audit.empty


# TEST 14 - Correct incorrect transaction amounts
def test_correct_transaction_amount(sample_data):

    cleaned_data, audit = clean_data(
        sample_data,
        ["Correct transaction amounts"]
    )

    assert cleaned_data.loc[1, "total_amount"] == 20.0


# TEST 15 - Fill missing transaction amounts
def test_fill_missing_amount(sample_data):

    cleaned_data, audit = clean_data(
        sample_data,
        ["Fill missing transaction amounts"]
    )

    assert cleaned_data.loc[3, "total_amount"] == 50.0


# TEST 16 - Standardise store names
def test_store_standardisation(sample_data):

    cleaned_data, audit = clean_data(
        sample_data,
        ["Standardise store names"]
    )

    assert cleaned_data.loc[1, "store"] == "Dublin"


# TEST 17 - Standardise payment methods
def test_payment_standardisation(sample_data):

    cleaned_data, audit = clean_data(
        sample_data,
        ["Standardise payment methods"]
    )

    assert cleaned_data.loc[1, "payment_method"] == "Card"


# TEST 18 - Remove exact duplicate records
def test_duplicate_removal(sample_data):

    duplicate_data = pd.concat(
        [sample_data, sample_data.iloc[[0]]],
        ignore_index=True
    )

    cleaned_data, audit = clean_data(
        duplicate_data,
        ["Remove exact duplicates"]
    )

    assert len(cleaned_data) == 4

    assert cleaned_data.duplicated().sum() == 0


# TEST 19 - Preserve original dataset
def test_original_data_preserved(sample_data):

    original_data = sample_data.copy(deep=True)

    clean_data(sample_data, cleaning_actions)

    mask_sensitive_data(sample_data)

    pd.testing.assert_frame_equal(
        sample_data,
        original_data
    )


# TEST 20 - Verify cleaning audit trail
def test_audit_trail(sample_data):

    cleaned_data, audit = clean_data(
        sample_data,
        cleaning_actions
    )

    assert len(audit) == len(cleaning_actions)

    assert "timestamp" in audit.columns

    assert "action" in audit.columns

    assert "affected_records" in audit.columns

    assert "status" in audit.columns


# TEST 21 - Ensure negative quantities are not blindly corrected
def test_invalid_quantity_preserved(sample_data):

    cleaned_data, audit = clean_data(
        sample_data,
        cleaning_actions
    )

    assert cleaned_data.loc[2, "quantity"] == -3

    assert cleaned_data.loc[2, "total_amount"] == 45.0


# TEST 22 - Verify cleaning reduces business violations
def test_cleaning_improvement(sample_data):

    before = validate_data(sample_data)

    cleaned_data, audit = clean_data(
        sample_data,
        cleaning_actions
    )

    after = validate_data(cleaned_data)

    assert (
        after["invalid_records"].sum()
        < before["invalid_records"].sum()
    )
