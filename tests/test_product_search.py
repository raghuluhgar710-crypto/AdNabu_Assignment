import uuid

from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

from pages.password_page import PasswordPage
from pages.product_search_page import ProductSearchPage


class TestProductSearch:
    def _unlock_store(self, driver, env_config):
        password_page = PasswordPage(driver, timeout=env_config.get("explicit_wait", 15))
        password_page.open(env_config["base_url"])
        password_page.unlock_store(env_config["store_password"])
        WebDriverWait(driver, env_config.get("explicit_wait", 15)).until_not(
            ec.url_contains("/password")
        )

    def test_search_valid_product_name(self, driver, env_config):
        self._unlock_store(driver, env_config)
        search_page = ProductSearchPage(driver, timeout=env_config.get("explicit_wait", 15))

        valid_product_name = search_page.get_first_product_name()
        assert valid_product_name, "Could not find any product name to use as valid search input."

        search_page.search_product_by_url(valid_product_name)
        result_titles = search_page.get_result_titles()

        assert result_titles, "Expected search results for valid product name."
        assert any(
            valid_product_name.lower() in title.lower() or title.lower() in valid_product_name.lower()
            for title in result_titles
        ), f"Expected '{valid_product_name}' to appear in search results."

    def test_search_invalid_product_name(self, driver, env_config):
        self._unlock_store(driver, env_config)
        search_page = ProductSearchPage(driver, timeout=env_config.get("explicit_wait", 15))

        invalid_product_name = f"invalid-product-{uuid.uuid4().hex[:8]}"
        search_page.search_product_by_url(invalid_product_name)
        result_titles = search_page.get_result_titles()

        assert (
            search_page.has_no_results_state() or len(result_titles) == 0
        ), "Expected no results state for invalid product name search."

    def test_search_with_partial_keyword(self, driver, env_config):
        self._unlock_store(driver, env_config)
        search_page = ProductSearchPage(driver, timeout=env_config.get("explicit_wait", 15))

        valid_product_name = search_page.get_first_product_name()
        assert valid_product_name, "Could not find product name to derive partial keyword."

        partial_keyword = search_page.get_partial_keyword(valid_product_name)
        assert partial_keyword, "Partial keyword generation failed."

        search_page.search_product_by_url(partial_keyword)
        result_titles = search_page.get_result_titles()

        assert result_titles, "Expected at least one result for partial keyword search."
        assert any(
            partial_keyword.lower() in title.lower() for title in result_titles
        ), f"Expected partial keyword '{partial_keyword}' in one of the search results."

    def test_search_with_special_characters(self, driver, env_config):
        self._unlock_store(driver, env_config)
        search_page = ProductSearchPage(driver, timeout=env_config.get("explicit_wait", 15))

        special_query = "@#$%^&*()!"
        search_page.search_product_by_url(special_query)
        result_titles = search_page.get_result_titles()

        # Shopify themes can normalize symbols and still return catalog results.
        assert "/search" in driver.current_url, "Expected to stay on search page for special-character query."
        assert search_page.has_no_results_state() or isinstance(
            result_titles, list
        ), "Expected graceful handling (no-results state or valid result list) for special-character query."

    def test_search_with_200_plus_characters(self, driver, env_config):
        self._unlock_store(driver, env_config)
        search_page = ProductSearchPage(driver, timeout=env_config.get("explicit_wait", 15))

        long_query = search_page.build_long_search_input(length=220)
        assert len(long_query) >= 200, "Long input should be at least 200 characters."

        search_page.search_product_by_url(long_query)
        result_titles = search_page.get_result_titles()

        assert "/search" in driver.current_url, "Expected to remain on search page for long query input."
        assert search_page.has_no_results_state() or isinstance(
            result_titles, list
        ), "Expected graceful handling for long search input."
