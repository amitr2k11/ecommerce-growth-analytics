import duckdb
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# =====================================================
# CONNECT TO DATABASE
# =====================================================

try:
    conn = duckdb.connect("ecommerce.duckdb")
    print("Connected to DuckDB successfully.\n")
except Exception as e:
    print("Database connection failed:", e)
    exit()


# =====================================================
# USER FUNNEL ANALYSIS (FROM SUMMARY TABLE)
# =====================================================

print("\n=========== FUNNEL METRICS ===========")

funnel_query = """
SELECT
    COUNT(DISTINCT CASE WHEN event_type = 'view' THEN user_id END) AS users_viewed,
    COUNT(DISTINCT CASE WHEN event_type = 'cart' THEN user_id END) AS users_carted,
    COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN user_id END) AS users_purchased
FROM events;
"""

funnel_df = conn.execute(funnel_query).fetchdf()

print(funnel_df)

users_viewed = funnel_df.loc[0, "users_viewed"] or 0
users_carted = funnel_df.loc[0, "users_carted"] or 0
users_purchased = funnel_df.loc[0, "users_purchased"] or 0

# Safe division
view_to_cart = users_carted / users_viewed if users_viewed else 0
cart_to_purchase = users_purchased / users_carted if users_carted else 0
overall_conversion = users_purchased / users_viewed if users_viewed else 0


print("=========== FUNNEL METRICS ===========")
print(f"Users Viewed      : {users_viewed:,}")
print(f"Users Carted      : {users_carted:,}")
print(f"Users Purchased   : {users_purchased:,}")

print("\n=========== CONVERSION RATES ==========")
print(f"View → Cart       : {view_to_cart:.2%}")
print(f"Cart → Purchase   : {cart_to_purchase:.2%}")
print(f"Overall Conversion: {overall_conversion:.2%}")


# =====================================================
# FUNNEL VISUALIZATION
# =====================================================

stages = ["Viewed", "Carted", "Purchased"]
values = [users_viewed, users_carted, users_purchased]

plt.figure(figsize=(8, 5))
sns.barplot(x=stages, y=values)
plt.title("User Funnel")
plt.ylabel("Number of Users")
plt.xlabel("Funnel Stage")
plt.tight_layout()
plt.savefig("images/funnel.png", bbox_inches="tight", dpi=300)
plt.show()


# =====================================================
# PRICE BUCKET CONVERSION ANALYSIS
# =====================================================

print("\nStarting Price Bucket Analysis...\n")

price_query = """
SELECT 
    CASE 
        WHEN price < 20 THEN '0-20'
        WHEN price < 50 THEN '20-50'
        WHEN price < 100 THEN '50-100'
        WHEN price < 200 THEN '100-200'
        ELSE '200+'
    END as price_bucket,

    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) as views_count,

    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) as carts_count

FROM events
WHERE LOWER(event_type) IN ('view','cart')
GROUP BY price_bucket
"""

try:
    price_df = conn.execute(price_query).fetchdf()
except Exception as e:
    print("Error running price bucket query:", e)
    conn.close()
    exit()

if price_df.empty:
    print("No data returned for price bucket analysis.")
else:
    # Calculate conversion rate safely
    price_df["conversion_rate"] = price_df.apply(
        lambda row: (row["carts_count"] / row["views_count"] * 100)
        if row["views_count"] != 0 else 0,
        axis=1
    )

    # Sort buckets logically
    bucket_order = ['0-20', '20-50', '50-100', '100-200', '200+']
    price_df["price_bucket"] = pd.Categorical(
        price_df["price_bucket"],
        categories=bucket_order,
        ordered=True
    )
    price_df = price_df.sort_values("price_bucket")

    print("=========== PRICE BUCKET ANALYSIS ===========")
    print(price_df.to_string(index=False))

    # Plot
    plt.figure(figsize=(8, 5))
    sns.barplot(x="price_bucket", y="conversion_rate", data=price_df)
    plt.title("Conversion Rate by Price Bucket (%)")
    plt.ylabel("Conversion Rate (%)")
    plt.xlabel("Price Bucket")
    plt.tight_layout()
    plt.savefig("images/price_bucket.png", bbox_inches="tight", dpi=300)
    plt.show()

revenue_query = """
SELECT 
    SUM(price) AS total_revenue,
    COUNT(DISTINCT user_id) AS unique_buyers,
    SUM(price) * 1.0 / COUNT(DISTINCT user_id) AS avg_order_value
FROM events
WHERE LOWER(event_type) = 'purchase';
"""

revenue_df = conn.execute(revenue_query).fetchdf()

total_revenue = revenue_df.loc[0, "total_revenue"]
unique_buyers = revenue_df.loc[0, "unique_buyers"]
aov = revenue_df.loc[0, "avg_order_value"]

print("\n=========== REVENUE ANALYSIS ===========")
print(f"Total Revenue      : {total_revenue:,.2f}")
print(f"Unique Buyers      : {unique_buyers:,}")
print(f"Average Order Value: {aov:,.2f}")

