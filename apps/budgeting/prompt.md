# Budgeting dashboard

Maintain the existing working static, private, browser-only application.

- Import CSV with Transaction Description, Transaction Date, Transaction Type,
  Transaction Amount, Balance. Default MM/DD/YY (e.g. 12/28/26); optional YY/MM/DD.
- Amounts are unsigned decimals; infer direction from Transaction Type, never
  assume all positive values are income. Categorize expense descriptions.
- Show spending, income, transaction counts, amounts per category, and a clear
  chart. Provide search, category and date filtering and a transaction table.
- Retain accurate import diagnostics, rejected rows and unknown-type mapping.
- Support variable row counts and arbitrary periods; do not hard-code fixture data.
- No network transmission or storage of uploaded personal data. Use memory only.
- Keep core.js unchanged unless an explicit logic change is approved.
- Keep the existing test IDs and accessible UI interactions stable.
- Implement requested changes incrementally, retaining all other functionality.
