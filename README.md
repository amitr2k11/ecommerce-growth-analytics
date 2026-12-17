# E-commerce Growth & Retention Analytics | Product Case Study

## Product problem

Find high-leverage opportunities to improve customer conversion, retention and revenue across a large e-commerce event dataset.

## Method

Analyze 66M+ events using DuckDB, SQL and Python to build a funnel, cohort retention view, revenue analysis, price segmentation and opportunity simulations.

## Key reported findings

| Funnel stage | Users |
|---|---:|
| Viewed | 4,506,400 |
| Carted | 979,983 |
| Purchased | 485,144 |

- View to cart: 21.75%; cart to purchase: 49.51%; overall: 10.77%.
- Largest reported funnel drop is view-to-cart; prioritize a targeted investigation into friction and customer intent.
- Reported average order value (AOV): ₹504; reported total revenue: ₹244.5M.
- Reported first-week retention is approximately 35%; investigate early activation and repeat purchase behavior.

## Product experiments

| Opportunity | Hypothesis | Primary metric | Guardrail |
|---|---|---|---|
| Product page friction | Clearer details and CTA could increase add-to-cart | View-to-cart rate | Return/refund rate |
| Checkout | Reduce friction in the cart-to-purchase journey | Cart-to-purchase rate | Payment failure rate |
| Retention | Improve first-week activation | Week-1 retention | Unsubscribe / discount cost |
| Basket size | Test relevant cross-sell | AOV | Conversion and margin |

The original analysis simulated an increase in AOV to ₹600 (roughly ₹46.5M additional revenue) and a 15% relative improvement in cart conversion (roughly ₹36.5M). These are **scenario estimates**, not realized or causal impact. Validate the event definitions, user deduplication, chronology, cohort denominators and assumptions before operational use.

## Stack

DuckDB · SQL · Python (Pandas, Matplotlib, Seaborn) · funnel/cohort/LTV analysis.

This independent case study demonstrates the translation of analytics into prioritized product hypotheses. Actual impact would require controlled experimentation and appropriate tracking.
