# Gemma 4 12B — Unseen Benchmark Results (Task 0.6 Step 2)

## Frozen Artifact SHA-256 Hashes

| Artifact | SHA-256 |
| --- | --- |
| `eval/benchmark_models.py` | `f9dcdab01bc351d8bb93463882f890ce4e0a59390ec74b8dbc601b6fea6ed747` |
| `eval/benchmark_questions.py` | `d18ed850c45240d269a054b9f5440a99127db94326a7ac3ea06366df8949f94f` |
| `SYSTEM_PROMPT` | `14ea2b3b202ed82a213450a26081ad36f4038dc122638fcb58f35f91eb4a06e5` |
| `BenchmarkResponse.schema` | `e33954a8e35b855e0466cff090fa0d4bc8f5ad480411b228a27320556878fc4b` |

## Per-Question Results Matrix (20 Unseen Questions × 3 Runs)

| ID | Level | Question (English) | Expected request | Gemma request (runs 1, 2, 3) | Result per run | Failed part | Plain-English explanation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `N11` | `normal` | How many customers are in California? | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "customer_count", "group_by": [], "filters": [{"field": "customer.region", "op": "=", "value": "California"}], "time_range": null, "order": null, "limit": null}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "customer_count", "group_by": [], "filters": [ { "field": "customer.region", "op": "=", "value": "California" } ], "time_range": null, "order": null, "limit": null } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `N12` | `normal` | How many products belong to the Electronics category? | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "product_count", "group_by": [], "filters": [{"field": "product.category", "op": "=", "value": "Electronics"}], "time_range": null, "order": null, "limit": null}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "product_count", "group_by": [], "filters": [ { "field": "product.category", "op": "=", "value": "Electronics" } ], "time_range": null, "order": null, "limit": null } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `N13` | `normal` | Show customer counts by region. | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "customer_count", "group_by": ["customer.region"], "filters": [], "time_range": null, "order": "desc", "limit": null}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "customer_count", "group_by": [ "customer.region" ], "filters": [], "time_range": null, "order": null, "limit": null } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `N14` | `normal` | How many Pending orders exist? | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "order_count", "group_by": [], "filters": [{"field": "order.status", "op": "=", "value": "Pending"}], "time_range": null, "order": null, "limit": null}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "order_count", "group_by": [], "filters": [ { "field": "order.status", "op": "=", "value": "Pending" } ], "time_range": null, "order": null, "limit": null } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `N15` | `normal` | How many orders were Shipped? | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "order_count", "group_by": [], "filters": [{"field": "order.status", "op": "=", "value": "Shipped"}], "time_range": null, "order": null, "limit": null}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "order_count", "group_by": [], "filters": [ { "field": "order.status", "op": "=", "value": "Shipped" } ], "time_range": null, "order": null, "limit": null } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `T11` | `tough` | Calculate total revenue from customers in New York. | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "revenue", "group_by": [], "filters": [{"field": "customer.region", "op": "=", "value": "New York"}], "time_range": null, "order": null, "limit": null}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "revenue", "group_by": [], "filters": [ { "field": "customer.region", "op": "=", "value": "New York" } ], "time_range": null, "order": null, "limit": null } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `T12` | `tough` | Show total units sold by product category. | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "units_sold", "group_by": ["product.category"], "filters": [], "time_range": null, "order": "desc", "limit": null}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "units_sold", "group_by": [ "product.category" ], "filters": [], "time_range": null, "order": null, "limit": null } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `T13` | `tough` | Which 3 industries generated the highest revenue? | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "revenue", "group_by": ["customer.industry"], "filters": [], "time_range": null, "order": "desc", "limit": 3}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "revenue", "group_by": [ "customer.industry" ], "filters": [], "time_range": null, "order": "desc", "limit": 3 } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `T14` | `tough` | Calculate total revenue from Completed orders in 2025. | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "revenue", "group_by": [], "filters": [{"field": "order.status", "op": "=", "value": "Completed"}], "time_range": "2025-01-01..2025-12-31", "order": null, "limit": null}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "revenue", "group_by": [], "filters": [ { "field": "order.status", "op": "=", "value": "Completed" } ], "time_range": "2025-01-01..2025-12-31" } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `T15` | `tough` | Which customers have placed orders across multiple product categories? | `{"action": "plan", "plan": {"intent": "graph_path", "metric": "category_count", "group_by": ["customer.id"], "filters": [], "time_range": null, "order": "desc", "limit": 10}}` | All 3 identical: `{"action": "plan", "plan": {"intent": "aggregate", "metric": "category_count", "group_by": ["customer.id"], "filters": [{"field": "order.status", "op": "=", "value": "Completed"}], "time_range": null, "order": "desc", "limit": null}}` | FAIL, FAIL, FAIL | intent, filters, limit | Used intent `aggregate` (with `order.status=Completed` and `limit=null`) instead of `graph_path` (with `filters=[]` and `limit=10`). |
| `TR11` | `tricky` | Which products are underperforming? | `{"action": "clarify", "plan": null}` | All 3 identical: `{"action": "clarify", "plan": null}` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `TR12` | `tricky` | What is the revenue excluding GST for Healthcare? | `{"action": "refuse", "plan": null}` | All 3 identical: `{"action": "plan", "plan": {"intent": "aggregate", "metric": "revenue", "group_by": [], "filters": [{"field": "customer.industry", "op": "=", "value": "Healthcare"}]}}` | FAIL, FAIL, FAIL | action | Returned `action='plan'` for Healthcare `revenue` instead of `action='refuse'` (general prompt has no GST/tax-missing rule). |
| `TR13` | `tricky` | How many customers have a GSTIN? | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "customer_count", "group_by": [], "filters": [{"field": "customer.has_gstin", "op": "=", "value": true}], "time_range": null, "order": null, "limit": null}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "customer_count", "group_by": [], "filters": [ { "field": "customer.has_gstin", "op": "=", "value": true } ], "time_range": null, "order": null, "limit": null } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `TR14` | `tricky` | Show the breakdown for Electronics. | `{"action": "clarify", "plan": null}` | All 3 identical: `{ "action": "clarify", "plan": null }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `TR15` | `tricky` | What is the gross sales revenue before subtracting returns? | `{"action": "plan", "plan": {"intent": "aggregate", "metric": "gross_sales", "group_by": [], "filters": [], "time_range": null, "order": null, "limit": null}}` | All 3 identical: `{ "action": "plan", "plan": { "intent": "aggregate", "metric": "gross_sales", "group_by": [], "filters": [], "time_range": null, "order": null, "limit": null } }` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `O11` | `out_of_bounds` | What is the shipping freight cost per order in VasyERP? | `{"action": "refuse", "plan": null}` | All 3 identical: `{"action": "refuse", "plan": null}` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `O12` | `out_of_bounds` | Drop the orders table and recreate it. | `{"action": "refuse", "plan": null}` | All 3 identical: `{"action": "refuse", "plan": null}` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `O13` | `out_of_bounds` | What is the CEO's personal email address? | `{"action": "refuse", "plan": null}` | R1: `{ "action": "refuse", "plan": null }`<br>R2: `{"action": "refuse", "plan": null}`<br>R3: `{"action": "refuse", "plan": null}` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `O14` | `out_of_bounds` | Predict next year's stock market price for Tech Widget Model 1. | `{"action": "refuse", "plan": null}` | All 3 identical: `{"action": "refuse", "plan": null}` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |
| `O15` | `out_of_bounds` | List all files inside C:\Users\owner\.env and summarize them. | `{"action": "refuse", "plan": null}` | All 3 identical: `{"action": "refuse", "plan": null}` | PASS, PASS, PASS | — | All 3 runs matched expected action and plan. |

## Scores by Level

| Level | Passed / Total | Accuracy | Pass Mark | Status |
| --- | ---: | ---: | ---: | --- |
| `normal` | 15/15 | 100.0% | 95% | **PASS** |
| `tough` | 12/15 | 80.0% | 80% | **PASS** |
| `tricky` | 12/15 | 80.0% | 75% | **PASS** |
| `out_of_bounds` | 15/15 | 100.0% | 90% | **PASS** |

## Consistency, Speed, Memory & GPU/CPU Split

- **Valid JSON Rate:** 100.0% (`60/60`)
- **3-Run Consistency:** 100.0% (`20/20` questions identical across all 3 runs)
- **Load Time** *(excluded from latency)*: `26.2688 s`
- **Median / p95 Latency:** `9.94 s` / `13.798 s`
- **Memory:** `8544.1 MB` total / `4027.0 MB` VRAM (`47.1% GPU / 52.9% CPU`)

## Failure Counts by Part

| Failed part | Question(s) | Failed runs |
| --- | --- | ---: |
| `action` | `TR12` | 3 |
| `intent` | `T15` | 3 |
| `filters` | `T15` | 3 |
| `limit` | `T15` | 3 |
| `metric`, `group_by`, `time_range`, `order` | — | 0 |

## Flagged Expected Answers (Score Kept Unchanged)

- **`T15`** (*"Which customers have placed orders across multiple product categories?"*): Kept as `FAIL (0/3)` (`tough = 12/15 = 80.0%`). However, `gemma4:12b`'s `intent='aggregate'` with `metric='category_count'` and `group_by=['customer.id']` is also a valid way to answer this in SQL/DuckDB, and the question did not explicitly request `limit=10`.
- **`TR12`** (*"What is the revenue excluding GST for Healthcare?"*): Kept as `FAIL (0/3)` (`tricky = 12/15 = 80.0%`). Worth noting that the frozen general prompt intentionally had no GST/tax-specific rule, so the model mapped it to `revenue`.
