"""Hand-made tiny fixtures for step-by-step verification of ground_truth.py."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Any

import openpyxl


def write_tiny_vasyerp_fixture(out_dir: Path) -> Path:
    """Write a 10-order-item hand-made VasyERP fixture into out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)

    def _dump(name: str, cols: list[str], rows: list[dict[str, Any]]) -> None:
        with (out_dir / name).open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)

    _dump(
        "customers.csv",
        ["CustomerID", "Name", "Industry", "Region", "CompanyID", "GSTIN"],
        [
            {"CustomerID": "CUST_1", "Name": "Alpha Corp", "Industry": "Healthcare", "Region": "Texas", "CompanyID": 101, "GSTIN": "GST1"},
            {"CustomerID": "CUST_2", "Name": "Beta Corp", "Industry": "Finance", "Region": "Texas", "CompanyID": 202, "GSTIN": "GST2"},
            {"CustomerID": "CUST_3", "Name": "Gamma Corp", "Industry": "Healthcare", "Region": "Florida", "CompanyID": 101, "GSTIN": ""},
            {"CustomerID": "CUST_4", "Name": "Delta Corp", "Industry": "Technology", "Region": "California", "CompanyID": 202, "GSTIN": ""},
        ],
    )

    _dump(
        "products.csv",
        ["ProductID", "ProductName", "Category", "UnitPrice", "StockQuantity", "CompanyID"],
        [
            {"ProductID": "PROD_1", "ProductName": "Widget A", "Category": "Hardware", "UnitPrice": 100.00, "StockQuantity": 50, "CompanyID": 101},
            {"ProductID": "PROD_2", "ProductName": "Widget B", "Category": "Software", "UnitPrice": 200.00, "StockQuantity": 30, "CompanyID": 101},
            {"ProductID": "PROD_3", "ProductName": "Widget C", "Category": "Hardware", "UnitPrice": 50.00, "StockQuantity": 20, "CompanyID": 202},
            {"ProductID": "PROD_4", "ProductName": "Widget D", "Category": "Services", "UnitPrice": "NaN", "StockQuantity": 10, "CompanyID": 202},
        ],
    )

    _dump(
        "orders.csv",
        ["OrderID", "CustomerID", "OrderDate", "Status", "CompanyID", "OrderType", "IsDeleted", "BillingCompnyName"],
        [
            {"OrderID": "ORD_1", "CustomerID": "CUST_1", "OrderDate": "2025-02-01", "Status": "Completed", "CompanyID": 101, "OrderType": "invoice", "IsDeleted": 0, "BillingCompnyName": "B2B Alpha"},
            {"OrderID": "ORD_2", "CustomerID": "CUST_2", "OrderDate": "2025-02-02", "Status": "Completed", "CompanyID": 202, "OrderType": "invoice", "IsDeleted": 0, "BillingCompnyName": "B2B Beta"},
            {"OrderID": "ORD_3", "CustomerID": "", "OrderDate": "2025-02-03", "Status": "Completed", "CompanyID": 101, "OrderType": "pos", "IsDeleted": 0, "BillingCompnyName": ""},
            {"OrderID": "ORD_4", "CustomerID": "CUST_3", "OrderDate": "2025-02-04", "Status": "Completed", "CompanyID": 101, "OrderType": "posreturn", "IsDeleted": 0, "BillingCompnyName": ""},
            {"OrderID": "ORD_5", "CustomerID": "CUST_4", "OrderDate": "2025-02-05", "Status": "Pending", "CompanyID": 202, "OrderType": "invoice", "IsDeleted": 0, "BillingCompnyName": ""},
            {"OrderID": "ORD_6", "CustomerID": "CUST_1", "OrderDate": "2025-02-06", "Status": "Cancelled", "CompanyID": 101, "OrderType": "invoice", "IsDeleted": 0, "BillingCompnyName": ""},
            {"OrderID": "ORD_7", "CustomerID": "CUST_2", "OrderDate": "2025-02-07", "Status": "Completed", "CompanyID": 202, "OrderType": "invoice", "IsDeleted": 1, "BillingCompnyName": ""},
        ],
    )

    _dump(
        "order_items.csv",
        ["OrderItemID", "OrderID", "ProductVarientID", "Quantity", "LineTotal"],
        [
            {"OrderItemID": "ITEM_01", "OrderID": "ORD_1", "ProductVarientID": "PROD_1", "Quantity": 2, "LineTotal": 200.00},
            {"OrderItemID": "ITEM_02", "OrderID": "ORD_1", "ProductVarientID": "PROD_2", "Quantity": 1, "LineTotal": "NaN"},
            {"OrderItemID": "ITEM_03", "OrderID": "ORD_2", "ProductVarientID": "PROD_3", "Quantity": 4, "LineTotal": 200.00},
            {"OrderItemID": "ITEM_04", "OrderID": "ORD_2", "ProductVarientID": "PROD_4", "Quantity": 2, "LineTotal": "NaN"},
            {"OrderItemID": "ITEM_05", "OrderID": "ORD_3", "ProductVarientID": "PROD_1", "Quantity": 3, "LineTotal": 300.00},
            {"OrderItemID": "ITEM_06", "OrderID": "ORD_4", "ProductVarientID": "PROD_2", "Quantity": -1, "LineTotal": -200.00},
            {"OrderItemID": "ITEM_07", "OrderID": "ORD_5", "ProductVarientID": "PROD_3", "Quantity": 5, "LineTotal": 250.00},
            {"OrderItemID": "ITEM_08", "OrderID": "ORD_6", "ProductVarientID": "PROD_1", "Quantity": 2, "LineTotal": 200.00},
            {"OrderItemID": "ITEM_09", "OrderID": "ORD_7", "ProductVarientID": "PROD_3", "Quantity": 10, "LineTotal": 500.00},
            {"OrderItemID": "ITEM_10", "OrderID": "ORD_4", "ProductVarientID": "PROD_1", "Quantity": -1, "LineTotal": "NaN"},
        ],
    )
    return out_dir


def write_tiny_retail_fixture(out_path: Path) -> Path:
    """Write a tiny 2-sheet Online Retail II Excel fixture with cross-sheet and intra-sheet repeats."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    headers = ["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "Price", "Customer ID", "Country"]

    ws1 = wb.active
    ws1.title = "Year 2009-2010"
    ws1.append(headers)
    # Row 1: repeated across Sheet 1 and Sheet 2 (must be counted ONCE)
    ws1.append(["10001", "A", "Item A", 2, datetime(2010, 12, 1, 9, 0), 10.0, 12345, "UK"])
    # Rows 2 & 3: repeated WITHIN Sheet 1 only (must be KEPT)
    ws1.append(["10002", "B", "Item B", 1, datetime(2010, 11, 15, 10, 0), 50.0, 12345, "UK"])
    ws1.append(["10002", "B", "Item B", 1, datetime(2010, 11, 15, 10, 0), 50.0, 12345, "UK"])

    ws2 = wb.create_sheet("Year 2010-2011")
    ws2.append(headers)
    # Cross-sheet duplicate of Sheet 1 Row 1
    ws2.append(["10001", "A", "Item A", 2, datetime(2010, 12, 1, 9, 0), 10.0, 12345, "UK"])
    # 'C'-prefixed negative adjustment
    ws2.append(["C10003", "A", "Item A", -1, datetime(2011, 1, 10, 11, 0), 10.0, 12345, "UK"])
    # Walk-in (null Customer ID)
    ws2.append(["10004", "C", "Item C", 3, datetime(2011, 2, 1, 12, 0), 5.0, None, "UK"])

    wb.save(out_path)
    wb.close()
    return out_path
