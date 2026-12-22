from PIL import Image, ImageChops, ImageDraw

# 색이 이만큼(0~255) 이하로 다른 픽셀은 같은 것으로 본다.
COLOR_TOLERANCE = 16


def compare_images(baseline_path, actual_path, diff_path):
    """두 스크린샷에서 다른 픽셀 수를 센다. 다르면 바뀐 부분을 표시한 이미지를 남긴다."""
    baseline = Image.open(baseline_path).convert("RGB")
    actual = Image.open(actual_path).convert("RGB")
    assert baseline.size == actual.size, f"화면 크기가 다름: 기준 {baseline.size}, 현재 {actual.size}"

    red, green, blue = ImageChops.difference(baseline, actual).split()
    strongest = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    mask = strongest.point(lambda value: 255 if value > COLOR_TOLERANCE else 0)
    changed = mask.histogram()[255]

    if changed:
        # 현재 화면을 흐리게 깔고, 바뀐 픽셀은 빨갛게, 바뀐 구역은 네모로 표시한다.
        diff = Image.blend(actual, Image.new("RGB", actual.size, "white"), 0.6)
        diff.paste((220, 0, 0), mask=mask)
        draw = ImageDraw.Draw(diff)
        cell = 40
        for x in range(0, mask.width, cell):
            for y in range(0, mask.height, cell):
                if mask.crop((x, y, x + cell, y + cell)).getbbox():
                    draw.rectangle((x, y, x + cell, y + cell), outline=(255, 140, 0))
        diff.save(diff_path)
    return changed
