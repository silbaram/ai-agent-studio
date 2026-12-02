"""420: 정리할 때 이미 있던 정리본(기록 밖 문서)을 지울지 묻지 않고 남겼다. 그 결정이 3번 문장 끝에 묻혀 있었다.
표준 라이브러리 unittest만 사용한다."""
import unittest

from _studio import ROOT

RECORD = ROOT / "skills/content-ideas/references/record.md"


def steps():
    tidy = RECORD.read_text(encoding="utf-8").split("## 기록이 길어졌을 때", 1)[1].split("\n## ", 1)[0]
    return {line[0]: line for line in tidy.splitlines() if line[:2] in ("1.", "2.", "3.", "4.", "5.")}


class OutsideDocsAreADecision(unittest.TestCase):
    def test_report_step_raises_outside_docs_as_a_decision(self):
        five = steps()["5"]
        self.assertIn("옮겨 적은 문서", five)
        self.assertIn("정할 것", five)
        for choice in ("지울지", "보관 폴더", "링크하는 안내"):   # 검토 1: 수치를 옮겨 적은 채 남기는 것은 선택지가 아니다
            self.assertIn(choice, five)
        self.assertNotIn("남길지", five)
        self.assertIn("어긋", five)          # 사용자가 그대로 두자고 하면 어긋날 수 있다고 말한다

    def test_only_copies_are_asked_about_2(self):
        five = steps()["5"]
        self.assertIn("옮겨 적은 문서", five)
        self.assertIn("가져온 검토안", five)   # 원래 자료는 묻지 않는다고 적는다

    def test_decision_lives_in_one_step(self):
        self.assertNotIn("지우거나 옮길지는 사용자가 정한다", steps()["3"])


if __name__ == "__main__":
    unittest.main()
