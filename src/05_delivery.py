from mart import *

r = mart_d[mart_d.review_score.notna()]

print(f"Доля опозданий: {mart_d.is_late.mean():.1%}")
print(mart_d.delivery_days.describe().round(1))

# распределение оценок
r.review_score.value_counts(normalize=True).sort_index().plot.bar(
    title="Распределение оценок")
save("score_dist"); plt.show()

# опоздал / вовремя
print(r.groupby("is_late").review_score.agg(["mean", "count"]).round(2))

# оценка по числу дней задержки
r = r.assign(delay_bucket=pd.cut(
    r.delay_days, [-100, -10, -1, 0, 3, 7, 14, 200],
    labels=["раньше >10д", "раньше 1-10д", "в срок", "+1-3д", "+4-7д", "+8-14д", ">14д"]))
r.groupby("delay_bucket", observed=True).review_score.mean().plot.bar(
    title="Средняя оценка в зависимости от задержки", rot=30)
save("score_by_delay"); plt.show()

# штаты: опоздания и оценки
st = mart_d.groupby("customer_state").agg(
    orders=("order_id", "count"),
    late_share=("is_late", "mean"),
    delivery_days=("delivery_days", "mean"),
    score=("review_score", "mean")).round(3).sort_values("late_share", ascending=False)
print(st)

# худшие категории по оценке (минимум 300 заказов)
cs = (items_full.merge(reviews_1, on="order_id")
      .groupby("category").agg(orders=("order_id", "nunique"), score=("review_score", "mean")))
print(cs[cs.orders >= 300].sort_values("score").head(10).round(2))

# частые слова в негативных отзывах (без ML)
from collections import Counter
import re
neg = r[(r.review_score <= 2) & r.review_comment_message.notna()].review_comment_message
stop = {"de", "a", "o", "que", "e", "do", "da", "em", "um", "para", "com", "não", "uma",
        "os", "no", "se", "na", "por", "mais", "as", "dos", "como", "mas", "foi", "ao",
        "ele", "das", "tem", "à", "seu", "sua", "ou", "ser", "quando", "muito", "há",
        "nos", "já", "está", "eu", "também", "só", "pelo", "pela", "meu", "minha", "me"}
words = Counter(w for t in neg for w in re.findall(r"[a-zçãõáéíóúâêô]+", t.lower())
                if len(w) > 3 and w not in stop)
print(words.most_common(25))