"""
Ground-Truth Pandas Validation for VASY-ERP Benchmark Questions.
Loads raw CSV files and computes expected answers independently of Neo4j.
"""
import pandas as pd
from pathlib import Path

# Dynamic path resolution — works on any machine
BASE_PATH = Path(__file__).resolve().parent.parent

print("Loading CSVs for ground-truth validation...")
orders = pd.read_csv(BASE_PATH / 'orders.csv')
customers = pd.read_csv(BASE_PATH / 'customers.csv')
products = pd.read_csv(BASE_PATH / 'products.csv')
order_items = pd.read_csv(BASE_PATH / 'order_items.csv')

# ==========================================
# GROUND TRUTH CHECKS
# ==========================================

print("\n" + "=" * 60)
print("📊 PANDAS GROUND TRUTH VALIDATION SUITE")
print("=" * 60)

# --- Q8: POS Returns for Company 450 ---
total_posreturns = len(orders[(orders['CompanyID'] == 450) & (orders['OrderType'] == 'posreturn')])
active_posreturns = len(orders[(orders['CompanyID'] == 450) & (orders['OrderType'] == 'posreturn') & (orders['IsDeleted'] == 0)])

print(f"\n[Q8] POS Returns — Company 450")
print(f"  Total (Including Deleted): {total_posreturns}")
print(f"  Active (IsDeleted == 0)  : {active_posreturns}")

# --- T1: Industries in Texas ---
texas_industries = customers[customers['Region'] == 'Texas']['Industry'].value_counts()
print(f"\n[T1] Industries in Texas:")
for industry, count in texas_industries.items():
    print(f"  {industry}: {count}")

# --- T2: Healthcare customer count ---
healthcare_count = len(customers[customers['Industry'] == 'Healthcare'])
print(f"\n[T2] Healthcare Customers: {healthcare_count}")

# --- T3: Florida customer count ---
florida_count = len(customers[customers['Region'] == 'Florida'])
print(f"\n[T3] Florida Customers: {florida_count}")

# --- T5: Total orders ---
total_orders = len(orders)
print(f"\n[T5] Total Orders: {total_orders}")

# --- T6: Completed orders ---
completed_orders = len(orders[orders['Status'] == 'Completed'])
print(f"\n[T6] Completed Orders: {completed_orders}")

# --- T8: Total revenue (scrub NaN) ---
order_items_clean = order_items.copy()
order_items_clean['LineTotal'] = pd.to_numeric(order_items_clean['LineTotal'], errors='coerce')
total_revenue = order_items_clean['LineTotal'].sum()
print(f"\n[T8] Total Revenue: {total_revenue:,.2f}")

# --- T15: Product count ---
product_count = len(products)
print(f"\n[T15] Total Products: {product_count}")

# --- T20: Distinct industries ---
distinct_industries = customers['Industry'].nunique()
print(f"\n[T20] Distinct Industries: {distinct_industries}")

print("\n" + "=" * 60)
print("✅ Ground Truth Validation Complete")
print("=" * 60 + "\n")
