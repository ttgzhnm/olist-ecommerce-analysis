import os
import pandas as pd

FOLDER = "/Users/toqash/PyCharmMiscProject/pet project"
REPORTS = os.path.join(FOLDER, "../reports")
os.makedirs(REPORTS, exist_ok=True)

def read(name, **kw):
    return pd.read_csv(os.path.join(FOLDER, name), **kw)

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