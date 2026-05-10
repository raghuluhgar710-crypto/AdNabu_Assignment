from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    def __init__(self, driver, timeout=10):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open_url(self, url: str):
        self.driver.get(url)

    def click(self, locator):
        self.wait.until(ec.element_to_be_clickable(locator)).click()

    def type_text(self, locator, text: str):
        element = self.wait.until(ec.visibility_of_element_located(locator))
        element.clear()
        element.send_keys(text)

    def get_text(self, locator) -> str:
        return self.wait.until(ec.visibility_of_element_located(locator)).text

    def is_visible(self, locator) -> bool:
        try:
            self.wait.until(ec.visibility_of_element_located(locator))
            return True
        except Exception:
            return False

    def _first_visible_element(self, locators):
        last_error = None
        for locator in locators:
            try:
                return self.wait.until(ec.visibility_of_element_located(locator))
            except Exception as error:
                last_error = error
        if last_error:
            raise last_error
        raise ValueError("No locators provided")

    def type_text_first(self, locators, text: str):
        element = self._first_visible_element(locators)
        element.clear()
        element.send_keys(text)

    def click_first(self, locators):
        last_error = None
        for locator in locators:
            try:
                self.wait.until(ec.element_to_be_clickable(locator)).click()
                return
            except Exception as error:
                last_error = error
        if last_error:
            raise last_error
        raise ValueError("No locators provided")
