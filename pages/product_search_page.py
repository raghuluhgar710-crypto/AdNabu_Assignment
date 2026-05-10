from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from urllib.parse import quote

from pages.base_page import BasePage


class ProductSearchPage(BasePage):
    search_inputs = [
        (By.ID, "Search-In-Modal"),
        (By.CSS_SELECTOR, "input[name='q']"),
        (By.CSS_SELECTOR, "form[action*='/search'] input"),
    ]
    search_buttons = [
        (By.CSS_SELECTOR, "button[type='submit']"),
        (By.CSS_SELECTOR, "button[aria-label*='Search']"),
        (By.XPATH, "//button[contains(., 'Search')]"),
    ]
    product_title_locators = [
        (By.CSS_SELECTOR, "a[href*='/products/']"),
        (By.CSS_SELECTOR, ".card__heading a"),
        (By.CSS_SELECTOR, ".product-card a"),
    ]
    no_results_locators = [
        (By.XPATH, "//*[contains(translate(., 'NORESULTSFOUND', 'noresultsfound'), 'no results')]"),
        (By.XPATH, "//*[contains(translate(., 'NOPRODUCTSFOUND', 'noproductsfound'), 'no products')]"),
        (By.CSS_SELECTOR, ".template-search__results .title"),
    ]

    def search_product(self, search_text: str):
        # Prefer Enter key submit for compatibility across themes.
        element = self._first_visible_element(self.search_inputs)
        element.clear()
        element.send_keys(search_text)
        element.send_keys(Keys.ENTER)

    def search_product_by_url(self, search_text: str):
        current = self.driver.current_url
        base_url = current.split("/search")[0]
        query = quote(search_text)
        self.open_url(f"{base_url}/search?q={query}")

    def build_long_search_input(self, length: int = 220) -> str:
        seed = "longsearchinput"
        repetitions = (length // len(seed)) + 1
        return (seed * repetitions)[:length]

    def open_search_page(self):
        current = self.driver.current_url
        base_url = current.split("/search")[0]
        self.open_url(f"{base_url}/search")

    def search_with_empty_input(self):
        self.open_search_page()
        try:
            element = self._first_visible_element(self.search_inputs)
        except Exception:
            try:
                # Some themes keep search input inside a collapsed modal.
                self.click_first(self.search_buttons)
                element = self._first_visible_element(self.search_inputs)
            except Exception:
                # Final fallback when UI search box is not interactable.
                self.search_product_by_url("")
                return

        element.clear()
        element.send_keys(Keys.SPACE)
        element.send_keys(Keys.BACKSPACE)
        element.send_keys(Keys.ENTER)

    def click_search_button(self):
        self.click_first(self.search_buttons)

    def get_first_product_name(self) -> str | None:
        for locator in self.product_title_locators:
            elements = self.driver.find_elements(*locator)
            for element in elements:
                text = (element.text or "").strip()
                if text:
                    return text
        return None

    def get_partial_keyword(self, product_name: str) -> str:
        cleaned = (product_name or "").strip()
        if not cleaned:
            return ""

        first_token = cleaned.split()[0]
        if len(first_token) >= 3:
            return first_token[: max(3, len(first_token) // 2)]
        return cleaned[:3]

    def get_result_titles(self) -> list[str]:
        titles: list[str] = []
        seen = set()
        for locator in self.product_title_locators:
            elements = self.driver.find_elements(*locator)
            for element in elements:
                text = (element.text or "").strip()
                lowered = text.lower()
                if text and lowered not in seen:
                    seen.add(lowered)
                    titles.append(text)
            if titles:
                return titles
        return titles

    def has_no_results_state(self) -> bool:
        for locator in self.no_results_locators:
            if self.is_visible(locator):
                return True
        return False
