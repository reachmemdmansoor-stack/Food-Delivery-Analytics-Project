# Online Food Delivery Analysis

This project turns the supplied 100,000-row CSV into a reproducible analytical dataset, a relational database, a business report, and an interactive Streamlit dashboard.

## Run locally

Run these commands from the workspace root using Python 3.11 or later.

```powershell
python -m pip install -r delivery_analytics/requirements.txt
python -m delivery_analytics.pipeline
python -m delivery_analytics.report
python -m unittest delivery_analytics.test_pipeline
python -m streamlit run delivery_analytics/dashboard.py
```

The pipeline reads `food_delivery_feature_engineered cleaned.csv` from the workspace root. Use `--source PATH` and `--output DIRECTORY` to change locations for the pipeline. The report and dashboard use the default output directory. Rebuilding replaces the generated SQLite database and CSV.

## Files

| File | Purpose |
| --- | --- |
| `pipeline.py` | Validation, cleaning, feature engineering, and database loading |
| `schema.sql` | Relational schema and order details view |
| `queries.sql` | Business analysis queries |
| `metrics.py` | Shared KPI calculations |
| `report.py` | Generates the business report |
| `dashboard.py` | Interactive dashboard with city, cuisine, status, and date filters |
| `output/analytics.csv` | Analytical records and derived fields |
| `output/food_delivery.sqlite` | Relational database |
| `output/quality.json` | Cleaning audit counts |
| `output/business_report.md` | Findings, tables, limitations, and recommendations |

The original notebook, Power BI file, CSV, and original SQL folder remain unchanged. The supplied Power BI report has not been validated against the new KPI definitions. The Streamlit dashboard is the verified interactive deliverable.

## Data preparation

The input is the supplied already-engineered CSV. The original raw file was unavailable locally. The pipeline selects source fields, trims categories, validates identifiers and statuses, parses dates, and converts invalid numeric observations to missing values. Ratings outside 1–5 are excluded. Delivery duration and ratings are excluded for cancelled orders. Missing cancellation reasons remain unknown.

Missing final amounts are reconstructed for delivered orders only when both order value and discount are known and their difference is nonnegative. Other missing amounts remain unknown. The pipeline retains valid negative margin ratios because a loss is possible. It retains nonnegative extreme durations and order values because there is no validated business threshold for capping them.

Day type is derived from the date. Age groups and delivery categories are derived from validated values. The supplied peak flag is retained because the source time field contains only midnight and missing values. No hour-level demand estimate is possible.

## KPI definitions

| KPI | Definition |
| --- | --- |
| Total orders | Count of distinct order records |
| Revenue | Sum of known final amounts for delivered orders |
| Average order value | Mean known final amount for delivered orders |
| Cancellation rate | Cancelled orders divided by all orders |
| Delivery time | Mean known duration for delivered orders |
| Delivery rating | Mean valid delivery rating for delivered orders |
| Estimated profit | Sum of final amount multiplied by supplied margin ratio for delivered orders |
| Estimated margin | Estimated profit divided by corresponding known final amounts |
| Amount coverage | Delivered orders with a known final amount divided by delivered orders |

The source does not specify a currency or a separate profit amount. Revenue is incomplete when amounts are missing. Estimated profit assumes `Profit_Margin` is a decimal ratio, such as 0.15 for 15%. The source does not establish that assumption independently. Comparisons are descriptive and may be affected by missingness.

## Database design

Customers and restaurants have source identifiers. Their observed attributes are stored in separate profile tables because a source ID can have multiple observed attribute combinations. Orders reference the observed profiles. Deliveries have one row per order, including orders without usable delivery observations. The `order_details` view joins these tables for reporting.

All 900 restaurant IDs have conflicting observed names or cuisines in this dataset. Restaurant rankings by source ID require identity validation before operational use. Customer attributes also conflict for many IDs, so age analyses use the observation associated with each order.

## MySQL

SQLite is built and tested locally. To load into an **empty** MySQL database, install the optional dependencies and set `DATABASE_URL` in the environment to a SQLAlchemy MySQL/PyMySQL connection URL. Then run

```powershell
python -m pip install -r delivery_analytics/requirements-mysql.txt
python -m delivery_analytics.pipeline --mysql
```

The loader creates tables and inserts records. It does not drop existing tables. MySQL DDL can commit independently, so use a new database and inspect any partial build after failure. A live MySQL instance was unavailable for verification. In `queries.sql`, replace the SQLite date query with its commented MySQL equivalent when using MySQL.

## Interpretation

The report uses known amounts and valid ratings. Examine the coverage tables before making city or cuisine comparisons. Investigate missing cancellation reasons and validate restaurant identities before taking action. Test dispatch or promotion changes with controlled pilots.
