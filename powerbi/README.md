# Interactive Power BI report

Open **Food Delivery.pbip** in Power BI Desktop after configuring the data path. Keep the adjacent Report and SemanticModel folders together.

## Pages

- **Executive Overview** shows order count, revenue, average order value, cancellation rate, estimated margin, and trends by month, city, cuisine, and day type.
- **Delivery Operations** shows delivery times, ratings, cancellations, and amount coverage.
- **Customers & Restaurants** explores age groups, payment preferences, cuisines, and the supplied peak flag.

Use the city, cuisine, month, and status slicers to filter each page. Select a chart element to cross-filter the other visuals. Slicers are independent on each page.

## Load the data

From the repository root, generate the analytical CSV and configure the project.

```powershell
python -m delivery_analytics.pipeline
python powerbi/build_report.py
```

The configuration command updates the CSV path in the Desktop semantic model. Run it again if you move the repository. To use a different CSV path, pass `--data-path`.

```powershell
python powerbi/build_report.py --data-path "C:\\path\\to\\analytics.csv"
```

In Desktop, select **Refresh** if the model opens without cached data. You can save a separate `.pbix` copy using **File → Save as**.

## Metric definitions

Revenue and average order value use known final amounts for delivered orders. Cancellation rate uses all orders. Delivery metrics exclude cancelled orders and invalid ratings. Estimated profit assumes the source margin is a decimal ratio. Amount coverage should be reviewed when interpreting revenue. Source restaurant IDs have conflicting attributes.

The report definition follows the Power BI enhanced report format. The JSON schemas can be checked with `python powerbi/validate_report.py` after installing `jsonschema`.
