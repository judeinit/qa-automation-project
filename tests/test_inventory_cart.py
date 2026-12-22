import pytest
from pages.cart_page import CartPage


# 상품 목록이 6개인지 확인
@pytest.mark.smoke
def test_product_count(driver, inventory):
    products = inventory.get_product_names()
    assert len(products) == 6, f"상품이 6개여야 하는데 {len(products)}개임"

# 장바구니에 상품 추가 확인
def test_add_to_cart(driver, inventory):
    inventory.add_first_item_to_cart()
    count = inventory.get_cart_count()
    assert count == "1", "장바구니에 1개가 담겨야 함"

# 장바구니에서 상품 제거 확인
def test_remove_from_cart(driver, inventory):
    inventory.add_first_item_to_cart()
    inventory.go_to_cart()
    cart = CartPage(driver)
    cart.remove_first_item()
    items = cart.get_cart_items()
    assert len(items) == 0, "장바구니가 비어있어야 함"
