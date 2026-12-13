from data import *

print("Период:", orders.order_purchase_timestamp.min(), "->", orders.order_purchase_timestamp.max())
print("\nСтатусы:\n", orders.order_status.value_counts())
print("\nДубли order_id:", orders.order_id.duplicated().sum())
print("Заказов с несколькими отзывами:", reviews.order_id.duplicated().sum())
print("Товаров без категории:", products.product_category_name.isna().sum())

d = orders[orders.order_status == "delivered"]
print("\nDelivered без даты доставки:", d.order_delivered_customer_date.isna().sum())
print("Доставка раньше покупки:",
      (d.order_delivered_customer_date < d.order_purchase_timestamp).sum())

# заказы без позиций в order_items
print("Заказов без позиций:", (~orders.order_id.isin(items.order_id)).sum())

# месяцы с малым числом заказов
print(orders.groupby(orders.order_purchase_timestamp.dt.to_period("M")).size().head(5))