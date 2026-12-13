from mart import *
from scipy import stats

r = mart_d[mart_d.review_score.notna()].copy()

# 1. Оценки: опоздавшие vs вовремя (Манн-Уитни, порядковая шкала)
a = r[r.is_late].review_score
b = r[~r.is_late].review_score
u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
rbc = 2 * u / (len(a) * len(b)) - 1          # rank-biserial, <0 => у "a" оценки ниже
print(f"1) Mann-Whitney: p={p:.2e}, rank-biserial={rbc:.2f}, "
      f"средние: late={a.mean():.2f}, on_time={b.mean():.2f}")

# 2. Средний чек в топ-5 штатах (Краскел-Уоллис)
top = mart_d.customer_state.value_counts().head(5).index
groups = [mart_d.loc[mart_d.customer_state == s, "order_total"] for s in top]
h, p = stats.kruskal(*groups)
n = sum(len(g) for g in groups)
print(f"2) Kruskal-Wallis: H={h:.1f}, p={p:.2e}, epsilon^2={h / (n - 1):.4f}")
# пост-хок: pip install scikit-posthocs
# import scikit_posthocs as sp
# sp.posthoc_dunn(mart_d[mart_d.customer_state.isin(top)],
#                 val_col="order_total", group_col="customer_state", p_adjust="bonferroni")

# 3. Время доставки и оценка (Спирмен)
rho, p = stats.spearmanr(r.delivery_days, r.review_score)
print(f"3) Spearman: rho={rho:.3f}, p={p:.2e}")

# 4. Доля опозданий: SP vs остальные (хи-квадрат + V Крамера)
ct = pd.crosstab(mart_d.customer_state == "SP", mart_d.is_late)
chi2, p, dof, _ = stats.chi2_contingency(ct)
v = np.sqrt(chi2 / (ct.values.sum() * (min(ct.shape) - 1)))
print(f"4) Chi2: p={p:.2e}, Cramer V={v:.3f}")
print("   доля опозданий SP / остальные:",
      mart_d[mart_d.customer_state == "SP"].is_late.mean().round(3),
      mart_d[mart_d.customer_state != "SP"].is_late.mean().round(3))

# 5. Бутстрэп-доверительные интервалы
rng = np.random.default_rng(42)
def boot_ci(x, stat=np.mean, n=2000):
    x = np.asarray(x)
    res = [stat(rng.choice(x, len(x))) for _ in range(n)]
    return np.percentile(res, [2.5, 97.5])

print("5) CI среднего чека:", boot_ci(mart_d.order_total).round(2))
repeat = (mart_d.groupby("customer_unique_id").order_id.nunique() >= 2).astype(int)
print("   CI доли повторных клиентов:", boot_ci(repeat).round(4))

# 6. Способ оплаты и топ-категории (хи-квадрат)
main_pay = (payments.sort_values("payment_value")
            .groupby("order_id").tail(1)[["order_id", "payment_type"]])
first_cat = (items_full.drop_duplicates("order_id")[["order_id", "category"]])
x = main_pay.merge(first_cat, on="order_id")
x = x[x.category.isin(x.category.value_counts().head(8).index)]
ct2 = pd.crosstab(x.payment_type, x.category)
chi2, p, _, _ = stats.chi2_contingency(ct2)
v = np.sqrt(chi2 / (ct2.values.sum() * (min(ct2.shape) - 1)))
print(f"6) Chi2 оплата x категория: p={p:.2e}, Cramer V={v:.3f}")

# 7. Дизайн A/B-теста: бесплатная доставка, цель - рост конверсии в повторную покупку
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
base = repeat.mean()
es = proportion_effectsize(base, base + 0.01)   # хотим +1 п.п.
n_per_group = NormalIndPower().solve_power(es, power=0.8, alpha=0.05)
print(f"7) Базовая доля повторных: {base:.3%}. Нужно ~{int(n_per_group):,} клиентов на группу")