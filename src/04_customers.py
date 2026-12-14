from mart import *
import duckdb

# --- 5.1 повторные покупки
per_cust = mart_d.groupby("customer_unique_id").order_id.nunique()
print(per_cust.value_counts().sort_index())
print(f"Клиентов всего: {len(per_cust):,}")
print(f"Доля клиентов с 2+ заказами: {(per_cust >= 2).mean():.1%}")

# --- 5.2 RFM
snap = mart_d.order_purchase_timestamp.max() + pd.Timedelta(days=1)
rfm = mart_d.groupby("customer_unique_id").agg(
    recency=("order_purchase_timestamp", lambda x: (snap - x.max()).days),
    frequency=("order_id", "nunique"),
    monetary=("revenue", "sum"))

rfm["R"] = pd.qcut(rfm.recency, 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["M"] = pd.qcut(rfm.monetary, 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["F"] = rfm.frequency.clip(upper=3)   # 1, 2, 3+  (qcut тут не работает)

rfm["segment"] = np.select(
    [(rfm.F >= 2) & (rfm.R >= 4),
     (rfm.F >= 2),
     (rfm.F == 1) & (rfm.R >= 4) & (rfm.M >= 4),
     (rfm.F == 1) & (rfm.R >= 4),
     (rfm.F == 1) & (rfm.R <= 2)],
    ["Чемпионы", "Лояльные (остывают)", "Новые крупные",
     "Новые", "Спящие"],
    default="Средние")

seg = rfm.groupby("segment").agg(
    clients=("recency", "size"),
    avg_recency=("recency", "mean"),
    avg_monetary=("monetary", "mean"),
    revenue=("monetary", "sum")).round(1)
seg["share_revenue"] = (seg.revenue / seg.revenue.sum()).round(3)
print(seg.sort_values("revenue", ascending=False))

seg.clients.sort_values().plot.barh(title="Сегменты RFM: число клиентов")
save("rfm_segments"); plt.show()

# --- 5.3 когортный анализ
d = mart_d[["customer_unique_id", "order_id", "purchase_month"]].copy()
d["cohort"] = d.groupby("customer_unique_id").purchase_month.transform("min")
d["period"] = (d.purchase_month - d.cohort).apply(lambda x: x.n)

cohort = (d.groupby(["cohort", "period"]).customer_unique_id.nunique()
            .unstack(fill_value=0))
retention = cohort.div(cohort[0], axis=0)
retention.index = retention.index.astype(str)

plt.figure(figsize=(14, 8))
sns.heatmap(retention.iloc[:, :12], annot=True, fmt=".1%", cmap="Blues", vmax=0.05)
plt.title("Удержание по когортам (доля вернувшихся клиентов)")
save("cohort_retention"); plt.show()

# --- то же самое на SQL (DuckDB)
# в DuckDB передаём только простые колонки: тип Period из pandas он не понимает
cust = mart_d[["customer_unique_id", "order_id", "order_purchase_timestamp"]]

q = """
WITH f AS (
  SELECT customer_unique_id, order_id,
         date_trunc('month', order_purchase_timestamp) AS m
  FROM cust
), c AS (
  SELECT *, MIN(m) OVER (PARTITION BY customer_unique_id) AS cohort FROM f
)
SELECT cohort,
       date_diff('month', cohort, m) AS period,
       COUNT(DISTINCT customer_unique_id) AS clients
FROM c GROUP BY 1, 2 ORDER BY 1, 2
"""
print(duckdb.sql(q).df().head(20))
