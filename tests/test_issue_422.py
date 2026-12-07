"""422: 긴 대화가 continue.md에 틀에 없는 항목('새로 연 주제(날짜)', '<날짜> 정한 것')을 붙여 결정과 경위를 다시 쌓았다.
훅은 제목·둘째 줄·크기만 봐서 잡지 못했다. 첫 줄에는 시각이 없었다. 표준 라이브러리 unittest만 사용한다."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from _studio import STUDIO, claude
from test_issue_419 import good_note

NOTE_DOC = STUDIO / "references/continue-note.md"


class NoteItems(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="studio-422-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def edit(self, text):
        path = self.root / "continue.md"
        path.write_text(text, encoding="utf-8")
        payload = {"tool_name": "Edit", "tool_input": {"file_path": str(path)}}
        return claude.post_edit(json.dumps(payload), project=self.root)

    def insert(self, line, after="- 하던 일:"):
        lines = good_note().split("\n")
        at = next(i for i, l in enumerate(lines) if l.startswith(after)) + 1
        return "\n".join(lines[:at] + [line] + lines[at:])

    def test_items_come_from_the_note_doc(self):
        items = claude.note_items()
        self.assertEqual(items, ["하던 일", "정할 것", "정한 뒤 할 일", "이미 한 것", "먼저 읽을 것", "일하던 파일"])
        for item in items:
            self.assertIn(f"- {item}:", NOTE_DOC.read_text(encoding="utf-8"))

    def test_new_topic_item_is_an_error(self):
        # 실제로 붙은 모양: 날짜를 단 '새로 연 주제'에 사용자 말과 결정
        code, _, err = self.edit(self.insert('- 새로 연 주제(2026-12-04): design/content/stages.md, 사용자 "좋아", 일반 4분으로 정함'))
        self.assertEqual(code, 2)
        self.assertIn("'새로 연 주제'", err)
        self.assertIn("틀에 없는 항목", err)
        self.assertIn("먼저 읽을 것", err)   # 기록에 두고 링크만 두라고 알린다

    def test_dated_decision_item_is_an_error(self):
        code, _, err = self.edit(self.insert("- 2026-12-04 정한 것: 한 판 약 30분"))
        self.assertEqual(code, 2)
        self.assertIn("'2026-12-04 정한 것'", err)

    def test_heading_and_loose_paragraph_are_errors(self):
        code, _, err = self.edit(good_note() + "\n## 메모\n")
        self.assertEqual(code, 2)
        self.assertIn("## 메모", err)
        code, _, err = self.edit(good_note() + "지난 판에서 사용자가 답답하다고 했다.\n")
        self.assertEqual(code, 2)
        self.assertIn("지난 판에서", err)

    def test_label_with_note_and_bold_is_fine(self):
        text = good_note().replace("- 이미 한 것:", "- 이미 한 것(이번 대화, 커밋 전. 사용자가 커밋은 \"나중에\"):")
        self.assertEqual(self.edit(text), (0, "", ""))
        self.assertEqual(self.edit(good_note().replace("- 하던 일:", "- **하던 일**:")), (0, "", ""))

    def test_indented_lines_inside_items_are_fine(self):
        text = self.insert("  - design/content/skills.md '고른 것'\n  - reports/stage-flow.md", after="- 먼저 읽을 것:")
        self.assertEqual(self.edit(text + "\n"), (0, "", ""))

    def test_long_doing_line_is_an_error(self):
        text = good_note().replace("벌 가를 다듬는 중", "시험판을 기다린다. " + "사용자 \"좋아\", 결정 '조건이 되면 켜짐'. " * 8)
        code, _, err = self.edit(text)
        self.assertEqual(code, 2)
        self.assertIn("하던 일", err)
        self.assertIn(str(claude.NOTE_DOING_MAX), err)

    def test_title_without_time_is_an_error(self):
        for title in ("# 이어 갈 일 (2026-12-07 +09:00)", "# 이어 갈 일 (2026-12-07 14:05)", "# 이어 갈 일 (2026-12-07)"):
            text = good_note().replace("# 이어 갈 일 (2026-12-02 14:05 +09:00)", title)
            code, _, err = self.edit(text)
            self.assertEqual(code, 2, title)
            self.assertIn("시각", err)

    def test_title_forms_that_are_fine(self):
        for title in ("# 이어 갈 일 (2026-12-07 09:30 +09:00)", "# 이어 갈 일 (2026-12-07 09:30:12 +0900)",
                      "# 이어 갈 일 (2026-12-07T00:30Z)", "# 이어 갈 일 (2026-12-07 9:30 KST)"):
            text = good_note().replace("# 이어 갈 일 (2026-12-02 14:05 +09:00)", title)
            self.assertEqual(self.edit(text), (0, "", ""), title)

    def test_flat_decision_shape_is_fine_1(self):
        # 검토 1: telling-the-user의 정할 것 모양을 들여 쓰지 않고 그대로 옮겨도 정할 것 안의 줄이다
        flat = ("- 정할 것:\n1. 가와 나 중 무엇을 고를까요?\n- 고를 수 있는 것: 가 / 나\n- 추천: 가. 법칙 2와 맞다\n"
                "- 정하지 않으면: 넘기지 못한다\n2) 다음 판을 만들까요?\n- 고를 수 있는 것: 예 / 아니오")
        text = good_note().replace("- 정할 것: 1. 가와 나 중 무엇을 고를까요?", flat)
        self.assertEqual(self.edit(text), (0, "", ""))

    def test_decision_shape_outside_decisions_is_an_error_1(self):
        code, _, err = self.edit(self.insert("- 추천: 가", after="- 먼저 읽을 것:"))
        self.assertEqual(code, 2)
        self.assertIn("'추천'", err)

    def test_history_merged_into_an_item_is_an_error_2(self):
        # 검토 2: 틀 밖 항목을 '이미 한 것'에 합쳐도 길이로 잡는다. 들여 쓴 줄로 나눠도 그 항목에 센다
        history = " 2026-12-04 정한 것: 일반 4분, 9스테이지(사용자 \"좋아\"). 새로 연 주제: stages.md, enemies.md." * 8
        code, _, err = self.edit(good_note(extra=history))
        self.assertEqual(code, 2)
        self.assertIn("'이미 한 것'", err)
        self.assertIn(str(claude.NOTE_ITEM_MAX), err)
        self.assertIn("합치지", err)
        code, _, err = self.edit(self.insert("  " + history, after="- 이미 한 것:"))
        self.assertEqual(code, 2)
        self.assertIn("'이미 한 것'", err)

    def test_long_decisions_are_not_item_limited_2(self):
        decisions = "\n".join(f"  {n}. 질문 {n}?\n     - 고를 수 있는 것: 가 / 나\n     - 추천: 가. " + "까닭을 길게 적는다. " * 10
                              for n in range(1, 6))
        text = good_note().replace("- 정할 것: 1. 가와 나 중 무엇을 고를까요?", "- 정할 것:\n" + decisions)
        self.assertEqual(self.edit(text), (0, "", ""))

    def test_title_with_trailing_text_says_so_3(self):
        text = good_note().replace("14:05 +09:00)", "14:05 +09:00) 스테이지 작업")
        code, _, err = self.edit(text)
        self.assertEqual(code, 2)
        self.assertIn("스테이지 작업", err)
        self.assertNotIn("다 있지 않습니다", err)

    def test_missing_second_line_still_checks_items_4(self):
        lines = good_note().split("\n")
        lines[2] = lines[2].replace("벌 가를 다듬는 중", "기다린다. " * 40)
        code, _, err = self.edit("\n".join(lines[:1] + lines[2:]))
        self.assertEqual(code, 2)
        self.assertIn("둘째 줄", err)
        self.assertIn("'하던 일' 줄이", err)

class Documented(unittest.TestCase):
    def test_hook_bullet_names_the_item_check(self):
        skill = (STUDIO / "SKILL.md").read_text(encoding="utf-8")
        bullet = [l for l in skill.splitlines() if l.startswith("- **PostToolUse(Write·Edit)**")][0]
        self.assertIn("항목", bullet)
        self.assertIn(str(claude.NOTE_DOING_MAX), bullet)

    def test_note_doc_sends_decisions_to_records(self):
        text = NOTE_DOC.read_text(encoding="utf-8")
        self.assertIn("틀에 없는 항목", text)


if __name__ == "__main__":
    unittest.main()
