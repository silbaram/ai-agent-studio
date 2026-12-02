"""419: 긴 대화가 노트 규칙을 다시 읽지 않고 continue.md 둘째 줄에 경위를 덧붙여 35KB가 됐다. 편집 훅이 노트를 쓸 때마다 본다.
표준 라이브러리 unittest만 사용한다."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from _studio import ROOT, STUDIO, claude

NOTE_DOC = STUDIO / "references/continue-note.md"


def good_note(skill="content-ideas", extra=""):
    line2 = claude.note_pickup_line().replace("<스킬>", skill)
    return "\n".join([
        "# 이어 갈 일 (2026-12-02 14:05 +09:00)",
        line2,
        f"- 하던 일: {skill}, 4단계 — 벌 가를 다듬는 중",
        "- 정할 것: 1. 가와 나 중 무엇을 고를까요?",
        "- 정한 뒤 할 일: 고른 벌을 넘긴다",
        "- 이미 한 것: design/content/skills.md 고침(커밋 전)" + extra,
        "- 먼저 읽을 것: design/content/skills.md '고른 것'",
        "- 일하던 파일: 없음",
    ]) + "\n"


class NoteHook(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="studio-419-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def edit(self, text, rel="continue.md"):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        payload = {"tool_name": "Write", "tool_input": {"file_path": str(path)}}
        return claude.post_edit(json.dumps(payload), project=self.root)

    def test_template_line_comes_from_the_note_doc(self):
        line = claude.note_pickup_line()
        self.assertTrue(line.startswith("이어 받는 법: <스킬> 스킬을 불러 쓴다."))
        self.assertIn(line, NOTE_DOC.read_text(encoding="utf-8"))

    def test_note_in_shape_is_silent(self):
        self.assertEqual(self.edit(good_note()), (0, "", ""))
        self.assertEqual(self.edit(good_note("art-direction")), (0, "", ""))

    def test_history_in_second_line_is_an_error(self):
        # 실제로 자란 모양: 둘째 줄이 틀 대신 지난 일을 적은 글
        text = good_note().split("\n")
        text[1] = "이어 받는 법: proto-0.9를 해 본 사용자의 개선점에서 시작해 키 스킬 역할을 정하고 proto-0.10~0.12를 만들었다."
        code, out, err = self.edit("\n".join(text))
        self.assertEqual(code, 2)
        self.assertIn("둘째 줄", err)
        self.assertIn("continue-note.md", err)

    def test_appended_second_line_is_an_error(self):
        text = good_note().split("\n")
        text[1] += " 답 대신 사용자가 다른 일을 맡겨 그것을 했다."
        code, _, err = self.edit("\n".join(text))
        self.assertEqual(code, 2)
        self.assertIn("둘째 줄", err)

    def test_large_note_is_an_error(self):
        code, _, err = self.edit(good_note(extra=" 지난 일." * 2000))
        self.assertEqual(code, 2)
        self.assertIn("바이트", err)

    def test_many_decisions_in_shape_fit_1(self):
        # 검토 1: 까닭이 긴 정할 것 열을(실제로 열셋까지 있었다) telling-the-user 모양대로 적어도 눈금 안이다
        decision = ("  {n}. 다음 시험판에서 무엇을 먼저 바꿀까요? 지난 판에서 사용자가 말한 답답함을 줄이는 쪽과 직업 차이를 키우는 쪽이 있습니다.\n"
                    "     - 고를 수 있는 것: 가) 대기 시간을 줄인다 / 나) 직업마다 다른 키 스킬을 먼저 연다 / 다) 그대로 두고 더 해 본다\n"
                    "     - 추천: 가. 사용자가 두 번 같은 답답함을 말했고, 법칙 2(손이 바쁜 것이 재미)와 맞습니다. 나는 직업 차이를 키우지만 "
                    "법칙 4(한 판 안에서 고른 것이 보인다)와 부딪고, 다는 다음 판에서도 같은 답답함이 남을 수 있습니다. 봇으로는 대기 시간을 "
                    "줄여도 처치 속도가 크게 바뀌지 않았고, 사람이 해야 아는 것은 손이 바쁜 느낌입니다\n"
                    "     - 정하지 않으면: 다음 시험판을 만들 수 없습니다")
        decisions = "\n".join(decision.format(n=n) for n in range(1, 11))
        text = good_note().replace("- 정할 것: 1. 가와 나 중 무엇을 고를까요?", "- 정할 것:\n" + decisions)
        self.assertGreater(len(text.encode("utf-8")), 8000)
        self.assertEqual(self.edit(text), (0, "", ""))

    def test_bom_note_is_fine_2(self):
        # 검토 2: PowerShell·메모장이 붙이는 BOM은 첫 줄 제목을 가리지 않는다
        self.assertEqual(self.edit("\ufeff" + good_note()), (0, "", ""))

    def test_missing_title_is_an_error(self):
        code, _, err = self.edit(good_note().split("\n", 1)[1])
        self.assertEqual(code, 2)
        self.assertIn("첫 줄", err)

    def test_other_continue_files_are_not_checked(self):
        self.assertEqual(self.edit("아무 글\n", rel="docs/continue.md"), (0, "", ""))
        self.assertEqual(self.edit("아무 글\n", rel="CONTINUE.txt"), (0, "", ""))


class Documented(unittest.TestCase):
    def test_note_doc_points_to_the_hook(self):
        text = NOTE_DOC.read_text(encoding="utf-8")
        self.assertIn("편집 훅", text)

    def test_hook_bullet_names_the_note_check(self):
        skill = (STUDIO / "SKILL.md").read_text(encoding="utf-8")
        bullet = [l for l in skill.splitlines() if l.startswith("- **PostToolUse(Write·Edit)**")][0]
        self.assertIn("continue.md", bullet)
        self.assertIn(str(claude.NOTE_MAX_BYTES), bullet)


if __name__ == "__main__":
    unittest.main()
