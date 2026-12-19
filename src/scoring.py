
from src.profiler import detect_outliers


def completeness_score(df):
    if df.size == 0:
        return 0.0

    missing = df.isnull().sum().sum()
    return round((1 - missing / df.size) * 100, 2)


def uniqueness_score(df):
    if len(df) == 0:
        return 0.0

    duplicates = df.duplicated().sum()
    return round((1 - duplicates / len(df)) * 100, 2)


def outlier_score(df):
    numeric_df = df.select_dtypes(include="number")
    total_values = numeric_df.count().sum()

    if total_values == 0:
        return 100.0

    report = detect_outliers(df)
    total_outliers = report["outlier_count"].sum()

    return round(max(0, (1 - total_outliers / total_values) * 100), 2)


def calculate_quality_score(df):
    completeness = completeness_score(df)
    uniqueness = uniqueness_score(df)
    outliers = outlier_score(df)

    overall = (
        completeness * 0.40
        + uniqueness * 0.30
        + outliers * 0.30
    )

    return {
        "Completeness": completeness,
        "Uniqueness": uniqueness,
        "Outlier Quality": outliers,
        "Overall Quality Score": round(overall, 2)
    }


def quality_grade(score):
    if score >= 95:
        return "Excellent"
    elif score >= 85:
        return "Good"
    elif score >= 70:
        return "Fair"
    elif score >= 50:
        return "Poor"
    else:
        return "Critical"
