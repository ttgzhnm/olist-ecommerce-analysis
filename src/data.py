from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)

# CSV могут лежать в папке data/ или прямо в корне проекта (рядом с src/)
DATA = ROOT / "data"
if not (DATA / "olist_orders_dataset.csv").exists():
    DATA = ROOT
if not (DATA / "olist_orders_dataset.csv").exists():
    raise FileNotFoundError(
        f"Не найден olist_orders_dataset.csv ни в {ROOT / 'data'}, ни в {ROOT}")


def read(name, **kw):
    return pd.read_csv(DATA / name, **kw)


orders = read("olist_orders_dataset.csv", parse_dates=[
    "order_purchase_timestamp", "order_approved_at",
    "order_delivered_carrier_date", "order_delivered_customer_date",
    "order_estimated_delivery_date"])
customers = read("olist_customers_dataset.csv")
items = read("olist_order_items_dataset.csv")
payments = read("olist_order_payments_dataset.csv")
reviews = read("olist_order_reviews_dataset.csv")
products = read("olist_products_dataset.csv")
sellers = read("olist_sellers_dataset.csv")
translation = read("product_category_name_translation.csv")
