import time

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

# 상품 목록이 나올 때까지 허용하는 시간(초).
# 재 보니 정상 계정은 1초 안팎, performance_glitch_user는 5초 이상이라 그 사이로 정했다.
MAX_SECONDS = 3


def measure(driver, action, is_done):
    """action을 하고 is_done이 될 때까지 걸린 시간(초)을 잰다.

    WebDriverWait은 기본으로 0.5초마다 확인해서 그만큼 오차가 생긴다. 시간을 잴 때는 0.05초마다 확인한다.
    제한 시간(10초)은 기준보다 넉넉하게 둬서, 느릴 때 "시간 초과"가 아니라 실제로 걸린 시간을 알 수 있게 한다.
    """
    start = time.perf_counter()
    action()
    WebDriverWait(driver, 10, poll_frequency=0.05).until(is_done)
    return time.perf_counter() - start


def check_speed(seconds, name, record_property):
    record_property("seconds", round(seconds, 2))  # 통과해도 junit.xml에 시간이 남는다
    assert seconds < MAX_SECONDS, f"{name}: {seconds:.1f}초 걸림 (기준 {MAX_SECONDS}초)"


list_is_visible = EC.visibility_of_element_located(InventoryPage.LIST)


def test_login_speed(driver, sauce_user, record_property):
    page = LoginPage(driver)
    page.open()
    page.enter_username(sauce_user)
    page.enter_password("secret_sauce")

    seconds = measure(driver, page.click_login, list_is_visible)

    check_speed(seconds, "로그인 후 상품 목록", record_property)


def test_sort_speed(driver, inventory, record_property):
    last_name = inventory.get_product_names()[-1]

    # 역순으로 정렬하면 맨 뒤에 있던 상품이 맨 앞으로 온다.
    seconds = measure(driver, lambda: inventory.sort_by("za"),
                      lambda d: inventory.get_product_names()[0] == last_name)

    check_speed(seconds, "정렬", record_property)


def test_back_to_list_from_detail_speed(driver, inventory, record_property):
    inventory.open_detail(0)

    seconds = measure(driver, inventory.click_back_to_products, list_is_visible)

    check_speed(seconds, "상세 화면에서 목록으로", record_property)


def test_back_to_list_from_cart_speed(driver, inventory, record_property):
    inventory.go_to_cart()

    seconds = measure(driver, CartPage(driver).click_continue_shopping, list_is_visible)

    check_speed(seconds, "장바구니에서 목록으로", record_property)
