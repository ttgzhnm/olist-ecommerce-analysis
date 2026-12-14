import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from data import *

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (11, 5)


def save(name):
    plt.savefig(f"{REPORTS}/{name}.png", dpi=150, bbox_inches="tight")


# --- позиции -> уровень заказа
items_agg = items.groupby("order_id").agg(
    items_total=("price", "sum"),
    freight_total=("freight_value", "sum"),
    items_cnt=("order_item_id", "count"),
).reset_index()

# --- один (последний) отзыв на заказ
reviews_1 = (reviews.sort_values("review_answer_timestamp")
                    .drop_duplicates("order_id", keep="last")
                    [["order_id", "review_score", "review_comment_message"]])

# --- главная витрина: 1 строка = 1 заказ
mart = (orders
        .merge(customers[["customer_id", "customer_unique_id",
                          "customer_state", "customer_city"]], on="customer_id")
        .merge(items_agg, on="order_id", how="left")
        .merge(reviews_1, on="order_id", how="left"))

mart["revenue"] = mart.items_total                         # выручка БЕЗ доставки
mart["order_total"] = mart.items_total + mart.freight_total  # товары + доставка
mart["purchase_month"] = mart.order_purchase_timestamp.dt.to_period("M")
mart["weekday"] = mart.order_purchase_timestamp.dt.day_of_week
mart["hour"] = mart.order_purchase_timestamp.dt.hour
mart["delivery_days"] = (mart.order_delivered_customer_date
                         - mart.order_purchase_timestamp).dt.days

# задержка в сутках с округлением вверх: доставка позже срока на любое время = опоздание
mart["delay_days"] = np.ceil(
    (mart.order_delivered_customer_date - mart.order_estimated_delivery_date)
    .dt.total_seconds() / 86400)
mart["is_late"] = np.where(mart.delay_days.isna(), np.nan, mart.delay_days > 0)

# --- рабочая выборка: доставленные, 2017-01 .. 2018-08
mart_d = mart[(mart.order_status == "delivered")
              & mart.order_purchase_timestamp.between("2017-01-01", "2018-08-31 23:59:59")
              & mart.order_total.notna()
              & mart.delivery_days.notna()].copy()
mart_d["is_late"] = mart_d.is_late.astype(bool)

# --- перевод категорий: добавляем 2 категории, которых нет в файле перевода
extra = pd.DataFrame({
    "product_category_name": ["pc_gamer",
                              "portateis_cozinha_e_preparadores_de_alimentos"],
    "product_category_name_english": ["pc_gamer",
                                      "portable_kitchen_food_preparers"]})
translation_full = (pd.concat([translation, extra], ignore_index=True)
                    .drop_duplicates("product_category_name"))

# --- витрина по позициям (товар + категория + продавец)
items_full = (items
              .merge(products[["product_id", "product_category_name"]], on="product_id", how="left")
              .merge(translation_full, on="product_category_name", how="left")
              .merge(sellers[["seller_id", "seller_state"]], on="seller_id", how="left")
              .merge(orders[["order_id", "order_status", "order_purchase_timestamp"]], on="order_id"))
items_full["category"] = items_full.product_category_name_english.fillna("unknown")
items_full = items_full[(items_full.order_status == "delivered")
                        & items_full.order_purchase_timestamp.between("2017-01-01", "2018-08-31 23:59:59")].copy()
items_full["purchase_month"] = items_full.order_purchase_timestamp.dt.to_period("M")
