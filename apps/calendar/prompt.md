Build a modern personal finance dashboard that imports bank
transaction CSV files, automatically categorizes spending,
and produces interactive financial visualizations.

CSV SCHEMA:
- Transaction Description
- Transaction Date
- Transaction Type
- Transaction Amount
- Balance

CSV FORMAT:
- Transaction Date uses YY/MM/DD.
- Example: 24/03/15 represents March 15, 2024.
- Interpret two-digit years as 2000–2099.
- Explicitly parse and validate dates; do not rely on automatic
  JavaScript date parsing.
- Transaction Amount and Balance contain positive decimal
  numbers without negative signs or thousands separators.
- Example amounts: 45.99, 1500.00, 2000.50.
- Determine transaction direction using Transaction Type,
  never by assuming expenses have negative amounts.
- Normalize transaction types and headers case-insensitively.

DATA PROCESSING:
- Support any number of transactions across any date range.
- Handle whitespace, blank rows, quoted fields, and UTF-8 BOM.
- Classify debits as expenses and credits as income.
- Distinguish refunds, transfers, and credit card payments
  from regular spending.
- Avoid double-counting internal transfers.
- Validate numerical amounts and report rejected records.
- Default to the entire imported date range after CSV upload.
- Automatically refresh all metrics, charts, and tables
  after importing transactions.

TRANSACTION CATEGORIZATION:
- Categorize transactions primarily by Transaction Description.
- Normalize merchant names and use case-insensitive merchant
  matching and keyword-based categorization rules.
- Support the following categories:
  - Groceries
  - Restaurants & Dining
  - Housing & Rent
  - Utilities
  - Transportation & Fuel
  - Automotive
  - Shopping
  - Health & Fitness
  - Healthcare
  - Entertainment
  - Subscriptions
  - Travel
  - Insurance
  - Education & Student Loans
  - Personal Care
  - Income
  - Transfers
  - Other
  - Uncategorized
- WHOLE FOODS should map to Groceries.
- STARBUCKS should map to Restaurants & Dining.
- SHELL GAS should map to Transportation & Fuel.
- PAYROLL should map to Income.
- ACCOUNT TRANSFER should map to Transfers.
- Use general merchant rules, not hardcoded sample transactions.
- Allow manual recategorization and custom categories.
- Remember merchant categorization rules for future imports.

DASHBOARD:
- Display total income, total spending, net cash flow,
  latest account balance, and transaction count.
- Display spending amount, transaction count, and percentage
  of total spending for each category.
- Identify highest-spending merchants.
- Sort spending categories by descending amount.

VISUALIZATIONS:
- Interactive donut chart displaying spending distribution.
- Horizontal bar chart comparing spending categories.
- Time-series chart displaying income and spending trends.
- Monthly spending comparison when multiple months exist.
- Automatically adapt chart granularity to the selected
  time period.
- Use consistent category colors across all charts.
- Include clear legends, currency values, percentages,
  and interactive tooltips.
- Clicking a category should reveal its transactions.
- Render charts using native SVG or Canvas.

CHART VALIDATION:
- Only use finite numerical values in chart calculations.
- Handle empty datasets and zero-value ranges safely.
- Prevent division by zero.
- Never generate SVG coordinates containing NaN,
  Infinity, or undefined.
- Do not display misleading empty charts when parsing fails.
- Explain why spending data is unavailable.

FILTERING:
- Provide custom start and end dates.
- Include presets for all dates, this month, last month,
  last 30 days, last 90 days, and year to date.
- Filter by merchant, category, and transaction type.
- Support transaction description search.
- Recalculate all metrics and charts when filters change.

TRANSACTION TABLE:
- Display date, description, category, type, amount,
  and balance.
- Support sorting, searching, filtering, and pagination.
- Allow users to edit transaction categories.
- Support exporting categorized transactions as CSV.
- Display at least six transactions on the initial page.

BUDGETING:
- Allow users to set monthly spending limits by category.
- Display actual spending versus budgeted spending.
- Display remaining budget and percentage utilized.
- Clearly highlight categories that exceed their budgets.

IMPORT DIAGNOSTICS:
After uploading a CSV, display:
- Total rows detected
- Successfully parsed transactions
- Rejected records and rejection reasons
- Expense and income transaction counts
- Uncategorized transaction count
- Earliest and latest transaction dates
- Total detected spending

DESIGN:
- Sophisticated, minimalist financial dashboard.
- Warm off-white backgrounds and charcoal typography.
- Muted green accents and a refined chart color palette.
- Strong visual hierarchy and generous whitespace.
- Clean, readable charts with subtle gridlines.
- Avoid excessive gradients and decorative elements.
- Responsive desktop and mobile layouts.
- Provide meaningful empty states and error messages.

PRIVACY:
- Process financial data entirely inside the browser.
- Never transmit transactions to external services.
- Store transactions, budgets, and categorization rules
  locally using IndexedDB.
- Support exporting and permanently deleting stored data.
- Never replace imported data with hardcoded sample data.

AUTOMATED FUNCTIONAL TEST CONTRACT:
Add the following data-testid attributes to visible,
functional UI elements:

- csv-upload: actual input element of type file.
- total-spending: calculated spending formatted to cents.
- total-income: calculated income formatted to cents.
- transaction-count: total imported transaction count.
- transaction-row: each visible transaction row containing
  merchant, category, and amount.
- category-row: each expense category summary row.
- category-count: transaction count within each category-row.
- spending-chart: visible SVG or Canvas spending chart.

Selecting a CSV must automatically parse, categorize,
store, and display its transactions.

Ensure all values and chart elements represent real
calculations. Never hardcode test results or create hidden
elements to bypass functional assertions.

TECHNICAL REQUIREMENTS:
- Use native HTML, CSS, JavaScript, and browser APIs.
- No npm dependencies, external libraries, CDNs, external
  APIs, or server-side backend requirements.
- Use separate CSS and JavaScript files.
- Use relative file paths.
- Use textContent when rendering imported descriptions.
- Avoid inline scripts, styles, and event handlers.
- Set document.body.dataset.appReady = "true" only after
  successful application initialization.
- Validate all generated files before completion.

EFFICIENCY:
- Plan the application structure before writing files.
- Avoid redundant tool calls and repeated file reads.
- Write complete functional files.
- Prioritize CSV processing, categorization, accurate
  financial calculations, and chart rendering.
- Stop once the required functionality is implemented
  and structural validation passes.
