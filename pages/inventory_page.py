from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class InventoryPage(BasePage):
    ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
    ITEM = (By.CLASS_NAME, "inventory_item")
    ITEM_PRICE = (By.CLASS_NAME, "inventory_item_price")
    ITEM_IMAGE = (By.CSS_SELECTOR, "img.inventory_item_img")
    ITEM_BUTTON = (By.TAG_NAME, "button")
    SORT = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    DETAIL_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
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

    def get_product_prices(self):
        return [Decimal(el.text.replace("$", "")) for el in self.find_all(self.ITEM_PRICE)]

    def get_image_urls(self):
        return [el.get_attribute("src") for el in self.find_all(self.ITEM_IMAGE)]

    def sort_by(self, value):
        """az, za(이름) / lohi, hilo(가격)"""
        Select(self.find(self.SORT)).select_by_value(value)

    def click_item_button(self, index):
        """index번째 상품의 버튼(Add to cart / Remove)을 누르고, 누른 뒤의 버튼 문구를 돌려준다."""
        self.find_all(self.ITEM)[index].find_element(*self.ITEM_BUTTON).click()
        return self.find_all(self.ITEM)[index].find_element(*self.ITEM_BUTTON).text

    def open_detail(self, index):
        """index번째 상품 이름을 눌러 상세 화면으로 가서, 거기 나온 상품 이름을 돌려준다."""
        self.find_all(self.ITEM_NAME)[index].click()
        self.wait.until(EC.url_contains("inventory-item.html"))
        return self.find(self.DETAIL_NAME).text

    def back_to_list(self):
        self.driver.back()
        self.wait.until(EC.url_contains("inventory.html"))
