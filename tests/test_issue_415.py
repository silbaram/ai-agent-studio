"""415: 사용자가 가져온 검토안을 기록 없이 바로 시험판으로 만들었다. 계획 문서가 사실상 원본이 됐다.
표준 라이브러리 unittest만 사용한다."""
import re
import unittest

from _studio import ROOT

SKILL = ROOT / "skills/content-ideas/SKILL.md"
CALLED = ROOT / "skills/content-ideas/references/when-called.md"
TITLE = "## 사용자가 써 온 안을 가져왔을 때"


def section():
    return CALLED.read_text(encoding="utf-8").split(TITLE, 1)[1].split("\n## ", 1)[0]


class BroughtPlan(unittest.TestCase):
    def test_description_names_brought_plans(self):
        head = SKILL.read_text(encoding="utf-8").split("---", 2)[1]
        desc = re.search(r'description: "([^"]+)"', head).group(1)
        self.assertIn("brings a written content plan", desc)   # 검토 2: 코드·일정 계획까지 덮지 않는다

    def test_step1_points_to_the_section(self):
        step1 = SKILL.read_text(encoding="utf-8").split("### 1.", 1)[1].split("### 2.", 1)[0]
        self.assertIn("references/when-called.md#사용자가-써-온-안을-가져왔을-때", step1)

    def test_plan_goes_through_the_record_before_building(self):
        text = section()
        self.assertIn("조사 메모", text)        # 원문은 링크로
        self.assertIn("법칙 대조", text)        # 벌로 싣고 법칙에 댄다
        self.assertIn("고른 것", text)
        self.assertIn("넘긴 곳을 적은 뒤", text)  # 시험판은 그 뒤
        self.assertIn("[가정]", text)           # 문서의 수치는 사용자가 정했다고 하기 전까지 가정

    def test_record_is_the_source_afterwards(self):
        text = section()
        self.assertIn("원본은 기록", text)
        self.assertIn("바뀐 곳만", text)


    def test_user_may_skip_sets_but_record_stays_1(self):
        text = section()
        self.assertIn("바로 만들자고 하면 따르", text)
        self.assertIn("한 줄씩", text)

    def test_set_name_names_the_document_3(self):
        self.assertIn("가져온 안: <문서 이름>", section())

    def test_codex_short_description_4(self):
        yaml = (ROOT / "skills/content-ideas/agents/openai.yaml").read_text(encoding="utf-8")
        short = [l for l in yaml.splitlines() if "short_description" in l][0]
        self.assertIn("써 온 안", short)

    def test_history_has_no_made_up_quote_5(self):
        self.assertNotIn('"확인하고 진행하자"', (ROOT / "docs/architecture.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
