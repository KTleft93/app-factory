Build a sophisticated personal finance dashboard that imports bank
transaction CSV files, automatically categorizes spending, and
provides interactive financial analytics and budgeting tools.

CSV SCHEMA:
- Transaction Description
- Transaction Date
- Transaction Type
- Transaction Amount
- Balance

CSV FORMAT:
- Transaction Date uses MM/DD/YY.
- 12/28/26 represents December 28, 2026.
- 10/05/26 represents October 5, 2026.
- Interpret two-digit years as 2000–2099.
- Explicitly parse month, day, and year.
- Validate actual calendar dates.
- Normalize dates internally to YYYY-MM-DD.
- Never rely on automatic JavaScript date parsing for two-digit years.
- Avoid timezone conversions that change transaction dates.
- Transaction Amount and Balance contain unsigned decimal numbers
  without negative signs or thousands separators.
- Example amounts: 45.99, 1500.00, 2000.50.
- Determine transaction direction using Transaction Type,
  never by assuming expenses have negative amounts.

DATA PROCESSING:
- Support variable transaction counts and arbitrary date ranges.
- Handle whitespace, blank rows, quoted fields, and UTF-8 BOM.
- Normalize column headers and transaction types case-insensitively.
- Classify DEBIT as expenses and CREDIT as income.
- Recognize refunds, transfers, and credit card payments.
- Exclude internal transfers from spending and income.
- Avoid double-counting internal transfers and credit card payments.
- Validate numerical amounts and calendar dates.
- Report rejected records with row numbers and specific reasons.
- Never silently discard valid transactions.
- Default to the entire imported date range after uploading a CSV.
- Recalculate all metrics and visualizations immediately after import.

TRANSACTION CATEGORIZATION:
- Categorize transactions using Transaction Description.
- Normalize merchant names and apply consistent, case-insensitive
  merchant matching and keyword-based categorization rules.
- Support the following categories:
  - Housing & Rent
  - Groceries
  - Restaurants & Dining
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

Merchant classification examples:
- WHOLE FOODS: Groceries
- STARBUCKS: Restaurants & Dining
- SHELL GAS: Transportation & Fuel
- PAYROLL: Income
- ACCOUNT TRANSFER: Transfers

Use general merchant classification rules.
Never hardcode sample transactions or test results.
Allow manual recategorization and custom categories.
Remember merchant categorization rules for future imports.

DASHBOARD:
- Total spending
- Total income
- Net cash flow
- Latest available account balance
- Total transaction count
- Average daily spending
- Highest-spending merchants
- Spending amount by category
- Transaction count by category
- Percentage of total spending by category

Sort expense categories by descending spending amount.
All financial metrics must derive from actual imported transactions.

VISUALIZATIONS:
- Interactive donut chart showing spending distribution.
- Horizontal bar chart comparing spending categories.
- Time-series chart showing income and spending trends.
- Monthly spending comparison across available months.
- Automatically adjust time-series granularity to the selected period.
- Include currency values, percentages, legends, and hover tooltips.
- Use consistent category colors across visualizations.
- Clicking a category reveals its underlying transactions.
- Render charts using native SVG or Canvas.

CHART VALIDATION:
- Only use finite numerical values in chart calculations.
- Handle empty datasets and zero-value ranges safely.
- Prevent division by zero.
- Never generate SVG coordinates containing NaN,
  Infinity, or undefined.
- Ensure chart data matches the filtered transaction dataset.
- Display useful explanations when there is no spending data.
- Do not conceal parsing errors behind empty charts.

FILTERING:
- Support custom start and end dates.
- Include presets for all dates, this month, last month,
  last 30 days, last 90 days, and year to date.
- Default to all imported dates after CSV upload.
- Filter by category, merchant, and transaction type.
- Support transaction description search.
- Update every relevant metric, chart, and table when filters change.

TRANSACTION TABLE:
- Display date, description, category, transaction type,
  amount, and balance.
- Implement sorting, filtering, searching, and pagination.
- Display at least six transactions on the initial page.
- Allow users to edit transaction categories directly.
- Allow exporting categorized transactions as CSV.

