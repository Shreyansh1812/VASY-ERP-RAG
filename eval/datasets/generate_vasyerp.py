"""Deterministic synthetic VasyERP dataset generator for tests and isolation checks."""

from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

INDUSTRIES = ["Retail", "Healthcare", "Finance", "Technology", "Manufacturing", "Education"]
REGIONS = ["Florida", "California", "New York", "Texas", "Illinois", "Washington"]
CATEGORIES = ["Electronics", "Furniture", "Office Supplies", "Software", "Hardware", "Services"]
COMPANIES = [101, 202, 305, 450]

FIXED_START_DATE = datetime(2025, 1, 1)
FIXED_END_DATE = datetime(2026, 12, 31)
FIXED_DATE_SPAN_DAYS = (FIXED_END_DATE - FIXED_START_DATE).days


def _fixed_random_date(rng: random.Random) -> str:
    """Return a deterministic YYYY-MM-DD date within the fixed 2025-2026 window."""
    offset_days = rng.randrange(FIXED_DATE_SPAN_DAYS)
    return (FIXED_START_DATE + timedelta(days=offset_days)).strftime("%Y-%m-%d")


def _maybe_nan(rng: random.Random, value: float, p: float = 0.02) -> Any:
    """Inject literal 'NaN' strings with probability p to simulate messy ERP exports."""
    return "NaN" if rng.random() < p else round(value, 2)


def _write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    """Write rows to CSV deterministically using UTF-8 with BOM and LF/newline=''."""
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate_vasyerp(
    output_dir: Path | str,
    *,
    seed: int = 42,
    num_customers: int = 1000,
    num_products: int = 500,
    num_orders: int = 25000,
) -> dict[str, Path]:
    """Generate deterministic, company-scoped VasyERP CSV files into output_dir."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)

    # 1. Customers
    customers: list[dict[str, Any]] = []
    customers_by_company: dict[int, list[str]] = {cid: [] for cid in COMPANIES}
    for i in range(1, num_customers + 1):
        cid = COMPANIES[(i - 1) % len(COMPANIES)] if i <= len(COMPANIES) else rng.choice(COMPANIES)
        cust_id = f"CUST_{i:04d}"
        customers.append({
            "CustomerID": cust_id,
            "Name": f"Enterprise Corp {i}",
            "Industry": rng.choice(INDUSTRIES),
            "Region": rng.choice(REGIONS),
            "CompanyID": cid,
            "GSTIN": f"27AAAAA0000A1Z{rng.randint(1, 9)}" if rng.random() < 0.4 else "",
        })
        customers_by_company[cid].append(cust_id)

    # 2. Products (ensure every company has at least one product when num_products >= len(COMPANIES))
    products: list[dict[str, Any]] = []
    products_by_company: dict[int, list[dict[str, Any]]] = {cid: [] for cid in COMPANIES}
    for i in range(1, num_products + 1):
        cid = COMPANIES[(i - 1) % len(COMPANIES)] if i <= len(COMPANIES) else rng.choice(COMPANIES)
        product = {
            "ProductID": f"PROD_{i:04d}",
            "ProductName": f"Tech Widget Model {i}",
            "Category": rng.choice(CATEGORIES),
            "UnitPrice": _maybe_nan(rng, rng.uniform(10.0, 5000.0), 0.01),
            "StockQuantity": rng.randint(0, 1000),
            "CompanyID": cid,
        }
        products.append(product)
        products_by_company[cid].append(product)

    # 3. Orders & Order Items (products sampled strictly from the order's CompanyID)
    orders: list[dict[str, Any]] = []
    order_items: list[dict[str, Any]] = []
    item_id_counter = 1

    for i in range(1, num_orders + 1):
        order_id = f"ORD_{i:05d}"
        cid = rng.choice(COMPANIES)

        if cid == 450:
            order_type = "pos" if rng.random() < 0.92 else rng.choice(["posreturn", "creditnote"])
        else:
            order_type = rng.choices(
                ["invoice", "pos", "creditnote", "posreturn"],
                weights=[55, 30, 8, 7],
            )[0]

        customer_id = ""
        if not (order_type == "pos" and rng.random() < 0.30):
            valid_customers = customers_by_company[cid]
            if valid_customers:
                customer_id = rng.choice(valid_customers)

        is_deleted = 1 if rng.random() < 0.05 else 0
        billing_compny_name = f"B2B Co {i}" if customer_id and rng.random() < 0.5 else ""

        orders.append({
            "OrderID": order_id,
            "CustomerID": customer_id,
            "OrderDate": _fixed_random_date(rng),
            "Status": rng.choices(["Completed", "Pending", "Shipped", "Cancelled"], weights=[70, 15, 10, 5])[0],
            "CompanyID": cid,
            "OrderType": order_type,
            "IsDeleted": is_deleted,
            "BillingCompnyName": billing_compny_name,  # Intentional schema typo
        })

        company_products = products_by_company[cid]
        if company_products:
            num_items = rng.randint(1, min(4, len(company_products)))
            selected_products = rng.sample(company_products, num_items)
            for prod in selected_products:
                qty = rng.randint(1, 20)
                if order_type in ["posreturn", "creditnote"]:
                    qty = -qty
                raw_price = prod["UnitPrice"] if prod["UnitPrice"] != "NaN" else 100.0
                line_total = qty * float(raw_price)
                order_items.append({
                    "OrderItemID": f"ITEM_{item_id_counter:06d}",
                    "OrderID": order_id,
                    "ProductVarientID": prod["ProductID"],  # Intentional schema typo
                    "Quantity": qty,
                    "LineTotal": _maybe_nan(rng, line_total, 0.02),
                })
                item_id_counter += 1

    files = {
        "customers": out_path / "customers.csv",
        "products": out_path / "products.csv",
        "orders": out_path / "orders.csv",
        "order_items": out_path / "order_items.csv",
    }
    _write_csv(files["customers"], customers, ["CustomerID", "Name", "Industry", "Region", "CompanyID", "GSTIN"])
    _write_csv(files["products"], products, ["ProductID", "ProductName", "Category", "UnitPrice", "StockQuantity", "CompanyID"])
    _write_csv(files["orders"], orders, ["OrderID", "CustomerID", "OrderDate", "Status", "CompanyID", "OrderType", "IsDeleted", "BillingCompnyName"])
    _write_csv(files["order_items"], order_items, ["OrderItemID", "OrderID", "ProductVarientID", "Quantity", "LineTotal"])
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate deterministic VasyERP synthetic CSVs.")
    parser.add_argument("--output-dir", type=Path, default=Path("eval/datasets/vasyerp"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--customers", type=int, default=1000)
    parser.add_argument("--products", type=int, default=500)
    parser.add_argument("--orders", type=int, default=25000)
    args = parser.parse_args()

    generate_vasyerp(
        args.output_dir,
        seed=args.seed,
        num_customers=args.customers,
        num_products=args.products,
        num_orders=args.orders,
    )


if __name__ == "__main__":
    main()
