from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class InventoryPage(BasePage):
    ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
    ADD_BUTTON = (By.CLASS_NAME, "btn_inventory")
    ADD_TO_CART_BUTTON = (By.CSS_SELECTOR, "button[data-test^='add-to-cart']")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")

    def get_product_names(self):
        return [item.text for item in self.find_all(self.ITEM_NAME)]

    def add_first_item_to_cart(self):
        self.find_clickable(self.ADD_BUTTON).click()

    def add_items_to_cart(self, count):
        """앞에서부터 count개를 담고, 담은 상품 이름을 돌려준다."""
        names = self.get_product_names()[:count]
        for expected in range(1, count + 1):
            # 담은 상품의 버튼은 Remove로 바뀌므로, 남은 Add to cart 버튼 중 첫 번째를 누른다.
            self.find_clickable(self.ADD_TO_CART_BUTTON).click()
            self.wait.until(lambda d: self.get_cart_count() == str(expected))
        return names

    def get_cart_count(self):
        return self.find(self.CART_BADGE).text

    def go_to_cart(self):
        self.find_clickable(self.CART_LINK).click()
