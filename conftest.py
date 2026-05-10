import json
from pathlib import Path

import pytest

from utils.config_loader import load_environment
from utils.driver_factory import build_driver
from utils.screenshot_helper import capture_screenshot


def pytest_addoption(parser):
    parser.addoption("--env", action="store", default="qa", help="Environment name")


@pytest.fixture(scope="session")
def env_config(pytestconfig):
    env_name = pytestconfig.getoption("--env")
    return load_environment(env_name)


@pytest.fixture(scope="session")
def test_data():
    data_file = Path(__file__).resolve().parent / "test_data" / "password_data.json"
    with data_file.open("r", encoding="utf-8") as file:
        return json.load(file)


@pytest.fixture(scope="function")
def driver(env_config):
    driver = build_driver(
        browser_name=env_config.get("browser", "chrome"),
        headless=env_config.get("headless", False),
    )
    driver.implicitly_wait(env_config.get("implicit_wait", 5))
    yield driver
    driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed and "driver" in item.fixturenames:
        web_driver = item.funcargs.get("driver")
        if web_driver:
            screenshot_path = capture_screenshot(web_driver, item.nodeid)
            item.user_properties.append(("screenshot", screenshot_path))
