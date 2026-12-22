"""화면을 기준 이미지와 비교하는 시각적 회귀 테스트.

기준 이미지는 정상 계정(standard_user)의 화면이다.
운영체제마다 글꼴이 다르게 그려지므로 기준 이미지도 운영체제별로 따로 둔다.
"""
import os
import sys
from pathlib import Path

import pytest
from selenium.webdriver.support.ui import WebDriverWait

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutCompletePage, CheckoutInfoPage, CheckoutOverviewPage
from tests.visual.compare import compare_images

BASELINE_DIR = Path(__file__).parent / "baseline" / sys.platform
REPORT_DIR = Path("reports/visual")

# 정상 화면끼리는 차이가 0픽셀이고, 가장 작은 깨짐(기울어진 메뉴 아이콘)도 수백 픽셀이다.
# 비율(%)로 정하면 화면이 클수록 작은 깨짐을 놓치므로 픽셀 수로 정한다.
MAX_CHANGED_PIXELS = 100

# 푸터에는 해마다 바뀌는 연도가 있어 가린다. 움직임과 깜빡이는 커서도 끈다.
STABLE_CSS = """
.footer { visibility: hidden !important; }
* { animation: none !important; transition: none !important; caret-color: transparent !important; }
"""


def open_list(driver, inventory):
    inventory.find(inventory.LIST)


def open_detail(driver, inventory):
    inventory.open_detail(0)


def open_cart(driver, inventory):
    inventory.add_items_to_cart(2)
    inventory.go_to_cart()
    CartPage(driver).get_cart_item_names()


def open_checkout_info(driver, inventory):
    open_cart(driver, inventory)
    CartPage(driver).go_to_checkout()
    info = CheckoutInfoPage(driver)
    info.find(info.FIRST_NAME)


def open_checkout_overview(driver, inventory):
    open_checkout_info(driver, inventory)
    info = CheckoutInfoPage(driver)
    info.fill("Jude", "Test", "12345")
    info.click_continue()
    CheckoutOverviewPage(driver).get_total()


def open_checkout_complete(driver, inventory):
    open_checkout_overview(driver, inventory)
    CheckoutOverviewPage(driver).finish()
    CheckoutCompletePage(driver).get_header()


SCREENS = {
    "list": open_list,
    "detail": open_detail,
    "cart": open_cart,
    "checkout-info": open_checkout_info,
    "checkout-overview": open_checkout_overview,
    "checkout-complete": open_checkout_complete,
}


def take_stable_screenshot(driver, path):
    driver.execute_script(
        "const s = document.createElement('style'); s.textContent = arguments[0]; document.head.append(s);",
        STABLE_CSS,
    )
    # 이미지와 글꼴을 다 불러온 뒤에 찍는다.
    WebDriverWait(driver, 10).until(lambda d: d.execute_script(
        "return document.fonts.status === 'loaded'"
        " && [...document.images].every(img => img.complete && img.naturalWidth > 0)"
    ))
    path.parent.mkdir(parents=True, exist_ok=True)
    driver.save_screenshot(str(path))


@pytest.mark.parametrize("screen", SCREENS)
def test_screen_matches_baseline(driver, inventory, sauce_user, request, screen):
    baseline = BASELINE_DIR / f"{screen}.png"
    updating = request.config.getoption("--update-baseline")
    if updating and sauce_user != "standard_user":
        pytest.fail("기준 이미지는 정상 계정(standard_user)으로만 만들 수 있음")
    if not updating and not baseline.exists():
        message = f"{sys.platform}용 기준 이미지가 없음. --update-baseline으로 먼저 만들어야 함"
        # CI에서 건너뛰면 비교를 안 하고도 통과한 것처럼 보이므로 실패로 처리한다.
        pytest.fail(message) if os.getenv("CI") else pytest.skip(message)

    driver.set_window_size(1280, 1250)
    SCREENS[screen](driver, inventory)

    if updating:
        take_stable_screenshot(driver, baseline)
        return

    actual = REPORT_DIR / f"{screen}-actual.png"
    diff = REPORT_DIR / f"{screen}-diff.png"
    take_stable_screenshot(driver, actual)
    changed = compare_images(baseline, actual, diff)
    assert changed <= MAX_CHANGED_PIXELS, f"화면이 기준과 {changed}픽셀 다름. 바뀐 부분: {diff}"
