# Online Food Delivery Analysis

A reproducible analysis of 100,000 food delivery orders using Python, SQL, and Interactive Power BI.
.

## Getting started

Run from the repository root with Python 3.11 or later.

```powershell
python -m pip install -r delivery_analytics/requirements.txt
python -m delivery_analytics.pipeline
python -m delivery_analytics.report
python -m streamlit run delivery_analytics/dashboard.py
```

See the [project guide](delivery_analytics/README.md) for data preparation, KPI definitions, database setup, and limitations.

## Results

The [business report](delivery_analytics/output/business_report.md) includes findings and recommendations. The [quality audit](delivery_analytics/output/quality.json) records cleaning decisions.

The [interactive Power BI project](powerbi/README.md) contains three pages with KPI cards, charts, and slicers. Follow its setup instructions to open `powerbi/Food Delivery.pbip` in Desktop. The original PBIX is retained as supplied. The Streamlit dashboard uses the documented KPI definitions.

The pipeline generates the analytical CSV and SQLite database locally. The source CSV is included to support reproduction.
