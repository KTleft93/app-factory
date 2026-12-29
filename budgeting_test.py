"""Trusted, deterministic browser acceptance test for the budgeting app."""
import csv
import io
import re
from decimal import Decimal
from playwright.sync_api import expect

HEADERS = [
    "Transaction Description", "Transaction Date", "Transaction Type",
    "Transaction Amount", "Balance",
]
ROWS = [
    ["WHOLE FOODS MARKET", "24/01/05", "DEBIT", "60.25", "1939.75"],
    ["WHOLE FOODS MARKET", "24/02/10", "DEBIT", "24.75", "1915.00"],
    ["STARBUCKS", "24/02/15", "DEBIT", "15.00", "1900.00"],
    ["SHELL GAS", "24/03/01", "DEBIT", "40.00", "1860.00"],
    ["PAYROLL", "24/03/05", "CREDIT", "1500.00", "3360.00"],
    ["ACCOUNT TRANSFER", "24/03/10", "TRANSFER", "100.00", "3260.00"],
]
EXPECTED = {
    "Groceries": ("85.00", 2),
    "Restaurants & Dining": ("15.00", 1),
    "Transportation & Fuel": ("40.00", 1),
}


def fixture_bytes():
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(HEADERS)
    writer.writerows(ROWS)
    return output.getvalue().encode("utf-8")


def amount_pattern(value: str):
    # Accept US grouping and a currency symbol, but require the exact cents.
    whole, cents = value.split(".")
    grouped = f"{int(whole):,}"
    return re.compile(r"(?<![\d.])(?:" + re.escape(whole) + "|" +
                      re.escape(grouped) + r")\." + cents + r"(?!\d)")


