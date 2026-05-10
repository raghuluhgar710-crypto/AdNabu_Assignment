from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.product_search_page import ProductSearchPage


class SearchAddCartPage(BasePage):
    """
    Search for a product, open a result, add it to the cart, and verify the cart
    contents (Shopify-friendly locators).
    """

    product_title_locators = ProductSearchPage.product_title_locators
    add_to_cart_buttons = [
        (By.NAME, "add"),
        (By.CSS_SELECTOR, "button[name='add']"),
        (By.CSS_SELECTOR, "button.product-form__submit"),
        (By.CSS_SELECTOR, "form[action*='/cart/add'] button[type='submit']"),
        (By.CSS_SELECTOR, ".product-form__buttons button[type='submit']"),
        (By.CSS_SELECTOR, "[data-testid='product-submit-button']"),
        (By.XPATH, "//button[contains(@class,'product-form__submit')]"),
        (By.XPATH, "//button[contains(normalize-space(.),'Add to cart')]"),
        (By.XPATH, "//button[contains(normalize-space(.),'Add to Cart')]"),
    ]
    cart_open_triggers = [
        (By.CSS_SELECTOR, "#cart-icon-bubble"),
        (By.CSS_SELECTOR, "a[href='/cart']"),
        (By.CSS_SELECTOR, "a[href$='/cart']"),
        (By.CSS_SELECTOR, "cart-drawer summary"),
    ]
    cart_line_title_locators = [
        (By.CSS_SELECTOR, ".cart-item__name"),
        (By.CSS_SELECTOR, ".cart__contents .cart-item__name"),
        (By.CSS_SELECTOR, "cart-drawer .cart-item__name"),
        (By.CSS_SELECTOR, "#CartDrawer-CartItems .cart-item__name"),
        (By.CSS_SELECTOR, ".cart-items .cart-item a"),
    ]

    def __init__(self, driver, timeout=10):
        super().__init__(driver, timeout)
        self._timeout = timeout
        self._search = ProductSearchPage(driver, timeout=timeout)

    def search_section(self) -> ProductSearchPage:
        return self._search

    def _store_base_url(self) -> str:
        current = self.driver.current_url
        for marker in ("/search", "/cart", "/products/"):
            if marker in current:
                return current.split(marker)[0]
        return current.rstrip("/")

    def search_product(self, query: str) -> None:
        self._search.search_product_by_url(query)

    def open_first_product_from_results(self) -> None:
        for locator in self.product_title_locators:
            elements = self.driver.find_elements(*locator)
            for element in elements:
                try:
                    if not element.is_displayed():
                        continue
                except Exception:
                    continue
                href = (element.get_attribute("href") or "").strip()
                if href and "/products/" in href:
                    self.wait.until(ec.element_to_be_clickable(element)).click()
                    return
        raise RuntimeError("No clickable product link found on the page.")

    def _ensure_buyable_variant(self) -> None:
        for fieldset in self.driver.find_elements(
            By.CSS_SELECTOR,
            "variant-radios fieldset, variant-selects fieldset, "
            ".product-form__input--pill fieldset, fieldset.product-form__input",
        ):
            try:
                if not fieldset.is_displayed():
                    continue
            except Exception:
                continue
            if fieldset.find_elements(By.CSS_SELECTOR, "input[type='radio']:checked"):
                continue
            for radio in fieldset.find_elements(By.CSS_SELECTOR, "input[type='radio']"):
                try:
                    if radio.is_displayed():
                        self.wait.until(ec.element_to_be_clickable(radio)).click()
                        break
                except Exception:
                    continue

        for sel in self.driver.find_elements(By.CSS_SELECTOR, "select[name='id']"):
            try:
                if not sel.is_displayed():
                    continue
                select = Select(sel)
                options = [o for o in select.options if (o.get_attribute("value") or "").strip()]
                if options:
                    select.select_by_value(options[0].get_attribute("value") or "")
            except Exception:
                continue

    def click_add_to_cart(self) -> None:
        self._ensure_buyable_variant()
        last_error = None
        for locator in self.add_to_cart_buttons:
            try:
                el = self.wait.until(ec.presence_of_element_located(locator))
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
                el = self.wait.until(ec.element_to_be_clickable(locator))
                el.click()
                return
            except Exception as error:
                last_error = error
                continue
        if last_error:
            raise last_error
        raise ValueError("No add-to-cart control matched any locator.")

    def search_add_first_result_to_cart(self, query: str) -> None:
        self.search_product(query)
        self.open_first_product_from_results()
        self.click_add_to_cart()

    def open_cart_view(self) -> None:
        """Open cart drawer if possible; otherwise load the /cart page."""
        for locator in self.cart_open_triggers:
            try:
                el = self.wait.until(ec.element_to_be_clickable(locator))
                el.click()
                return
            except Exception:
                continue
        self.open_url(f"{self._store_base_url()}/cart")

    def _cart_line_texts(self) -> list[str]:
        texts: list[str] = []
        for locator in self.cart_line_title_locators:
            for element in self.driver.find_elements(*locator):
                try:
                    if not element.is_displayed():
                        continue
                except Exception:
                    continue
                t = (element.text or "").strip()
                if t:
                    texts.append(t)
        return texts

    def is_product_in_cart(self, product_name: str, wait_seconds: int | None = None) -> bool:
        """
        Return True if cart UI (drawer or /cart) shows a line matching ``product_name``
        (substring match, case-insensitive).
        """
        seconds = wait_seconds if wait_seconds is not None else self._timeout
        wait = WebDriverWait(self.driver, seconds)
        needle = (product_name or "").strip().lower()
        if not needle:
            return False
        first_token = needle.split()[0] if needle.split() else needle

        def _cart_contains_product(_driver):
            for text in self._cart_line_texts():
                lowered = text.lower()
                if needle in lowered or lowered in needle:
                    return True
                if first_token and len(first_token) >= 3 and first_token in lowered:
                    return True
            return False

        try:
            self.open_cart_view()
            wait.until(_cart_contains_product)
            return True
        except Exception:
            self.open_url(f"{self._store_base_url()}/cart")
            try:
                wait.until(_cart_contains_product)
                return True
            except Exception:
                return False
