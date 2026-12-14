# Olist: e-commerce analysis

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce):
The dataset contains 9 related tables and approximately 99k orders from 2016 to 2018.

## Assumptions and data preparation

- Customers are identified by `customer_unique_id`, bc `customer_id` is unique for each order.
- Analysis period: 2017-01 - 2018-08. There is very little data for 2016, and the final month of the dataset is incomplite
- Revenue includes only orders with 'delivered' status, excludes delivery fees. Currency is Brazilian reais (R$)
- If an order has several reviews, only the latest review is used
- Order items are aggregated at the order level before joining the tables to avoid double counting revenue

## Key findings

### 1. Most customers do not return

Out of 93 104 customers only **3,0%** made 2 or more orders. The marketplace depends mainly on new customers rather than repeat purchases

**Recommendations:** Start sending follow up emails, and offer a loyalty program within the first 1-2 months after purchase, while the shopping experience is still fresh in the customers mind

![Удержание по когортам](https://github.com/ttgzhnm/olist-ecommerce-analysis/blob/main/reports/cohort_retention.png)

### 2. Late deliveries have strong impact on customer ratings

6,8% of orders were delivered late. The average review score for late orders was 2,27 compared to 4,29 for delivered on time.

**Recommendations:** Improve delivery time estimates and include a time buffer. Track regions with frequent delays separately, and an honest estimate "5-7 days" is better than promising "3 days" and delivering late
![Оценка по задержке](https://github.com/ttgzhnm/olist-ecommerce-analysis/blob/main/reports/score_by_delay.png)

### 3. Black Friday increased daily revenue by x5.2 times

On 24.11.2017 daily revenue reached R$ 149 917, which was 5,2 times higher than the average daily revenue on other days of November (R$ 28 887). November 2017 was also the highest-revenue month - R$ 987 648.

**Recommendations:** prepare storge, logistics and customer support team for major sales beforehand, bc sharp increase in orders can also increase the risk of delivery delays

![Динамика продаж](https://github.com/ttgzhnm/olist-ecommerce-analysis/blob/main/reports/sales_monthly.png)

### 4. Most revenue comes from small number of product categories

**17 out 73** product categories account for 80% of total revenue. Bestsellers: `health_beauty`, `watches_gifts`, `bed_bath_table`.

**Recommendations:** Focus marketing campaigns and product promotions on the top performing categories. (for less popular categories, evaluate profitability before investing more in them)

![Most revenue comes from small number of product categories](https://github.com/ttgzhnm/olist-ecommerce-analysis/blob/main/reports/category_trend.png)

### 5. Geography: most revenue comes from Southeast Brazil

State **SP** accounts for **38,4%** of total revenue. Together SP, RJ and MG account for **63,4%**. RJ (Rio de Janeiro) the second largest state by revenue generates R$ 1,75 million, compared to R$ 5,06 million in SP.

**Recommendations:** improve logistics and warehouse operations in top performing states. In other regions investigate long delivery times may be causing lost sales

![Geography](https://github.com/ttgzhnm/olist-ecommerce-analysis/blob/main/reports/states_revenue.png)

### 6. Payment: credit card and installment

Credit cards account for **78,5%** of the total payment amount, followed by boleto (18,0%), vouchers (2,2%), debit cards  (1,4%).
**66,8%** of credit payments are split into two or more installments

**Recommendations:** Keep offering installment payments, as they are clearly important to customers. Make the boleto process easier to avoid losing customers during checkout

![Payment](https://github.com/ttgzhnm/olist-ecommerce-analysis/blob/main/reports/installments_aov.png)

## Project structure

```
src/       analysis scripts (run in order 01 → 08)
reports/   visualizations
data/      CSV-files (not included in repo)
```

## How to run

```bash
git clone https://github.com/ttgzhnm/olist-ecommerce-analysis.git
cd olist-ecommerce-analysis
pip install -r requirements.txt
# Download the CSV files from kaggle and place them in the data/ folder
python src/01_quality.py
```
