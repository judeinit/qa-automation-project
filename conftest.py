import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

def pytest_addoption(parser):
    parser.addoption("--keep-open", action="store_true", default=False)
    parser.addoption("--headless", action="store_true", default=False)
    parser.addoption("--update-baseline", action="store_true", default=False,
                     help="화면 비교 테스트의 기준 이미지를 새로 만든다")
    # Sauce Demo는 버그를 일부러 넣어 둔 계정을 함께 제공한다 (예: problem_user).
    parser.addoption("--sauce-user", default="standard_user", help="UI 테스트에 쓸 Sauce Demo 계정")

@pytest.fixture
def driver(request):
    options = Options()
    # 연습 사이트의 공개 비밀번호로 로그인하면 Chrome이 "비밀번호 유출" 경고 창을 띄워
    # 클릭을 막을 수 있으므로, 테스트 브라우저에서는 비밀번호 관리 기능을 끈다.
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    options.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    options.add_argument("--disable-features=PasswordLeakDetection,PasswordManagerOnboarding")
    if request.config.getoption("--headless"):
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    
    driver = webdriver.Chrome(options=options)
    # 암묵적 대기는 쓰지 않는다. 기다리기는 pages/base_page.py의 명시적 대기로 한다.
    yield driver
    
    keep_open = request.config.getoption("--keep-open")
    if not keep_open:
        driver.quit()

# 정상 계정에서도 늘 나오는 콘솔 메시지. 실패 원인과 상관없으므로 뺀다.
CONSOLE_NOISE = ("Failed to load resource", "Permissions policy violation")


def get_console_errors(driver):
    messages = [
        entry["message"].splitlines()[0] for entry in driver.get_log("browser")
        if entry["level"] == "SEVERE" and not any(noise in entry["message"] for noise in CONSOLE_NOISE)
    ]
    return list(dict.fromkeys(messages))  # 같은 오류는 한 번만


# 테스트가 실패하면 스크린샷과 페이지 HTML을 reports/ 폴더에 남긴다.
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        driver = item.funcargs.get("driver")
        if driver is not None:
            import os
            os.makedirs("reports", exist_ok=True)
            driver.save_screenshot(f"reports/{item.name}.png")
            with open(f"reports/{item.name}.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            # 화면만 봐서는 모르는 자바스크립트 오류를 실패 메시지 아래에 함께 보여 준다.
            errors = get_console_errors(driver)
            if errors:
                report.sections.append(("브라우저 콘솔 오류", "\n".join(errors)))
