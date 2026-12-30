# TC-001: End-to-End Order Processing

Buys two products on SauceDemo, downloads the PDF receipt, emails it, and logs out.
Built with Python, Playwright (page object model) and Prefect.

## 1. Install

Needs Python 3.10 or newer. Run these in the project folder (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
copy .env.example .env
```

On macOS or Linux, use `source .venv/bin/activate` and `cp .env.example .env`.

## 2. Configure

Open `.env` and fill in the empty values:

| Setting | Value |
|---|---|
| `SAUCE_PASSWORD` | Printed on the SauceDemo login page |
| `SMTP_USERNAME` | The account that sends the email, for example your Gmail address |
| `SMTP_PASSWORD` | For Gmail, an App Password (needs 2-Step Verification): https://myaccount.google.com/apppasswords |
| `EMAIL_TO` | The recipient, already set to `fffff@yopmail.com` |

YOPmail can receive the email but cannot be the SMTP sender. Its inboxes are public, so
anyone who knows the address can read what is sent there.

## 3. Run

**Terminal 1:** start Prefect and leave it running. The dashboard is at http://127.0.0.1:4200

```powershell
prefect server start
```

**Terminal 2:** pick one (activate `.venv` first):

```powershell
python flow.py --dry-run   # everything except sending the email
python flow.py             # the full run
python serve.py            # adds the flow to the dashboard, then use Deployments > Run
```

To watch the browser, set `HEADLESS=false` and `SLOW_MO_MS=400` in `.env`.

## 4. Results

| What | Where |
|---|---|
| Receipt, exactly as downloaded | `output/downloads` |
| Log of each run | `output/logs` |
| Screenshot of any failed step | `output/screenshots` |
| Run history, task states, logs | Prefect dashboard |

For the assignment's screenshots, open a completed run in the dashboard and capture the
task timeline and the Logs tab.

## 5. How it is built

The test case is written in plain English (Gherkin). Each line runs one Python function:

```
features/tc001_order_processing.feature    When I select "Sauce Labs Backpack"
        |
steps/order_steps.py                       @step('I select "{product}"')
        |
pages/products_page.py                     open_product(product)
```

```
features/        the test case in plain English, one scenario per Prefect task
steps/           the function behind each line
pages/           page objects: locators, actions and page checks
services/        receipt check, email
core/            step runner, settings, browser session, logging, error types
flow.py          the Prefect flow and its 5 tasks
serve.py         makes the flow runnable from the dashboard
```

**To add a line:** write it in the feature file, then add a function with the same sentence
in `steps/`. If a line has no matching function, the run stops before the browser opens and
names the line. A new file in `steps/` must also be added to `steps/__init__.py`.

The `# Step 4` comments link each line to its number in the TC-001 document, and those
numbers appear in the logs.

**Why not behave or Robot Framework?** They run the whole test themselves, but here Prefect
must run it as 5 tasks that share one browser. `core/bdd.py` does only the matching. The
feature file is read with Cucumber's official Gherkin parser.

| Task | Steps | Retries |
|---|---|---|
| Login | 1-3 | 2 |
| Place Order | 4-15 | None, so an order is never placed twice |
| Download PDF | 16-18 | 2 |
| Send Email | 19-21 | 2 |
| Logout | 22-26 | 2 |

- **Failure handling:** when a task fails, Prefect marks the later ones `NotReady` and they
  do not run. The flow is marked Failed, and the browser always closes.
- **Smart retries:** a wrong password or a refused email is not retried, because it would
  fail again. If the connection drops in the middle of sending, it is not retried either,
  because the email may already have gone out.
- **Order check:** prices on the overview must match the product pages and add up. The
  receipt must then match the overview. The PDF is only read, never changed.
- **Step 21** passes when the SMTP server accepts the email. Check the inbox to confirm
  it was delivered.

## 6. Editor setup (optional)

To jump from a line in the feature file to its function in `steps/`, use VS Code with the
official Cucumber extension:

```powershell
code --install-extension CucumberOpen.cucumber-official
```

Open the project folder itself, not its parent, then **Ctrl+Click** a line or press **F12**.
The settings are in `.vscode/settings.json`:

```json
{
  "cucumber.features": ["features/**/*.feature"],
  "cucumber.glue": ["steps/**/*.py"],
  "cucumber.parameterTypes": [
    { "name": "name", "regexp": ".+" },
    { "name": "product", "regexp": "[^\"]+" },
    { "name": "count:d", "regexp": "\\d+" },
    { "name": "price", "regexp": "\\d+\\.\\d{2}" }
  ]
}
```

`cucumber.glue` is where the step functions are. `cucumber.parameterTypes` lists every
placeholder used in a `@step` sentence, so **add an entry when you use a new one**, such as
`{email}`. These settings only affect the editor, not the test run.

**PyCharm:** the Gherkin plugin highlights the feature file, but jumping to Python steps is a
PyCharm Pro feature made for behave and pytest-bdd, not this project's own `@step`. Instead,
select the text without `Given`/`When`/`Then` and press **Ctrl+Shift+F**. For a line with a
changing value, search only the fixed part.
