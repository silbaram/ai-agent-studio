"""414: 내용 기록과 이어 갈 일 노트가 쌓이기만 해 읽을 수 없게 되고, 사용자가 정리를 부탁하자 정리본(둘째 기록)이 생겼다.
표준 라이브러리 unittest만 사용한다."""
import unittest

from _studio import ROOT

CONTENT = ROOT / "skills/content-ideas"
RECORD = CONTENT / "references/record.md"
NOTE = ROOT / "skills/studio-data/references/continue-note.md"


def read(path):
    return path.read_text(encoding="utf-8")


def template(text):
    return text.split("```markdown", 1)[1].split("```", 1)[0]


class RecordIsCurrentState(unittest.TestCase):
    def test_record_has_scope_not_open_questions_section(self):
        tpl = template(read(RECORD))
        self.assertNotIn("## 정할 것", tpl)   # 묻고 답한 것이 쌓이던 절
        self.assertIn("## 범위", tpl)
        self.assertNotIn("'정할 것'", read(CONTENT / "references/when-called.md"))

    def test_record_is_overwritten_not_appended(self):
        text = read(RECORD)
        self.assertIn("**기록은 지금 모습이다.**", text)
        self.assertIn("git", text.split("**기록은 지금 모습이다.**", 1)[1].split("\n", 1)[0])

    def test_unchosen_sets_fold_to_one_line(self):
        tpl = template(read(RECORD))
        self.assertNotIn("고르지 않은 벌도 지우지 않는다", tpl)
        sets = tpl.split("## 벌", 1)[1].split("##", 1)[0]
        self.assertIn("한 줄", sets)


class TidyInPlace(unittest.TestCase):
    def test_tidy_section_forbids_second_document(self):
        text = read(RECORD)
        self.assertIn("## 기록이 길어졌을 때", text)
        section = text.split("## 기록이 길어졌을 때", 1)[1].split("\n## ", 1)[0]
        self.assertIn("새 문서를 만들지 않는다", section)
        self.assertIn("[결정: 사용자", section)   # 지우는 것은 지난 모습이지 사용자의 결정이 아니다

    def test_skill_table_points_to_tidy_section(self):
        skill = read(CONTENT / "SKILL.md")
        self.assertIn("references/record.md#기록이-길어졌을-때", skill)


class NoteIsRewritten(unittest.TestCase):
    def test_existing_note_is_not_carried_over(self):
        text = read(NOTE)
        self.assertNotIn("그 내용을 이어 받아 고쳐 쓴다", text)
        self.assertIn("경위는 옮기지 않는다", text)

    def test_done_line_is_this_stop_only(self):
        line = [l for l in read(NOTE).splitlines() if l.startswith("- 이미 한 것:")][0]
        self.assertIn("이번 대화", line)

    def test_second_line_has_no_history(self):
        bullet = [l for l in read(NOTE).splitlines() if l.startswith("- **이어 받는 법은 노트 둘째 줄에 둔다.**")][0]
        self.assertIn("경위", bullet)


def section(text, head):
    return text.split(head, 1)[1].split("\n## ", 1)[0]


class Review(unittest.TestCase):
    """414 먼저 검토에서 나온 것."""

    def test_chosen_and_handed_keep_earlier_rounds_1(self):
        tpl = template(read(RECORD))
        for head in ("## 고른 것", "## 넘긴 곳"):
            self.assertIn("앞선 차례", tpl.split(head, 1)[1].split("\n## ", 1)[0], head)

    def test_note_carries_uncommitted_changes_3(self):
        text = read(NOTE)
        place = [l for l in text.splitlines() if l.startswith("**자리:**")][0]
        done = [l for l in text.splitlines() if l.startswith("- 이미 한 것:")][0]
        self.assertIn("커밋하지 않은", place)
        self.assertIn("커밋하지 않은", done)

    def test_step5_still_writes_handed_section_4(self):
        step5 = read(CONTENT / "SKILL.md").split("### 5. 가르고 넘긴다", 1)[1].split("\n## ", 1)[0]
        self.assertIn("'넘긴 곳'에 적는다", step5)

    def test_sets_fold_after_handing_on_5(self):
        sets = template(read(RECORD)).split("## 벌", 1)[1].split("\n## ", 1)[0]
        self.assertIn("넘긴 뒤", sets)
        tidy = section(read(RECORD), "## 기록이 길어졌을 때")
        self.assertIn("넘긴 차례", tidy)

    def test_no_git_claim_without_commit_6_8(self):
        text = read(RECORD)
        tidy = section(text, "## 기록이 길어졌을 때")
        self.assertIn("되찾을 수 없다", tidy)
        self.assertNotIn("git에 있다", tidy)
        self.assertEqual(text.count("git에 있다"), 1)

    def test_issue_417_does_not_lean_on_414_7(self):
        self.assertNotIn("414와 함께", read(ROOT / "docs/skill-issues.md"))


if __name__ == "__main__":
    unittest.main()
