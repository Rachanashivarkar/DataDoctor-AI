
# DataDoctor AI – System Architecture

## Architecture Overview

DataDoctor AI follows a modular architecture that separates
data diagnosis, risk assessment, governance, decision support,
data cleaning and visualisation.

Each module has a specific responsibility, making the system
easier to maintain, test and extend.

## System Architecture Diagram

```mermaid
flowchart TD

    A[Synthetic Dataset / CSV Upload]
    B[Data Loading and Schema Validation]

    A --> B

    B --> C[Data Profiling Engine]
    B --> D[Business Rule Validation]
    B --> E[Privacy Detection]

    C --> F[Data Quality Scoring]
    D --> G[Business Risk Assessment]
    D --> H[Financial Discrepancy Analysis]

    F --> I[Streamlit Dashboard]
    G --> I
    H --> I
    E --> I

    G --> J[Rule-Based Recommendation Engine]
    E --> J
    J --> I

    J --> K{Human Approval}

    K -->|Approved| L[Smart Cleaning Engine]
    K -->|Not Approved| M[Preserve Original Data]

    L --> N[Cleaned Dataset]
    L --> O[Audit Trail]

    N --> P[Performance Evaluation]
    O --> Q[Audit and Reports]

    P --> Q

    N --> R[Privacy Masking]
    R --> S[Safe Data Export]

    Q --> I

    classDef input fill:#E2E8F0,stroke:#64748B,color:#111827
    classDef analysis fill:#DBEAFE,stroke:#2563EB,color:#111827
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#111827
    classDef output fill:#D1FAE5,stroke:#059669,color:#111827
    classDef dashboard fill:#EDE9FE,stroke:#7C3AED,color:#111827

    class A,B input
    class C,D,E,F,G,H analysis
    class J,K decision
    class L,M,N,O,P,Q,R,S output
    class I dashboard
```

## Backend Components

| Module | Responsibility |
|---|---|
| profiler.py | Dataset profiling and outlier detection |
| validator.py | Business rule validation |
| scoring.py | Technical data quality scoring |
| risk_engine.py | Business and financial risk assessment |
| privacy.py | Sensitive data detection and masking |
| recommendations.py | Prioritised corrective recommendations |
| cleaner.py | Approved data cleaning and audit logging |
| evaluate.py | Reference-based performance evaluation |
| app.py | Interactive Streamlit dashboard |
| test_quality.py | Automated backend testing |

## Data Processing Workflow

1. Load a synthetic or uploaded retail transaction dataset.
2. Validate the required schema and numerical columns.
3. Identify missing values, duplicates and unusual values.
4. Evaluate technical data quality.
5. Identify business rule violations.
6. Assess financial and operational risks.
7. Detect known sensitive customer fields.
8. Generate prioritised corrective recommendations.
9. Request human approval before applying cleaning operations.
10. Apply selected corrections without modifying source data.
11. Record cleaning operations in an audit trail.
12. Compare performance before and after cleaning.
13. Mask known sensitive information before exporting data.

## Design Principles

- Modular and maintainable code
- Human oversight of automated corrections
- Original data preservation
- Explainable business rules
- Privacy-aware data handling
- Transparent risk assessment
- Reproducible performance evaluation
- Automated backend testing

## Current Limitations

- Designed for a predefined retail transaction schema.
- Uses rule-based decision support rather than a trained AI model.
- Sensitive data detection is limited to known customer fields.
- Cleaning cannot recover information without reliable source values.
- Audit records are maintained at the operation level.
- Dashboard cleaning history is session-based.
- Risk scores use custom demonstration weights.
- Privacy masking does not guarantee GDPR compliance.
- Financial discrepancies do not represent confirmed financial losses.

## Future Improvements

- Machine learning-based anomaly detection
- Configurable validation rules
- AI-generated business explanations
- Automated sensitive data discovery
- Database integration
- Persistent audit history
- Role-based access control
- Support for additional business domains
