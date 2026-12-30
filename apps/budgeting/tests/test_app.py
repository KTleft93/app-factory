"""Trusted acceptance tests against the packaged application."""
from pathlib import Path
import subprocess
from playwright.sync_api import expect

HERE = Path(__file__).resolve().parent

def test_app(page, source):
    # Run the pure-data unit tests against the actual candidate core.
    subprocess.run(["node", str(HERE / "test-core.cjs"), str(source / "core.js")],
                   check=True, timeout=20)
    page.set_default_timeout(10000)
    upload = page.get_by_test_id("csv-upload")
    upload.set_input_files(str(HERE / "transactions.csv"))
    expect(page.get_by_test_id("import-parsed-count")).to_have_text("6")
    expect(page.get_by_test_id("import-rejected-count")).to_have_text("0")
    expect(page.get_by_test_id("total-spending")).to_have_text("$140.00")
    expect(page.get_by_test_id("total-income")).to_have_text("$1,500.00")
    expect(page.get_by_test_id("transaction-count")).to_have_text("6")
    rows = page.get_by_test_id("transaction-row")
    expect(rows).to_have_count(6)
    for merchant, category, amount, date in [
        ("WHOLE FOODS", "Groceries", "$60.25", "2026-10-05"),
        ("WHOLE FOODS", "Groceries", "$24.75", "2026-11-23"),
        ("STARBUCKS", "Restaurants & Dining", "$15.00", "2026-12-22"),
        ("SHELL", "Transportation & Fuel", "$40.00", "2026-12-23"),
        ("PAYROLL", "Income", "$1,500.00", "2026-12-28"),
        ("ACCOUNT TRANSFER", "Transfers", "$100.00", "2026-12-28"),
    ]:
        row = rows.filter(has_text=merchant).filter(has_text=amount)
        expect(row).to_have_count(1)
        expect(row.locator("select")).to_have_value(category)
        expect(row.get_by_test_id("transaction-date")).to_have_attribute("datetime", date)
    chart = page.get_by_test_id("spending-chart")
    expect(chart).to_be_visible()
    cats = chart.get_by_test_id("category-row")
    expect(cats).to_have_count(3)
    for name, amount, count in [
        ("Groceries", "$85.00", "2"),
        ("Restaurants & Dining", "$15.00", "1"),
        ("Transportation & Fuel", "$40.00", "1"),
    ]:
        row = cats.filter(has_text=name)
        expect(row).to_be_visible()
        expect(row).to_contain_text(amount)
        expect(row.get_by_test_id("category-count")).to_have_text(count)
        # The proven UI uses CSS bars, not SVG or canvas.
        bar = row.locator(".bar")
        expect(bar).to_be_visible()
        assert bar.bounding_box()["width"] > 0
    # Clicking a category must update both chart and table.
    cats.filter(has_text="Groceries").click()
    expect(rows).to_have_count(2)
    expect(page.get_by_test_id("total-spending")).to_have_text("$85.00")
    page.locator("#clear-filter").click()
    expect(rows).to_have_count(6)
    page.locator("#from").fill("2026-12-01")
    expect(rows).to_have_count(4)
    expect(page.get_by_test_id("total-spending")).to_have_text("$55.00")
    page.locator("#reset").click()
    expect(page.locator("#dashboard")).to_be_hidden()
    # A second fixture tests YY/MM/DD and invalid dates through the upload UI.
    page.locator("#date-format").select_option("ymd")
    upload.set_input_files({
        "name": "alternate.csv", "mimeType": "text/csv",
        "buffer": b"Transaction Description,Transaction Date,Transaction Type,Transaction Amount,Balance\n"
                  b"SHELL,26/12/28,DEBIT,25.00,500.00\n"
                  b"BAD,26/02/30,DEBIT,10.00,490.00\n",
    })
    expect(page.get_by_test_id("import-parsed-count")).to_have_text("1")
    expect(page.get_by_test_id("import-rejected-count")).to_have_text("1")
    expect(page.get_by_test_id("total-spending")).to_have_text("$25.00")
    expect(rows).to_have_count(1)
    print("PASS: CSV upload, exact dates and totals, categories, visible chart bars, filters, reset, invalid rows.")
