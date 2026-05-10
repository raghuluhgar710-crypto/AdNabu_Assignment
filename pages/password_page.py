from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class PasswordPage(BasePage):
    password_inputs = [
        (By.ID, "password"),
        (By.ID, "Password"),
        (By.NAME, "password"),
        (By.CSS_SELECTOR, "input[type='password']"),
    ]
    enter_buttons = [
        (By.CSS_SELECTOR, "button[type='submit']"),
        (By.XPATH, "//button[contains(., 'Enter')]"),
        (By.XPATH, "//input[@type='submit']"),
    ]
    page_title = (By.CSS_SELECTOR, "h1")
    error_message = (By.CSS_SELECTOR, ".errors, .form__message, [role='alert'], .password-form__error")

    def open(self, url: str):
        self.open_url(url)

    def unlock_store(self, password: str):
        self.type_text_first(self.password_inputs, password)
        self.click_first(self.enter_buttons)

    def get_title_text(self) -> str:
        return self.get_text(self.page_title)

    def has_error_message(self) -> bool:
        return self.is_visible(self.error_message)
