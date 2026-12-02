"""418: 문서를 정리해 달라는 요청에 content-ideas가 불리지 않아 414의 '기록이 길어졌을 때'에 닿지 못했다.
표준 라이브러리 unittest만 사용한다."""
import re
import unittest

from _studio import ROOT

SKILL = ROOT / "skills/content-ideas/SKILL.md"
RECORD = ROOT / "skills/content-ideas/references/record.md"


def description():
    head = SKILL.read_text(encoding="utf-8").split("---", 2)[1]
    return re.search(r'description: "([^"]+)"', head).group(1)


class TidyRequestReachesTheSkill(unittest.TestCase):
    def test_description_names_tidy_requests(self):
        desc = description()
        self.assertIn("tidy", desc)
        self.assertIn("content plan documents", desc)   # 검토 3: 제작 계획·기획서 정리까지 덮지 않는다
        self.assertLess(len(desc), 1024)

    def test_split_request_becomes_sections_of_the_record(self):
        text = RECORD.read_text(encoding="utf-8")
        tidy = text.split("## 기록이 길어졌을 때", 1)[1].split("\n## ", 1)[0]
        self.assertIn("나눠 달라고", tidy)
        self.assertIn("'고른 것' 안에", tidy)          # 검토 2: 어느 단계에서 나누는지
        self.assertIn("맨 위 절은 틀 그대로", tidy)

    def test_screen_distinctions_go_to_handed_rest_1(self):
        text = RECORD.read_text(encoding="utf-8")
        rest = [l for l in text.splitlines() if l.startswith("- 나머지:")][0]
        self.assertIn("화면", rest)
        self.assertIn("art-handoff", rest)

    def test_tidy_moves_accepted_content_from_outside_docs_4(self):
        tidy = RECORD.read_text(encoding="utf-8").split("## 기록이 길어졌을 때", 1)[1].split("\n## ", 1)[0]
        self.assertIn("기록 밖", tidy)
        self.assertIn("조사 메모", tidy)

    def test_codex_short_description_mentions_tidy_5(self):
        yaml = (ROOT / "skills/content-ideas/agents/openai.yaml").read_text(encoding="utf-8")
        short = [l for l in yaml.splitlines() if "short_description" in l][0]
        self.assertIn("정리", short)


if __name__ == "__main__":
    unittest.main()
