"""Tests for the deterministic VasyERP synthetic data generator."""

from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval.datasets.generate_vasyerp import generate_vasyerp  # noqa: E402


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_deterministic_byte_identical_across_runs(tmp_path: Path) -> None:
    dir_a = tmp_path / "run_a"
    dir_b = tmp_path / "run_b"

    files_a = generate_vasyerp(dir_a, seed=42, num_customers=80, num_products=40, num_orders=300)
    files_b = generate_vasyerp(dir_b, seed=42, num_customers=80, num_products=40, num_orders=300)

    for key in ("customers", "products", "orders", "order_items"):
        assert _sha256(files_a[key]) == _sha256(files_b[key]), f"{key}.csv differed across runs"


def test_no_dependence_on_current_datetime() -> None:
    src = (ROOT / "eval" / "datasets" / "generate_vasyerp.py").read_text(encoding="utf-8")
    assert ".now(" not in src
    assert ".today(" not in src


def test_configurable_size_and_output_dir(tmp_path: Path) -> None:
    out_dir = tmp_path / "custom_out"
    files = generate_vasyerp(out_dir, seed=7, num_customers=25, num_products=20, num_orders=60)

    _, customers = _read_csv(files["customers"])
    _, products = _read_csv(files["products"])
    _, orders = _read_csv(files["orders"])
    _, order_items = _read_csv(files["order_items"])

    assert len(customers) == 25
    assert len(products) == 20
    assert len(orders) == 60
    assert len(order_items) >= 60


def test_products_come_only_from_orders_company(tmp_path: Path) -> None:
    files = generate_vasyerp(tmp_path / "iso", seed=42, num_customers=100, num_products=80, num_orders=1000)

    _, customers = _read_csv(files["customers"])
    _, products = _read_csv(files["products"])
    _, orders = _read_csv(files["orders"])
    _, order_items = _read_csv(files["order_items"])

    customer_company = {c["CustomerID"]: c["CompanyID"] for c in customers}
    product_company = {p["ProductID"]: p["CompanyID"] for p in products}
    order_company = {o["OrderID"]: o["CompanyID"] for o in orders}

    for order in orders:
        if order["CustomerID"]:
            assert customer_company[order["CustomerID"]] == order["CompanyID"]

    for item in order_items:
        assert item["OrderID"] in order_company
        assert item["ProductVarientID"] in product_company
        assert order_company[item["OrderID"]] == product_company[item["ProductVarientID"]]


def test_intentional_data_errors_preserved(tmp_path: Path) -> None:
    files = generate_vasyerp(tmp_path / "traps", seed=42, num_customers=200, num_products=200, num_orders=2000)

    _, products = _read_csv(files["products"])
    order_cols, orders = _read_csv(files["orders"])
    item_cols, order_items = _read_csv(files["order_items"])

    # Intentional column typos
    assert "BillingCompnyName" in order_cols
    assert "ProductVarientID" in item_cols

    # NaN strings in UnitPrice and LineTotal
    assert any(p["UnitPrice"] == "NaN" for p in products)
    assert any(i["LineTotal"] == "NaN" for i in order_items)

    # Walk-in POS orders (empty CustomerID)
    assert any(o["OrderType"] == "pos" and o["CustomerID"] == "" for o in orders)

    # Soft-deleted and active orders
    assert any(o["IsDeleted"] == "1" for o in orders)
    assert any(o["IsDeleted"] == "0" for o in orders)

    # Negative quantities for posreturn/creditnote, positive for invoice/pos
    order_types = {o["OrderID"]: o["OrderType"] for o in orders}
    return_items = [i for i in order_items if order_types[i["OrderID"]] in ("posreturn", "creditnote")]
    sale_items = [i for i in order_items if order_types[i["OrderID"]] in ("invoice", "pos")]
    assert return_items and all(int(i["Quantity"]) < 0 for i in return_items)
    assert sale_items and all(int(i["Quantity"]) > 0 for i in sale_items)
