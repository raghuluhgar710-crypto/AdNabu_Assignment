# Selenium Pytest Framework - AdNabu Assignment

Robust UI automation framework using Selenium, Pytest, and Page Object Model (POM).

## Tech stack

- Python 3.10+
- Selenium WebDriver
- Pytest
- Pytest HTML report
- WebDriver Manager

## Project structure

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
├── requirements.txt
└── README.md
```

## Setup

1. Create and activate virtual environment:
   - Windows PowerShell:
     - `python -m venv .venv`
     - `.venv\Scripts\Activate.ps1`
2. Install dependencies:
   - `pip install -r requirements.txt`

## Run tests

- Run all tests:
  - `pytest`
- Run with specific environment:
  - `pytest --env=qa`

## Outputs

- HTML report generated at:
  - `reports/report.html`
- Failure screenshots captured in:
  - `screenshots/`

## Notes

- Target site:
  - `https://adnabu-store-assignment1.myshopify.com/password`
- Default credentials/config are in:
  - `config/environments/qa.yaml`
