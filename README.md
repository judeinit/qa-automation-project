# QA Automation Project

![CI](https://github.com/judeinit/qa-automation-project/actions/workflows/test.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![Selenium](https://img.shields.io/badge/Selenium-4.x-green)
![Pytest](https://img.shields.io/badge/Pytest-9.x-yellow)
![requests](https://img.shields.io/badge/requests-API_test-orange)

쇼핑몰 화면(UI)과 예약 API를 자동으로 테스트하는 프로젝트입니다. push할 때는 핵심 기능만, 매일 한 번은 전체를 GitHub Actions에서 실행합니다.

## 테스트 범위

| 대상 | 영역 | 확인하는 것 | 개수 |
|---|---|---|--:|
| UI · [Sauce Demo](https://www.saucedemo.com) | 로그인 | 정상 로그인, 오류 메시지 | 3 |
| | 상품·장바구니 | 이미지, 정렬, 담기·빼기, 상세 화면 | 12 |
| | 결제 | 주문 완료(E2E), 필수 입력, 금액 계산, 취소 | 10 |
| | 화면 비교 | 화면 6개를 기준 이미지와 픽셀 단위로 비교 | 6 |
| | 속도 | 상품 목록이 3초 안에 나오는지 | 4 |
| API · [Restful Booker](https://restful-booker.herokuapp.com) | 인증·예약 | 토큰, 예약 생성·조회·수정·삭제, 권한, 한글·특수문자 | 12 |
| **합계** | | | **47** |

알려진 문제 1건은 `xfail`로 표시했습니다. 장바구니가 비어 있어도 $0 주문이 완료됩니다.

## 테스트가 버그를 잡는지 확인

Sauce Demo에는 일부러 버그를 넣어 둔 계정이 있습니다. 이 계정으로 테스트를 돌려 놓친 버그를 찾고, 잡을 수 있게 보강했습니다.

| 계정 | 전체 버그 | 처음 잡은 수 | 보강 후 잡은 수 |
|---|--:|--:|--:|
| `problem_user` | 6 | 0 | **6** |
| `error_user` | 7 | 6 | **7** |
| `visual_user` | 7 | 1 | **7** |
| `performance_glitch_user` | 1 | 0 | **1** |

## CI

| 구분 | 실행 시점 | 테스트 |
|---|---|--:|
| 스모크 | push, PR | 6 |
| 회귀 | 매일, 수동 | 47 |

- 회귀가 실패하면 실패 목록을 담은 GitHub 이슈를 만들고, 다시 통과하면 닫습니다.
- 실패한 순간의 스크린샷, HTML, 브라우저 콘솔 오류를 리포트에 남깁니다.

## 실행

```bash
pip install -r requirements.txt

python -m pytest                # 전체
python -m pytest -m smoke       # 스모크만
python -m pytest tests/api      # API만
```

| 옵션 | 설명 |
|---|---|
| `--headless` | 브라우저 창 없이 실행 |
| `--keep-open` | 테스트가 끝나도 창 유지 |
| `--sauce-user problem_user` | 버그가 있는 계정으로 실행 (실패하는 것이 정상) |

<details>
<summary>화면 비교 기준 이미지 만들기</summary>

글꼴이 운영체제마다 다르게 그려져서, 저장소에는 CI(리눅스)에서 만든 이미지만 있습니다.

- **내 PC에서 비교하기:** `python -m pytest tests/visual --headless --update-baseline`으로 먼저 만듭니다. 기준 이미지가 없으면 건너뜁니다.
- **화면이 의도적으로 바뀌었을 때:** Actions에서 "화면 비교 기준 이미지 만들기"를 실행하고, 결과를 눈으로 확인한 뒤 `tests/visual/baseline/linux/`에 커밋합니다.

</details>

## 구조

```
api/                 API 클라이언트, 테스트 데이터
pages/               화면별 Page Object
tests/               UI 테스트
├── api/             API 테스트
└── visual/          화면 비교 테스트, 기준 이미지
scripts/             CI 결과에서 실패 목록 추출
.github/workflows/   스모크·회귀, 기준 이미지 생성
```

## 만들면서 쓴 글

- [한 번도 안 돌던 CI를 켰더니 테스트가 깨졌다](https://judeinit.github.io/posts/ci-failed-cart-test/)
- [실패하면 GitHub 이슈가 알아서 생기게 만들기](https://judeinit.github.io/posts/regression-failure-issue/)
- [결제 테스트를 만들다가 0달러 주문을 발견했다](https://judeinit.github.io/posts/checkout-e2e-test/)
- [버그투성이 계정에서도 내 테스트는 전부 통과했다](https://judeinit.github.io/posts/problem-user-test/)
- [처음 보는 버그도 잡을까?](https://judeinit.github.io/posts/error-user-test/)
- [버튼이 엉뚱한 곳에 있어도 테스트는 통과한다](https://judeinit.github.io/posts/visual-regression-test/)
- [5초씩 멈추는데 테스트는 전부 통과했다](https://judeinit.github.io/posts/performance-glitch-test/)
