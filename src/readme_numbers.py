import pandas as pd

from mart import *

print("=== 1. Repeat purchases ===")
per_cust = mart_d.groupby("customer_unique_id").order_id.nunique()
print(f"Customers: {len(per_cust):,}; with 2 or more orders: {(per_cust >= 2).mean():.1%}")

print("\n=== 2. Late deliveries ===")
r = mart_d[mart_d.review_score.notna()]
print(f"Share of late orders: {mart_d.is_late.mean():.1%}")
sc = r.groupby("is_late").review_score.mean().round(2)
print(f"Average review score: late {sc[True]}, on time {sc[False]}")

print("\n=== 3. Black Friday ===")
nov = mart_d[mart_d.purchase_month == pd.Period("2017-11")]
daily = nov.groupby(nov.order_purchase_timestamp.dt.normalize()).revenue.sum()
bf_day = pd.Timestamp("2017-11-24")
bf = daily[bf_day]
print(f"Revenue on 24.11.2017: R$ {bf:,.0f}")
print(f"Average daily revenue, all November: R$ {daily.mean():,.0f} (x{bf / daily.mean():.1f})")
print(f"Average daily revenue, November without Black Friday: R$ {daily.drop(bf_day).mean():,.0f} (x{bf / daily.drop(bf_day).mean():.1f})")
monthly = mart_d.groupby("purchase_month").revenue.sum()
print(f"Revenue in November 2017: R$ {daily.sum():,.0f}; best month: {monthly.idxmax()} (R$ {monthly.max():,.0f})")

print("\n=== 4. Categories ===")
ic = items_full[items_full.order_id.isin(mart_d.order_id) & (items_full.category != "unknown")]
cat = ic.groupby("category").price.sum().sort_values(ascending=False)
cum = cat.cumsum() / cat.sum()
print(f"{int((cum <= 0.8).sum() + 1)} out of {len(cat)} categories make 80% of revenue")
print("Top 3:", list(cat.index[:3]))

print("\n=== 5. Geography ===")
g = mart_d.groupby("customer_state").revenue.sum().sort_values(ascending=False)
print(f"Total revenue: R$ {g.sum():,.0f}")
print(f"SP: R$ {g['SP']:,.0f} ({g['SP'] / g.sum():.1%})")
print(f"RJ: R$ {g['RJ']:,.0f}; second state: {g.index[1]}")
print(f"SP+RJ+MG: {g[['SP', 'RJ', 'MG']].sum() / g.sum():.1%}")

print("\n=== 6. Payments ===")
pay = payments[payments.order_id.isin(mart_d.order_id)]
bt = pay.groupby("payment_type").payment_value.sum()
print("Share of payment amount:", (bt / bt.sum()).round(3).sort_values(ascending=False).to_dict())
cc = pay[pay.payment_type == "credit_card"]
print(f"Credit card payments with 2 or more installments: {(cc.payment_installments >= 2).mean():.1%}")
