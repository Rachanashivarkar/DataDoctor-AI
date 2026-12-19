
import streamlit as st
import pandas as pd
import plotly.express as px
import hashlib
from pathlib import Path

from src.profiler import (
    dataset_overview,
    missing_value_report,
    duplicate_report,
    column_report,
    numerical_summary,
    detect_outliers
)

from src.scoring import (
    calculate_quality_score,
    quality_grade
)

from src.validator import validate_data

from src.risk_engine import (
    assess_risks,
    risk_summary,
    financial_risk_analysis
)

from src.privacy import (
    detect_sensitive_data,
    mask_sensitive_data,
    privacy_summary
)

from src.recommendations import (
    generate_recommendations,
    add_privacy_recommendations,
    prioritise_recommendations,
    recommendation_summary
)

from src.cleaner import (
    cleaning_actions,
    clean_data,
    cleaning_summary
)


# Configure the dashboard
st.set_page_config(
    page_title="DataDoctor AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Load the sample dataset
@st.cache_data
def load_sample_data():

    file_path = (
        Path(__file__).resolve().parent
        / "data"
        / "sample_transactions.csv"
    )

    return pd.read_csv(file_path)


# Sidebar navigation
with st.sidebar:

    st.title("🛡️ DataDoctor AI")

    st.caption(
        "Intelligent Data Quality, Risk & Governance"
    )

    st.divider()

    st.subheader("Navigation")

    page = st.radio(
        "Select a page",
        [
            "Executive Overview",
            "Data Diagnosis",
            "Risk & Governance",
            "Smart Treatment",
            "Audit & Reports"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.subheader("Data Source")

    uploaded_file = st.file_uploader(
        "Upload retail transaction CSV",
        type=["csv"]
    )

    st.caption(
        "Use the sample dataset or upload a "
        "CSV with the same retail transaction schema."
    )


    with st.expander("Dataset requirements"):

        st.write(
            "Required columns for retail transaction data:"
        )

        st.code(
            "transaction_id\n"
            "transaction_date\n"
            "customer_id\n"
            "customer_email\n"
            "store\n"
            "quantity\n"
            "unit_price\n"
            "total_amount\n"
            "payment_method"
        )

        st.caption(
            "Use synthetic data for demonstrations."
        )

# Load uploaded data or the sample dataset
try:

    if uploaded_file is not None:

        df = pd.read_csv(uploaded_file)

        dataset_name = uploaded_file.name

    else:

        df = load_sample_data()

        dataset_name = "sample_transactions.csv"

except Exception:

    st.error(
        "Unable to load the dataset. "
        "Please check your CSV file."
    )

    st.stop()


# Check that the required columns are available
required_columns = [
    "transaction_id",
    "transaction_date",
    "customer_id",
    "customer_email",
    "store",
    "quantity",
    "unit_price",
    "total_amount",
    "payment_method"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]


if missing_columns:

    st.error(
        "The dataset is missing required columns: "
        + ", ".join(missing_columns)
    )

    st.stop()


if df.empty:

    st.error("The dataset contains no records.")

    st.stop()


# Check numerical columns
numeric_columns = [
    "quantity",
    "unit_price",
    "total_amount"
]

for column in numeric_columns:

    if not pd.api.types.is_numeric_dtype(df[column]):

        st.error(
            f"Column '{column}' must contain numeric values."
        )

        st.stop()


# Display dataset information in the sidebar
with st.sidebar:

    st.divider()

    st.subheader("Dataset Information")

    st.write(dataset_name)

    st.write(f"Records: {len(df):,}")

    st.write(f"Columns: {len(df.columns)}")

    st.divider()

    st.caption("DataDoctor AI | Version 1.0")


# Identify the current dataset
# Prevent old cleaning results appearing for a new dataset
dataset_content = df.to_csv(index=False).encode("utf-8")

dataset_signature = hashlib.sha256(
    dataset_content
).hexdigest()


if st.session_state.get("dataset_signature") != dataset_signature:

    st.session_state["dataset_signature"] = dataset_signature

    st.session_state["cleaned_df"] = None

    st.session_state["audit_report"] = None

    st.session_state["approved_actions"] = []

    st.session_state.pop("treatment_selection", None)

    st.session_state.pop("treatment_approval", None)

# Generate backend analysis
overview = dataset_overview(df)

scores = calculate_quality_score(df)

validation_report = validate_data(df)

risk_report = assess_risks(validation_report)

business_risk = risk_summary(
    risk_report,
    len(df)
)

financial_risk = financial_risk_analysis(df)

privacy_report = detect_sensitive_data(df)

privacy_results = privacy_summary(
    df,
    privacy_report
)


# Generate recommendations
recommendations = generate_recommendations(
    risk_report
)

recommendations = add_privacy_recommendations(
    recommendations,
    privacy_report
)

recommendations = prioritise_recommendations(
    recommendations
)


# Main dashboard header
st.title("DataDoctor AI")

st.caption(
    "Turning unreliable data into trusted business decisions."
)

st.divider()


# Dashboard pages

if page == "Executive Overview":

    st.header("Executive Overview")

    st.write(
        "A consolidated view of data quality, "
        "business risks and governance performance."
    )

    # Main performance indicators
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Transactions",
        f"{overview['total_rows']:,}"
    )

    col2.metric(
        "Data Quality Score",
        f"{scores['Overall Quality Score']}%"
    )

    col3.metric(
        "Business Risk Level",
        business_risk["risk_level"]
    )

    col4.metric(
        "Rule Violations",
        f"{business_risk['total_violations']:,}"
    )

    st.divider()

    # Additional business indicators
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Financial Discrepancy",
        f"€{financial_risk['total_discrepancy']:,.2f}"
    )

    col2.metric(
        "Privacy Exposure",
        f"{privacy_results['exposure_percentage']}%"
    )

    col3.metric(
        "Recommendations",
        len(recommendations)
    )

    # Explain the difference between quality and risk
    if business_risk["risk_level"] == "High":

        st.warning(
            "High business risk detected. "
            "A high technical quality score does not "
            "guarantee reliable business decisions."
        )

    else:

        st.info(
            "Review the validation results before "
            "using this dataset for business decisions."
        )

    st.divider()

    # Create two charts side by side
    left, right = st.columns(2)

    with left:

        st.subheader("Data Quality Dimensions")

        quality_data = pd.DataFrame({
            "Dimension": [
                metric for metric in scores
                if metric != "Overall Quality Score"
            ],

            "Score": [
                value for metric, value in scores.items()
                if metric != "Overall Quality Score"
            ]
        })

        quality_chart = px.bar(
            quality_data,
            x="Score",
            y="Dimension",
            orientation="h",
            text="Score",
            color_discrete_sequence=["#168C82"]
        )

        quality_chart.update_traces(
            texttemplate="%{x:.2f}%",
            textposition="inside"
        )

        quality_chart.update_layout(
            xaxis_range=[0, 100],
            xaxis_title="Quality Score (%)",
            yaxis_title=None,
            height=330,
            margin=dict(l=10, r=10, t=10, b=10)
        )

        st.plotly_chart(
            quality_chart,
            use_container_width=True
        )

        st.caption(
            "Technical quality measures completeness, "
            "uniqueness and outlier quality."
        )


    with right:

        st.subheader("Violation Severity")

        severity_data = (
            validation_report
            .groupby("severity", as_index=False)
            ["invalid_records"]
            .sum()
        )

        severity_data = severity_data[
            severity_data["invalid_records"] > 0
        ]

        if severity_data.empty:

            st.success("No business rule violations detected.")

        else:

            severity_chart = px.pie(
                severity_data,
                names="severity",
                values="invalid_records",
                hole=0.55,
                color="severity",
                color_discrete_map={
                    "Critical": "#DC2626",
                    "High": "#F97316",
                    "Medium": "#EAB308",
                    "Low": "#168C82"
                }
            )

            severity_chart.update_traces(
                textinfo="percent+label"
            )

            severity_chart.update_layout(
                height=330,
                margin=dict(l=10, r=10, t=10, b=10),
                legend_title=None
            )

            st.plotly_chart(
                severity_chart,
                use_container_width=True
            )

        st.caption(
            "A record can violate more than one rule."
        )


    st.divider()

    # Display the most important business risks
    st.subheader("Top Business Risks")

    if risk_report.empty:

        st.success("No business risks detected.")

    else:

        top_risks = risk_report.head(5)[
            [
                "validation_rule",
                "severity",
                "invalid_records",
                "risk_points",
                "business_impact"
            ]
        ].copy()

        top_risks.columns = [
            "Business Risk",
            "Severity",
            "Violations",
            "Risk Points",
            "Business Impact"
        ]

        st.dataframe(
            top_risks,
            use_container_width=True,
            hide_index=True
        )


    st.divider()

    # Display the most urgent recommended actions
    st.subheader("Recommended Next Actions")

    if recommendations.empty:

        st.success("No corrective actions required.")

    else:

        for _, row in recommendations.head(3).iterrows():

            with st.container(border=True):

                st.markdown(
                    f"**{row['issue']}**"
                )

                st.write(
                    f"Priority: {row['priority']}"
                )

                st.write(
                    row["recommended_action"]
                )

                st.caption(
                    "Human approval required before correction."
                )


    st.caption(
        "Financial discrepancies represent potential "
        "data inconsistencies, not confirmed financial losses."
    )




elif page == "Data Diagnosis":

    st.header("Data Diagnosis")

    st.write(
        "Understand the quality, structure and "
        "reliability of your dataset."
    )

    # Main data quality indicators
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Records",
        f"{overview['total_rows']:,}"
    )

    col2.metric(
        "Missing Values",
        overview["missing_values"]
    )

    col3.metric(
        "Duplicate Records",
        overview["duplicate_rows"]
    )

    col4.metric(
        "Numerical Columns",
        overview["numeric_columns"]
    )

    st.divider()

    # Organise diagnosis into separate tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Missing Values",
        "Validation Rules",
        "Outlier Analysis",
        "Column Profile",
        "Data Preview"
    ])


    # TAB 1 - Missing value analysis
    with tab1:

        st.subheader("Missing Value Analysis")

        missing_report = missing_value_report(df)

        if missing_report.empty:

            st.success("No missing values detected.")

        else:

            missing_chart = px.bar(
                missing_report,
                x="column",
                y="missing_count",
                text="missing_count",
                color_discrete_sequence=["#168C82"]
            )

            missing_chart.update_traces(
                textposition="outside"
            )

            missing_chart.update_layout(
                xaxis_title="Column",
                yaxis_title="Missing Values",
                height=400
            )

            st.plotly_chart(
                missing_chart,
                use_container_width=True
            )

            st.dataframe(
                missing_report,
                use_container_width=True,
                hide_index=True
            )

            st.info(
                "Missing values may reduce the reliability "
                "of financial reporting and customer analytics."
            )


    # TAB 2 - Business validation
    with tab2:

        st.subheader("Business Validation Report")

        failed_rules = validation_report[
            validation_report["status"] == "Failed"
        ]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Rules",
            len(validation_report)
        )

        col2.metric(
            "Failed Rules",
            len(failed_rules)
        )

        col3.metric(
            "Passed Rules",
            len(validation_report) - len(failed_rules)
        )

        selected_severity = st.selectbox(
            "Filter by severity",
            ["All", "Critical", "High", "Medium", "Low"]
        )

        show_failed_only = st.checkbox(
            "Show failed rules only",
            value=True
        )

        filtered_report = validation_report.copy()

        if selected_severity != "All":

            filtered_report = filtered_report[
                filtered_report["severity"]
                == selected_severity
            ]

        if show_failed_only:

            filtered_report = filtered_report[
                filtered_report["status"] == "Failed"
            ]

        st.dataframe(
            filtered_report,
            use_container_width=True,
            hide_index=True
        )

        if not filtered_report.empty:

            validation_chart = px.bar(
                filtered_report,
                x="invalid_records",
                y="validation_rule",
                color="severity",
                orientation="h",
                color_discrete_map={
                    "Critical": "#DC2626",
                    "High": "#F97316",
                    "Medium": "#EAB308",
                    "Low": "#168C82"
                }
            )

            validation_chart.update_layout(
                xaxis_title="Number of Violations",
                yaxis_title=None,
                height=450
            )

            st.plotly_chart(
                validation_chart,
                use_container_width=True
            )

        st.caption(
            "A transaction may violate more than one rule."
        )


    # TAB 3 - Outlier analysis
    with tab3:

        st.subheader("Outlier Analysis")

        st.write(
            "Identify unusual numerical values using "
            "the Interquartile Range (IQR) method."
        )

        outlier_report = detect_outliers(df)

        if outlier_report.empty:

            st.info("No eligible numerical columns found.")

        else:

            st.dataframe(
                outlier_report,
                use_container_width=True,
                hide_index=True
            )

        available_numeric_columns = [
            column for column in numeric_columns
            if column in df.columns
        ]

        selected_column = st.selectbox(
            "Select a numerical column",
            available_numeric_columns
        )

        box_chart = px.box(
            df,
            y=selected_column,
            points="outliers",
            color_discrete_sequence=["#168C82"]
        )

        box_chart.update_layout(
            height=450,
            yaxis_title=selected_column
        )

        st.plotly_chart(
            box_chart,
            use_container_width=True
        )

        st.warning(
            "An outlier is not necessarily an error. "
            "Unusual transactions should be investigated "
            "before being corrected or removed."
        )


    # TAB 4 - Column profiling
    with tab4:

        st.subheader("Column Information")

        st.dataframe(
            column_report(df),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Numerical Summary")

        st.dataframe(
            numerical_summary(df),
            use_container_width=True
        )


    # TAB 5 - Privacy-masked dataset preview
    with tab5:

        st.subheader("Dataset Preview")

        st.info(
            "Customer identifiers and email addresses "
            "are masked to protect sensitive information."
        )

        safe_preview = mask_sensitive_data(df)

        number_of_rows = st.slider(
            "Number of records to display",
            min_value=5,
            max_value=100,
            value=10,
            step=5
        )

        st.dataframe(
            safe_preview.head(number_of_rows),
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Duplicate Record Preview")

        duplicates = duplicate_report(df)

        if duplicates.empty:

            st.success("No exact duplicate records detected.")

        else:

            safe_duplicates = mask_sensitive_data(
                duplicates
            )

            st.dataframe(
                safe_duplicates.head(number_of_rows),
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "This preview includes original records "
                "and their matching duplicate copies."
            )




elif page == "Risk & Governance":

    st.header("Risk & Governance")

    st.write(
        "Assess business risks, financial inconsistencies "
        "and sensitive data exposure."
    )

    # Main risk indicators
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Business Risk Level",
        business_risk["risk_level"]
    )

    col2.metric(
        "Risk Score",
        f"{business_risk['risk_score']}/100"
    )

    col3.metric(
        "Critical Violations",
        business_risk["critical_violations"]
    )

    col4.metric(
        "High Severity Violations",
        business_risk["high_violations"]
    )

    if business_risk["risk_level"] == "High":

        st.warning(
            "High business risk detected. Critical or "
            "significant issues require investigation."
        )

    st.divider()

    tab1, tab2, tab3 = st.tabs([
        "Business Risk",
        "Financial Risk",
        "Privacy & Governance"
    ])


    # TAB 1 - Business risk
    with tab1:

        st.subheader("Business Risk Assessment")

        if risk_report.empty:

            st.success("No business risks detected.")

        else:

            risk_chart = px.bar(
                risk_report.head(10),
                x="risk_points",
                y="validation_rule",
                color="severity",
                orientation="h",
                color_discrete_map={
                    "Critical": "#DC2626",
                    "High": "#F97316",
                    "Medium": "#EAB308",
                    "Low": "#168C82"
                }
            )

            risk_chart.update_layout(
                xaxis_title="Weighted Risk Points",
                yaxis_title=None,
                yaxis=dict(autorange="reversed"),
                height=450
            )

            st.plotly_chart(
                risk_chart,
                use_container_width=True
            )

            st.dataframe(
                risk_report,
                use_container_width=True,
                hide_index=True
            )

        with st.expander("How is business risk calculated?"):

            st.write(
                "Each validation rule is assigned a weight "
                "according to its severity."
            )

            st.table(pd.DataFrame({
                "Severity": [
                    "Critical", "High", "Medium", "Low"
                ],
                "Weight": [10, 5, 3, 1]
            }))

            st.write(
                "Risk points = Number of violations "
                "multiplied by severity weight."
            )

            st.write(
                "The total risk points are normalised "
                "using the dataset size."
            )

            st.caption(
                "This is a custom demonstration risk model, "
                "not a certified industry risk framework."
            )


    # TAB 2 - Financial risk
    with tab2:

        st.subheader("Financial Discrepancy Analysis")

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Discrepancy",
            f"€{financial_risk['total_discrepancy']:,.2f}"
        )

        col2.metric(
            "Affected Transactions",
            financial_risk["affected_records"]
        )

        col3, col4 = st.columns(2)

        col3.metric(
            "Potential Overstatement",
            f"€{financial_risk['potential_overstatement']:,.2f}"
        )

        col4.metric(
            "Potential Understatement",
            f"€{financial_risk['potential_understatement']:,.2f}"
        )

        discrepancies = financial_risk[
            "affected_transactions"
        ]

        if discrepancies.empty:

            st.success(
                "No eligible financial discrepancies detected."
            )

        else:

            st.subheader("Largest Financial Discrepancies")

            largest = discrepancies.copy()

            largest["absolute_difference"] = (
                largest["difference"].abs()
            )

            largest = largest.sort_values(
                "absolute_difference",
                ascending=False
            ).head(10)

            financial_chart = px.bar(
                largest,
                x="transaction_id",
                y="difference",
                color_discrete_sequence=["#DC6262"]
            )

            financial_chart.update_layout(
                xaxis_title="Transaction ID",
                yaxis_title="Amount Difference (EUR)",
                height=400
            )

            st.plotly_chart(
                financial_chart,
                use_container_width=True
            )

            safe_discrepancies = mask_sensitive_data(
                discrepancies
            )

            st.dataframe(
                safe_discrepancies[
                    [
                        "transaction_id",
                        "quantity",
                        "unit_price",
                        "total_amount",
                        "expected_amount",
                        "difference"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

        st.warning(
            "These discrepancies represent potential data "
            "inconsistencies, not confirmed financial losses."
        )

        st.caption(
            "The calculation excludes transactions with "
            "missing totals or non-positive quantities "
            "and prices."
        )


    # TAB 3 - Privacy and governance
    with tab3:

        st.subheader("Sensitive Data Assessment")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Sensitive Columns",
            privacy_results["sensitive_columns"]
        )

        col2.metric(
            "Exposed Values",
            f"{privacy_results['exposed_values']:,}"
        )

        col3.metric(
            "Records with Sensitive Data",
            f"{privacy_results['exposure_percentage']}%"
        )

        st.dataframe(
            privacy_report,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Privacy Protection")

        st.write(
            "Generate a masked version of the dataset "
            "without modifying the original records."
        )

        masked_data = mask_sensitive_data(df)

        st.dataframe(
            masked_data.head(10),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Download Masked Dataset",
            data=masked_data.to_csv(index=False),
            file_name="masked_transactions.csv",
            mime="text/csv"
        )

        st.divider()

        st.subheader("Responsible Data Governance")

        st.markdown("""
        - Preserve the original source dataset.
        - Identify known sensitive customer fields.
        - Mask customer information before sharing.
        - Require human approval for data corrections.
        - Maintain an audit trail of cleaning operations.
        - Investigate unresolved critical issues.
        """)

        st.caption(
            "Masking known sensitive columns reduces "
            "exposure but does not guarantee anonymisation "
            "or GDPR compliance."
        )



elif page == "Smart Treatment":

    st.header("Smart Treatment")

    st.write(
        "Review intelligent recommendations and apply "
        "approved data quality improvements."
    )

    # Recommendation summary
    recommendation_results = recommendation_summary(
        recommendations
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Recommendations",
        recommendation_results["total_recommendations"]
    )

    col2.metric(
        "Immediate Actions",
        recommendation_results["immediate_actions"]
    )

    col3.metric(
        "Automation Candidates",
        recommendation_results["automation_candidates"]
    )

    col4.metric(
        "Manual Review",
        recommendation_results["manual_review_required"]
    )

    st.divider()

    tab1, tab2, tab3 = st.tabs([
        "Recommendations",
        "Approved Cleaning",
        "Manual Investigation"
    ])


    # TAB 1 - Intelligent recommendations
    with tab1:

        st.subheader("Prioritised Recommendations")

        selected_priority = st.selectbox(
            "Filter by priority",
            ["All", "Immediate", "High", "Medium", "Low"]
        )

        filtered_recommendations = recommendations.copy()

        if selected_priority != "All":

            filtered_recommendations = (
                filtered_recommendations[
                    filtered_recommendations["priority"]
                    == selected_priority
                ]
            )

        st.dataframe(
            filtered_recommendations[
                [
                    "issue",
                    "affected_records",
                    "priority",
                    "treatment_type",
                    "recommended_action",
                    "human_approval"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Priority Action Cards")

        if filtered_recommendations.empty:

            st.success(
                "No recommendations for the selected priority."
            )

        else:

            for _, row in filtered_recommendations.iterrows():

                with st.expander(
                    f"{row['priority']} | {row['issue']}"
                ):

                    st.write(
                        f"**Affected records:** "
                        f"{row['affected_records']}"
                    )

                    st.write(
                        f"**Business impact:** "
                        f"{row['business_impact']}"
                    )

                    st.write(
                        f"**Recommended action:** "
                        f"{row['recommended_action']}"
                    )

                    st.write(
                        f"**Treatment:** "
                        f"{row['treatment_type']}"
                    )

                    st.caption(
                        "Human approval is required."
                    )


    # TAB 2 - Human-approved cleaning
    with tab2:

        st.subheader("Smart Data Cleaning")

        st.info(
            "Only selected and approved operations "
            "will be applied. The original dataset "
            "will remain unchanged."
        )

        # Reset approval whenever selected actions change
        def reset_approval():

            st.session_state["treatment_approval"] = False


        selected_actions = st.multiselect(
            "Select cleaning operations",
            options=cleaning_actions,
            default=cleaning_actions,
            key="treatment_selection",
            on_change=reset_approval
        )

        with st.expander("Understand the cleaning operations"):

            st.markdown("""
            **Remove exact duplicates**

            Remove completely identical records.

            **Correct transaction amounts**

            Recalculate inconsistent totals using eligible
            positive quantities and prices.

            **Fill missing transaction amounts**

            Recover missing totals using available inputs.

            **Standardise store names**

            Correct formatting of recognised store names.

            **Standardise payment methods**

            Apply consistent payment method formatting.
            """)

        st.warning(
            "Missing customer information, invalid dates "
            "and negative prices or quantities will not "
            "be automatically invented or corrected."
        )

        st.caption(
            "Recalculation assumes that eligible quantities "
            "and prices are reliable. Formatting corrections "
            "cannot recover unknown original values."
        )

        st.divider()

        st.subheader("Human Approval")

        approval = st.checkbox(
            "I have reviewed the selected operations "
            "and approve these corrections.",
            key="treatment_approval"
        )

        if st.button(
            "Apply Approved Cleaning",
            type="primary",
            disabled=not approval or not selected_actions
        ):

            with st.spinner("Applying approved corrections..."):

                cleaned_df, audit_report = clean_data(
                    df.copy(deep=True),
                    selected_actions
                )

                # Preserve results across dashboard pages
                st.session_state["cleaned_df"] = cleaned_df

                st.session_state["audit_report"] = audit_report

                st.session_state["approved_actions"] = (
                    selected_actions.copy()
                )

            st.success(
                "Approved cleaning operations completed."
            )


        # Display saved cleaning results
        if st.session_state["cleaned_df"] is not None:

            cleaned_df = st.session_state["cleaned_df"]

            audit_report = st.session_state["audit_report"]

            results = cleaning_summary(
                df,
                cleaned_df,
                audit_report
            )

            cleaned_validation = validate_data(cleaned_df)

            before_violations = int(
                validation_report["invalid_records"].sum()
            )

            after_violations = int(
                cleaned_validation["invalid_records"].sum()
            )

            st.divider()

            st.subheader("Cleaning Results")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Records Removed",
                results["records_removed"]
            )

            col2.metric(
                "Operations Applied",
                results["cleaning_operations_applied"]
            )

            col3.metric(
                "Violations Reduced",
                before_violations - after_violations
            )

            st.dataframe(
                audit_report,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Approved operations: "
                + ", ".join(
                    st.session_state["approved_actions"]
                )
            )

            st.info(
                "Open Audit & Reports for the complete "
                "before-and-after comparison."
            )

            # Clear previous cleaning results
            def reset_cleaning():

                st.session_state["cleaned_df"] = None

                st.session_state["audit_report"] = None

                st.session_state["approved_actions"] = []

                st.session_state["treatment_approval"] = False

            st.button(
                "Reset Cleaning Results",
                on_click=reset_cleaning
            )


    # TAB 3 - Issues requiring manual investigation
    with tab3:

        st.subheader("Manual Investigation")

        manual_review = recommendations[
            recommendations["treatment_type"]
            == "Manual review"
        ]

        if manual_review.empty:

            st.success(
                "No manual investigation recommendations."
            )

        else:

            st.warning(
                "These issues require verification "
                "against the original source system."
            )

            st.dataframe(
                manual_review[
                    [
                        "issue",
                        "affected_records",
                        "priority",
                        "business_impact",
                        "recommended_action"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

        st.caption(
            "Recommendations are generated using "
            "the original dataset and predefined business rules."
        )




elif page == "Audit & Reports":

    st.header("Audit & Reports")

    st.write(
        "Measure data quality improvements, review "
        "cleaning history and export business reports."
    )

    # Check whether cleaning has been performed
    if st.session_state["cleaned_df"] is None:

        st.info(
            "No cleaning results available. "
            "Go to Smart Treatment, select cleaning "
            "operations and approve the corrections."
        )

    else:

        cleaned_df = st.session_state["cleaned_df"]

        audit_report = st.session_state["audit_report"]

        # Analyse the cleaned dataset
        cleaned_scores = calculate_quality_score(
            cleaned_df
        )

        cleaned_validation = validate_data(
            cleaned_df
        )

        cleaned_risk_report = assess_risks(
            cleaned_validation
        )

        cleaned_business_risk = risk_summary(
            cleaned_risk_report,
            len(cleaned_df)
        )

        cleaned_financial_risk = financial_risk_analysis(
            cleaned_df
        )

        results = cleaning_summary(
            df,
            cleaned_df,
            audit_report
        )

        # Calculate improvements
        before_violations = int(
            validation_report["invalid_records"].sum()
        )

        after_violations = int(
            cleaned_validation["invalid_records"].sum()
        )

        violation_reduction = (
            before_violations - after_violations
        )

        reduction_percentage = round(
            violation_reduction
            / max(before_violations, 1) * 100,
            2
        )

        risk_reduction = round(
            (
                business_risk["risk_score"]
                - cleaned_business_risk["risk_score"]
            )
            / max(business_risk["risk_score"], 0.000001)
            * 100,
            2
        )

        financial_reduction = (
            financial_risk["total_discrepancy"]
            - cleaned_financial_risk["total_discrepancy"]
        )

        # Main improvement indicators
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Violations Reduced",
            f"{reduction_percentage}%"
        )

        col2.metric(
            "Risk Score Reduction",
            f"{risk_reduction}%"
        )

        col3.metric(
            "Financial Discrepancy Reduced",
            f"€{financial_reduction:,.2f}"
        )

        col4.metric(
            "Records Removed",
            results["records_removed"]
        )

        st.divider()

        tab1, tab2, tab3, tab4 = st.tabs([
            "Impact Analysis",
            "Audit Trail",
            "Remaining Issues",
            "Download Reports"
        ])


        # TAB 1 - Before-and-after comparison
        with tab1:

            st.subheader("Data Quality Improvement")

            comparison_data = []

            for metric in scores:

                comparison_data.append({
                    "Metric": metric,
                    "Stage": "Before Cleaning",
                    "Score": scores[metric]
                })

                comparison_data.append({
                    "Metric": metric,
                    "Stage": "After Cleaning",
                    "Score": cleaned_scores[metric]
                })

            quality_comparison = pd.DataFrame(
                comparison_data
            )

            quality_chart = px.bar(
                quality_comparison,
                x="Metric",
                y="Score",
                color="Stage",
                barmode="group",
                color_discrete_map={
                    "Before Cleaning": "#94A3B8",
                    "After Cleaning": "#168C82"
                }
            )

            quality_chart.update_layout(
                yaxis_range=[0, 100],
                yaxis_title="Quality Score (%)",
                xaxis_title=None,
                height=400
            )

            st.plotly_chart(
                quality_chart,
                use_container_width=True
            )

            st.divider()

            st.subheader("Business Risk Improvement")

            left, right = st.columns(2)

            with left:

                violation_data = pd.DataFrame({
                    "Stage": [
                        "Before Cleaning",
                        "After Cleaning"
                    ],
                    "Violations": [
                        before_violations,
                        after_violations
                    ]
                })

                violation_chart = px.bar(
                    violation_data,
                    x="Stage",
                    y="Violations",
                    color="Stage",
                    text="Violations",
                    color_discrete_map={
                        "Before Cleaning": "#DC6262",
                        "After Cleaning": "#168C82"
                    }
                )

                violation_chart.update_layout(
                    showlegend=False,
                    height=350,
                    xaxis_title=None
                )

                st.plotly_chart(
                    violation_chart,
                    use_container_width=True
                )


            with right:

                risk_data = pd.DataFrame({
                    "Stage": [
                        "Before Cleaning",
                        "After Cleaning"
                    ],
                    "Risk Score": [
                        business_risk["risk_score"],
                        cleaned_business_risk["risk_score"]
                    ]
                })

                risk_chart = px.bar(
                    risk_data,
                    x="Stage",
                    y="Risk Score",
                    color="Stage",
                    text="Risk Score",
                    color_discrete_map={
                        "Before Cleaning": "#DC6262",
                        "After Cleaning": "#168C82"
                    }
                )

                risk_chart.update_layout(
                    showlegend=False,
                    height=350,
                    xaxis_title=None
                )

                st.plotly_chart(
                    risk_chart,
                    use_container_width=True
                )

            st.divider()

            st.subheader("Executive Comparison")

            executive_report = pd.DataFrame({
                "Metric": [
                    "Total Records",
                    "Missing Values",
                    "Duplicate Records",
                    "Overall Quality Score (%)",
                    "Business Rule Violations",
                    "Business Risk Score",
                    "Business Risk Level",
                    "Financial Discrepancy (EUR)"
                ],

                "Before Cleaning": [
                    len(df),
                    results["missing_values_before"],
                    results["duplicates_before"],
                    scores["Overall Quality Score"],
                    before_violations,
                    business_risk["risk_score"],
                    business_risk["risk_level"],
                    financial_risk["total_discrepancy"]
                ],

                "After Cleaning": [
                    len(cleaned_df),
                    results["missing_values_after"],
                    results["duplicates_after"],
                    cleaned_scores["Overall Quality Score"],
                    after_violations,
                    cleaned_business_risk["risk_score"],
                    cleaned_business_risk["risk_level"],
                    cleaned_financial_risk["total_discrepancy"]
                ]
            })

            st.dataframe(
                executive_report,
                use_container_width=True,
                hide_index=True
            )

            if cleaned_business_risk["risk_level"] == "High":

                st.warning(
                    "Business risk remains high. "
                    "Unresolved issues require manual investigation."
                )

            st.caption(
                "Financial improvements represent corrected "
                "data inconsistencies, not actual money recovered."
            )


        # TAB 2 - Cleaning audit history
        with tab2:

            st.subheader("Cleaning Audit Trail")

            st.write(
                "Review the operations performed, "
                "their timestamps and reasons."
            )

            st.dataframe(
                audit_report,
                use_container_width=True,
                hide_index=True
            )

            st.metric(
                "Total Record Actions",
                results["total_record_actions"]
            )

            st.caption(
                "A record may be affected by multiple "
                "cleaning operations."
            )

            if not audit_report.empty:

                audit_chart = px.bar(
                    audit_report,
                    x="affected_records",
                    y="action",
                    orientation="h",
                    color_discrete_sequence=["#168C82"],
                    text="affected_records"
                )

                audit_chart.update_layout(
                    xaxis_title="Affected Records",
                    yaxis_title=None,
                    height=350
                )

                st.plotly_chart(
                    audit_chart,
                    use_container_width=True
                )


        # TAB 3 - Remaining validation issues
        with tab3:

            st.subheader("Remaining Data Quality Issues")

            remaining_issues = cleaned_validation[
                cleaned_validation["invalid_records"] > 0
            ]

            if remaining_issues.empty:

                st.success(
                    "No remaining business rule violations."
                )

            else:

                st.warning(
                    "Some issues could not be resolved "
                    "through approved cleaning operations."
                )

                st.dataframe(
                    remaining_issues,
                    use_container_width=True,
                    hide_index=True
                )

                remaining_recommendations = (
                    generate_recommendations(
                        cleaned_risk_report
                    )
                )

                remaining_recommendations = (
                    prioritise_recommendations(
                        remaining_recommendations
                    )
                )

                st.subheader("Recommended Follow-up Actions")

                st.dataframe(
                    remaining_recommendations[
                        [
                            "issue",
                            "priority",
                            "affected_records",
                            "recommended_action"
                        ]
                    ],
                    use_container_width=True,
                    hide_index=True
                )


        # TAB 4 - Download business reports
        with tab4:

            st.subheader("Export Reports")

            st.write(
                "Download results for further analysis, "
                "business reporting and governance review."
            )

            # Mask known sensitive columns before export
            safe_cleaned_data = mask_sensitive_data(
                cleaned_df
            )

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("**Executive Summary**")

                st.caption(
                    "Before-and-after business indicators."
                )

                st.download_button(
                    "Download Executive Summary",
                    data=executive_report.to_csv(index=False),
                    file_name="executive_summary.csv",
                    mime="text/csv"
                )

                st.markdown("**Cleaning Audit Trail**")

                st.caption(
                    "History of approved cleaning operations."
                )

                st.download_button(
                    "Download Audit Trail",
                    data=audit_report.to_csv(index=False),
                    file_name="cleaning_audit_report.csv",
                    mime="text/csv"
                )


            with col2:

                st.markdown("**Cleaned Dataset**")

                st.caption(
                    "Cleaned transactions with known "
                    "sensitive fields masked."
                )

                st.download_button(
                    "Download Cleaned Dataset",
                    data=safe_cleaned_data.to_csv(index=False),
                    file_name="cleaned_transactions.csv",
                    mime="text/csv"
                )

                st.markdown("**Remaining Issues**")

                st.caption(
                    "Validation issues requiring further review."
                )

                st.download_button(
                    "Download Remaining Issues",
                    data=remaining_issues.to_csv(index=False),
                    file_name="remaining_validation_issues.csv",
                    mime="text/csv"
                )

            st.divider()

            st.subheader("Masked Cleaned Data Preview")

            st.dataframe(
                safe_cleaned_data.head(10),
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Validation results are calculated before "
                "privacy masking. Masking intentionally "
                "changes customer identifiers and emails."
            )

# Common dashboard footer
st.divider()

st.caption(
    "DataDoctor AI v1.0 | "
    "Intelligent Data Quality, Risk & Governance"
)

st.caption(
    "Developed by Rachana Shivarkar | "
    "MSc Computing (Data Analytics)"
)

st.caption(
    "Rule-based decision support with human oversight."
)
