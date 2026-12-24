# GitHub App Factory 

Turn a written specification and related datasets into a generated web app and
a deployed GitHub Pages URL. No Docker, Conda, or local runtime required.

## 1. Set up once (5–10 minutes)

1. Create a GitHub repository named `app-factory` (or another name). Extract
   this ZIP and upload the contents of its root folder, including the hidden
   `.github/workflows/build-apps.yml` path, to your default branch.
   For Git CLI, from the extracted folder:

   ```bash
   git init -b main
   git add .
   git commit -m "Initial app factory"
   git remote add origin https://github.com/YOUR_USERNAME/app-factory.git
   git push -u origin main
   ```

   Replace YOUR_USERNAME and use an empty repository. Alternatively, create
   the workflow in GitHub via Add file > Create new file at its exact path.
2. Repository Settings > Secrets and variables > Actions > New repository
   secret: name it `OPENAI_API_KEY`, paste your OpenAI API key.
3. Settings > Pages > Build and deployment > Source: select GitHub Actions.
4. Optional: create a repository variable named `OPENAI_MODEL` to override
   the default gpt-4.1-mini with a model your API project can access.

**Privacy:** GitHub Pages normally publishes publicly accessible websites.
Use synthetic/non-sensitive prompts and input datasets. A private repository
does not automatically mean a private website. Relevant inputs and generated
source go to the OpenAI API. Never commit real credentials, account data,
private calendar events or sensitive documents.

## 2. Generate and view (one click plus opening the URL)

GitHub > Actions > Generate and deploy apps > Run workflow. Select the default
branch. The workflow creates three jobs:

- Generate: install dependencies, run unit tests, use the model with MCP to
  generate complete files and repair structural/syntax errors (up to 3 attempts).
  The API key is injected only into the generation step.
- Verify: download the generated source artifact into a clean runner; use an
  actual Chromium browser with Playwright to check startup and page errors.
  No OpenAI key is present in this job. The smoke test serves a repository
  subpath to catch incorrectly hard-coded absolute URLs.
- Deploy: upload verified output to GitHub Pages. This job alone has Pages
  deployment permissions. If generation or testing fails, deployment is skipped.

Open the URL on the successful deployment run, or Settings > Pages. For a
repository named app-factory, it is normally:

- Catalog: https://YOUR_USERNAME.github.io/app-factory/
- Calendar: https://YOUR_USERNAME.github.io/app-factory/calendar/

GitHub may assign a different URL depending on your Pages configuration. The
run may take several minutes. Actual model generation, browser startup, and
first-time runner installs vary; 30 minutes is the MVP development target,
not a guaranteed completion time. API usage is billed separately.

The generated files are downloadable from the run's **generated-apps**
artifact (retained 7 days). The output is not committed to your Git repo.
The Pages deployment remains hosted after the runner shuts down.


## 3. What each component does

```text
GitHub Actions (hosted Ubuntu)
  generate job
    agent.py  -->  OpenAI API
       |
       | MCP stdio (local subprocess)
       v
    server.py
    list_data / read_data / write_file / read_file / list_files / validate_app
       |
       v
    runtime.py --> dist/<app-slug>/
       |
       v
  generated-apps artifact
       |
       v
  verify job (fresh runner, no API key)
    smoke_test.py --> headless Chromium
       |
       v
  Pages artifact --> deploy job --> public URL
```

The MCP server is not a public HTTP endpoint and does not need its own host.
The Agents SDK starts it over stdin/stdout. It imports standalone FastMCP
(`from fastmcp import FastMCP`), avoiding the previously removed
`mcp.server.fastmcp` import.

The runtime checks file paths, local HTML references, JSON parsing, JavaScript
syntax via Node (parse only), and injects a restrictive meta Content Security
Policy. It does not execute generated JS in the key-bearing generator job.
The smoke test executes generated JS in a fresh job, checks visible text, a
ready flag and the absence of page/network errors. It blocks requests outside
the current app path; this is a practical guard, not a hardened sandbox.
Review any generated code before using sensitive input or opening in a trusted
browser session. GitHub Pages apps share an origin; localStorage is not a
security isolation boundary between apps.
