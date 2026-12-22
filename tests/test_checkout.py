from decimal import ROUND_HALF_UP, Decimal

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutCompletePage, CheckoutInfoPage, CheckoutOverviewPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

# 사이트에 세율이 적혀 있지 않아, 화면에 나온 금액에서 역산한 값이다.
TAX_RATE = Decimal("0.08")


@pytest.fixture
def inventory(driver):
    """로그인해서 상품 목록 화면까지 간다."""
    page = LoginPage(driver)
    page.open()
    page.enter_username("standard_user")
    page.enter_password("secret_sauce")
    page.click_login()
    return InventoryPage(driver)


def start_checkout(inventory, item_count):
    """상품을 담고 배송 정보 입력 화면까지 간다. 담은 상품 이름을 돌려준다."""
    names = inventory.add_items_to_cart(item_count)
    inventory.go_to_cart()
    CartPage(inventory.driver).go_to_checkout()
    return names


# 로그인부터 주문 완료까지 전체 흐름
@pytest.mark.smoke
def test_checkout_complete(driver, inventory):
    names = start_checkout(inventory, item_count=2)

    info = CheckoutInfoPage(driver)
    info.fill("Jude", "Test", "12345")
    info.click_continue()

    overview = CheckoutOverviewPage(driver)
    assert overview.get_item_names() == names, "담은 상품과 주문 확인 화면의 상품이 같아야 함"
    overview.finish()

    complete = CheckoutCompletePage(driver)
    complete.wait_until_open()
    assert complete.get_header() == "Thank you for your order!"
    assert inventory.count_now(inventory.CART_BADGE) == 0, "주문이 끝나면 장바구니가 비어야 함"


# 필수 정보를 하나씩 비웠을 때
@pytest.mark.parametrize(
    "first_name, last_name, postal_code, expected",
    [
        ("", "Test", "12345", "First Name is required"),
        ("Jude", "", "12345", "Last Name is required"),
        ("Jude", "Test", "", "Postal Code is required"),
    ],
    ids=["no-first-name", "no-last-name", "no-postal-code"],
)
def test_checkout_required_fields(driver, inventory, first_name, last_name, postal_code, expected):
    start_checkout(inventory, item_count=1)

    info = CheckoutInfoPage(driver)
    info.fill(first_name, last_name, postal_code)
    info.click_continue()

    assert expected in info.get_error_message()
    assert "checkout-step-one" in driver.current_url, "다음 단계로 넘어가면 안 됨"


# 상품 합계, 세금, 총액이 맞는지 직접 계산해서 비교
@pytest.mark.parametrize("item_count", [1, 3, 6])
def test_checkout_total_price(driver, inventory, item_count):
    start_checkout(inventory, item_count)

    info = CheckoutInfoPage(driver)
    info.fill("Jude", "Test", "12345")
    info.click_continue()

    overview = CheckoutOverviewPage(driver)
    prices = overview.get_item_prices()
    expected_tax = (sum(prices) * TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    assert len(prices) == item_count
    assert overview.get_subtotal() == sum(prices), "상품 합계가 각 가격의 합과 같아야 함"
    assert overview.get_tax() == expected_tax, "세금은 상품 합계의 8%여야 함"
    assert overview.get_total() == sum(prices) + expected_tax, "총액은 상품 합계 + 세금이어야 함"


# 정보 입력 중 취소하면 장바구니로 돌아가고 상품은 그대로
def test_checkout_cancel_keeps_cart(driver, inventory):
    names = start_checkout(inventory, item_count=2)

    CheckoutInfoPage(driver).cancel()

    cart = CartPage(driver)
    cart.wait.until(EC.url_contains("cart.html"))
    assert cart.get_cart_item_names() == names, "취소해도 담은 상품이 남아 있어야 함"


# 빈 장바구니로는 결제할 수 없어야 한다고 보고 만든 테스트.
# 지금 사이트는 막지 않으므로 "알려진 문제"로 표시해 둔다.
# strict=True라서 사이트가 고쳐지면 이 테스트가 실패하고, 그때 표시를 지우면 된다.
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="빈 장바구니로도 결제 단계에 들어갈 수 있음")
def test_checkout_with_empty_cart_is_blocked(driver, inventory):
    start_checkout(inventory, item_count=0)

    try:
        WebDriverWait(driver, 3).until(EC.url_contains("checkout-step-one"))
        entered_checkout = True
    except TimeoutException:
        entered_checkout = False

    assert not entered_checkout, "상품이 없으면 결제 단계로 넘어가면 안 됨"
