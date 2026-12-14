from mart import *

m = mart_d.groupby("purchase_month").agg(
    orders=("order_id", "nunique"),
    customers=("customer_unique_id", "nunique"),
    revenue=("revenue", "sum"))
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

# Black Friday 2017 (24 ноября): выручка по дням ноября
nov = mart_d[mart_d.purchase_month == pd.Period("2017-11")]
daily = nov.groupby(nov.order_purchase_timestamp.dt.normalize()).revenue.sum()
bf_day = pd.Timestamp("2017-11-24")
bf = daily[bf_day]
avg_all = daily.mean()                      # среднее по всем дням ноября
avg_rest = daily.drop(bf_day).mean()        # среднее по остальным дням ноября
print(f"\nBlack Friday {bf_day.date()}: R$ {bf:,.0f}")
print(f"Среднее за день, весь ноябрь:        R$ {avg_all:,.0f}  (x{bf / avg_all:.1f})")
print(f"Среднее за день, ноябрь без BF:      R$ {avg_rest:,.0f}  (x{bf / avg_rest:.1f})")
print(f"Выручка за ноябрь 2017:              R$ {daily.sum():,.0f}")

daily.loc["2017-11-15":"2017-11-30"].plot(
    marker="o", title="Выручка по дням, ноябрь 2017", rot=45)
save("black_friday"); plt.show()
