# Assignment Explanation Guide (Interview Ready)

This document explains the implementation in detail so you can present the framework confidently in an interview.

## 1) Assignment Objective

I built a robust Selenium automation framework using:
- Python
- Pytest
- Selenium WebDriver
- Page Object Model (POM)

Target application:
- [AdNabu Shopify Password Page](https://adnabu-store-assignment1.myshopify.com/password)

Primary automation scope:
- Validate password-based store access
- Validate behavior for both valid and invalid password inputs

---

## 2) Why This Framework Design

I used **Page Object Model** to keep test logic clean and maintainable.

Key design goals:
- **Reusability:** common browser actions are centralized in `BasePage`
- **Scalability:** easy to add more pages and tests (search, cart, checkout)
- **Configurability:** env-specific values live in YAML files
- **Reliability:** explicit waits + fallback locators reduce flaky failures
- **Debuggability:** screenshots are captured automatically on failures
- **Reporting:** HTML report is generated after each run

---

## 3) Project Structure and Purpose

```text
AdNabu_Assignment/
├── config/
│   └── environments/
│       └── qa.yaml
├── logs/
├── pages/
│   ├── base_page.py
│   └── password_page.py
├── reports/
├── screenshots/
├── test_data/
│   └── password_data.json
├── tests/
│   └── test_password_page.py
├── utils/
│   ├── config_loader.py
│   ├── driver_factory.py
│   └── screenshot_helper.py
├── conftest.py
├── pytest.ini
└── requirements.txt
```

Folder responsibilities:
- `pages/`: page-level business actions and element locators
- `tests/`: test scenarios and assertions
- `utils/`: shared utilities
- `config/`: environment-specific values
- `test_data/`: input data separated from test logic
- `reports/`, `screenshots/`, `logs/`: execution artifacts

---

## 4) File-by-File Implementation Details

## `utils/config_loader.py`

Purpose:
- Loads environment config from YAML.

Function:
- `load_environment(env_name="qa")`
  - Builds path: `config/environments/{env}.yaml`
  - Validates file existence
  - Returns dictionary using `yaml.safe_load`

Interview point:
- Separating config from code supports multi-environment runs without editing Python files.

## `utils/driver_factory.py`

Purpose:
- Centralized WebDriver creation.

Function:
- `build_driver(browser_name="chrome", headless=False)`
  - Validates browser support (currently Chrome)
  - Applies stable Chrome options
  - Enables optional headless mode
  - Uses `webdriver-manager` to auto-download/manage driver binaries

Interview point:
- Driver setup in one place avoids duplication and makes browser strategy extensible.

## `utils/screenshot_helper.py`

Purpose:
- Capture failure screenshots in a predictable way.

Function:
- `capture_screenshot(driver, test_name)`
  - Ensures `screenshots/` exists
  - Sanitizes test name for safe filename creation
  - Appends timestamp for uniqueness
  - Saves and returns screenshot path

Interview point:
- Timestamped screenshot naming prevents file overwrite and helps trace failures quickly.

## `pages/base_page.py`

Purpose:
- Common reusable Selenium actions for all pages.

Functions:
- `open_url(url)`: navigates to a URL
- `click(locator)`: waits for clickability then clicks
- `type_text(locator, text)`: waits for visibility, clears, then types
- `get_text(locator)`: waits for visibility and returns text
- `is_visible(locator)`: visibility check with boolean response
- `_first_visible_element(locators)`: private helper to find first valid locator from fallback list
- `type_text_first(locators, text)`: types into first available matching element
- `click_first(locators)`: clicks first available matching clickable element

Interview point:
- Fallback locator methods were added for resilience because Shopify themes can differ in IDs/DOM patterns.

## `pages/password_page.py`

Purpose:
- Page Object for password-protected storefront page.

Class:
- `PasswordPage(BasePage)`

Locators:
- `password_inputs`: multiple locators (ID/name/CSS fallback strategy)
- `enter_buttons`: multiple locator fallback strategy
- `page_title`
- `error_message`

Functions:
- `open(url)`: opens password page
- `unlock_store(password)`: enters password and submits
- `get_title_text()`: returns heading text
- `has_error_message()`: checks whether an error UI is shown

Interview point:
- This class encapsulates UI operations so tests remain readable and focused on behavior validation.

## `tests/test_password_page.py`

Purpose:
- Contains behavioral test scenarios.

Test class:
- `TestPasswordPage`

Tests:
- `test_unlock_store_with_valid_password`
  - Opens page
  - Submits valid password from environment config
  - Asserts no validation error is shown
  - Asserts URL no longer remains on `/password`

- `test_store_shows_error_for_invalid_password`
  - Opens page
  - Submits invalid password from test data
  - Asserts protected behavior remains (error message shown OR still on `/password`)

Interview point:
- Assertions are intentionally behavior-based instead of fragile DOM-only checks.

## `conftest.py`

Purpose:
- Pytest framework glue code (fixtures + hooks).

Functions and fixtures:
- `pytest_addoption(parser)`
  - Adds CLI option `--env` to choose environment file dynamically

- `env_config` (session fixture)
  - Reads selected YAML using `load_environment`

- `test_data` (session fixture)
  - Loads JSON test data once per session

- `driver` (function fixture)
  - Creates WebDriver per test
  - Sets implicit wait from config
  - Quits driver after test completes

- `pytest_runtest_makereport(item, call)` (hook)
  - Runs after each test phase
  - On failure, captures screenshot
  - Stores screenshot path in test user properties

Interview point:
- Fixture scoping is optimized: config/data once per session, browser per test for isolation.

## `config/environments/qa.yaml`

Purpose:
- Environment-specific runtime controls.

Fields used:
- `base_url`
- `store_password`
- `browser`
- `headless`
- `implicit_wait`
- `explicit_wait`

Interview point:
- Eliminates hardcoded values in tests and supports easy environment switching.

## `test_data/password_data.json`

Purpose:
- Test inputs independent from test implementation.

Fields:
- `valid_password`
- `invalid_password`

Interview point:
- Data separation enables data-driven tests and easier maintenance.

---

## 5) Test Flow (End-to-End Execution)

1. `pytest` starts.
2. `conftest.py` registers `--env`.
3. `env_config` loads YAML.
4. `test_data` loads JSON.
5. For each test, `driver` fixture creates browser.
6. Test uses `PasswordPage` actions built on `BasePage`.
7. On failure, `pytest_runtest_makereport` triggers screenshot capture.
8. Browser closes after each test.
9. HTML report is generated in `reports/report.html`.

---

## 6) Representation Details (How to Present in Interview)

You can present the solution in this sequence:

1. **Problem statement**
   - “Automate a password-protected Shopify storefront using Selenium with a reusable framework.”

2. **Architecture choice**
   - “I used POM + Pytest fixtures to separate page logic, test logic, config, and utilities.”

3. **Reliability strategy**
   - “Used explicit waits and fallback locators due to potential Shopify theme-level DOM differences.”

4. **Maintainability strategy**
   - “Environment settings in YAML, test data in JSON, and common browser functions in BasePage.”

5. **Debug strategy**
   - “On failure screenshots + HTML report allow fast root-cause analysis.”

6. **Scalability strategy**
   - “Same structure can scale to product search/add-to-cart by adding new page objects and tests.”

Short pitch (30-40 seconds):
- “I implemented a Selenium Pytest automation framework using Page Object Model for maintainability and scalability. I separated config, data, utilities, pages, and tests to keep code modular. For reliability, I used explicit waits and fallback locators to handle Shopify DOM variations. For debugging, failed tests capture screenshots and generate an HTML report. This setup is ready to extend for search and cart journeys with minimal code duplication.”

---

## 7) How to Extend This Framework (Next Steps)

Recommended additions for stronger assignment quality:
- Add logging utility integrated with Python `logging`
- Add custom assertion helpers
- Add markers (`smoke`, `regression`) and command-line filtering
- Add CI pipeline (GitHub Actions) for automated execution
- Add Allure or richer reporting
- Add retries only for known transient failures (carefully)

---

## 8) Commands You Can Mention in Interview

- Install dependencies:
  - `python -m pip install -r requirements.txt`
- Run all tests:
  - `python -m pytest -q`
- Run by env:
  - `python -m pytest --env=qa`

Execution artifacts:
- Report: `reports/report.html`
- Screenshots: `screenshots/`

