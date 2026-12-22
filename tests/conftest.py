import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


@pytest.fixture
def sauce_user(request):
    """UI 테스트에 쓸 계정. --sauce-user 옵션으로 바꾼다."""
    return request.config.getoption("--sauce-user")


@pytest.fixture
def inventory(driver, sauce_user):
    """로그인해서 상품 목록 화면까지 간다."""
    page = LoginPage(driver)
    page.open()
    page.enter_username(sauce_user)
    page.enter_password("secret_sauce")
    page.click_login()
    return InventoryPage(driver)
