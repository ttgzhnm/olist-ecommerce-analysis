from mart import *

m = mart_d.groupby("purchase_month").agg(
    orders=("order_id", "nunique"),
    customers=("customer_unique_id", "nunique"),
    revenue=("order_total", "sum"))
m["aov"] = m.revenue / m.orders
m["revenue_mom"] = m.revenue.pct_change()
m["revenue_yoy"] = m.revenue.pct_change(12)
m.index = m.index.astype(str)
print(m.round(2))

# выручка и число заказов
fig, ax = plt.subplots()
ax.plot(m.index, m.revenue / 1e6, marker="o", color="tab:blue")
ax.set_ylabel("Выручка, млн R$")
ax.tick_params(axis="x", rotation=60)
ax2 = ax.twinx()
ax2.plot(m.index, m.orders, marker="s", color="tab:orange")
ax2.set_ylabel("Заказов")
plt.title("Выручка и заказы по месяцам")
save("sales_monthly"); plt.show()

# средний чек
m.aov.plot(marker="o", title="Средний чек (AOV) по месяцам", rot=60)
save("aov"); plt.show()

# день недели x час
pv = mart_d.pivot_table(index="weekday", columns="hour", values="order_id", aggfunc="count")
pv.index = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
sns.heatmap(pv, cmap="YlOrRd")
plt.title("Когда покупают: день недели x час")
save("heatmap_weekday_hour"); plt.show()

# Black Friday 2017 (24 ноября)
bf = mart_d[mart_d.order_purchase_timestamp.between("2017-11-15", "2017-11-30")]
bf.groupby(bf.order_purchase_timestamp.dt.date).order_id.count().plot(
    marker="o", title="Заказы по дням, ноябрь 2017", rot=45)
save("black_friday"); plt.show()