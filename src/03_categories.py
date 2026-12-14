from mart import *

# категории без названия (unknown) в анализе категорий не участвуют
ic = items_full[items_full.category != "unknown"]

cat = ic.groupby("category").agg(
    orders=("order_id", "nunique"),
    revenue=("price", "sum"),
    avg_price=("price", "mean")).sort_values("revenue", ascending=False)
print(cat.head(10).round(1))

# топ-10 по выручке
cat.revenue.head(10).sort_values().plot.barh(title="Топ-10 категорий по выручке")
save("top_categories"); plt.show()

# Парето по категориям
cum = cat.revenue.cumsum() / cat.revenue.sum()
n80 = int((cum <= 0.8).sum() + 1)
print(f"{n80} из {len(cat)} категорий дают 80% выручки")

fig, ax = plt.subplots()
ax.bar(range(len(cat)), cat.revenue / 1e6)
ax2 = ax.twinx()
ax2.plot(range(len(cat)), cum * 100, color="red")
ax2.axhline(80, ls="--", color="gray")
ax.set_title("Парето: категории")
save("pareto_categories"); plt.show()

# ABC-класс
cat["abc"] = np.select([cum <= 0.8, cum <= 0.95], ["A", "B"], "C")
print(cat.abc.value_counts())

# концентрация продавцов
sel = items_full.groupby("seller_id").price.sum().sort_values(ascending=False)
sc = sel.cumsum() / sel.sum()
print(f"Продавцов всего: {len(sel)}; "
      f"50% выручки дают {int((sc <= 0.5).sum() + 1)}; "
      f"80% дают {int((sc <= 0.8).sum() + 1)}")

# тренд топ-5 категорий во времени
top5 = cat.index[:5]
t = (ic[ic.category.isin(top5)]
     .pivot_table(index="purchase_month", columns="category", values="price", aggfunc="sum"))
t.index = t.index.astype(str)
t.plot(title="Выручка топ-5 категорий по месяцам", rot=60)
save("category_trend"); plt.show()
