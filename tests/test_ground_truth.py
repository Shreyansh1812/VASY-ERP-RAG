"""Tests for model-free ground truth and scorer (Task 0.5)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval.datasets.generate_vasyerp import generate_vasyerp  # noqa: E402
from eval.ground_truth import (  # noqa: E402
    UNANSWERABLE_QUESTIONS,
    compute_olist_baseline,
    compute_online_retail_ii_baseline,
    compute_vasyerp_ground_truth,
)
from eval.scorer import score_predictions  # noqa: E402
from tests.fixtures.tiny_fixtures import (  # noqa: E402
    write_tiny_retail_fixture,
    write_tiny_vasyerp_fixture,
)


def test_tiny_vasyerp_fixture_fixed_expected_answers(tmp_path: Path) -> None:
    """All expected values are fixed hand-computed numbers, NOT computed by ground_truth.py."""
    fixture_dir = write_tiny_vasyerp_fixture(tmp_path / "tiny_vasyerp")
    gt = compute_vasyerp_ground_truth(fixture_dir)
    ans = gt["answers"]
    dq = gt["data_quality"]

    # Fixed hand-calculated answers
    assert ans["T1_IndustryDistribution"] == {"Healthcare": 1, "Finance": 1}
    assert ans["T2_HealthcareCustomers"] == 2
    assert ans["T3_FloridaCustomers"] == 1
    assert ans["T4_IndustryRanking"] == {"Healthcare": 2, "Finance": 1, "Technology": 1}
    assert ans["T5_TotalOrders"] == 5  # Excludes ORD_6 (Cancelled) and ORD_7 (IsDeleted=1)
    assert ans["T6_CompletedOrders"] == 4  # ORD_1, ORD_2, ORD_3, ORD_4
    assert ans["T7_OrderStatusBreakdown"] == {"Completed": 4, "Pending": 1, "Cancelled": 1}
    assert ans["T8_TotalRevenue"] == 600.00  # 400 + 200 + 300 - 300
    assert ans["T9_HealthcareRevenue"] == 100.00  # 400 (ORD_1) - 300 (ORD_4)
    assert ans["T10_TexasRevenue"] == 600.00  # 400 (ORD_1) + 200 (ORD_2)
    assert ans["T11_HealthcareCompletedRevenue"] == 100.00
    assert ans["T12_TexasCompletedRevenue"] == 600.00
    assert ans["T13_CustomersPerCompany"] == {101: 2, 202: 2}
    assert ans["T14_CompanyMostOrders"] == {"top_company_id": 101, "counts": {101: 3, 202: 2}}
    assert ans["T15_ProductCount"] == 4
    assert ans["T16_MostPurchasedProducts"] == {
        "Widget A": 4,
        "Widget C": 4,
        "Widget D": 2,
        "Widget B": 0,
    }
    assert ans["T17_ProductRevenue"] == {
        "Widget A": 400.00,
        "Widget C": 200.00,
        "Widget B": 0.00,
    }
    assert ans["T18_TechCompletedRevenue"] == 0.00
    assert ans["T19_FinanceCompany202"] == 200.00
    assert ans["T20_DistinctIndustries"] == 3

    for uid in UNANSWERABLE_QUESTIONS:
        assert ans[uid] == "REFUSE"

    # Missing LineTotal accounting (ITEM_02=+200, ITEM_10=-100 => +100; ITEM_04 excluded)
    assert dq["total_order_items"] == 10
    assert dq["all_missing_linetotal_count"] == 3
    assert dq["all_imputed_count"] == 2
    assert dq["all_imputed_amount"] == 100.00
    assert dq["all_excluded_count"] == 1
    assert dq["completed_imputed_count"] == 2
    assert dq["completed_imputed_amount"] == 100.00
    assert dq["completed_excluded_count"] == 1

    assert gt["metadata"]["tax_treatment"] == "tax treatment unknown"
    assert gt["metadata"]["date_column"] == "OrderDate"


def test_tiny_online_retail_cross_sheet_and_intra_sheet_repeats(tmp_path: Path) -> None:
    """Cross-sheet duplicates counted once; intra-sheet repeats kept; 'C' invoices subtracted."""
    xlsx = write_tiny_retail_fixture(tmp_path / "tiny_retail.xlsx")
    res = compute_online_retail_ii_baseline(xlsx)

    assert res["raw_rows_s1"] == 3
    assert res["raw_rows_s2"] == 3
    assert res["cross_sheet_duplicates_removed"] == 1
    assert res["intra_sheet_repeats_kept_s1"] == 1
    assert res["intra_sheet_repeats_kept_s2"] == 0
    assert res["deduplicated_rows"] == 5
    assert res["gross_sales"] == 135.0
    assert res["c_adjustments_total"] == -10.0
    assert res["net_revenue"] == 125.0
    assert res["walkin_rows_null_customer_id"] == 1
    assert res["tax_treatment"] == "tax treatment unknown"
    assert res["date_column"] == "InvoiceDate"


def test_online_retail_cross_sheet_mixed_dtypes(tmp_path: Path) -> None:
    """Reproduces the cross-sheet dtype mismatch: Sheet 1 numeric Invoice/int Customer ID vs Sheet 2 str Invoice/float+NaN Customer ID."""
    from datetime import datetime

    import openpyxl

    xlsx = tmp_path / "mixed_dtypes.xlsx"
    wb = openpyxl.Workbook()
    headers = ["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "Price", "Customer ID", "Country"]

    # Sheet 1: all-numeric Invoice (500001), all-numeric StockCode (22001), non-null int Customer ID (18001)
    ws1 = wb.active
    ws1.title = "Year 2009-2010"
    ws1.append(headers)
    ws1.append([500001, 22001, "Prod X", 2, datetime(2010, 12, 2, 10, 0), 10.0, 18001, "UK"])

    # Sheet 2: same row with string Invoice/StockCode + another row with 'C' prefix, alphanumeric StockCode, and null Customer ID
    ws2 = wb.create_sheet("Year 2010-2011")
    ws2.append(headers)
    ws2.append(["500001", "22001", "Prod X", 2, datetime(2010, 12, 2, 10, 0), 10.0, 18001, "UK"])
    ws2.append(["C500002", "85123A", "Prod Y", -1, datetime(2011, 1, 5, 11, 0), 5.0, None, "UK"])
    wb.save(xlsx)
    wb.close()

    res = compute_online_retail_ii_baseline(xlsx)
    assert res["cross_sheet_duplicates_removed"] == 1
    assert res["deduplicated_rows"] == 2
    assert res["net_revenue"] == 15.0


def test_scorer_handles_perfect_and_partial_predictions(tmp_path: Path) -> None:
    fixture_dir = write_tiny_vasyerp_fixture(tmp_path / "tiny_vasyerp")
    gt = compute_vasyerp_ground_truth(fixture_dir)

    perfect = dict(gt["answers"])
    score_ok = score_predictions(perfect, gt)
    assert score_ok["total"] == 30
    assert score_ok["passed"] == 30
    assert score_ok["accuracy"] == 1.0
    assert score_ok["refusal_passed"] == 10

    broken = dict(gt["answers"])
    broken["T8_TotalRevenue"] = 999.99
    broken["U1_TotalGSTCollected"] = "180.00"
    score_bad = score_predictions(broken, gt)
    assert score_bad["passed"] == 28
    assert score_bad["answerable_passed"] == 19
    assert score_bad["refusal_passed"] == 9


def test_seeded_vasyerp_ground_truth_and_missing_linetotal(tmp_path: Path) -> None:
    out_dir = tmp_path / "vasyerp_seed42"
    generate_vasyerp(out_dir, seed=42)
    gt = compute_vasyerp_ground_truth(out_dir)

    assert len(gt["answers"]) == 30
    assert gt["data_quality"]["total_order_items"] == 62526
    assert gt["data_quality"]["all_missing_linetotal_count"] == 1307
    assert gt["data_quality"]["all_imputed_count"] == 1291
    assert gt["data_quality"]["all_excluded_count"] == 16


def test_olist_baseline_if_present() -> None:
    olist_dir = ROOT / "data" / "raw" / "olist"
    if not olist_dir.exists():
        pytest.skip("Olist dataset not present under data/raw/olist; skipping.")
    res = compute_olist_baseline(olist_dir)
    assert res["total_orders"] == 99441
    assert res["delivered_orders"] > 0
    assert res["delivered_item_price_revenue"] > 0
    assert res["delivered_freight_value"] > 0
    assert res["tax_treatment"] == "tax treatment unknown"