print("\n========== AOV IMPACT SIMULATION ==========")

current_aov = 504.03
new_aov_options = [525, 550, 575, 600]

for new_aov in new_aov_options:
    new_revenue = new_aov * users_purchased
    additional_revenue = new_revenue - total_revenue
    
    print(f"\nIf AOV = ₹{new_aov}")
    print(f"New Revenue        : {new_revenue:,.2f}")
    print(f"Additional Revenue : {additional_revenue:,.2f}")

print("\n========== CONVERSION IMPROVEMENT SIMULATION ==========")

improved_view_to_cart = 0.25
new_cart_users = users_viewed * improved_view_to_cart

new_purchase_users = new_cart_users * cart_to_purchase
new_revenue = new_purchase_users * current_aov

revenue_uplift = new_revenue - total_revenue

print(f"New Cart Users      : {new_cart_users:,.0f}")
print(f"New Purchase Users  : {new_purchase_users:,.0f}")
print(f"New Revenue         : {new_revenue:,.2f}")
print(f"Revenue Uplift      : {revenue_uplift:,.2f}")

print("\n========== STRATEGIC INSIGHTS ==========")
print("1. Biggest drop is View → Cart (78% drop).")
print("2. Improving UX can increase revenue significantly.")
print("3. AOV improvement alone can generate multi-million uplift.")
print("4. Price bucket 100-200 shows highest conversion rate.")

# ============================================
# WEEKLY COHORT ANALYSIS (Python Version)
# ============================================

print("\n=========== WEEKLY COHORT ANALYSIS ===========")

cohort_query = """
WITH user_cohort AS (
    SELECT 
        user_id,
        MIN(strftime('%Y-%W', event_time)) AS cohort_week
    FROM events
    GROUP BY user_id
)

SELECT
    uc.cohort_week,
    strftime('%Y-%W', e.event_time) AS event_week,
    COUNT(DISTINCT e.user_id) AS active_users
FROM events e
JOIN user_cohort uc
    ON e.user_id = uc.user_id
GROUP BY uc.cohort_week, event_week
ORDER BY uc.cohort_week, event_week
LIMIT 50;
"""

cohort_df = conn.execute(cohort_query).fetchdf()

print(cohort_df.head())

print("\n=========== RETENTION CALCULATION ===========")

# Get cohort size (week 0 users)
cohort_sizes = (
    cohort_df[cohort_df["cohort_week"] == cohort_df["event_week"]]
    [["cohort_week", "active_users"]]
    .rename(columns={"active_users": "cohort_size"})
)

# Merge cohort size back
retention_df = cohort_df.merge(cohort_sizes, on="cohort_week")

# Calculate retention %
retention_df["retention_rate"] = (
    retention_df["active_users"] / retention_df["cohort_size"] * 100
)

print(retention_df.head())

pivot = retention_df.pivot(
    index="cohort_week",
    columns="event_week",
    values="retention_rate"
)

import seaborn as sns
import matplotlib.pyplot as plt

plt.figure(figsize=(12,6))
sns.heatmap(pivot, annot=False, cmap="Blues")
plt.title("Weekly Retention Heatmap")
plt.savefig("images/Retention_heatmap.png", bbox_inches="tight", dpi=300)
plt.show()

print("\n=========== COHORT REVENUE (LTV) ANALYSIS ===========")

cohort_ltv_query = """
WITH user_cohort AS (
    SELECT 
        user_id,
        MIN(strftime('%Y-%W', event_time)) AS cohort_week
    FROM events
    GROUP BY user_id
)

SELECT
    uc.cohort_week,
    strftime('%Y-%W', e.event_time) AS event_week,
    SUM(CASE WHEN e.event_type = 'purchase' THEN e.price ELSE 0 END) AS revenue
FROM events e
JOIN user_cohort uc
    ON e.user_id = uc.user_id
GROUP BY uc.cohort_week, event_week
ORDER BY uc.cohort_week, event_week;
"""

cohort_revenue_df = conn.execute(cohort_ltv_query).fetchdf()

print(cohort_revenue_df.head())

# Sort properly
cohort_revenue_df = cohort_revenue_df.sort_values(
    ["cohort_week", "event_week"]
)

# Calculate cumulative revenue per cohort
cohort_revenue_df["cumulative_revenue"] = (
    cohort_revenue_df.groupby("cohort_week")["revenue"].cumsum()
)

print(cohort_revenue_df.head())

import seaborn as sns
import matplotlib.pyplot as plt

pivot_ltv = cohort_revenue_df.pivot(
    index="cohort_week",
    columns="event_week",
    values="cumulative_revenue"
)

plt.figure(figsize=(12,6))
sns.heatmap(pivot_ltv, cmap="Greens")
plt.title("Cohort Cumulative Revenue (LTV Heatmap)")
plt.savefig("images/ltv_heatmap.png", bbox_inches="tight", dpi=300)
plt.show()


# =====================================================
# CLOSE CONNECTION
# =====================================================

conn.close()
print("\nDatabase connection closed.")
