"""416: 등급별 룬 세기를 봇으로 재며 측정 스크립트를 대화 임시 폴더에 두고, 결과 표를 내용 기록에 적었다. 어느 스킬도 불리지 않았다.
표준 라이브러리 unittest만 사용한다."""
import re
import unittest

from _studio import ROOT

RULES = ROOT / "skills/studio-data/references/data-rules.md"
BUDGET = ROOT / "skills/stat-budget/SKILL.md"
RECORD = ROOT / "skills/content-ideas/references/record.md"
LINK = "data-rules.md#효과가-규칙인-콘텐츠의-비교"


def rule_section():
    return RULES.read_text(encoding="utf-8").split("## 효과가 규칙인 콘텐츠의 비교", 1)[1].split("\n## ", 1)[0]


class MeasureWhereItCanRunAgain(unittest.TestCase):
    def test_script_and_results_live_in_the_project(self):
        text = rule_section()
        self.assertIn("대화 임시 폴더", text)
        self.assertIn("다시 돌릴 수", text)
        self.assertIn("링크", text)          # 설계 기록에는 결과 파일 링크만
        self.assertIn("reports/work/", text)  # 검토 1: 다 하면 지우는 일하던 파일 자리가 아니다

    def test_stat_budget_routes_rule_effects_away(self):
        text = BUDGET.read_text(encoding="utf-8")
        head = text.split("---", 2)[1]
        desc = re.search(r'description: "([^"]+)"', head).group(1)
        self.assertIn("runes", desc)          # '등급에 맞는 세기인지' 요청이 이 스킬에 닿아 길을 안내받는다
        self.assertIn("whose effects are rules", desc)   # 검토 2: 스탯만 바꾸는 룬은 예산으로 잰다
        self.assertIn(LINK, text)
        self.assertIn("스탯만 바꾸는", text)

    def test_content_record_links_measurements(self):
        para = RECORD.read_text(encoding="utf-8").split("## 기록 파일", 1)[1].split("**기록은 지금 모습이다.**", 1)[0]
        self.assertIn(LINK, para)               # 검토 3: 규칙은 data-rules 한 곳, 여기는 링크만
        self.assertNotIn("reports/", para)


if __name__ == "__main__":
    unittest.main()