def test_budgeting(page):
    """Upload through the real UI, then inspect visible state and actual chart marks."""
    page.set_default_timeout(10000)
    upload = page.get_by_test_id("csv-upload")
    # The fallback exercises an old artifact even before it has test IDs.
    if upload.count() == 0:
        upload = page.locator('input[type="file"]').first
    upload.set_input_files({
        "name": "synthetic-transactions.csv",
        "mimeType": "text/csv",
        "buffer": fixture_bytes(),
    }, timeout=10000)

    expect(page.get_by_test_id("total-spending")).to_be_visible(timeout=15000)
    expect(page.get_by_test_id("total-spending")).to_contain_text(
        amount_pattern("140.00"), timeout=15000
    )
    expect(page.get_by_test_id("total-income")).to_contain_text(
        amount_pattern("1500.00"), timeout=10000
    )
    expect(page.get_by_test_id("transaction-count")).to_contain_text(
        re.compile(r"\b6\b")
    )

    rows = page.get_by_test_id("transaction-row")
    expect(rows).to_have_count(6, timeout=10000)
    for merchant, category, amount in [
        ("WHOLE FOODS", "Groceries", "60.25"),
        ("WHOLE FOODS", "Groceries", "24.75"),
        ("STARBUCKS", "Restaurants & Dining", "15.00"),
        ("SHELL", "Transportation & Fuel", "40.00"),
        ("PAYROLL", "Income", "1500.00"),
        ("ACCOUNT TRANSFER", "Transfers", "100.00"),
    ]:
        row = rows.filter(has_text=re.compile(merchant, re.I)).filter(
            has_text=amount_pattern(amount)
        )
        expect(row).to_have_count(1)
        expect(row).to_be_visible()
        expect(row).to_contain_text(re.compile(re.escape(category), re.I))

    category_rows = page.get_by_test_id("category-row")
    for category, (amount, count) in EXPECTED.items():
        row = category_rows.filter(has_text=re.compile(re.escape(category), re.I))
        expect(row).to_have_count(1)
        expect(row).to_be_visible()
        expect(row).to_contain_text(amount_pattern(amount))
        expect(row.get_by_test_id("category-count")).to_contain_text(
            re.compile(rf"\b{count}\b")
        )

    # Chart must render visible SVG marks or nonblank canvas pixels.
    chart = page.get_by_test_id("spending-chart")
    expect(chart).to_be_visible()
    chart_result = chart.evaluate("""el => {
      const svg = el.matches('svg') ? el : el.querySelector('svg');
      const canvas = el.matches('canvas') ? el : el.querySelector('canvas');
      if (svg) {
        const bad = [...svg.querySelectorAll('*')].flatMap(node =>
          [...node.attributes].filter(a =>
            /^(d|points|x|y|x1|y1|x2|y2|cx|cy|r|rx|ry|width|height|transform)$/.test(a.name)
            && /NaN|Infinity|undefined/.test(a.value)
          ).map(a => a.name + '=' + a.value)
        );
        const marks = [...svg.querySelectorAll('path,rect,circle,polygon,polyline')]
          .filter(node => !node.closest('defs,clipPath,mask,pattern') &&
            getComputedStyle(node).display !== 'none' &&
            getComputedStyle(node).visibility !== 'hidden' &&
            node.getBoundingClientRect().width > 0 &&
            node.getBoundingClientRect().height > 0);
        return { kind: 'svg', bad, marks: marks.length };
      }
      if (canvas && canvas.width && canvas.height) {
        const ctx = canvas.getContext('2d');
        if (!ctx) return {kind: 'canvas', colors: 0};
        const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
        const colors = new Set();
        for (let i = 0; i < pixels.length; i += 4) {
          if (pixels[i + 3]) colors.add(pixels.slice(i, i + 4).join(','));
          if (colors.size >= 3) break;
        }
        return {kind: 'canvas', colors: colors.size};
      }
      return {kind: 'missing'};
    }""")
    if chart_result["kind"] == "svg":
        if chart_result["bad"] or chart_result["marks"] < 3:
            raise AssertionError(f"Spending SVG has invalid or missing marks: {chart_result}")
    elif chart_result["kind"] == "canvas":
        if chart_result["colors"] < 3:
            raise AssertionError("Spending chart canvas is blank or not populated")
    else:
        raise AssertionError("Spending chart contains no SVG or canvas")

    # Check every visible chart SVG, not only the spending distribution.
    invalid = page.locator("svg").evaluate_all("""svgs => svgs.flatMap(svg =>
      [...svg.querySelectorAll('*')].flatMap(node =>
        [...node.attributes].filter(a =>
          /^(d|points|x|y|x1|y1|x2|y2|cx|cy|r|rx|ry|width|height|transform)$/.test(a.name)
          && /NaN|Infinity|undefined/.test(a.value)
        ).map(a => a.name + '=' + a.value)
      )
    )""")
    if invalid:
        raise AssertionError(f"Invalid SVG coordinates: {invalid[:10]}")
    print("PASS: CSV imported; 6 transactions; 3 categories; $140 spending; $1500 income; chart populated.", flush=True)


def check_fixture():
    """No-browser unit check of fixture values and parser-relevant features."""
    rows = list(csv.DictReader(io.StringIO(fixture_bytes().decode("utf-8-sig"))))
    assert len(rows) == 6
    assert rows[0]["Transaction Description"] == "WHOLE FOODS MARKET"
    assert rows[0]["Transaction Date"] == "24/01/05"
    assert all(re.fullmatch(r"\d{2}/\d{2}/\d{2}", r["Transaction Date"]) for r in rows)
    assert all(re.fullmatch(r"\d+(?:\.\d+)?", r["Transaction Amount"]) for r in rows)
    def amount(row):
        return abs(Decimal(row["Transaction Amount"]))
    assert sum(amount(r) for r in rows if r["Transaction Type"] == "DEBIT") == Decimal("140.00")
    assert sum(amount(r) for r in rows if r["Transaction Type"] == "CREDIT") == Decimal("1500")
    assert sum(Decimal(v[0]) for v in EXPECTED.values()) == Decimal("140")
    assert sum(v[1] for v in EXPECTED.values()) == 4
    print("Synthetic CSV fixture and expected amounts validated.")


if __name__ == "__main__":
    check_fixture()
