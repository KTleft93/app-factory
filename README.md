# App Factory v2

A reusable GitHub Actions + OpenAI Agents SDK + FastMCP pipeline for static
browser apps. The repository is the source of truth; the AI edits source
only when explicitly requested. The default deploy mode makes no API calls.

## One-time migration from v1

1. Create a backup branch of your current repo.
2. Extract this archive and copy its contents into the repository root,
   including the hidden directory .github/workflows and .gitignore.
   Replace matching files; do not copy a containing folder into your repo.
3. Delete the legacy root files repair.py, budgeting_test.py,
   budgeting-test-contract.md and test_runtime.py if present. Their work
   is replaced by the new workflow, app-local tests and tests/test_runtime.py.
   Remove apps/calendar/ only if its prompt was repurposed for budgeting and
   you don't want to retain it. Prompt-only folders are ignored on deployment.
4. Commit the replacement files. In Settings > Pages, set the source to
   GitHub Actions. Keep OPENAI_API_KEY as an Actions secret if you want
   create/update. OPENAI_MODEL is optional.
5. Actions > App Factory > Run workflow > app_name budgeting, mode deploy.
   On success the deployment URL is in the deploy job. The app is at
   /app-factory/budgeting/ on the Pages site (if using default project URL).

## Modes

- **deploy:** validates, packages all source-backed apps, runs trusted tests
  in a clean job, deploys. No OpenAI dependencies are installed or key passed.
- **create:** select a new slug. Provide prompt.md under apps/slug/ or a
  specification in change_request. Creates a review candidate, not a release.
- **update:** select an existing slug and enter a specific change request.
  Agent edits only the selected app's src folder. Existing core.js is
  protected unless allow_core_changes is checked.

Create/update have one agent invocation (12 maximum turns, six-minute
wall-clock cap); no automatic repair retry. Inspect the failure report and
request a targeted update rather than spend tokens automatically.
The whole workflow is limited by GitHub job timeouts; those bounds are not
a fixed token or dollar cap.

## Review and publish a candidate

1. Wait for verify to pass. If it fails, download verify-report from the
   Actions run and review the candidate-source artifact. Do not publish.
2. Download candidate-source and extract it at the repository root. It contains
   apps/<slug>/src and prompt.md. Review the source changes before committing.
3. Commit approved changes. Run App Factory in deploy mode. This retests and
   publishes the committed code. No extra model call is needed.
4. Open the Pages URL. See the catalog at its root.

New apps without an app-local test receive startup-only coverage. Add trusted
apps/<slug>/tests/test_app.py with a function test_app(page, source) when you
need functional coverage. The verifier imports the tests from the checked-out
repository, not the generated artifact. Do not let the agent edit these tests.
The budgeting regression tests upload only synthetic data and check totals,
dates, categories, chart visibility, filtering and reset.

## Local verification

From the repository root, with Python 3.12 and Node installed:

    python -m unittest discover -s tests -v
    APP_NAME=budgeting python runtime.py
    node apps/budgeting/tests/test-core.cjs dist/budgeting/core.js
    node apps/budgeting/tests/test-ui.cjs dist/budgeting
    python -m pip install -r requirements-test.txt
    python -m playwright install chromium
    python smoke_test.py

The Node UI harness is a simulation, not a substitute for real Chromium.

## Security and scope

Static HTML/JS/CSS only. No arbitrary backend execution. The agent has bounded
MCP file operations, not a terminal. Browser code is verified in a separate
job without OPENAI_API_KEY. CSP and request interception are practical controls,
not a hardened sandbox. Review generated code before deployment or opening
private CSVs; GitHub Pages apps share an origin. Do not commit or submit real
transaction files, account data, or credentials. The bundled budgeting baseline
processes uploads in memory and makes no network calls.

Only src/ files from supported web formats are published. Tests, prompts and
model credentials are not copied into dist/. All source-backed apps are included
each time to prevent an update from deleting other applications from Pages.
