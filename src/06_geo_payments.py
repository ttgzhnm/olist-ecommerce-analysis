from mart import *

# --- география
g = mart_d.groupby("customer_state").agg(
    orders=("order_id", "count"),
    revenue=("order_total", "sum"),
    aov=("order_total", "mean"),
    freight_share=("freight_total", "sum"),
    items=("items_total", "sum"))
g["freight_share"] = g.freight_share / (g.freight_share + g["items"])
g = g.drop(columns="items").sort_values("revenue", ascending=False)
print(g.round(3))

g.revenue.head(10).sort_values().plot.barh(title="Топ-10 штатов по выручке")
save("states_revenue"); plt.show()

g.freight_share.sort_values(ascending=False).head(10).plot.bar(
    title="Доля доставки в стоимости заказа, топ-10 штатов")
save("states_freight"); plt.show()

# --- платежи: основной способ оплаты заказа (по максимальной сумме)
main_pay = (payments.sort_values("payment_value")
            .groupby("order_id").tail(1)[["order_id", "payment_type", "payment_installments"]])
pm = mart_d.merge(main_pay, on="order_id")

print(pm.payment_type.value_counts(normalize=True).round(3))
print(pm.groupby("payment_type").agg(
    orders=("order_id", "count"),
    aov=("order_total", "mean"),
    score=("review_score", "mean")).round(2))

pm.groupby("payment_installments").order_total.mean().head(12).plot(
    marker="o", title="Средний чек по числу рассрочек")
save("installments_aov"); plt.show()