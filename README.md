# 🧪 QA Automation Project

Selenium·Pytest로 만든 **웹 UI 자동화 테스트**와 requests로 만든 **API 자동화 테스트**를 GitHub Actions에서 **스모크 / 회귀**로 나눠 실행합니다.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Selenium](https://img.shields.io/badge/Selenium-4.x-green)
![Pytest](https://img.shields.io/badge/Pytest-9.x-yellow)
![requests](https://img.shields.io/badge/requests-API_test-orange)
![CI](https://github.com/judeinit/qa-automation-project/actions/workflows/test.yml/badge.svg)

---

## 🛠 기술 스택

| 분류 | 기술 |
|------|------|
| 언어 | Python 3.11 |
| UI 자동화 | Selenium, Pytest |
| API 자동화 | requests, Pytest |
| CI | GitHub Actions (스모크 / 회귀 분리, 매일 자동 실행) |
| 리포트 | pytest-html, 실패 시 스크린샷·HTML 자동 저장 |
| 디자인 패턴 | Page Object Model (UI), API Client (API) |

---

## 📁 프로젝트 구조

```
qa-automation-project/
├── .github/workflows/test.yml   # CI: push=스모크, 매일=회귀
├── api/
│   ├── booking_client.py        # API 호출을 감싼 클라이언트
│   └── test_data.py             # 테스트용 예약 데이터
├── pages/                       # Page Object Model
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   └── checkout_page.py         # 배송 정보 → 주문 확인 → 주문 완료
├── tests/
│   ├── api/                     # API 테스트
│   │   ├── conftest.py          # 클라이언트·토큰·테스트 예약 픽스처
│   │   ├── test_auth.py
│   │   └── test_booking.py
│   ├── test_login.py            # UI: 로그인
│   ├── test_inventory_cart.py   # UI: 상품 목록·장바구니
│   ├── test_catalog.py          # UI: 이미지·정렬·담기·상세 링크
│   ├── test_checkout.py         # UI: 결제 흐름
│   ├── visual/                  # UI: 스크린샷 비교, 기준 이미지
│   └── conftest.py              # 로그인 픽스처 (계정 선택)
├── scripts/failed_tests.py      # CI 결과(JUnit XML)에서 실패한 테스트 목록 추출
├── conftest.py                  # 드라이버 픽스처, 실패 시 스크린샷 저장
├── pytest.ini                   # smoke 마커 등록
└── requirements.txt
```

---

## 🚦 스모크 / 회귀 테스트

[토스 QA 플랫폼 팀 글](https://judeinit.github.io/posts/toss-qa-platform/)에서 배운 "스모크 → 회귀" 구조를 적용했습니다.

| 구분 | 언제 | 무엇을 | 테스트 수 |
|---|---|---|---|
| **스모크** | push, PR마다 | 핵심 기능만 빠르게 (`@pytest.mark.smoke`) | 6개 |
| **회귀** | 매일 예약 실행(오전 9시 17분 KST 예약), 수동 실행 | 전체 테스트 | 43개 |

스모크 테스트: 토큰 발급, 예약 목록 조회, 예약 생성 (API) / 로그인 성공, 상품 목록 표시, 결제 완료 (UI)

> GitHub Actions 예약 실행은 서버 사정에 따라 늦어집니다. 실측으로는 매일 오후 2~3시쯤 실행됐습니다.

### 🔔 회귀 실패 알림

예약 실행은 언제 돌지 모르기 때문에, 결과를 직접 보러 가지 않아도 되게 했습니다.

- 회귀가 **실패하면** `regression-failure` 라벨을 붙인 **GitHub 이슈를 자동으로 생성**합니다. 실패한 테스트 목록, 실행 기록 링크, 리포트 위치가 들어갑니다.
- 이미 열린 실패 이슈가 있으면 새로 만들지 않고 **댓글로 이어 붙입니다** (같은 장애로 이슈가 쌓이지 않게).
- 회귀가 **다시 통과하면** 열린 실패 이슈를 **자동으로 닫습니다**.
- 수동 실행 시 `booker_base_url`에 잘못된 주소를 넣으면 실패 알림을 시험해 볼 수 있습니다.

---

## ✅ 테스트 시나리오

### 🌐 API 테스트 — [Restful Booker](https://restful-booker.herokuapp.com) (호텔 예약 API)

| 테스트 | 내용 | 스모크 |
|---|---|:-:|
| test_create_token_success | 토큰 발급 | ✅ |
| test_create_token_wrong_password | 잘못된 비밀번호면 토큰 없이 실패 사유 반환 | |
| test_get_booking_ids | 예약 목록 조회 | ✅ |
| test_create_booking | 예약 생성, 응답 값이 보낸 값과 같은지 | ✅ |
| test_get_booking | 예약 상세 조회 | |
| test_update_booking | 예약 전체 수정 후 조회해도 바뀐 값인지 | |
| test_partial_update_booking | 일부 수정 시 나머지 값은 그대로인지 | |
| test_update_without_token_is_forbidden | 토큰 없이 수정하면 403 | |
| test_delete_booking | 삭제 후 조회하면 404 | |
| test_create_booking_with_various_names | 한글, 따옴표, 50자 이름으로 예약 생성 | |

### 🔐 UI 테스트 — [Sauce Demo](https://www.saucedemo.com)

| 테스트 | 내용 | 스모크 |
|---|---|:-:|
| test_login_success | 정상 로그인 | ✅ |
| test_login_wrong_password | 잘못된 비밀번호 오류 메시지 | |
| test_login_empty_username | 아이디 미입력 오류 메시지 | |
| test_product_count | 상품 6개 표시 | ✅ |
| test_add_to_cart | 장바구니 담기 | |
| test_remove_from_cart | 장바구니에서 빼기 | |
| test_product_images_are_different | 상품마다 다른 이미지 표시 | |
| test_sort_by_name / test_sort_by_price | 이름·가격 정렬 4가지 | |
| test_every_product_can_be_added | 모든 상품을 담을 수 있는지 | |
| test_remove_from_product_list | 상품 목록에서 바로 빼기 | |
| test_product_link_opens_same_product | 상품 이름을 누르면 같은 상품 상세가 열리는지 | |
| test_product_detail_matches_list | 상세 화면의 설명·가격이 목록과 같은지 | |
| test_checkout_form_keeps_typed_values | 배송 정보에 입력한 값이 그대로 들어가는지 | |
| test_checkout_complete | 로그인 → 담기 → 배송 정보 → 주문 완료 (E2E) | ✅ |
| test_checkout_required_fields | 이름·성·우편번호를 하나씩 비웠을 때 오류 메시지 (3건) | |
| test_checkout_total_price | 상품 1·3·6개일 때 합계 + 세금 = 총액 (3건) | |
| test_checkout_cancel_keeps_cart | 결제를 취소해도 장바구니 유지 | |
| test_checkout_with_empty_cart_is_blocked | 빈 장바구니 결제 차단 — **알려진 문제(xfail)**: 현재 $0 주문이 완료됨 | |
| test_screen_matches_baseline | 화면 6개를 기준 이미지와 픽셀 단위로 비교 | |

#### 테스트가 버그를 잡는지 확인하기

Sauce Demo는 버그를 일부러 넣어 둔 계정을 제공합니다. 같은 UI 테스트 31개를 계정만 바꿔 돌린 결과입니다.

| 계정 | 통과 | 실패 | xfail |
|---|:-:|:-:|:-:|
| standard_user | 30 | 0 | 1 |
| problem_user | 10 | 20 | 1 |
| error_user | 16 | 14 | 1 |
| visual_user | 21 | 9 | 1 |

#### 화면 비교 기준 이미지

- 글꼴이 운영체제마다 다르게 그려져서, 저장소에는 CI(리눅스)에서 만든 기준 이미지만 둡니다. 다른 환경에서는 `python -m pytest tests/visual --headless --update-baseline`으로 먼저 만들어야 하며, 없으면 건너뜁니다.
- 화면을 의도적으로 바꿨다면 Actions의 "화면 비교 기준 이미지 만들기"를 실행하고, 결과를 눈으로 확인한 뒤 `tests/visual/baseline/linux/`에 커밋합니다.
- 실패하면 달라진 곳을 표시한 이미지가 리포트의 `visual/` 폴더에 남습니다.

---

## ⚙️ 설치 및 실행

```bash
pip install -r requirements.txt

# 스모크 테스트만
python -m pytest -m smoke -v

# 전체(회귀) 테스트
python -m pytest -v

# API 테스트만
python -m pytest tests/api -v

# 버그가 있는 계정으로 UI 테스트 (실패하는 것이 정상)
python -m pytest tests --ignore=tests/api -v --sauce-user problem_user

# 헤드리스 모드 (CI 환경)
python -m pytest -v --headless

# 브라우저 창 유지 (디버깅용)
python -m pytest -v --keep-open
```

---

## 💡 주요 구현 내용

- **Page Object Model / API Client**: 테스트 코드가 화면 요소나 URL을 직접 다루지 않도록 분리
- **pytest fixture**: 테스트용 예약을 만들고 테스트가 끝나면 지우는 정리(teardown)까지 자동화
- **smoke 마커 + CI 분기**: push마다 빠른 확인, 매일 전체 회귀
- **실패 증거 자동 저장**: 실패한 순간의 스크린샷과 HTML을 CI 아티팩트로 저장
- **브라우저 콘솔 오류 기록**: 실패하면 화면에 보이지 않는 자바스크립트 오류까지 결과에 표시
- **회귀 실패 알림**: 실패하면 GitHub 이슈 자동 생성, 다시 통과하면 자동 닫기
- 정상·실패·경계값(한글, 특수문자, 긴 이름) 케이스 포함

## 📝 관련 글

- [스크린샷을 비교하는 시각적 회귀 테스트](https://judeinit.github.io/posts/visual-regression-test/)
- [버그투성이 계정에서도 내 테스트는 전부 통과했다](https://judeinit.github.io/posts/problem-user-test/)
- [결제 흐름 E2E 테스트를 만들다가 0달러 주문을 발견했다](https://judeinit.github.io/posts/checkout-e2e-test/)
- [실패하면 GitHub 이슈가 알아서 생기게 만들기](https://judeinit.github.io/posts/regression-failure-issue/)
- [한 번도 안 돌던 CI를 켰더니 테스트가 깨졌다 — 실패 스크린샷으로 원인 찾기](https://judeinit.github.io/posts/ci-failed-cart-test/)
