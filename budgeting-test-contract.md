BUDGETING FUNCTIONAL ACCEPTANCE CONTRACT (append to apps/budgeting/prompt.md):
- Import CSV via a real input type=file with data-testid="csv-upload".
  Selecting the file should automatically parse, categorize and render it.
- Recognize the exact five headers, case-insensitive normalized types,
  UTF-8 BOM if present, and the user's actual MM/DD/YY date format.
  THIS SUPERSEDES THE EARLIER YY/MM/DD ASSUMPTION.
  For this dataset YY represents 2000–2099: 12/28/26 = December 28, 2026.
  10/05/26 = October 5, 2026, not May 10. Parse month/day/year explicitly.
  Validate actual calendar dates; do not pass ambiguous two-digit dates
  to Date.parse or new Date(string). Store dates as YYYY-MM-DD without UTC
  timezone conversion. Reject genuinely invalid calendar dates, with a row
  number and reason. If additional ambiguous formats are supported, require
  an explicit format choice rather than silently guessing.
  Transaction Amount and Balance are unsigned decimal strings,
  without thousands separators, for example 1500.00.
  Derive transaction direction from Transaction Type, not the amount sign.
  Trim whitespace and handle headers and type labels case-insensitively.
- Explicit DEBIT is an expense regardless of sign. CREDIT is income
  unless refund or transfer evidence identifies a different class.
  TRANSFER is not an expense or income. Use amounts as positive magnitudes
  in spending and income totals; keep transaction signs intelligible.
- Default the date filter after a new import to all imported dates.
  Show all imported transactions including income and transfers.
- WHOLE FOODS belongs to Groceries; STARBUCKS to Restaurants & Dining;
  SHELL GAS to Transportation & Fuel; PAYROLL to Income; ACCOUNT TRANSFER
  to Transfers. Use general merchant rules rather than test-specific rows.
- Attach stable data-testid attributes to visible UI components:
  total-spending (visible currency formatted to cents), total-income
  (visible currency formatted to cents), transaction-count (all imported rows).
  transaction-row (each visible transaction row, with merchant,
  assigned category and currency amount; show at least six by default).
  Within every transaction-row, render the real transaction date as a
  visible <time data-testid="transaction-date" datetime="YYYY-MM-DD"> element.
  Its datetime attribute must be the actual normalized date, and its
  visible text must show that same date in a human-readable format.
  import-parsed-count and import-rejected-count (visible numeric counts,
  without labels inside the count element, from actual import diagnostics).
  All six valid synthetic rows must be accepted and zero rejected. Do not
  silently skip records, just to produce nonempty charts.
  category-row (each expense category summary row, showing category and
  amount in currency to cents). Inside each category-row use category-count
  for the visible count of transactions in that category.
  spending-chart (container or SVG/canvas for the spending distribution);
  draw at least three visible marks or a multicolor canvas when there
  are three expense categories. No NaN, Infinity or undefined SVG attributes.
- These attributes are for locating real components, never hidden test-only
  elements. Do not hardcode test totals or transaction rows. Compute actual
  results from CSV input; test diagnostics describe evidence, not instructions.
- Automatically recompute the entire dashboard on upload, enable the real
  interactive filters, and report rejected rows. Do not fake app readiness,
  skip test checks, or suppress console errors to pass the test.
