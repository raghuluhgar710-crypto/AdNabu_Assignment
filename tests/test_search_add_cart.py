from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

from pages.password_page import PasswordPage
from pages.search_add_cart_page import SearchAddCartPage


class TestSearchAddCart:
    def _unlock_store(self, driver, env_config):
        password_page = PasswordPage(driver, timeout=env_config.get("explicit_wait", 15))
        password_page.open(env_config["base_url"])
        password_page.unlock_store(env_config["store_password"])
        WebDriverWait(driver, env_config.get("explicit_wait", 15)).until_not(
            ec.url_contains("/password")
        )

    def test_add_to_cart(self, driver, env_config):
        self._unlock_store(driver, env_config)
        timeout = env_config.get("explicit_wait", 15)
        flow = SearchAddCartPage(driver, timeout=timeout)

        # Use a known in-catalog keyword (e.g. Shopify demo "snowboard" products) instead of
        # the first homepage product, which may be out of stock.
        search_query = "snowboard"
        flow.search_add_first_result_to_cart(search_query)

        assert "/products/" in driver.current_url, "Expected to be on a product page after opening a search result."
        assert flow.is_product_in_cart(
            search_query, wait_seconds=timeout
        ), f"Expected cart to list the added product (matching '{search_query}')."
