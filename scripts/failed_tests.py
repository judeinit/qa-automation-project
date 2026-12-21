"""pytest가 남긴 JUnit XML에서 실패한 테스트 목록을 마크다운으로 뽑는다.

CI에서 회귀 테스트가 실패했을 때 이슈 본문에 넣으려고 만들었다.
사용법: python scripts/failed_tests.py reports/junit.xml
"""
import sys
import xml.etree.ElementTree as ET


def main(path):
    try:
        root = ET.parse(path).getroot()
    except (FileNotFoundError, ET.ParseError):
        print("- (테스트 결과 파일이 없어요. 테스트가 실행되기 전 단계에서 실패했을 수 있어요.)")
        return

    lines = []
    for case in root.iter("testcase"):
        problem = case.find("failure")
        if problem is None:
            problem = case.find("error")
        if problem is None:
            continue
        name = f"{case.get('classname')}::{case.get('name')}"
        message = (problem.get("message") or "").splitlines()[0]
        # fixture(준비 단계)에서 실패하면 pytest가 'failed on setup with "..."' 형태로 감싼다.
        if message.startswith('failed on setup with "'):
            message = "(준비 단계 실패) " + message[len('failed on setup with "'):].rstrip('"')
        message = message[:150]
        lines.append(f"- `{name}`  \n  {message}")

    print("\n".join(lines) if lines else "- (실패한 테스트 케이스가 없어요. 수집 단계나 설정 문제일 수 있어요.)")


if __name__ == "__main__":
    main(sys.argv[1])
