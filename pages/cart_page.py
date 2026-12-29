from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    CART_LIST = (By.CLASS_NAME, "cart_list")
    CART_ITEM = (By.CLASS_NAME, "cart_item")
    REMOVE_BUTTON = (By.CLASS_NAME, "cart_button")
    ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
    CHECKOUT_BUTTON = (By.ID, "checkout")
    CONTINUE_SHOPPING = (By.ID, "continue-shopping")

    def get_cart_items(self):
        return self.driver.find_elements(*self.CART_ITEM)

    def remove_first_item(self):
        # 장바구니 화면이 다 그려져서 제거 버튼을 누를 수 있을 때까지 기다린다.
        button = self.find_clickable(self.REMOVE_BUTTON)
        before = self.count_now(self.CART_ITEM)
        button.click()
        # 장바구니 상품 수가 줄어들 때까지 기다린다.
        # 암묵적 대기가 없으므로 줄어드는 순간 바로 끝난다.
        self.wait.until(lambda d: self.count_now(self.CART_ITEM) < before)

    def get_cart_item_names(self):
        # 주소가 먼저 바뀌고 화면은 조금 뒤에 그려지므로, 목록이 보일 때까지 기다린 다음 읽는다.
        self.find(self.CART_LIST)
        return [el.text for el in self.driver.find_elements(*self.ITEM_NAME)]

    def click_continue_shopping(self):
        self.find_clickable(self.CONTINUE_SHOPPING).click()

    def go_to_checkout(self):
        self.find_clickable(self.CHECKOUT_BUTTON).click()
