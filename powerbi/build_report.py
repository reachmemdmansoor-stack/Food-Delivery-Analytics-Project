"""Generate a Power BI Desktop project using the cleaned analytical CSV."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/"

FIELDS = {
    "order_id": ("Order ID", "string"), "customer_id": ("Customer ID", "string"),
    "restaurant_id": ("Restaurant ID", "string"), "city": ("City", "string"),
    "cuisine": ("Cuisine", "string"), "order_date": ("Order Date", "dateTime"),
    "order_status": ("Order Status", "string"), "payment_mode": ("Payment Mode", "string"),
    "day_type": ("Day Type", "string"), "age_group": ("Age Group", "string"),
    "peak_hour": ("Peak Flag", "int64"), "cancellation_reason": ("Cancellation Reason", "string"),
    "final_amount": ("Final Amount", "double"), "order_value": ("Order Value", "double"),
    "discount": ("Discount", "double"), "margin_ratio": ("Margin Ratio", "double"),
    "estimated_profit": ("Estimated Profit Value", "double"),
    "distance_km": ("Distance Km", "double"), "delivery_minutes": ("Delivery Minutes", "double"),
    "delivery_rating": ("Delivery Rating Value", "double"),
    "restaurant_rating": ("Restaurant Rating Value", "double"),
    "delivery_category": ("Delivery Category", "string"),
}
M_TYPES = {"string": "type text", "dateTime": "type date", "int64": "Int64.Type", "double": "type number"}
MEASURES = {
    "Total Orders": ("COUNTROWS(Orders)", "#,##0"),
    "Delivered Orders": ('CALCULATE([Total Orders], Orders[Order Status] = "Delivered")', "#,##0"),
    "Cancelled Orders": ('CALCULATE([Total Orders], Orders[Order Status] = "Cancelled")', "#,##0"),
    "Cancellation Rate": ("DIVIDE([Cancelled Orders], [Total Orders])", "0.0%"),
    "Revenue": ('CALCULATE(SUM(Orders[Final Amount]), Orders[Order Status] = "Delivered")', "#,##0.00"),
    "Average Order Value": ('CALCULATE(AVERAGE(Orders[Final Amount]), Orders[Order Status] = "Delivered")', "#,##0.00"),
    "Amount Coverage": ('DIVIDE(CALCULATE(COUNT(Orders[Final Amount]), Orders[Order Status] = "Delivered"), [Delivered Orders])', "0.0%"),
    "Estimated Profit": ('CALCULATE(SUM(Orders[Estimated Profit Value]), Orders[Order Status] = "Delivered")', "#,##0.00"),
    "Estimated Margin": ('DIVIDE([Estimated Profit], CALCULATE(SUM(Orders[Final Amount]), Orders[Order Status] = "Delivered", NOT ISBLANK(Orders[Estimated Profit Value])))', "0.0%"),
    "Average Delivery Minutes": ('CALCULATE(AVERAGE(Orders[Delivery Minutes]), Orders[Order Status] = "Delivered")', "#,##0.0"),
    "Average Delivery Rating": ('CALCULATE(AVERAGE(Orders[Delivery Rating Value]), Orders[Order Status] = "Delivered")', "0.00"),
    "Average Restaurant Rating": ('CALCULATE(AVERAGE(Orders[Restaurant Rating Value]), Orders[Order Status] = "Delivered")', "0.00"),
}


def uid(label):
    return hashlib.sha256(label.encode()).hexdigest()[:20]


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def literal(value):
    return {"expr": {"Literal": {"Value": value}}}


def string(value):
    return literal("'" + value.replace("'", "''") + "'")


def color(value):
    return {"solid": {"color": {"expr": {"Literal": {"Value": "'" + value + "'"}}}}}


def field(name, kind="Column"):
    return {kind: {"Expression": {"SourceRef": {"Entity": "Orders"}}, "Property": name}}


def projection(name, kind="Column", active=False):
    p = {"field": field(name, kind), "queryRef": "Orders." + name, "nativeQueryRef": name}
    if active:
        p["active"] = True
    return p


def build_model(path, data_path):
    names = list(FIELDS)
    cols = [{"name": name, "dataType": typ, "sourceColumn": name, "summarizeBy": "none"}
            for name, typ in FIELDS.values()]
    cols += [{"name": "Month Start", "dataType": "dateTime", "sourceColumn": "Month Start",
              "summarizeBy": "none", "formatString": "MMM yyyy"}]
    m_path = str(data_path).replace('"', '""')
    selected = ", ".join('"' + n + '"' for n in names)
    rename = ", ".join('{"' + n + '", "' + FIELDS[n][0] + '"}' for n in names)
    types = ", ".join('{"' + name + '", ' + M_TYPES[typ] + '}' for name, typ in FIELDS.values())
    expression = [
        "let",
        '    Source = Csv.Document(File.Contents("' + m_path + '"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
        "    Selected = Table.SelectColumns(Headers, {" + selected + "}),",
        "    Renamed = Table.RenameColumns(Selected, {" + rename + "}),",
        '    Typed = Table.TransformColumnTypes(Renamed, {' + types + '}, "en-US"),',
        '    Month = Table.AddColumn(Typed, "Month Start", each if [Order Date] = null then null else Date.StartOfMonth([Order Date]), type date)',
        "in",
        "    Month",
    ]
    model = {
        "name": "FoodDelivery", "compatibilityLevel": 1600,
        "model": {"culture": "en-US", "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "tables": [{"name": "Orders", "columns": cols,
                "measures": [{"name": n, "expression": e, "formatString": fmt}
                             for n, (e, fmt) in MEASURES.items()],
                "partitions": [{"name": "Orders", "mode": "import",
                    "source": {"type": "m", "expression": expression}}]}]}}
    write(path / "model.bim", model)
    write(path / "definition.pbism", {"version": "1.0", "settings": {}})


def visual(page, key, typ, rect, roles=None, title=None, accent="#087F8C"):
    name = uid(page.name + key)
    x, y, w, h = rect
    v = {"visualType": typ, "drillFilterOtherVisuals": True}
    if roles:
        v["query"] = {"queryState": {role: {"projections": [
            projection(n, kind, role == "Category" or role == "Values" and kind == "Column")
            for n, kind in fields]} for role, fields in roles.items()}}
    if title:
        v["visualContainerObjects"] = {
            "title": [{"properties": {"show": literal("true"), "text": string(title),
                       "fontColor": color("#16324F"), "fontSize": literal("13D")}}],
            "background": [{"properties": {"show": literal("true"), "color": color("#FFFFFF")}}],
            "border": [{"properties": {"show": literal("true"), "color": color("#D9E4EC")}}]}
    if typ in ("lineChart", "barChart", "columnChart"):
        v["objects"] = {"dataPoint": [{"properties": {"defaultColor": color(accent)}}]}
    write(page / "visuals" / name / "visual.json", {
        "$schema": SCHEMA + "definition/visualContainer/2.7.0/schema.json",
        "name": name, "position": {"x": x, "y": y, "width": w, "height": h, "z": 0},
        "visual": v})


def heading(page, text, sub):
    name = uid(page.name + "heading")
    paragraphs = [
        {"textRuns": [{"value": text, "textStyle": {"fontSize": "24pt", "fontWeight": "bold",
                                                   "color": "#16324F"}}]},
        {"textRuns": [{"value": sub, "textStyle": {"fontSize": "11pt", "color": "#456179"}}]},
    ]
    write(page / "visuals" / name / "visual.json", {
        "$schema": SCHEMA + "definition/visualContainer/2.7.0/schema.json",
        "name": name, "position": {"x": 24, "y": 12, "width": 1388, "height": 76, "z": 0},
        "visual": {"visualType": "textbox", "objects": {"general": [
            {"properties": {"paragraphs": paragraphs}}]}}})


def build_report(path):
    write(path / "definition.pbir", {"$schema": SCHEMA + "definitionProperties/2.0.0/schema.json",
        "version": "4.0", "datasetReference": {"byPath": {"path": "../Food Delivery.SemanticModel"}}})
    d = path / "definition"
    write(d / "version.json", {"$schema": SCHEMA + "definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    write(d / "report.json", {"$schema": SCHEMA + "definition/report/3.2.0/schema.json",
        "themeCollection": {},
        "settings": {"defaultDrillFilterOtherVisuals": True}})
    specs = [
        ("Executive Overview", "Food Delivery | Executive Overview",
         "Revenue covers delivered orders with known amounts. Select a chart or slicer to explore.",
         ["Total Orders", "Revenue", "Average Order Value", "Cancellation Rate", "Estimated Margin"],
         [("lineChart", "Month Start", "Revenue", "Monthly revenue"),
          ("barChart", "City", "Revenue", "Revenue by city"),
          ("barChart", "Cuisine", "Delivered Orders", "Delivered orders by cuisine"),
          ("columnChart", "Day Type", "Total Orders", "Weekday and weekend demand")]),
        ("Delivery Operations", "Food Delivery | Delivery Operations",
         "Delivery metrics use valid observations from delivered orders. Explore city and date filters.",
         ["Delivered Orders", "Average Delivery Minutes", "Average Delivery Rating", "Cancellation Rate", "Amount Coverage"],
         [("barChart", "City", "Average Delivery Minutes", "Delivery time by city"),
          ("columnChart", "Delivery Category", "Average Delivery Rating", "Rating by delivery time band"),
          ("barChart", "Cancellation Reason", "Cancelled Orders", "Cancellation reasons"),
          ("lineChart", "Month Start", "Average Delivery Minutes", "Monthly delivery time")]),
        ("Customers & Restaurants", "Food Delivery | Customers & Restaurants",
         "Restaurant IDs have conflicting attributes in the source. Validate identities before decisions.",
         ["Total Orders", "Revenue", "Average Restaurant Rating", "Estimated Profit", "Amount Coverage"],
         [("barChart", "Age Group", "Average Order Value", "Average order value by age"),
          ("barChart", "Payment Mode", "Total Orders", "Payment preferences"),
          ("barChart", "Cuisine", "Average Restaurant Rating", "Restaurant rating by cuisine"),
          ("columnChart", "Peak Flag", "Total Orders", "Demand by supplied peak flag")]),
    ]
    ids = [uid(s[0]) for s in specs]
    write(d / "pages" / "pages.json", {"$schema": SCHEMA + "definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": ids, "activePageName": ids[0]})
    for pid, (name, title, sub, cards, charts) in zip(ids, specs):
        page = d / "pages" / pid
        write(page / "page.json", {"$schema": SCHEMA + "definition/page/2.1.0/schema.json",
            "name": pid, "displayName": name, "displayOption": "FitToPage", "width": 1440, "height": 900})
        heading(page, title, sub)
        for i, col in enumerate(["City", "Cuisine", "Month Start", "Order Status"]):
            visual(page, "filter" + col, "slicer", (24 + i * 350, 96, 334, 70),
                   {"Values": [(col, "Column")]}, col)
        for i, measure in enumerate(cards):
            visual(page, "card" + measure, "card", (24 + i * 280, 182, 264, 112),
                   {"Values": [(measure, "Measure")]})
        for i, (typ, col, measure, title) in enumerate(charts):
            visual(page, "chart" + title, typ, (24 + (i % 2) * 704, 310 + (i // 2) * 286, 688, 270),
                   {"Category": [(col, "Column")], "Y": [(measure, "Measure")]}, title,
                   ["#087F8C", "#3978A8", "#D97706", "#53758D"][i])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-path", type=Path,
                        default=ROOT.parent / "delivery_analytics/output/analytics.csv")
    args = parser.parse_args()
    model = ROOT / "Food Delivery.SemanticModel"
    desktop_table = model / "definition/tables/Orders.tmdl"
    if desktop_table.exists():
        # Desktop converts the initial TMSL model to TMDL when it opens the project.
        source = desktop_table.read_text(encoding="utf-8")
        path = str(args.data_path.resolve()).replace('"', '""')
        updated, count = re.subn(r'File\.Contents\("(?:[^"]|"")*"\)',
                                 lambda _: 'File.Contents("' + path + '")', source)
        if count != 1:
            raise ValueError("Expected one CSV source in Orders.tmdl")
        desktop_table.write_text(updated, encoding="utf-8")
        return
    build_model(model, args.data_path.resolve())
    build_report(ROOT / "Food Delivery.Report")
    write(ROOT / "Food Delivery.pbip", {"version": "1.0",
        "artifacts": [{"report": {"path": "Food Delivery.Report"}}],
        "settings": {"enableAutoRecovery": True}})


if __name__ == "__main__":
    main()
