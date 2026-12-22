from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


def to_money(text):
    """'Item total: $39.98' 같은 문구에서 금액만 꺼낸다.

    float은 0.1 + 0.2 같은 계산에서 오차가 생기므로 금액은 Decimal로 다룬다.
    """
    return Decimal(text.split("$")[1])


class CheckoutInfoPage(BasePage):
    """결제 1단계: 배송 정보 입력"""

    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    CANCEL_BUTTON = (By.ID, "cancel")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    def fill(self, first_name, last_name, postal_code):
        self.find(self.FIRST_NAME).send_keys(first_name)
        self.find(self.LAST_NAME).send_keys(last_name)
        self.find(self.POSTAL_CODE).send_keys(postal_code)

    def get_values(self):
        """입력칸에 실제로 들어간 값"""
        fields = (self.FIRST_NAME, self.LAST_NAME, self.POSTAL_CODE)
        return tuple(self.find(field).get_attribute("value") for field in fields)

    def click_continue(self):
        self.find_clickable(self.CONTINUE_BUTTON).click()

    def cancel(self):
        self.find_clickable(self.CANCEL_BUTTON).click()

    def get_error_message(self):
        return self.find(self.ERROR_MESSAGE).text


class CheckoutOverviewPage(BasePage):
    """결제 2단계: 주문 내용과 금액 확인"""

    ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
    ITEM_PRICE = (By.CLASS_NAME, "inventory_item_price")
    SUBTOTAL = (By.CLASS_NAME, "summary_subtotal_label")
    TAX = (By.CLASS_NAME, "summary_tax_label")
    TOTAL = (By.CLASS_NAME, "summary_total_label")
    FINISH_BUTTON = (By.ID, "finish")

    def get_item_names(self):
        return [el.text for el in self.find_all(self.ITEM_NAME)]

    def get_item_prices(self):
        return [to_money(el.text) for el in self.find_all(self.ITEM_PRICE)]

    def get_subtotal(self):
        return to_money(self.find(self.SUBTOTAL).text)

    def get_tax(self):
        return to_money(self.find(self.TAX).text)

    def get_total(self):
        return to_money(self.find(self.TOTAL).text)

    def finish(self):
        self.find_clickable(self.FINISH_BUTTON).click()


class CheckoutCompletePage(BasePage):
    """결제 3단계: 주문 완료"""

    HEADER = (By.CLASS_NAME, "complete-header")

    def wait_until_open(self):
        self.wait.until(EC.url_contains("checkout-complete"))

    def get_header(self):
        return self.find(self.HEADER).text
