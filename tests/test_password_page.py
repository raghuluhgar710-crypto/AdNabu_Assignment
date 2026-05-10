from pages.password_page import PasswordPage


class TestPasswordPage:
    def test_unlock_store_with_valid_password(self, driver, env_config):
        password_page = PasswordPage(driver, timeout=env_config.get("explicit_wait", 15))
        password_page.open(env_config["base_url"])
        password_page.unlock_store(env_config["store_password"])

        assert not password_page.has_error_message(), "No validation error should be shown for valid password."
        assert "/password" not in driver.current_url, "Store should unlock and navigate away from password page."

    def test_store_shows_error_for_invalid_password(self, driver, env_config, test_data):
        password_page = PasswordPage(driver, timeout=env_config.get("explicit_wait", 15))
        password_page.open(env_config["base_url"])
        password_page.unlock_store(test_data["invalid_password"])

        assert (
            password_page.has_error_message() or "/password" in driver.current_url
        ), "Store should stay protected for invalid password."
