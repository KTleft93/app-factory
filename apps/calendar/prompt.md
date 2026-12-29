Build a modern personal finance dashboard that imports CSV
transactions, automatically categorizes spending, and provides
interactive financial visualizations.

CSV SCHEMA:
- Transaction Description
- Transaction Date
- Transaction Type
- Transaction Amount
- Balance

DATA PROCESSING:
- Support CSV files containing any number of transactions
  and covering any date range.
- Correctly parse dates, quoted fields, monetary values,
  and column headers.
- Use Transaction Type and Transaction Amount to distinguish
  expenses, income, refunds, and transfers.
- Prevent double-counting credit card payments and transfers.
- Handle missing or invalid records gracefully.
- Never assume a fixed number of transactions or months.

TRANSACTION CATEGORIZATION:
- Categorize transactions primarily using Transaction Description.
- Normalize merchant names and identify spending patterns.
- Use case-insensitive merchant matching and keyword-based rules.
- Assign transactions to appropriate categories:
  - Groceries
  - Restaurants & Dining
  - Shopping
  - Housing & Rent
  - Utilities
  - Transportation & Fuel
  - Automotive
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
- Assign uncertain transactions to Uncategorized rather
  than inventing classifications.
- Allow manual recategorization and remember merchant rules.
- Allow users to create custom categories.

DASHBOARD:
- Display total income, total spending, net cash flow,
  and latest available account balance.
- Display total transaction count.
- Display spending amount, transaction count, and percentage
  of total spending for each expense category.
- Sort categories by highest spending.
- Identify the highest-spending merchants.

VISUALIZATIONS:
- Interactive donut chart showing spending distribution by category.
- Horizontal bar chart comparing spending across categories.
- Time-series chart displaying spending and income trends.
- Monthly spending comparison when multiple months are available.
- Automatically adjust chart granularity to the selected date range.
- Display currency values, percentages, legends, and hover tooltips.
- Clicking a category should display its underlying transactions.
- Keep chart colors consistent across all visualizations.

FILTERING:
- Support custom start and end dates.
- Provide presets for this month, last month, last 30 days,
  last 90 days, year to date, and all available dates.
- Filter by category, merchant, and transaction type.
- Search transaction descriptions.
- Dynamically update every chart, metric, and transaction table
  whenever filters change.

TRANSACTION TABLE:
- Display date, description, category, type, amount, and balance.
- Support sorting, searching, filtering, and pagination.
- Allow category editing directly from the table.
- Support exporting categorized transactions as CSV.

BUDGETING:
- Allow users to set monthly spending limits by category.
- Compare actual spending against each category budget.
- Display remaining budget and percentage utilized.
- Highlight overspending.

DESIGN:
- Create a sophisticated, modern financial dashboard.
- Use warm off-white backgrounds, charcoal typography,
  muted green accents, and a refined chart color palette.
- Prioritize readability, whitespace, and visual hierarchy.
- Avoid excessive gradients, decorative elements, and clutter.
- Provide responsive desktop and mobile layouts.
- Include meaningful empty states and CSV validation errors.

PRIVACY:
- Process all imported financial data entirely in the browser.
- Do not transmit transactions to external services.
- Store transactions, budgets, and categorization rules
  locally using IndexedDB.
- Allow users to export and permanently delete their data.
- Use synthetic data only for demonstration.

TECHNICAL REQUIREMENTS:
- Use native HTML, CSS, JavaScript and browser APIs.
- Implement charts using native SVG or Canvas.
- Do not require npm, external libraries, CDNs, APIs,
  or a server-side backend.
- Use relative paths for all application files.
- Ensure all controls and visualizations are functional.
- Set document.body.dataset.appReady = "true" only after
  successful application initialization.
- Validate all generated files before completion.
