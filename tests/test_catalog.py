import pytest


# 상품마다 다른 이미지가 나오는지
def test_product_images_are_different(inventory):
    urls = inventory.get_image_urls()
    assert len(set(urls)) == len(urls), "서로 다른 상품에 같은 이미지가 나오면 안 됨"


# 이름순 정렬
@pytest.mark.parametrize("value, reverse", [("az", False), ("za", True)])
def test_sort_by_name(inventory, value, reverse):
    # 처음 화면이 이미 이름 오름차순이라, 반대로 바꿔 둔 뒤 확인해야 정렬이 동작했는지 알 수 있다.
    inventory.sort_by("za" if value == "az" else "az")
    before = inventory.get_product_names()

    inventory.sort_by(value)

    names = inventory.get_product_names()
    assert names == sorted(names, reverse=reverse)
    assert names != before, "정렬을 바꾸면 순서가 달라져야 함"


# 가격순 정렬
@pytest.mark.parametrize("value, reverse", [("lohi", False), ("hilo", True)])
def test_sort_by_price(inventory, value, reverse):
    inventory.sort_by(value)

    prices = inventory.get_product_prices()
    assert prices == sorted(prices, reverse=reverse)


# 첫 번째 상품만이 아니라 모든 상품을 담을 수 있는지
def test_every_product_can_be_added(inventory):
    names = inventory.get_product_names()
    failed = [name for i, name in enumerate(names) if inventory.click_item_button(i) != "Remove"]
    assert failed == [], f"담기지 않는 상품: {failed}"


# 상품 목록 화면에서 담은 상품을 바로 뺄 수 있는지
def test_remove_from_product_list(inventory):
    assert inventory.click_item_button(0) == "Remove"
    assert inventory.click_item_button(0) == "Add to cart", "Remove를 누르면 다시 담기 버튼으로 바뀌어야 함"
    assert inventory.count_now(inventory.CART_BADGE) == 0


# 상품 이름을 누르면 그 상품의 상세 화면이 열리는지
def test_product_link_opens_same_product(inventory):
    wrong = {}
    for i, name in enumerate(inventory.get_product_names()):
        opened = inventory.open_detail(i)
        if opened != name:
            wrong[name] = opened
        inventory.back_to_list()
    assert wrong == {}, f"다른 상품이 열림: {wrong}"


# 상세 화면의 설명과 가격이 목록에 나온 것과 같은지
def test_product_detail_matches_list(inventory):
    names = inventory.get_product_names()
    expected = inventory.get_product_infos()
    wrong = {}
    for i, name in enumerate(names):
        inventory.open_detail(i)
        shown = inventory.get_detail_info()
        if shown != expected[i]:
            wrong[name] = shown
        inventory.back_to_list()
    assert wrong == {}, f"목록과 다르게 나온 상품 (설명, 가격): {wrong}"