BUDGETING:
- Allow users to define monthly spending limits by category.
- Compare actual spending with budgeted spending.
- Display remaining budget and percentage utilized.
- Clearly indicate categories that exceed their budgets.
- Preserve budgeting preferences between sessions.

IMPORT DIAGNOSTICS:
Following CSV upload, display:
- Total rows detected
- Successfully parsed transactions
- Rejected transaction count
- Rejection reasons and row numbers
- Expense transaction count
- Income transaction count
- Transfer transaction count
- Uncategorized transaction count
- Earliest and latest transaction dates
- Total detected spending

The import diagnostics must reflect actual processing results.
Never reject valid dates or silently discard valid transactions.

DESIGN:
- Create a sophisticated, minimalist financial dashboard.
- Use warm off-white backgrounds and charcoal typography.
- Use muted green accents and a refined chart color palette.
- Emphasize readability, whitespace, and visual hierarchy.
- Provide elegant charts with subtle gridlines.
- Use consistent spacing, typography, and component styling.
- Avoid excessive gradients, decorative elements, and clutter.
- Support responsive desktop and mobile layouts.
- Include helpful empty states and clear error messages.

PRIVACY:
- Process all uploaded financial data entirely in the browser.
- Never transmit transactions to external services.
- Store transactions, budgets, and categorization rules
  locally using IndexedDB.
- Allow users to export and permanently delete stored data.
- Do not embed actual personal financial data in source code.
- Never replace imported transactions with hardcoded sample data.

AUTOMATED FUNCTIONAL TEST CONTRACT:

Add the following data-testid attributes to actual visible
and functional UI components:

csv-upload:
- Actual input element of type file.
- Selecting a CSV automatically initiates processing.

import-parsed-count:
- Visible numeric count of successfully parsed transactions.
- The element contains only the numeric count.

import-rejected-count:
- Visible numeric count of rejected transactions.
- The element contains only the numeric count.

total-spending:
- Calculated spending formatted to two decimal places.

total-income:
- Calculated income formatted to two decimal places.

transaction-count:
- Total imported transaction count.

transaction-row:
- Each displayed transaction row.
- Contains merchant, category, amount, and date.

transaction-date:
- Visible time element inside each transaction row.
- Include a datetime attribute using normalized YYYY-MM-DD.
- Display the corresponding human-readable date.
- Example:
  <time data-testid="transaction-date" datetime="2026-12-28">
    Dec 28, 2026
  </time>

category-row:
- Each expense category summary row.
- Contains the category name and calculated spending amount.

category-count:
- Visible transaction count within each category-row.

spending-chart:
- Visible SVG or Canvas showing spending distribution.
- Render actual graphical marks representing category spending.

FUNCTIONAL ACCEPTANCE REQUIREMENTS:
- Every valid synthetic CSV transaction must be accepted.
- Valid MM/DD/YY dates must produce correct normalized dates.
- Valid CSV imports must have zero rejected records.
- Categorization must reflect transaction descriptions.
- Spending and income totals must match imported transaction values.
- Categories must display accurate counts and spending amounts.
- Transfers must not contribute to spending or income.
- Charts must render without browser runtime errors.
- No hidden test-only elements or hardcoded expected results.
- Never fake application readiness or suppress legitimate errors.

TECHNICAL REQUIREMENTS:
- Use native HTML, CSS, JavaScript, and browser APIs.
- No npm dependencies, external libraries, CDNs, external APIs,
  or server-side backend requirements.
- Use separate CSS and JavaScript files.
- Use relative file paths.
- Use textContent for imported transaction descriptions.
- Avoid inline scripts, styles, and event handlers.
- Ensure HTML element IDs match JavaScript selectors.
- Verify required DOM elements exist before manipulating them.
- Handle asynchronous initialization properly.
- Set document.body.dataset.appReady = "true" only after
  successful application initialization.
- Validate all generated files before completion.

EXECUTION EFFICIENCY:
- Plan the application structure before writing files.
- Avoid redundant tool calls and repeated file reads.
- Write complete functional files.
- Prioritize accurate CSV processing, date parsing,
  categorization, calculations, and chart rendering.
- Correct underlying errors rather than suppressing symptoms.
- Stop once implementation and structural validation are complete.
