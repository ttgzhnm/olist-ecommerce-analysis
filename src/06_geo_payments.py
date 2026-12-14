from mart import *

# --- география (выручка без доставки)
g = mart_d.groupby("customer_state").agg(
    orders=("order_id", "count"),
    revenue=("revenue", "sum"),
    aov=("revenue", "mean"),
    freight=("freight_total", "sum"),
    items=("items_total", "sum"))
g["freight_share"] = g.freight / (g.freight + g["items"])
g["revenue_share"] = g.revenue / g.revenue.sum()
g = g.drop(columns=["freight", "items"]).sort_values("revenue", ascending=False)
print(g.round(3))
print(f"\nSP + RJ + MG: {g.revenue_share.loc[['SP', 'RJ', 'MG']].sum():.1%}")

g.revenue.head(10).sort_values().plot.barh(title="Топ-10 штатов по выручке")
save("states_revenue"); plt.show()

g.freight_share.sort_values(ascending=False).head(10).plot.bar(
    title="Доля доставки в стоимости заказа, топ-10 штатов")
save("states_freight"); plt.show()

# --- платежи по сумме (только доставленные заказы из выборки)
pay = payments[payments.order_id.isin(mart_d.order_id)]
by_type = pay.groupby("payment_type").payment_value.sum()
print("\nДоли способов оплаты по сумме:")
print((by_type / by_type.sum()).round(3).sort_values(ascending=False))

# рассрочка: доля кредитных платежей с 2+ взносами
cc = pay[pay.payment_type == "credit_card"]
print(f"\nКредитки в рассрочку 2+ (по платежам): {(cc.payment_installments >= 2).mean():.1%}")

# для сверки: те же две цифры по ВСЕЙ таблице платежей
by_type_all = payments.groupby("payment_type").payment_value.sum()
cc_all = payments[payments.payment_type == "credit_card"]
print("\nДля сверки, вся таблица платежей:")
print((by_type_all / by_type_all.sum()).round(3).sort_values(ascending=False))
print(f"Кредитки в рассрочку 2+: {(cc_all.payment_installments >= 2).mean():.1%}")

# --- основной способ оплаты заказа (по максимальной сумме платежа)
main_pay = (payments.sort_values("payment_value")
            .groupby("order_id").tail(1)[["order_id", "payment_type", "payment_installments"]])
pm = mart_d.merge(main_pay, on="order_id")

print("\nОсновной способ оплаты, доли по числу заказов:")
print(pm.payment_type.value_counts(normalize=True).round(3))
print(pm.groupby("payment_type").agg(
    orders=("order_id", "count"),
    aov=("revenue", "mean"),
    score=("review_score", "mean")).round(2))

pm.groupby("payment_installments").revenue.mean().head(12).plot(
    marker="o", title="Средний чек по числу рассрочек")
save("installments_aov"); plt.show()
