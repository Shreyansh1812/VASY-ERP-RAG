"""Verify registered public datasets under data/raw/ (skips cleanly if absent)."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path

import openpyxl
import pytest

ROOT = Path(__file__).resolve().parent.parent
OLIST_DIR = ROOT / "data" / "raw" / "olist"
RETAIL_DIR = ROOT / "data" / "raw" / "online_retail_ii"

OLIST_SPECS: dict[str, tuple[str, list[str]]] = {
    "olist_customers_dataset.csv": (
        "983a422239e1712ded753b3bf9ecf47dc73f144d306029dcfa99e70a226883d2",
        ["customer_id", "customer_unique_id", "customer_zip_code_prefix", "customer_city", "customer_state"],
    ),
    "olist_geolocation_dataset.csv": (
        "b514f6fc991b9566aeba02aa5d67e2c3630f034b60a0e05aa0d082a3b66d88d6",
        ["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng", "geolocation_city", "geolocation_state"],
    ),
    "olist_order_items_dataset.csv": (
        "0bc4d068c4fe38cbb01bd90e8746e3c613fe7b4baef75fab7b0e329701c3e279",
        ["order_id", "order_item_id", "product_id", "seller_id", "shipping_limit_date", "price", "freight_value"],
    ),
    "olist_order_payments_dataset.csv": (
        "4f713964f2815dbbaa40b9488268c55aac3627bfce5aa96cf58d1f3616de3cc0",
        ["order_id", "payment_sequential", "payment_type", "payment_installments", "payment_value"],
    ),
    "olist_order_reviews_dataset.csv": (
        "012b61c7593e34f51fa614efdf802b9c7056ce6aae5307ddb93236e7cfc797d7",
        ["review_id", "order_id", "review_score", "review_comment_title", "review_comment_message", "review_creation_date", "review_answer_timestamp"],
    ),
    "olist_orders_dataset.csv": (
        "8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf",
        ["order_id", "customer_id", "order_status", "order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date", "order_estimated_delivery_date"],
    ),
    "olist_products_dataset.csv": (
        "3e6569628a17fbc75fd206ee357b59e20364b9afa90f5b6cd5b4d624c58aa9cc",
        ["product_id", "product_category_name", "product_name_lenght", "product_description_lenght", "product_photos_qty", "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"],
    ),
    "olist_sellers_dataset.csv": (
        "1f643d2b950373b85735e7794b20986f528d7a000432e7c6f9bcbb44d0846a0e",
        ["seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"],
    ),
    "product_category_name_translation.csv": (
        "a81f0d1f27b27e7293f761bc79e3ce8f348ee39c4b3ed3e49bde38f478586278",
        ["product_category_name", "product_category_name_english"],
    ),
}

RETAIL_FILE = "online_retail_II.xlsx"
RETAIL_SHA256 = "bcbe73b35f5b7babf197fb0cb983a11f5d9ff929078d4aa53d171b1f2df2e980"
RETAIL_SHEETS = ["Year 2009-2010", "Year 2010-2011"]
RETAIL_COLUMNS = ["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "Price", "Customer ID", "Country"]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@pytest.mark.parametrize("filename,spec", list(OLIST_SPECS.items()))
def test_olist_dataset_files(filename: str, spec: tuple[str, list[str]]) -> None:
    if not OLIST_DIR.exists():
        pytest.skip(f"Olist dataset not present at {OLIST_DIR}; skipping on fresh clone.")

    path = OLIST_DIR / filename
    assert path.is_file(), f"Missing Olist file: {path}"

    expected_sha, expected_cols = spec
    assert _sha256(path) == expected_sha, f"Checksum mismatch for {filename}"

    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        header = next(csv.reader(handle), [])
    assert header == expected_cols, f"Column mismatch in {filename}"


def test_online_retail_ii_dataset() -> None:
    if not RETAIL_DIR.exists():
        pytest.skip(f"Online Retail II dataset not present at {RETAIL_DIR}; skipping on fresh clone.")

    path = RETAIL_DIR / RETAIL_FILE
    assert path.is_file(), f"Missing Online Retail II file: {path}"
    assert _sha256(path) == RETAIL_SHA256, f"Checksum mismatch for {RETAIL_FILE}"

    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        assert workbook.sheetnames == RETAIL_SHEETS
        for sheet_name in RETAIL_SHEETS:
            sheet = workbook[sheet_name]
            header = [str(cell) if cell is not None else "" for cell in next(sheet.iter_rows(values_only=True), [])]
            assert header == RETAIL_COLUMNS, f"Column mismatch in sheet {sheet_name}"
    finally:
        workbook.close()
