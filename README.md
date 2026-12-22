# 🛡️ DataDoctor AI

**Data Quality, Risk Assessment & Governance Platform**

*Turning unreliable data into trusted business decisions.*

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Pandas](https://img.shields.io/badge/Pandas-Analytics-purple)
![Plotly](https://img.shields.io/badge/Plotly-Visualisation-blue)
![Pytest](https://img.shields.io/badge/Pytest-Testing-green)

## About the Project

I built DataDoctor AI to explore how poor data quality can affect business decisions. While working with datasets during my studies, I became interested in going beyond traditional data cleaning and understanding the actual business impact of unreliable data.

The project simulates a retail business operating across five locations in Ireland. It identifies data quality issues, evaluates potential financial and operational risks, recommends corrective actions and allows users to approve cleaning operations before making changes.

The main idea is simple: finding errors is important, but understanding their impact and knowing how to handle them responsibly is equally important.

## Key Features

- **Data Profiling:** Detects missing values, duplicates and statistical outliers.
- **Quality Scoring:** Measures completeness, uniqueness and outlier quality.
- **Business Validation:** Checks transaction records against 12 business rules.
- **Risk Assessment:** Prioritises issues based on severity and business impact.
- **Financial Analysis:** Identifies incorrect transaction amounts and potential revenue discrepancies.
- **Data Privacy:** Detects and masks known sensitive customer information.
- **Smart Recommendations:** Suggests corrective actions using explainable business rules.
- **Human Approval:** Requires approval before applying selected cleaning operations.
- **Audit Trail:** Records cleaning actions, timestamps and affected records.
- **Reporting:** Provides before-and-after comparisons and downloadable reports.

## Results

The application was tested using 5,100 synthetic retail transaction records containing intentionally introduced data quality problems.

| Metric | Before Cleaning | After Cleaning |
|---|---:|---:|
| Business rule violations | 782 | 430 |
| Business risk score | 8.72 | 4.36 |
| Financial discrepancy | €1,006,577.55 | €0.00 |
| Business risk level | High | High |

- **45.01% reduction** in business rule violations.
- **50% reduction** in the custom business risk score.
- **100% reduction** in measured financial discrepancies eligible for automated correction.
- Original dataset preserved throughout the cleaning process.
- 22 automated backend test cases developed.

An interesting finding was that the dataset had a technical quality score of **98.62%**, despite having a High business risk classification. This showed me that good technical data quality does not always mean reliable business information.

*These results are based on synthetic data and do not represent actual financial savings.*

## Dashboard

The Streamlit application contains five interactive pages:

| Page | Purpose |
|---|---|
| Executive Overview | Overall data health and business performance indicators. |
| Data Diagnosis | Detailed investigation of data quality issues. |
| Risk & Governance | Financial risks, business impact and privacy analysis. |
| Smart Treatment | Recommendations and human-approved cleaning. |
| Audit & Reports | Performance comparison, audit history and report downloads. |

## System Architecture

```mermaid
flowchart TD
    A[Retail Transaction Data] --> B[Data Profiling and Validation]
    B --> C[Quality Scoring]
    B --> D[Risk and Privacy Assessment]
    C --> E[Streamlit Dashboard]
    D --> E
    D --> F[Recommendations]
    F --> G{Human Approval}
    G -->|Approved| H[Data Cleaning]
    G -->|Not Approved| I[No Changes]
    H --> J[Audit Trail]
    H --> K[Performance Evaluation]
    J --> L[Reports]
    K --> L
```

## Technology Stack

- **Python** – Backend development
- **Pandas & NumPy** – Data processing and statistical analysis
- **Streamlit** – Interactive dashboard
- **Plotly** – Data visualisation
- **Pytest** – Automated testing
- **HTML & CSS** – Interface styling
- **Git & GitHub** – Version control

## Dataset

I generated synthetic retail transaction data to introduce controlled errors and evaluate how effectively the application could resolve them.

| Dataset | Records |
|---|---:|
| Original reference dataset | 5,000 |
| Corrupted sample dataset | 5,100 |

The dataset includes transaction amounts, product details, customer information, store locations and payment methods.

No real customer information was used.

## Project Structure

```text
DataDoctor-AI/
├── .streamlit/
├── data/
├── src/
│   ├── profiler.py
│   ├── validator.py
│   ├── scoring.py
│   ├── risk_engine.py
│   ├── privacy.py
│   ├── recommendations.py
│   ├── cleaner.py
│   └── styles.py
├── tests/
├── docs/
├── reports/
├── screenshots/
├── app.py
├── backend_demo.py
├── evaluate.py
├── requirements.txt
└── README.md
```

## Getting Started

Clone the repository and navigate to the project folder.

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python -m streamlit run app.py
```

Open `http://localhost:8501` in your browser.

The sample dataset loads automatically.

### Run Automated Tests

```bash
python -m pytest tests/ -v
```

### Run Performance Evaluation

```bash
python evaluate.py
```

## Limitations and Future Improvements

The current version uses rule-based recommendations and a predefined retail transaction schema. Privacy detection is limited to known sensitive fields, and some data quality issues require manual investigation.

In future versions, I would like to explore:

- Machine learning-based anomaly detection.
- Configurable business rules.
- Automated sensitive data detection.
- SQL database integration.
- Persistent audit history.
- AI-generated explanations of analytical findings.

## What I Learned

This project helped me understand that data analytics is not just about processing data and creating visualisations. It also involves understanding business requirements, recognising risks and making responsible decisions about how data should be handled.

I particularly enjoyed connecting technical data quality problems with their potential business impact and building a complete application around that idea.

## Author

**Rachana Shivarkar**

MSc Computing (Data Analytics)  
Dublin City University, Ireland

Interested in Data Analytics, Machine Learning, Artificial Intelligence and Business Intelligence.
